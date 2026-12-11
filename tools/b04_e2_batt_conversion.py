"""Offline stock battery-temperature digital conversion and nominal acquisition gate.
No peripheral or physical I/O. Read-only FLASH, RAM writes only.
"""
from pathlib import Path
from hashlib import sha1,sha256
from collections import Counter
import sys
from cpu16 import decode
from cpu16sim import CPU
B=0xf8000; END=B+4096
PINS={'cpu16sim.py':'6d3b53e241085d4f686af59a06cb5a3c05315d37','cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085','cpu16_isa.json':'7cc7427ae08bd042e4ec007aab8f3458257d5742'}
ROMS={'05269833AI':'37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd','05269834AJ':'936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3','05293190AC':'f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea','05032017AA':'0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4'}
PTS=[(0,255),(47,183),(75,156),(100,138),(130,120),(160,102),(189,84),(222,57),(241,30),(255,0)]
class Bench(CPU):
    def rb(self,a):
        a&=0xfffff;assert a<self.rom_size or B<=a<END,('read',hex(a));return super().rb(a)
    def wb(self,a,v):
        a&=0xfffff;assert B<=a<END,('write',hex(a));return super().wb(a,v)
def interp(x):
    if x<=PTS[0][0]:return PTS[0][1]
    if x>=PTS[-1][0]:return PTS[-1][1]
    for (a,b),(c,d) in zip(PTS,PTS[1:]):
        if a<=x<=c:return b-(x-a)*(b-d)//(c-a)
    raise AssertionError(x)
def run(n,r):
    g=n=='05032017AA';start=0xd6b6 if g else 0xd67c;gate=0xd6ba if g else start;stop=0xd6e4 if g else 0xd6a6
    assert r[0x330]==(0x22 if g else 0x28)
    assert decode(r,gate).target()==stop and not r[0x330]&0x10
    if g:
        assert decode(r,start).target()==0x2c67a
        assert decode(r,0x2c68e).target()==0xc08e
        assert r[0x7065:0x707b]==bytes([10,128]+[v for pt in PTS for v in pt])
        assert not r[0x330]&4
    c=Bench(r);total=Counter();digest=sha256()
    for k,seed in enumerate((0,85,170,255)):
        for x in (range(256) if g else (0,)):
            c.reset_regs();c.mem[B:END]=bytes([seed])*4096;c.reads.clear();c.writes.clear();c.d=((seed^x)<<8)|((x*3+seed)&255);initial_d=c.d
            if g:c.ram_byte(0xa5e,x)
            exp=bytearray(c.mem[B:END]);y=interp(x) if g else None;word=(0xd55+(y*65536)//461) if g else None
            if g:exp[0xc5d]=y;exp[0xae2:0xae4]=word.to_bytes(2,'big')
            c.jump(start);calls=Counter();lookup_inputs=[]
            while (p:=(c.pk<<16)|c.pc)!=stop:
                assert c.steps<512,('budget',hex(p));calls[p]+=1
                if p==0x2c68e:lookup_inputs.append((c.a,c.ix))
                c.step(p)
            assert c.mem[B:END-32]==exp[:-32],(n,seed,x,[(hex(i),a,b) for i,(a,b) in enumerate(zip(c.mem[B:END-32],exp[:-32])) if a!=b][:10])
            assert c.mem[:len(r)]==r and c.sp==0x8ffe and c.ccr()&0xe0==0xe0 and c.d==initial_d and c.k()&15==15
            assert calls[gate]==1 and calls[0x2c67a]==int(g) and calls[0xc08e]==int(g)
            assert lookup_inputs==([(x,0x7065)] if g else [])
            if g:assert c.e==word
            else:assert c.steps==1 and not c.writes
            total.update(cases=1,steps=c.steps,conversion=int(g),lookup=int(g),gate_skip=1)
            digest.update(bytes([seed,x])+((word if g else 0).to_bytes(2,'big')))
            print('PASS',n,seed,x,y,word,c.steps,flush=False)
    print('ROM TOTAL',n,dict(total),digest.hexdigest(),flush=True);return total
def main():
    print('Python',sys.version.split()[0],flush=True)
    for n,h in PINS.items():
        b=Path(__file__).with_name(n).read_bytes();actual=sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();assert actual==h;print('PIN',n,h)
    images={}; reverse={h:n for n,h in ROMS.items()}
    for p in Path(sys.argv[1]).glob('*.bin'):
        b=p.read_bytes();h=sha256(b).hexdigest()
        if h in reverse:
            n=reverse[h];assert len(b)==262144 and n not in images;images[n]=b;print('SHA256',n,h)
    assert set(images)==set(ROMS);total=Counter()
    for n,b in sorted(images.items()):total.update(run(n,b))
    print('TOTAL',dict(total));print('EXIT=0')
if __name__=='__main__':main()

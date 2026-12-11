"""Offline selected original-ROM startup slices, no hardware access."""
from pathlib import Path
from hashlib import sha1,sha256
from collections import Counter
import argparse,sys
from cpu16 import decode
from cpu16sim import CPU
B=0xf8000; END=B+4096; IO=B+0x1012
PINS={'cpu16sim.py':'6d3b53e241085d4f686af59a06cb5a3c05315d37','cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085','cpu16_isa.json':'7cc7427ae08bd042e4ec007aab8f3458257d5742'}
ROMS={'91cb7e264c3cc657153ccab9c8137ef2ae12d96ce5dae670ed29a4a3ed6af9da':'AH','37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd':'AI','936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3':'AJ','f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea':'F','0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4':'G'}
class Bench(CPU):
    def __init__(self,r,io=False):
        self.io=io;self.iow=[];super().__init__(r)
    def rb(self,a):
        a &= 0xfffff; assert a<self.rom_size or B<=a<END or self.io and IO<=a<IO+2,('read',hex(a));return super().rb(a)
    def wb(self,a,v):
        a &= 0xfffff;assert B<=a<END or self.io and IO<=a<IO+2,('write',hex(a));
        if IO<=a<IO+2:self.iow.append((a,v&255))
        return super().wb(a,v)
def read_table(r,a):
    n,flags=r[a:a+2];assert flags==128 and 1<=n<=16
    p=list(zip(r[a+2:a+2+2*n:2],r[a+3:a+2+2*n:2]));assert all(x<u for (x,y),(u,v) in zip(p,p[1:]));return p
def lookup(p,x):
    if x<=p[0][0]:return p[0][1]
    if x>=p[-1][0]:return p[-1][1]
    for (a,b),(c,d) in zip(p,p[1:]):
        if a<=x<=c:return b+(1 if d>=b else -1)*((x-a)*abs(d-b)//(c-a))
    raise AssertionError(x)
def setup(c,seed):
    c.reset_regs();c.reads.clear();c.writes.clear();c.iow.clear();c.mem[B:END]=bytes([seed])*4096

def execute(c,start,stop):
    c.jump(start); trace=[]
    while (pc:=(c.pk<<16)|c.pc)!=stop:
        assert c.steps<1000,('budget',hex(pc));trace.append(pc);c.step(pc)
    assert c.sp==0x8ffe and c.ccr()&0xe0==0xe0
    return trace

def verify(c,r,exp):
    actual=c.mem[B:END-32];assert actual==exp[:-32],[(hex(i),a,b) for i,(a,b) in enumerate(zip(actual,exp[:-32])) if a!=b][:20]
    assert c.mem[:len(r)]==r

def e1(n,r):
    g=n=='G';start=0xd5d8 if n=='AH' else 0xd54c if g else 0xd538;stop=start+10
    target=decode(r,start+6).target();assert bool(r[0x32e]&4)==g
    c=Bench(r,io=g);total=Counter()
    for seed in (0,85,170,255):
        for val in (0,0x200,0x55aa,0xffff):
            setup(c,seed);c.d=seed*257;c.mem[IO:IO+2]=val.to_bytes(2,'big');exp=bytearray(c.mem[B:END]);
            if g:exp[0xa02]|=6;exp[0xa09]|=1;exp[0xa05]=0
            t=execute(c,start,stop);verify(c,r,exp);assert c.d==seed*257
            if g:
                assert t.count(target)==1 and t.count(target+14)==16 and t.count(target+16)==16,(t,hex(target))
                lo=val&~0x200;hi=val|0x200;assert c.iow==[(IO,lo>>8),(IO+1,lo&255),(IO,hi>>8),(IO+1,hi&255)],c.iow
                assert c.mem[IO:IO+2]==hi.to_bytes(2,'big')
            else:assert t==[start] and not c.iow and c.mem[IO:IO+2]==val.to_bytes(2,'big')
            total.update(cases=1,steps=c.steps,calls=int(g));print('PASS E1',n,seed,val,c.steps,flush=True)
    return total

def e3(n,r):
    g=n=='G';start=0xd9ac if g else 0xd96e;stop=start+4;target=decode(r,start).target();
    assert decode(r,target+0xe).mn=='LDX';t1=decode(r,target+0xe).vals[0][1];p1=read_table(r,t1)
    t2=decode(r,target+0x20).vals[0][1];p2=read_table(r,t2);enabled=bool(r[0x331]&128);assert enabled==g
    t3=decode(r,target+0x42).vals[0][1] if g else decode(r,target+0x42).vals[0][1]
    assert decode(r,target+0x42).mn=='LDX'
    c=Bench(r);total=Counter()
    for seed in (0,85,170,255):
        for x in range(256):
            setup(c,seed);c.ram_byte(0xc,x);exp=bytearray(c.mem[B:END]);exp[0x19]=0x80;exp[0x17]=0x40;exp[0x18]=255
            y=lookup(p1,x);exp[0x2a]=y;exp[0xc5d]=y
            if enabled:
                y2=lookup(p2,x);exp[0xf0]=y2;exp[0xc5d]=y2;exp[0xf2]=8;exp[0x1a:0x22]=r[t3:t3+8];exp[0x22:0x2a]=r[t3:t3+8]
            t=execute(c,start,stop);verify(c,r,exp);assert t.count(target)==1 and t.count(0xc08e)==1+enabled
            total.update(cases=1,steps=c.steps,lookups=1+enabled);print('PASS E3',n,seed,x,c.steps,flush=True)
    return total

def main():
    p=argparse.ArgumentParser();p.add_argument('test',choices=['E1','E3']);p.add_argument('roms',nargs='+',type=Path);a=p.parse_args()
    print('Python',sys.version.split()[0],flush=True)
    for n,h in PINS.items():
        b=Path(__file__).with_name(n).read_bytes();assert sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==h;print('PIN',n,h)
    images={}
    for path in a.roms:
        r=path.read_bytes();h=sha256(r).hexdigest()
        if h in ROMS:
            n=ROMS[h];assert n not in images and len(r)==262144;images[n]=r;print('SHA256',n,h)
    assert set(images)==set(ROMS.values());total=Counter()
    for n,r in sorted(images.items()):
        if a.test=='E3' and n=='AH':continue
        c=(e1 if a.test=='E1' else e3)(n,r);total.update(c);print('ROM TOTAL',n,dict(c),flush=True)
    print('TOTAL',a.test,dict(total),flush=True)
if __name__=='__main__':main()

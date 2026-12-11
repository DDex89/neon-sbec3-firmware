"""Offline exact-ROM final ADC and equipment classification slices; no hardware."""
from pathlib import Path
from hashlib import sha1, sha256
from collections import Counter
import sys
from cpu16 import decode
from cpu16sim import CPU
B=0xf8000; END=B+4096
PINS={'cpu16sim.py':'6d3b53e241085d4f686af59a06cb5a3c05315d37','cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085','cpu16_isa.json':'7cc7427ae08bd042e4ec007aab8f3458257d5742'}
ROMS={'37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd':'AI','936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3':'AJ','f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea':'F','0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4':'G'}
PF=(B+0x7a19)&0xfffff; PC=(B+0x7a41)&0xfffff; CMD=(B+0x770d)&0xfffff; STAT=(B+0x770e)&0xfffff; DATA=(B+0x7715)&0xfffff
class Bench(CPU):
    def __init__(self,r):
        super().__init__(r); self.allowed=set();self.io_reads=[];self.io_writes=[];self.pending=False;self.polls=0;self.delay=None;self.sample=0
    def rb(self,a):
        a&=0xfffff;assert a<self.rom_size or B<=a<END or a in self.allowed,('read',hex(a))
        if a in self.allowed:
            if a==STAT:
                assert self.pending; self.polls+=1
                self.mem[a]=0x80 if self.delay is not None and self.polls>self.delay else 0
            if a==DATA:assert self.pending and self.mem[STAT]&128;self.mem[a]=self.sample;self.pending=False
            self.io_reads.append(a)
        return super().rb(a)
    def wb(self,a,v):
        a&=0xfffff;assert B<=a<END or a in self.allowed and a in (PF,PC,CMD),('write',hex(a))
        if a in self.allowed:
            self.io_writes.append((a,v&255))
            if a==CMD:assert v&255==0x20 and not self.pending;self.pending=True
        return super().wb(a,v)

def init(c,seed):
    c.reset_regs();c.mem[B:END]=bytes([seed])*4096;c.reads.clear();c.writes.clear();c.io_reads.clear();c.io_writes.clear();c.pending=False;c.polls=0

def execute(c,start,stop,held=False):
    c.jump(start);trace=[]
    while (p:=(c.pk<<16)|c.pc)!=stop:
        assert c.steps<256,('budget',hex(p));trace.append(p);c.step(p)
        if held and c.polls==16:break
    assert c.sp==0x8ffe and c.ccr()&0xe0==0xe0
    return trace

def verify(c,r,exp):
    assert c.mem[B:END-32]==exp[:-32],[(hex(i),a,b) for i,(a,b) in enumerate(zip(c.mem[B:END-32],exp[:-32])) if a!=b][:20]
    assert c.mem[:len(r)]==r

def adc(n,r):
    g=n=='G';start=0xd6e4 if g else 0xd6a6;stop=start+44;wait=start+18;off=0x476 if g else 0x470
    assert decode(r,wait).target()==wait
    c=Bench(r);c.allowed={PF,PC,CMD,STAT,DATA};total=Counter()
    for k,seed in enumerate((0,85,170,255)):
        for x in range(256):
            init(c,seed);c.delay=(0,1,3,7)[k];c.sample=x;pf=(x+seed)&255;pc=(255-x)^seed;c.mem[PF]=pf;c.mem[PC]=pc;exp=bytearray(c.mem[B:END]);exp[off]=x
            t=execute(c,start,stop);verify(c,r,exp);assert c.polls==c.delay+1 and t.count(wait)==c.polls and not c.pending
            assert c.io_reads==[PF]+[STAT]*c.polls+[DATA,PC]
            assert c.io_writes==[(PF,(pf&31)|64),(CMD,32),(PC,(pc&239)|8)]
            total.update(complete=1,steps=c.steps,polls=c.polls);print('PASS ADC',n,seed,x,c.polls,c.steps)
        init(c,seed);c.delay=None;c.mem[PF]=seed;c.mem[PC]=seed;exp=bytearray(c.mem[B:END]);t=execute(c,start,stop,True);verify(c,r,exp)
        assert ((c.pk<<16)|c.pc)==wait and c.pending and c.io_reads==[PF]+[STAT]*16 and c.io_writes==[(PF,(seed&31)|64),(CMD,32)]
        total.update(held=1,steps=c.steps,polls=c.polls);print('PASS HELD',n,seed,c.polls,c.steps)
    return total

def equipment(n,r):
    g=n=='G';f=n=='F';start=0xd816 if g else 0xd7d8;stop=start+60;target=decode(r,start).target();off=0x56 if g else 0x55
    # Source-derived fixed stock option mappings, not alternate calibrations.
    # F adds an extra gate for one flag; preserve it in the independent oracle.
    opts=[(0x330,0x10,0,1),(0x32f,8,1,0x20),(0x331,8,0,4),(0x335,8,0,2),(0x333,1,1,0x10),(0x333,0x10,1,0x40),(0x335,4,1,0x80),(0x333,0x80,1,8),(0x32e,4,1,4),(0x32e,0x20,0,0x20)]
    c=Bench(r);total=Counter()
    for k,seed in enumerate((0,85,170,255)):
        for x in range(256):
            init(c,seed);c.ram_byte(off,x);c.ram_byte(off+1,(x*(2*k+1)+seed)&255);exp=bytearray(c.mem[B:END])
            for a,m,d,v in opts:
                if a==0x331 and f and r[0x337]&1:continue
                if r[a]&m:exp[off+d]|=v
            cal=r[0x316];exp[off+4]=(cal+4 if cal>=5 and r[0x32e]&128 else cal)&255
            flags=exp[off];trans=4 if flags&32 else 2 if r[0x32e]&64 else 3 if flags&16 else 1
            exp[off+3]=trans
            if r[0x33e]&2:exp[off]|=8
            t=execute(c,start,stop);verify(c,r,exp);assert t.count(target)==1 and not c.io_reads and not c.io_writes
            total.update(cases=1,steps=c.steps);total['type'+str(trans)]+=1;print('PASS EQUIPMENT',n,seed,x,trans,c.steps)
    return total

def main():
    assert sys.argv[1] in ('adc','equipment');fn=adc if sys.argv[1]=='adc' else equipment
    print('Python',sys.version.split()[0]);print('MODE',sys.argv[1])
    for n,h in PINS.items():
        b=Path(__file__).with_name(n).read_bytes();assert sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==h;print('PIN',n,h)
    images={}
    for path in sys.argv[2:]:
        r=Path(path).read_bytes();h=sha256(r).hexdigest()
        if h in ROMS:
            n=ROMS[h];assert len(r)==262144 and n not in images;images[n]=r;print('SHA256',n,h)
    assert set(images)==set(ROMS.values());total=Counter()
    for n,r in sorted(images.items()):
        x=fn(n,r);total.update(x);print('ROM TOTAL',n,dict(x))
    print('TOTAL',dict(total))
if __name__=='__main__':main()

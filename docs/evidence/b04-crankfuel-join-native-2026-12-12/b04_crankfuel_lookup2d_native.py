"""Offline qualification of unsigned Lookup2D producer dependencies, stock ROM only."""
from bisect import bisect_right
from collections import Counter
from hashlib import sha1, sha256
from pathlib import Path
import json, sys
from cpu16sim import CPU
from b04_crankfuel_preflight import ROMS

PINS={"cpu16sim.py":"6d3b53e241085d4f686af59a06cb5a3c05315d37",
      "cpu16.py":"9da4a5068bda97cd35f7b0f7556c166edeee2085",
      "cpu16_isa.json":"7cc7427ae08bd042e4ec007aab8f3458257d5742"}
B,END=0xf8000,0xf9000
ENTRY,STOP=0xc08e,0xc1a8
LOOKUP_HASH="bdc350aae931e546593b2a83d0654b384ad3eeb404e82feee4497be4772b6f9a"
# Original source-derived bytes, never used to patch a ROM.
# AJ annotations pin pointers; actual AJ contents must pass admission.
TABLES={
    "AI": (
        ("CrankCoolantAdder", 0xae1, bytes([3,128,0,0,8,33,23,67])),
        ("CrankEthanolScale", 0x860, bytes([2,128,0,0,200,255])),
        ("CrankRpmDecayClosed", 0xa6c, bytes([2,128,4,1,16,128])),
        ("CrankRpmDecay", 0xa62, bytes([2,128,4,1,16,160])),
        ("CrankRpmDecayWeight", 0xa76, bytes([1,128,255,255])),
        ("CrankV0769Decay", 0xa82, bytes([3,128,4,0,9,26,200,51])),
        ("CrankV0769DecayWeight", 0xa8e, bytes([2,128,99,255,160,0])),
        ("CrankBaroDecay", 0xaa4, bytes([1,128,255,0])),
        ("CrankBaroDecayWeight", 0xaac, bytes([1,128,255,255])),
        ("CrankVacuumFactor", 0xab4, bytes([4,128,0,255,65,246,130,236,255,223])),
        ("CrankCoolantAdder2", 0xa9a, bytes([1,128,255,0])),
    ),
    "F": (
        ("CrankCoolantAdder", 0xb6d, bytes([3,128,0,0,8,33,23,67])),
        ("CrankEthanolScale", 0x8ec, bytes([2,128,0,0,200,255])),
        ("CrankRpmDecayClosed", 0xaf8, bytes([2,128,4,1,16,128])),
        ("CrankRpmDecay", 0xaee, bytes([2,128,4,1,16,160])),
        ("CrankRpmDecayWeight", 0xb02, bytes([1,128,255,255])),
        ("CrankV0769Decay", 0xb0e, bytes([3,128,4,0,9,26,200,51])),
        ("CrankV0769DecayWeight", 0xb1a, bytes([2,128,99,255,160,0])),
        ("CrankBaroDecay", 0xb30, bytes([1,128,255,0])),
        ("CrankBaroDecayWeight", 0xb38, bytes([1,128,255,255])),
        ("CrankVacuumFactor", 0xb40, bytes([4,128,0,255,65,246,130,236,255,223])),
        ("CrankCoolantAdder2", 0xb26, bytes([1,128,255,0])),
    ),
    "G": (
        ("CrankCoolantAdder", 0xb6b, bytes([3,128,0,18,5,40,9,85])),
        ("CrankEthanolScale", 0x866, bytes([2,128,0,0,200,255])),
        ("CrankRpmDecayClosed", 0xaf6, bytes([4,128,5,1,7,51,14,102,19,154])),
        ("CrankRpmDecay", 0xaec, bytes([4,128,5,1,7,38,14,102,19,115])),
        ("CrankRpmDecayWeight", 0xb00, bytes([4,128,88,255,177,255,210,205,232,192])),
        ("CrankV0769Decay", 0xb0c, bytes([3,128,4,1,8,64,192,128])),
        ("CrankV0769DecayWeight", 0xb18, bytes([1,128,255,255])),
        ("CrankBaroDecay", 0xb2e, bytes([3,128,81,51,101,11,120,0])),
        ("CrankBaroDecayWeight", 0xb36, bytes([1,128,255,255])),
        ("CrankVacuumFactor", 0xb3e, bytes([4,128,0,255,40,246,81,237,127,228])),
        ("CrankCoolantAdder2", 0xb24, bytes([1,128,255,0])),
    ),
    "AJ": (
        ("CrankCoolantAdder", 0xae1, bytes([3,128,0,0,8,33,23,67])),
        ("CrankEthanolScale", 0x860, bytes([2,128,0,0,200,255])),
        ("CrankRpmDecayClosed", 0xa6c, bytes([2,128,4,1,16,128])),
        ("CrankRpmDecay", 0xa62, bytes([2,128,4,1,16,160])),
        ("CrankRpmDecayWeight", 0xa76, bytes([1,128,255,255])),
        ("CrankV0769Decay", 0xa82, bytes([3,128,4,0,9,26,200,51])),
        ("CrankV0769DecayWeight", 0xa8e, bytes([2,128,99,255,160,0])),
        ("CrankBaroDecay", 0xaa4, bytes([1,128,255,0])),
        ("CrankBaroDecayWeight", 0xaac, bytes([1,128,255,255])),
        ("CrankVacuumFactor", 0xab4, bytes([4,128,0,255,65,246,130,236,255,223])),
        ("CrankCoolantAdder2", 0xa9a, bytes([1,128,255,0])),
    ),
}

def need(ok,info):
    if not ok: raise AssertionError(info)

def points(raw):
    need(len(raw)==2+2*raw[0] and raw[0]>0 and raw[1]==128,"table format")
    p=tuple(zip(raw[2::2],raw[3::2]))
    need(all(a[0]<b[0] for a,b in zip(p,p[1:])),"strict axis")
    return p

def oracle(p,x):
    if x<=p[0][0]:return p[0][1]
    if x>=p[-1][0]:return p[-1][1]
    i=bisect_right([a for a,_ in p],x)-1
    a,y=p[i];b,z=p[i+1]
    delta=abs(z-y)*(x-a)//(b-a)
    return y+delta if z>=y else y-delta

class Guard(CPU):
    def rb(self,a):
        a &= 0xfffff
        need(a<self.rom_size or B<=a<END,("read guard",hex(a)))
        return super().rb(a)
    def wb(self,a,v):
        a &= 0xfffff
        need(a==B+0xc5d or END-64<=a<END,("write guard",hex(a)))
        return super().wb(a,v)
    def step(self,pc):
        need(ENTRY<=pc<STOP,("PC guard",hex(pc)))
        return super().step(pc)

def run(n,r):
    need(sha256(r[ENTRY:STOP]).hexdigest()==LOOKUP_HASH,("lookup region",n))
    c=Guard(r);total=Counter()
    for tid,(name,addr,raw) in enumerate(TABLES[n]):
        need(r[addr:addr+len(raw)]==raw,("stock table mismatch",n,name,hex(addr)))
        p=points(raw)
        print("TABLE",n,tid,name,hex(addr),sha256(raw).hexdigest(),flush=True)
        for x in range(256):
            seed=(0,85,170,255)[(tid+x)%4]
            c.reset_regs();c.mem[B:END]=bytes([seed])*4096
            c.ix,c.xk,c.a,c.b=addr,0,x,seed
            c.e,c.iy=0xa55a,0x1234
            saved=(c.sp,c.e,c.iy,c.k(),c.iz)
            y=oracle(p,x)
            expected=bytearray(c.mem[B:END-64]);expected[0xc5d]=y
            steps=c.call(ENTRY,max_steps=1000)
            need((c.a,c.b)==(y,y),("AB",n,tid,x,y,c.a,c.b))
            need(c.mem[B:END-64]==expected,("RAM",n,tid,x))
            need((c.sp,c.e,c.iy,c.k(),c.iz)==saved,("preserved",n,tid,x))
            need(c.ccr()&0xe0==0xe0,("IPL",n,tid,x))
            need(c.mem[:len(r)]==r,("FLASH",n,tid,x))
            total.update(cases=1,steps=steps)
            print("PASS",n,tid,x,y,steps,flush=True)
    print("ROM TOTAL",n,json.dumps(dict(total),sort_keys=True),flush=True)
    return total

def main():
    need(len(sys.argv)==2,"usage: b04_crankfuel_lookup2d_native.py PRIVATE_ROM_DIRECTORY")
    for name,h in PINS.items():
        b=Path(__file__).with_name(name).read_bytes()
        need(sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==h,("core pin",name))
        print("PIN",name,h,flush=True)
    root=Path(sys.argv[1]);total=Counter()
    for n,(ident,h,*_) in ROMS.items():
        r=(root/(ident+".bin")).read_bytes()
        need(len(r)==262144 and sha256(r).hexdigest()==h,("ROM",n))
        print("ROM",n,h,flush=True)
        total.update(run(n,r))
    need(total["cases"]==11264,("count",total))
    print("TOTAL",json.dumps(dict(total),sort_keys=True),flush=True)

if __name__=="__main__":main()

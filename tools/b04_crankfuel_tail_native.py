"""Isolated offline CrankFuel arithmetic tail; synthetic RAM operands, original code/ROM."""
from collections import Counter
from hashlib import sha1, sha256
from pathlib import Path
import json, sys
from cpu16 import decode
from cpu16sim import CPU
from b04_crankfuel_preflight import ROMS

PINS={"cpu16sim.py":"6d3b53e241085d4f686af59a06cb5a3c05315d37",
      "cpu16.py":"9da4a5068bda97cd35f7b0f7556c166edeee2085",
      "cpu16_isa.json":"7cc7427ae08bd042e4ec007aab8f3458257d5742"}
B,END=0xf8000,0xf9000
LOOKUP,LOOKUP_END=0xc08e,0xc1a8
LOOKUP_HASH="bdc350aae931e546593b2a83d0654b384ad3eeb404e82feee4497be4772b6f9a"
# Start at STD ScratchA, exclusive end just past original RTS.
SITES={"AI":(0x12340,0x123d0,0x09f9),"AJ":(0x12340,0x123d0,0x09f9),
       "F":(0x125f0,0x12680,0x0a85),"G":(0x1240a,0x1249a,0x0a83)}
# (base squared/raw synthetic, three decay coefficients, vacuum Q16, additive Q16).
# Zero decay is identity (branch skips multiplication); zero vacuum is not identity.
# High raw values deliberately exercise arithmetic saturation, not stock reachability.
VECTORS=(
 (0,0,0,0,0xff00,0),
 (1,0,0,0,0x8000,0),
 (24**2,0,0,0,0xff00,0),
 (91**2,0,0,0,0xff00,0),
 (70**2,0xff00,0x8000,0x4000,0xc000,0x2000),
 (70**2,0,0x8000,0,0xff00,0),
 (91**2,0x8000,0,0x8000,0x8000,0x8000),
 (91**2,0,0,0,0,0xff00),
 (91**2,0x0001,0,0,0xff00,0),
 (91**2,0xffff,0xffff,0xffff,0xff00,0xff00),
 (0x5555,0,0,0,0xff00,0),
 (0x5556,0,0,0,0xff00,0),
 (0x5557,0,0,0,0xff00,0),
 (0xffff,0,0,0,0xff00,0),
 (0xffff,0,0,0,0xff00,0xff00),
 (0x8001,0x7fff,0x8000,0xffff,0x8000,0x0100),
)

def need(ok,info):
    if not ok: raise AssertionError(info)

def q16(a,b):
    return (a*b+32768)//65536

def factor(n,x):
    if n!="G": return 64
    return 96 if x<=177 else 32 if x>=232 else 96-(64*(x-177))//55

def model(n,v,x):
    base,d2,d4,d6,vac,add=v
    e=base
    for d in (d2,d4,d6):
        if d: e=q16(e,d)
    e=q16(e,vac)
    scratch8=vac
    if add:
        scratch8=e
        e=(e+q16(e,add))&0xffff
    pulse=(3*(e//2))&0xffff # stock cylinder count 4
    bank=min(65535,pulse*4)
    y=factor(n,x)
    return scratch8,pulse,bank,(bank*y)//256,y

def selftest():
    for a in range(65536):
        for b in (0,1,0x7fff,0x8000,0xffff,0xff00):
            hi,lo=divmod(a*b,65536)
            need(q16(a,b)==hi+(lo>=32768),("q16",a,b))
    for p in range(65536):
        need(min(65535,p*4)==(65535 if p>=0x4000 else p*4),("bank",p))
    need(model("AI",(1,0,0,0,0x8000,0),0)==(0x8000,0,0,0,64),"odd truncation")
    need(model("AI",(4,0,0,0,0x8000,0),0)==(0x8000,3,12,3,64),"base example")
    need(factor("G",177)==96 and factor("G",232)==32,"G endpoints")
    print("ORACLE_SELFTEST PASS 393216 Q16 65536 SATURATION",flush=True)

class Guard(CPU):
    def __init__(self,r,start,end):
        self.start,self.end=start,end
        super().__init__(r)
    def rb(self,a):
        a&=0xfffff
        need(a<self.rom_size or B<=a<END,("read guard",hex(a)))
        return super().rb(a)
    def wb(self,a,v):
        a&=0xfffff
        need(B<=a<END,("write guard",hex(a)))
        return super().wb(a,v)
    def step(self,pc):
        need(self.start<=pc<self.end or LOOKUP<=pc<LOOKUP_END,("PC guard",hex(pc)))
        return super().step(pc)

def run(n,r):
    start,end,table=SITES[n]
    need(sha256(r[LOOKUP:LOOKUP_END]).hexdigest()==LOOKUP_HASH,("Lookup2D pin",n))
    want=bytes((2,128,177,96,232,32)) if n=="G" else bytes((1,128,255,64))
    need(r[table:table+len(want)]==want,("table pin",n))
    ins=[];pc=start
    while pc<end:
        x=decode(r,pc)
        need(x is not None and x.size>0 and pc+x.size<=end,("decode",n,hex(pc)))
        ins.append(x);pc+=x.size
    need(pc==end and ins[0].mn=="STD" and dict(ins[0].vals).get("ff")==0xfa and ins[-1].mn=="RTS",("boundaries",n))
    need([x.target() for x in ins if x.mn=="JSR"]==[LOOKUP],("lookup call",n))
    j=next(i for i,x in enumerate(ins) if x.mn=="JSR")
    need(ins[j-1].mn=="LDX" and dict(ins[j-1].vals).get("jjkk")==table,("lookup pointer",n))
    tests=[x for x in ins if x.mn=="BRSET"]
    need(len(tests)==2,"cylinder tests")
    for x in tests:
        f=dict(x.vals)
        need(f.get("mm")==6 and "hhll" in f and r[f["hhll"]]==4,("stock cylinders",n,x))
    print("REGION",n,hex(start),hex(end),sha256(r[start:end]).hexdigest(),flush=True)
    c=Guard(r,start,end);totals=Counter()
    for i,v in enumerate(VECTORS):
        for x in range(256):
            seed=(0,85,170,255)[(i+x)%4]
            c.reset_regs()
            c.mem[B:END]=bytes([seed])*4096
            for off,val in zip((0xf0,0xf2,0xf4,0xf6,0xf8),v[:5]): c.ram_word(off,val)
            c.ram_byte(0xfc,x);c.d=v[5]
            expected=bytearray(c.mem[B:END-64])
            s8,pulse,bank,cool,y=model(n,v,x)
            for off,val in ((0xfa,v[5]),(0xf8,s8),(0x766,pulse),(0x780,bank),(0x782,bank),(0x76b,cool)):
                expected[off:off+2]=val.to_bytes(2,"big")
            expected[0xc5d]=y
            sp=c.sp
            steps=c.call(start,max_steps=1000)
            need(c.mem[B:END-64]==expected,("RAM",n,i,x,[(hex(k),a,b) for k,(a,b) in enumerate(zip(c.mem[B:END-64],expected)) if a!=b][:12]))
            need(c.sp==sp and c.ccr()&0xe0==0xe0 and c.e==cool,("registers",n,i,x))
            need(c.mem[:len(r)]==r,("FLASH",n,i,x))
            totals.update(cases=1,steps=steps,saturated=int(bank==65535))
            print("PASS",n,i,x,pulse,bank,cool,s8,steps,flush=True)
    print("ROM TOTAL",n,json.dumps(dict(totals),sort_keys=True),flush=True)
    return totals

def main():
    selftest()
    if sys.argv[1:]==["--selftest"]:return
    need(len(sys.argv)==2,"usage: b04_crankfuel_tail_native.py PRIVATE_ROM_DIRECTORY")
    for name,h in PINS.items():
        b=Path(__file__).with_name(name).read_bytes()
        need(sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==h,("core pin",name))
        print("PIN",name,h,flush=True)
    root=Path(sys.argv[1]);tot=Counter()
    for n,(ident,h,*_) in ROMS.items():
        r=(root/(ident+".bin")).read_bytes()
        need(len(r)==262144 and sha256(r).hexdigest()==h,("ROM",n))
        print("ROM",n,h,flush=True)
        tot.update(run(n,r))
    need(tot["cases"]==16384,("count",tot))
    print("TOTAL",json.dumps(dict(tot),sort_keys=True),flush=True)

if __name__=="__main__":main()

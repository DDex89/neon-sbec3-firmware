"""Offline, exact-byte oracle for the two stock unsigned CrankFuel Lookup3D tables."""
from bisect import bisect_right
from hashlib import sha1, sha256
from pathlib import Path
from collections import Counter
import json, sys
from cpu16sim import CPU
from b04_crankfuel_preflight import ROMS

PINS = {"cpu16sim.py":"6d3b53e241085d4f686af59a06cb5a3c05315d37",
        "cpu16.py":"9da4a5068bda97cd35f7b0f7556c166edeee2085",
        "cpu16_isa.json":"7cc7427ae08bd042e4ec007aab8f3458257d5742"}
B, END = 0xF8000, 0xF9000
ENTRY, STOP = 0xC214, 0xC36A
POS = (0,1,31,32,63,127,128,255)
BASE = ((94,99,110,121,132,144,155,194,205),(91,88,70,62,54,46,37,27,24))
ETH = ((99,105,110,144,204),(16,16,16,16,16))
GBASE = ((99,105,110,121,132,144,155,177,232),(70,63,57,50,43,36,30,24,18))
GETH = ((99,105,110,121,132),(39,20,26,64,128))
TABLES = {"AI":((0xA05,BASE),(0xAC0,ETH)), "AJ":((0xA05,BASE),(0xAC0,ETH)),
          "F":((0xA91,BASE),(0xB4C,ETH)), "G":((0xA8F,GBASE),(0xB4A,GETH))}

def need(ok, info):
    if not ok: raise AssertionError(info)

def lerp(a,b,f):
    # Round magnitude to nearest, ties away from zero; then apply direction.
    mag = (abs(b-a)*f+128)//256
    return a+mag if b>=a else a-mag

def oracle(axis, rows, pos, col):
    i=max(0,bisect_right(axis,col)-1)
    k=min(i+1,len(axis)-1)
    fc=0 if col<=axis[0] or i==k else (256*(col-axis[i]))//(axis[k]-axis[i])
    j,fr=divmod(pos*(len(rows)-1),256)
    jj=min(j+1,len(rows)-1)
    return lerp(lerp(rows[j][i],rows[j][k],fc),
                lerp(rows[jj][i],rows[jj][k],fc),fr)

def selftest():
    for a in range(256):
        for b in range(256):
            need(lerp(a,b,0)==a,("endpoint",a,b))
            for f in (1,127,128,129,255):
                v=lerp(a,b,f)
                need(min(a,b)<=v<=max(a,b),("bounds",a,b,f))
    need(lerp(0,1,128)==1 and lerp(1,0,128)==0,"tie direction")
    need(oracle((0,128),((0,100),(50,150)),128,64)==75,"two-axis example")
    print("ORACLE_SELFTEST PASS",flush=True)

class Guard(CPU):
    def rb(self,a):
        a &= 0xfffff
        need(a<self.rom_size or B<=a<END,("read guard",hex(a)))
        return super().rb(a)
    def wb(self,a,v):
        a &= 0xfffff
        need(B<=a<END,("write guard",hex(a)))
        return super().wb(a,v)
    def step(self,pc):
        need(ENTRY<=pc<STOP,("PC guard",hex(pc)))
        return super().step(pc)

def run(n,r):
    c=Guard(r)
    totals=Counter()
    for tid,(addr,(axis,row)) in enumerate(TABLES[n]):
        size=len(axis)
        raw=bytes([size,size,0])+bytes(axis)+bytes(row)*size
        need(r[addr:addr+len(raw)]==raw,("table provenance",n,tid,hex(addr)))
        rows=(row,)*size
        print("TABLE",n,tid,hex(addr),sha256(raw).hexdigest(),flush=True)
        for pos in POS:
            for col in range(256):
                seed=(0,85,170,255)[(pos+col)%4]
                c.reset_regs()
                c.mem[B:END]=bytes([seed])*4096
                c.ix,c.a,c.b=addr,pos,col
                c.e,c.iy=0xA55A,0x1234
                saved=(c.sp,c.e,c.iy,c.k(),c.iz)
                expected=bytearray(c.mem[B:END-64])
                y=oracle(axis,rows,pos,col)
                expected[0xC5D]=y
                steps=c.call(ENTRY,max_steps=1200)
                need((c.a,c.b)==(y,y),("AB",n,tid,pos,col,y,c.a,c.b))
                need(c.mem[B:END-64]==expected,("RAM",n,tid,pos,col))
                need((c.sp,c.e,c.iy,c.k(),c.iz)==saved,("saved registers",n,tid,pos,col))
                need(c.ccr()&0xe0==0xe0,("IPL",n,tid,pos,col))
                need(c.mem[:len(r)]==r,("FLASH",n,tid,pos,col))
                totals.update(cases=1,steps=steps)
                print("PASS",n,tid,pos,col,y,steps,flush=True)
    print("ROM TOTAL",n,json.dumps(dict(totals),sort_keys=True),flush=True)
    return totals

def main():
    selftest()
    if sys.argv[1:]==["--selftest"]: return
    need(len(sys.argv)==2,"usage: b04_lookup3d_native.py PRIVATE_ROM_DIRECTORY")
    for name,h in PINS.items():
        b=Path(__file__).with_name(name).read_bytes()
        need(sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==h,("core pin",name))
        print("PIN",name,h,flush=True)
    root=Path(sys.argv[1]);total=Counter()
    for n,(ident,h,*_) in ROMS.items():
        r=(root/(ident+".bin")).read_bytes()
        need(len(r)==262144 and sha256(r).hexdigest()==h,("ROM",n))
        print("ROM",n,h,"LOOKUP_SHA256",sha256(r[ENTRY:STOP]).hexdigest(),flush=True)
        total.update(run(n,r))
    need(total["cases"]==16384,("count",total))
    print("TOTAL",json.dumps(dict(total),sort_keys=True),flush=True)

if __name__=="__main__":main()

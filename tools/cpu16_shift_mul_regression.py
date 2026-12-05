#!/usr/bin/env python3
"""Synthetic CPU16 shift and arithmetic result tests (no firmware or peripherals)."""
import json
from pathlib import Path
from collections import Counter
from cpu16sim import CPU, Halt
from cpu16frames import RawFrameCPU
ISA = json.loads(Path(__file__).with_name('cpu16_isa.json').read_text())
MODES = (CPU, RawFrameCPU)
WORD = (0,1,2,127,128,255,256,0x3fff,0x4000,0x7ffe,0x7fff,0x8000,0x8001,0xff00,0xfffe,0xffff)
OPS = ('ASL','ASR','LSR','ROL','ROR')

def signed(x, bits):
    return x if x < 2**(bits-1) else x-2**bits

def shift(op, x, bits, c):
    mod = 2**bits
    if op in ('ASL','ROL'):
        out, r = divmod(2*x+(c if op=='ROL' else 0),mod)
    else:
        out = x%2
        r = (signed(x,bits)//2)%mod if op=='ASR' else x//2+(c*mod//2 if op=='ROR' else 0)
    n = int(r>=mod//2)
    return r,n,int(r==0),n^out,out

def main():
    counts=Counter(); unsupported=[]
    for code, spec in ISA.items():
        mn,mode=spec['mn'],spec['mode']
        if mode=='INH' and mn[:-1] in OPS and mn[-1] in 'ABDE':
            reg=mn[-1].lower(); bits=8 if reg in 'ab' else 16
            for cls in MODES:
                cpu=cls(bytes.fromhex(code))
                for x in (range(256) if bits==8 else WORD):
                    for c in (0,1):
                        cpu.reset_regs(); setattr(cpu,reg,x);cpu.c=c
                        cpu.n=cpu.z=cpu.v=1
                        cpu.step(0)
                        got=(getattr(cpu,reg),cpu.n,cpu.z,cpu.v,cpu.c)
                        assert got==shift(mn[:-1],x,bits,c),(mn,x,c,got)
                        assert cpu.pc==spec['size'] and not cpu.reads and not cpu.writes
                        counts['shift8' if bits==8 else 'shift16']+=1
        elif mn in ('ASLM','ASRM'):
            try: CPU(bytes.fromhex(code)).step(0)
            except NotImplementedError: unsupported.append(mn)
            else: raise AssertionError('Unexpected implemented DSP shift: '+mn)
    for mn in ('MUL','EMUL','EMULS','FMULS','IDIV','FDIV','EDIV','EDIVS'):
        code=bytes.fromhex(next(k for k,v in ISA.items() if v['mn']==mn and v['mode']=='INH'))
        for cls in MODES:
            cpu=cls(code)
            if mn=='MUL':
                for a in range(256):
                    for b in range(256):
                        cpu.reset_regs();cpu.a=a;cpu.b=b;cpu.step(0)
                        p=a*b;assert (cpu.d,cpu.c)==(p,(p//128)%2)
                        counts[mn]+=1
            elif mn in ('EMUL','EMULS','FMULS'):
                for a in WORD:
                    for b in WORD:
                        cpu.reset_regs();cpu.e=a;cpu.d=b;cpu.step(0)
                        p=(a*b if mn=='EMUL' else signed(a,16)*signed(b,16)*(2 if mn=='FMULS' else 1))%2**32
                        assert (cpu.e*65536+cpu.d,cpu.n,cpu.z,cpu.c)==(p,int(p>=2**31),int(p==0),(p//32768)%2)
                        if mn=='FMULS': assert cpu.v==int(a==b==32768)
                        counts[mn]+=1
            else:
                for hi in ((0,) if mn in ('IDIV','FDIV') else WORD):
                    for lo in WORD:
                        for divisor in WORD[1:]:
                            num=hi*65536+lo
                            if mn=='FDIV': num=lo*65536
                            den=divisor
                            if mn=='EDIVS': num=signed(num,32);den=signed(den,16)
                            q=abs(num)//abs(den)*(1 if (num>=0)==(den>=0) else -1)
                            r=num-q*den
                            if not ((-32768<=q<=32767) if mn=='EDIVS' else (0<=q<=65535)):
                                continue
                            cpu.reset_regs();cpu.e=hi;cpu.d=lo;cpu.ix=divisor;cpu.step(0)
                            assert (cpu.ix,cpu.d)==(q%65536,r%65536),(mn,hi,lo,divisor,q,r)
                            assert cpu.z==int(q==0) and cpu.v==0
                            if mn in ('EDIV','EDIVS'): assert cpu.n==((q&65535)>>15) and cpu.c==int(2*abs(r)>=abs(den))
                            else: assert cpu.c==0
                            counts[mn]+=1
    print(dict(counts));print('TOTAL',sum(counts.values()),'PASS; DSP unsupported:',sorted(unsupported))

if __name__=='__main__': main()

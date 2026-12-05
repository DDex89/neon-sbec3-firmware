#!/usr/bin/env python3
"""Synthetic ALU tests: no ECU firmware, no peripheral state."""
from cpu16sim import CPU
from cpu16frames import RawFrameCPU
import json
from pathlib import Path
ISA = json.loads(Path(__file__).with_name('cpu16_isa.json').read_text())

def signed(x, bits):
    return x if x < 1 << (bits-1) else x - (1 << bits)

def expected(op, x, y, bits, carry):
    mod = 1 << bits
    if op in ('ADD', 'ADC', 'SUB', 'SBC', 'CMP'):
        plus = op in ('ADD', 'ADC')
        c = carry if op in ('ADC', 'SBC') else 0
        u = x+y+c if plus else x-y-c
        s = signed(x,bits)+signed(y,bits)+c if plus else signed(x,bits)-signed(y,bits)-c
        r = u % mod
        return (x if op=='CMP' else r, r>>(bits-1), int(r==0), int(not -mod//2<=s<mod//2), int(not 0<=u<mod))
    r = {'AND':x&y, 'OR':x|y, 'EOR':x^y, 'BIT':x&y}[op]
    return (x if op=='BIT' else r,r>>(bits-1),int(r==0),0,carry)

def main():
    totals={}
    for bits, reg, names in [(8,'a',{'ADDA':'ADD','ADCA':'ADC','SUBA':'SUB','SBCA':'SBC','CMPA':'CMP','ANDA':'AND','ORAA':'OR','EORA':'EOR','BITA':'BIT'}),(16,'d',{'ADDD':'ADD','ADCD':'ADC','SUBD':'SUB','SBCD':'SBC','CPD':'CMP','ANDD':'AND','ORD':'OR','EORD':'EOR'})]:
        for mn,op in names.items():
            codes=[k for k,v in ISA.items() if v['mn']==mn and v['mode']==f'IMM{bits}']
            if len(codes)!=1:
                print('SKIP',mn,'encoding count',len(codes)); continue
            values=range(256) if bits==8 and op in ('ADD','SUB') else sorted({0,1,2,15,16, (1<<(bits-1))-2,(1<<(bits-1))-1,1<<(bits-1),(1<<(bits-1))+1,(1<<bits)-2,(1<<bits)-1})
            code=bytes.fromhex(codes[0]); width=bits//8; n=0
            for cls in (CPU,RawFrameCPU):
                cpu=cls(code+bytes(width))
                for y in values:
                    cpu.mem[len(code):len(code)+width]=y.to_bytes(width,'big')
                    for x in values:
                        for c in (0,1):
                            setattr(cpu,reg,x); cpu.c=c; cpu.step(0)
                            got=(getattr(cpu,reg),cpu.n,cpu.z,cpu.v,cpu.c)
                            want=expected(op,x,y,bits,c)
                            assert got==want,(cls.__name__,mn,x,y,c,got,want)
                            n+=1
            totals[mn]=n
            print(mn,n,'PASS',flush=True)
    print('TOTAL',sum(totals.values()),'executions',len(totals),'mnemonics PASS',flush=True)

if __name__=='__main__': main()

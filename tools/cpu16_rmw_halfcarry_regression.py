#!/usr/bin/env python3
"""Synthetic ordinary-memory RMW and byte-add half-carry checks.
No ECU image, peripherals, interrupts, or hardware. Arithmetic oracle only.
"""
from collections import Counter
from pathlib import Path
import json
from cpu16sim import CPU
from cpu16frames import RawFrameCPU

ISA = json.loads(Path(__file__).with_name('cpu16_isa.json').read_text())
MODES = CPU, RawFrameCPU
OPS = ('CLR','COM','NEG','INC','DEC','TST','ASL','ASR','LSR','ROL','ROR')
WORDS = (0,1,2,127,128,255,256,0x3fff,0x4000,0x7ffe,0x7fff,0x8000,0x8001,0xff00,0xfffe,0xffff)


def code(mn, mode):
    return bytes.fromhex(next(k for k,v in ISA.items() if v['mn']==mn and v['mode']==mode))


def oracle(op, x, bits, carry):
    mod = 2**bits
    half = mod//2
    signed = x if x<half else x-mod
    if op == 'CLR': r,v,c = 0,0,0
    elif op == 'COM': r,v,c = mod-1-x,0,1
    elif op == 'NEG': r,v,c = (-x)%mod,int(x==half),int(x!=0)
    elif op == 'INC': r,v,c = (x+1)%mod,int(x==half-1),carry
    elif op == 'DEC': r,v,c = (x-1)%mod,int(x==half),carry
    elif op == 'TST': r,v,c = x,0,0
    else:
        if op in ('ASL','ROL'):
            c,r = divmod(2*x+(carry if op=='ROL' else 0),mod)
        else:
            c = x%2
            r = signed//2%mod if op=='ASR' else x//2+(carry*half if op=='ROR' else 0)
        v = int(r>=half)^c
    return r,int(r>=half),int(r==0),v,c


def main():
    counts=Counter()
    for cls in MODES:
        for bits in (8,16):
            width=bits//8
            for op in OPS:
                image=code(op+('W' if width==2 else ''),'EXT')+b'\x40\x00'
                cpu=cls(image)
                addr=0x24000
                for x in range(256) if bits==8 else WORDS:
                    for carry in (0,1):
                        cpu.reset_regs();cpu.ek=2;cpu.c=carry;cpu.n=cpu.z=cpu.v=1
                        cpu.mem[addr-1:addr+width+1]=b'\xa5'+x.to_bytes(width,'big')+b'\x5a'
                        cpu.reads.clear();cpu.writes.clear();cpu.step(0)
                        got=(int.from_bytes(cpu.mem[addr:addr+width],'big'),cpu.n,cpu.z,cpu.v,cpu.c)
                        assert got==oracle(op,x,bits,carry),(cls.__name__,op,bits,x,carry,got)
                        assert cpu.pc==len(image) and cpu.pk==0
                        assert cpu.reads==(set() if op=="CLR" else set(range(addr,addr+width)))
                        assert cpu.writes==(set() if op=='TST' else set(range(addr,addr+width)))
                        assert cpu.mem[addr-1]==0xa5 and cpu.mem[addr+width]==0x5a
                        assert bytes(cpu.mem[:len(image)])==image
                        counts['rmw'+str(bits)]+=1
        for mn in ('ADDA','ADCA','ADDB','ADCB'):
            opcode=code(mn,'IMM8');cpu=cls(opcode+b'\0');reg=mn[-1].lower()
            for upper_x,upper_y in ((0,0),(0,15),(7,8),(15,15)):
                for low_x in range(16):
                    for low_y in range(16):
                        x,y=upper_x*16+low_x,upper_y*16+low_y
                        for carry in (0,1):
                            for old_h in (0,1):
                                cpu.reset_regs();setattr(cpu,reg,x);cpu.c=carry;cpu.h=old_h
                                cpu.mem[len(opcode)]=y;cpu.step(0)
                                cin=carry if mn.startswith('ADC') else 0
                                total=x+y+cin;r=total%256
                                sx=x if x<128 else x-256;sy=y if y<128 else y-256
                                expected=(r,int(r>=128),int(r==0),int(not -128<=sx+sy+cin<128),int(total>=256),int(low_x+low_y+cin>=16))
                                got=(getattr(cpu,reg),cpu.n,cpu.z,cpu.v,cpu.c,cpu.h)
                                assert got==expected,(cls.__name__,mn,x,y,carry,old_h,got,expected)
                                assert cpu.pc==len(opcode)+1
                                counts['byte_add_h']+=1
    print(dict(counts)); print('TOTAL',sum(counts.values()),'PASS')

if __name__=='__main__':main()

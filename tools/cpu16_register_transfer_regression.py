#!/usr/bin/env python3
"""Synthetic register data transfers per CPU16RM tables 5-4/5/26/27/28.
No ROM, peripherals, or CCR conformance claim. Both frame modes share the core.
"""
import json
from collections import Counter
from pathlib import Path
from cpu16sim import CPU
from cpu16frames import RawFrameCPU

ISA = json.loads(Path(__file__).with_name('cpu16_isa.json').read_text())
MOVES = {'TAB':('A','B'), 'TBA':('B','A'), 'TDE':('D','E'), 'TED':('E','D')}
EXCHANGES = {'XGAB':('A','B'), 'XGDE':('D','E'), **{
    'XG'+a+b:(a,b) for a in 'DE' for b in 'XYZ'}}
INDEX = { 'T'+a+b:(a,b) for a in 'XYZS' for b in 'XYZS' if a!=b }
TO_BANK = {'TB'+r+'K':r for r in 'EXYZS'}
FROM_BANK = {'T'+r+'KB':r for r in 'EXYZS'}
WIDTH = {'A':8, 'B':8, **{r:16 for r in 'DEXYZS'}}
VALUES = (0,1,0x7f,0x80,0xff,0x100,0x7fff,0x8000,0xfffe,0xffff)
BANKS = (0,1,7,15)
REGS = {'A':'a','B':'b','E':'e','X':'ix','Y':'iy','Z':'iz','S':'sp'}

def get_data(s, r):
    return (s['A']<<8)|s['B'] if r=='D' else s[r]

def set_data(s,r,v):
    if r=='D': s['A'],s['B']=v>>8,v&255
    else: s[r]=v

def expected(mn, data, banks):
    d,k=data.copy(),banks.copy()
    if mn in MOVES:
        a,b=MOVES[mn]; set_data(d,b,get_data(data,a))
    elif mn in EXCHANGES:
        a,b=EXCHANGES[mn];set_data(d,a,get_data(data,b));set_data(d,b,get_data(data,a))
    elif mn in INDEX:
        a,b=INDEX[mn];v=(banks[a]<<16)|data[a]
        v=(v+(2 if a=='S' else -2 if b=='S' else 0))&0xfffff
        k[b],d[b]=v>>16,v&65535
    elif mn in TO_BANK: k[TO_BANK[mn]]=data['B']&15
    else: d['B']=banks[FROM_BANK[mn]]
    return d,k

def main():
    totals=Counter(); groups=Counter()
    for group, definitions in [('move',MOVES),('exchange',EXCHANGES),('index_stack',INDEX),('to_bank',TO_BANK),('from_bank',FROM_BANK)]:
        for mn in definitions:
            code=bytes.fromhex(next(c for c,s in ISA.items() if s['mn']==mn and s['mode']=='INH'))
            for cls in (CPU,RawFrameCPU):
                cpu=cls(code)
                for i,x in enumerate(VALUES):
                    for j,y in enumerate(VALUES):
                        for bank in BANKS:
                            d={r: ((x if n%2==0 else y)+n*0x101)&((1<<WIDTH[r])-1) for n,r in enumerate(REGS)}
                            # Explicitly exercise exact boundary values in the source register.
                            source=definitions[mn][0] if group in ('move','exchange','index_stack') else 'B'
                            if group!='from_bank': set_data(d,source,x&((1<<WIDTH[source])-1))
                            if group=='exchange': set_data(d,definitions[mn][1],y&((1<<WIDTH[definitions[mn][1]])-1))
                            k={r:(bank+n)&15 for n,r in enumerate('EXYZS')}
                            if group=='from_bank': k[definitions[mn]]=bank
                            if group=='index_stack': k[source]=bank
                            cpu.reset_regs()
                            for r,a in REGS.items():setattr(cpu,a,d[r])
                            for r,v in k.items():setattr(cpu,r.lower()+'k',v)
                            cpu.set_ccr(((i*10+j)&255)<<8)
                            cpu.reads.clear();cpu.writes.clear();cpu.step(0)
                            got=({r:getattr(cpu,a) for r,a in REGS.items()}, {r:getattr(cpu,r.lower()+'k') for r in k})
                            want=expected(mn,d,k)
                            assert got==want,(mn,cls.__name__,d,k,got,want)
                            assert cpu.pc==len(code) and cpu.pk==0
                            assert not cpu.reads and not cpu.writes and bytes(cpu.mem[:len(code)])==code
                            totals[mn]+=1;groups[group]+=1
    print('GROUPS',dict(groups));print('TOTAL',sum(totals.values()),'executions',len(totals),'mnemonics PASS')

if __name__=='__main__':main()

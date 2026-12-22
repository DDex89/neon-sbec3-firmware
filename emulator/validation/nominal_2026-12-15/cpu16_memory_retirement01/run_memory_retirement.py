#!/usr/bin/env python3
"""Synthetic fixed-reference RAM retirement, not measured clocks or bus timing."""
import hashlib
import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CORE = ROOT / 'core'
PINS = {'cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085',
        'cpu16sim.py':'f5c4cfb51094d65720a95ce361888025dac3b65c',
        'cpu16frames.py':'eb61ab99665496de6c06d94efd42b32c1cb49e58',
        'cpu16_isa.json':'63f0b9ba88564ec65ea8768e58d8545180a14047'}
# Exact rows selected from timing reference v1; source checked before publication.
ROWS = {'75':('LDAA','IMM8',2,2), '45':('LDAA','IND8, X',2,6),
        '4A':('STAA','IND8, X',2,4), '37B5':('LDD','IMM16',4,4),
        '85':('LDD','IND8, X',2,6), '8A':('STD','IND8, X',2,4),
        '274C':('NOP','INH',2,2)}
TEMPLATES = (('7500','4A00','4500','4A02','274C'),
             ('37B58000','8A02','8502','8A04','274C'),
             ('4501','4A00','8500','8A04','274C'))
# Explicit independent expected retirement boundaries, not computed from ROWS.
BOUNDARIES = ((2,6,12,16,18),(4,8,14,18,20),(6,10,16,20,22))
BASE = 0x34000
SEEDS = ((0x1234,0xD3F0,bytes.fromhex('AA FF 00 01 55 66')),
         (0xFFFF,0x0000,bytes.fromhex('00 00 80 00 AA 55')),
         (0x0000,0x2F00,bytes.fromhex('7F 80 FF FF 01 00')))

def fp(path):
    b=path.read_bytes()
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),
                gitBlob=hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest())

def need(ok,ctx):
    if not ok: raise AssertionError(ctx)

class Retirement:
    """Bench-only atomic publication at supplied nominal boundaries."""
    def __init__(self,cpu,image,decode):
        self.cpu=cpu; self.elapsed=0; self.events=[]; self.plan=[]
        pc=0; end=0
        while pc<len(image):
            ins=decode(image,pc)
            if ins is None or ins.key not in ROWS: raise ValueError('unsupported or truncated stream')
            mn,mode,size,clt=ROWS[ins.key]
            if (ins.mn,ins.mode,ins.size)!=(mn,mode,size): raise ValueError('reference identity')
            end+=clt; self.plan.append((end,pc,ins.key)); pc+=size
        self.total=end
    def advance(self,budget):
        if type(budget) is not int or budget<0: raise ValueError('invalid clock budget')
        limit=min(self.elapsed+budget,self.total)
        while len(self.events)<len(self.plan):
            end,pc,key=self.plan[len(self.events)]
            if end>limit: break
            self.cpu.step(pc)
            self.events.append((end,key,self.cpu.pc))
        self.elapsed=limit

def oracle(index,seed):
    d,ccr,mem=seed; mem=bytearray(mem); pc=0; reads=set();writes=set(); events=[]
    states=[(0,d,ccr,bytes(mem),frozenset(),frozenset(),())]
    for raw,t in zip(TEMPLATES[index],BOUNDARIES[index]):
        if raw.startswith('75'):
            key='75'; value=int(raw[2:],16);d=value*256+(d&255);width=8
        elif raw.startswith('45'):
            key='45'; offset=int(raw[2:],16);value=mem[offset];d=value*256+(d&255);width=8;reads.add(BASE+offset)
        elif raw.startswith('4A'):
            key='4A'; offset=int(raw[2:],16);value=d>>8;width=8;mem[offset]=value;writes.add(BASE+offset)
        elif raw.startswith('37B5'):
            key='37B5';value=int(raw[4:],16);d=value;width=16
        elif raw.startswith('85'):
            key='85';offset=int(raw[2:],16);value=int.from_bytes(mem[offset:offset+2],'big');d=value;width=16;reads.update((BASE+offset,BASE+offset+1))
        elif raw.startswith('8A'):
            key='8A';offset=int(raw[2:],16);value=d;width=16;mem[offset:offset+2]=value.to_bytes(2,'big');writes.update((BASE+offset,BASE+offset+1))
        else:
            need(raw=='274C',raw);key=raw;value=None
        if value is not None:
            ccr=(ccr&~0x0E00)|(0x800 if value>=2**(width-1) else 0)|(0x400 if value==0 else 0)
        pc+=len(raw)//2;events.append((t,key,pc))
        states.append((pc,d,ccr,bytes(mem),frozenset(reads),frozenset(writes),tuple(events)))
    return states

def main():
    need(__debug__,'assertions disabled')
    inputs={name:fp(CORE/name) for name in PINS}
    need({k:v['gitBlob'] for k,v in inputs.items()}==PINS,'core pins')
    sys.path.insert(0,str(CORE))
    from cpu16 import decode
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    for name in ('cpu16','cpu16sim','cpu16frames'):
        need(Path(sys.modules[name].__file__).resolve().parent==CORE,'import '+name)
    counts=dict(schedules=0,observations=0,assertions=0,completed=0,referenceClt=0,invalidBudgets=0,unsupportedStreams=0)
    forms=set()
    for cls in (CPU,RawFrameCPU):
        for i,template in enumerate(TEMPLATES):
            image=bytes.fromhex(''.join(template)); total=BOUNDARIES[i][-1]
            for seed in SEEDS:
                expected=oracle(i,seed)
                for first,second in itertools.combinations_with_replacement(range(total+1),2):
                    cpu=cls(image);cpu.d,cpu_ccr,initial=seed;cpu.set_ccr(cpu_ccr);cpu.set20('X',BASE)
                    cpu.mem[BASE-1:BASE+7]=b'\xA5'+initial+b'\x5A';run=Retirement(cpu,image,decode)
                    preserve=(cpu.e,cpu.iy,cpu.iz,cpu.k(),cpu.sk,cpu.sp)
                    previous=0;counts['schedules']+=1
                    for stop in (first,second,total,total+3):
                        run.advance(stop-previous);previous=stop
                        clock=min(stop,total); n=sum(t<=clock for t in BOUNDARIES[i]); pc,d,ccr,mem,reads,writes,events=expected[n]
                        facts=(run.elapsed==clock,len(run.events)==n,cpu.steps==n,cpu.pc==pc and cpu.pk==0,cpu.d==d,cpu.ccr()==ccr,
                               bytes(cpu.mem[BASE-1:BASE+7])==b'\xA5'+mem+b'\x5A',cpu.reads==reads,cpu.writes==writes,
                               tuple(run.events)==events,(cpu.e,cpu.iy,cpu.iz,cpu.k(),cpu.sk,cpu.sp)==preserve,
                               bytes(cpu.mem[:len(image)])==image)
                        need(all(facts),(cls.__name__,i,first,second,stop,facts));counts['assertions']+=len(facts);counts['observations']+=1
                    counts['completed']+=cpu.steps;counts['referenceClt']+=run.elapsed;forms.update(k for _,k,_ in run.events)
        for image in (b'\x37',bytes.fromhex('B2 02'),bytes.fromhex('37 B5 80')):
            cpu=cls(image)
            try: Retirement(cpu,image,decode)
            except ValueError: need(cpu.steps==0 and cpu.pc==0 and not cpu.reads and not cpu.writes,'preflight state');counts['unsupportedStreams']+=1
            else: raise AssertionError('unsupported stream accepted')
        for budget in (-1,True,1.5,None,'1'):
            cpu=cls(bytes.fromhex('7500'));run=Retirement(cpu,bytes.fromhex('7500'),decode);run.advance(1)
            try: run.advance(budget)
            except ValueError: need(run.elapsed==1 and not run.events and cpu.steps==0 and cpu.pc==0,'invalid budget state');counts['invalidBudgets']+=1
            else: raise AssertionError('invalid budget accepted')
    need(forms==set(ROWS),'form domain')
    report=dict(id='CPU16-MEMORY-RETIREMENT01-NATIVE-20261215',status='PASS',python=sys.version,
                firmwareRevision='afa7bdb4043e2b3341a329a5c1bcca48dba3304e',referenceBlob='5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14',
                inputs=inputs,runner=fp(Path(__file__)),forms=sorted(forms),counts=counts,observedClt=None,physicalClt=None,
                newUniqueSemanticCoverage=0,fixedFormCredit=0,scope='Synthetic ordinary byte/word RAM retirement at imposed reference boundaries. Shared interpreter; no bus access phase, MMIO, hardware timing or firmware claim.')
    (ROOT/'report').mkdir(exist_ok=True);(ROOT/'report/memory_retirement.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(counts,sort_keys=True));print('MEMORY_RETIREMENT01 PASS')
if __name__=='__main__':main()

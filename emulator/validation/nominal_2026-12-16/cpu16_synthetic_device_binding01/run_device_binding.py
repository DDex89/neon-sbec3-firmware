#!/usr/bin/env python3
"""Bench-only CPU16 and synthetic register clock binding, no physical timing."""
import hashlib, itertools, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PINS={'cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085','cpu16sim.py':'f5c4cfb51094d65720a95ce361888025dac3b65c','cpu16frames.py':'eb61ab99665496de6c06d94efd42b32c1cb49e58','cpu16_isa.json':'63f0b9ba88564ec65ea8768e58d8545180a14047'}
BASE=0x34000
IMAGE=bytes.fromhex('4500 4A01 4502 4A03 4501 274C')
ROWS={'45':('LDAA','IND8, X',2,6),'4A':('STAA','IND8, X',2,4),'274C':('NOP','INH',2,2)}
ENDS=(6,10,16,20,26,28)
CONFIGS=((2,0,3,1),(3,1,5,2))
SEEDS=((250,253,0x55,0xD3F0),(0,127,0xAA,0x0000))
def need(ok,ctx):
    if not ok: raise AssertionError(ctx)
def fp(p):
    b=p.read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),gitBlob=hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest())
class Binding:
    def __init__(self,cpu,decode,cfg,seed):
        self.cpu=cpu;self.cfg=cfg;self.clock=0;self.plan=[];self.retired=[];self.edges=[];self.access=[]
        self.a,self.b,self.latch,ccr=seed;cpu.set_ccr(ccr);cpu.set20('X',BASE);cpu.mem[BASE+3]=0x69
        self.rb,self.wb=cpu.rb,cpu.wb;cpu.rb=self.read;cpu.wb=self.write
        pc=end=0
        while pc<len(IMAGE):
            ins=decode(IMAGE,pc);mn,mode,size,clt=ROWS[ins.key]
            need((ins.mn,ins.mode,ins.size)==(mn,mode,size),'decode')
            end+=clt;self.plan.append((end,pc,ins.key));pc+=size
        self.total=end
    def read(self,address):
        if address in (BASE,BASE+1,BASE+2):
            value=(self.a,self.latch,self.b)[address-BASE]
            self.access.append([self.clock,'read',address-BASE,value]);return value
        return self.rb(address)
    def write(self,address,value):
        if address==BASE+1:
            self.latch=value&255;self.access.append([self.clock,'write',1,self.latch]);return
        self.wb(address,value)
    def advance(self,budget):
        if type(budget) is not int or budget<0:raise ValueError('budget')
        target=min(self.clock+budget,self.total)
        while self.clock<target:
            self.clock+=1
            for name,period,phase in (('a',*self.cfg[:2]),('b',*self.cfg[2:])):
                if (self.clock+phase)%period==0:
                    value=(getattr(self,name)+1)&255;setattr(self,name,value);self.edges.append([self.clock,name,value])
            if len(self.retired)<len(self.plan) and self.plan[len(self.retired)][0]==self.clock:
                t,pc,key=self.plan[len(self.retired)];self.cpu.step(pc);self.retired.append([t,key,self.cpu.pc])
    def snapshot(self):
        c=self.cpu
        return (self.clock,self.a,self.b,self.latch,c.a,c.ccr(),c.pc,c.pk,c.steps,c.mem[BASE+3],sorted(c.reads),sorted(c.writes),self.edges,self.access,self.retired)
def oracle(t,cfg,seed):
    a,b,latch,ccr=seed
    pa,fa,pb,fb=cfg
    def value(start,period,phase,at):return (start+(at+phase)//period-phase//period)&255
    va=lambda at:value(a,pa,fa,at);vb=lambda at:value(b,pb,fb,at)
    edges=sorted([[x,'a',va(x)] for x in range(pa-fa,t+1,pa)]+[[x,'b',vb(x)] for x in range(pb-fb,t+1,pb)])
    acc=0;ram=0x69;access=[];ret=[];writes=[]
    for i,end in enumerate(ENDS):
        if end>t:break
        if i==0:acc=va(end);access.append([end,'read',0,acc])
        elif i==1:latch=acc;access.append([end,'write',1,latch])
        elif i==2:acc=vb(end);access.append([end,'read',2,acc])
        elif i==3:ram=acc;writes=[BASE+3]
        elif i==4:acc=latch;access.append([end,'read',1,acc])
        if i<5:ccr=(ccr&~0xE00)|(0x800 if acc&128 else 0)|(0x400 if acc==0 else 0)
        ret.append([end,('45','4A','45','4A','45','274C')[i],2*(i+1)])
    return (t,va(t),vb(t),latch,acc,ccr,2*len(ret),0,len(ret),ram,[],writes,edges,access,ret)
def main():
    inputs={k:fp(ROOT/'core'/k) for k in PINS};need({k:v['gitBlob'] for k,v in inputs.items()}==PINS,'pins')
    sys.path.insert(0,str(ROOT/'core'))
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    from cpu16 import decode
    counts=dict(schedules=0,observations=0,assertions=0,completed=0,referenceClt=0,generatedEvents=0,mappedAccesses=0,invalidBudgets=0)
    for cls in (CPU,RawFrameCPU):
        for cfg,seed in itertools.product(CONFIGS,SEEDS):
            for x,y in itertools.combinations_with_replacement(range(29),2):
                cpu=cls(IMAGE);run=Binding(cpu,decode,cfg,seed);prev=0;counts['schedules']+=1
                for stop in (x,y,28,31):
                    run.advance(stop-prev);prev=stop;t=min(stop,28)
                    facts=tuple(a==b for a,b in zip(run.snapshot(),oracle(t,cfg,seed)))+(bytes(cpu.mem[:len(IMAGE)])==IMAGE,)
                    need(all(facts),(cls.__name__,cfg,seed,x,y,stop,facts));counts['assertions']+=len(facts);counts['observations']+=1
                counts['completed']+=cpu.steps;counts['referenceClt']+=run.clock;counts['generatedEvents']+=len(run.edges);counts['mappedAccesses']+=len(run.access)
        for budget in (-1,True,None,1.5):
            run=Binding(cls(IMAGE),decode,CONFIGS[0],SEEDS[0]);run.advance(1);before=json.dumps(run.snapshot())
            try:run.advance(budget)
            except ValueError:need(json.dumps(run.snapshot())==before,'invalid budget mutation');counts['invalidBudgets']+=1
            else:raise AssertionError('invalid accepted')
    report=dict(id='CPU16-SYNTHETIC-DEVICE-BINDING01-20261216',status='PASS',python=sys.version,inputs=inputs,runner=fp(Path(__file__)),counts=counts,forms=sorted(ROWS),observedClt=None,physicalClt=None,fixedFormCredit=0,newUniqueSemanticCoverage=0,scope='Actual pinned CPU instruction steps with toy periodic counters and latch through host byte hooks. Explicit event-before-retirement tie convention; no real MMIO module, hardware clock, IRQ or production scheduler.')
    (ROOT/'report'/'binding.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(counts,sort_keys=True));print('SYNTHETIC_DEVICE_BINDING01 PASS')
if __name__=='__main__':main()

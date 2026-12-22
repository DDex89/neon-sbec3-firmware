#!/usr/bin/env python3
"""Bounded CPU16 host routing and nominal retirement ledger; no hardware timing."""
import hashlib,itertools,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PINS={'core/cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085','core/cpu16sim.py':'f5c4cfb51094d65720a95ce361888025dac3b65c','core/cpu16frames.py':'eb61ab99665496de6c06d94efd42b32c1cb49e58','core/cpu16_isa.json':'63f0b9ba88564ec65ea8768e58d8545180a14047','dependencies/mmio_routing.py':'355562da3a1812c59b210fb2a0957e6a22c1f31c','dependencies/mmio_integration.py':'8ca747bd85f17f76391676e123d870cd4e3ec42c','dependencies/mmio_fault.py':'9bd40fb4a0faff6510f0cc724212eb9588fde89f'}
IMAGE=bytes.fromhex('4500 4A01 4501 274C')
BASE=0x34000
DUR={'45':6,'4A':4,'274C':2}
MODES=('normal','route','mutating_write','invalid_read','internal','boundary')
def fp(p):
    b=p.read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),gitBlob=hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest())
def need(ok,ctx):
    if not ok:raise AssertionError(ctx)
class Ledger:
    def __init__(self,cpu,session,decode,counter,period):
        self.cpu,self.session,self.decode,self.counter,self.period=cpu,session,decode,counter,period
        self.known=0;self.coordinate=0;self.completed=0;self.events=[];self.rows=[]
    def dispatch(self,admitted):
        c=self.cpu;s=self.session;before=s.boundary();start=len(c.data_bus.trace)
        clt=None
        if admitted and not s.latched and before==s.expected:
            ins=self.decode(c.mem,before[0]);need(ins is not None and ins.key in DUR,'fixture instruction')
            clt=DUR[ins.key]
        try:r=s.step(admitted=admitted)
        except RuntimeError:
            r=s.records[-1];need(r.outcome=='internal_fault','unexpected error')
        if r.outcome=='completed':
            need(clt is not None and self.coordinate is not None,'completion without known boundary')
            old=self.known;self.known+=clt;self.coordinate=self.known;self.completed+=1
            # Fixture convention: dispatch first, deliver periodic ticks on successful retirement only.
            for t in range(old+1,self.known+1):
                if t%self.period==0:
                    self.counter.data[0]=(self.counter.data[0]+1)&255
                    self.events.append(t)
        elif r.outcome in ('access_fault','internal_fault','boundary_fault'):
            self.coordinate=None
        accesses=[dict(x,nominalAccessClt=None,observedAccessClt=None) for x in c.data_bus.trace[start:]]
        row=dict(outcome=r.outcome,code=r.code,knownSubtotal=self.known,coordinate=self.coordinate,completed=self.completed,accesses=accesses,observedClt=None,physicalClt=None)
        self.rows.append(row);return row

def main():
    inputs={k:fp(ROOT/k) for k in PINS};need({k:v['gitBlob'] for k,v in inputs.items()}==PINS,'source pins')
    sys.path[:0]=[str(ROOT/'core'),str(ROOT/'dependencies')]
    from cpu16 import decode
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    from mmio_routing import Region,Kind,AddressMap,RouteError
    from mmio_integration import RoutedDataMixin,RegisterFixture
    from mmio_fault import FaultSession
    for k in ('cpu16','cpu16sim','cpu16frames','mmio_routing','mmio_integration','mmio_fault'):
        need(Path(sys.modules[k].__file__).resolve().parent in (ROOT/'core',ROOT/'dependencies'),'import pin')
    class Latch(RegisterFixture):
        def __init__(self,mode):super().__init__([0x55]);self.mode=mode
        def write(self,offset,width,value):
            super().write(offset,width,value)
            if self.mode=='mutating_write':raise RouteError('device_fault')
            if self.mode=='internal':raise RuntimeError('synthetic callback')
        def read(self,offset,width):
            v=super().read(offset,width)
            if self.mode=='invalid_read':self.data[0]^=1;return 256
            return v
    counts=dict(scenarios=0,decisions=0,assertions=0,dispatchAttempts=0,completed=0,accessFaults=0,internalFaults=0,boundaryFaults=0,denied=0,latchedDenials=0,traceEntries=0,events=0,referenceClt=0,untracedMutations=0)
    summaries=[]
    def check(ok,ctx):need(ok,ctx);counts['assertions']+=1
    for core,mode,period,initial,deny in itertools.product((CPU,RawFrameCPU),MODES,(2,5),(0,253),(False,True)):
        class Routed(RoutedDataMixin,core):pass
        cpu=Routed(IMAGE);cpu.set20('X',BASE);counter=RegisterFixture([initial]);latch=Latch(mode)
        one=frozenset({1});none=frozenset()
        cpu.bind_data_bus(AddressMap((Region('counter',BASE,BASE+1,Kind.MMIO,one,none,False),Region('latch',BASE+1,BASE+2,Kind.MMIO,one,none if mode=='route' else one,False))),{'counter':counter,'latch':latch})
        session=FaultSession(cpu);run=Ledger(cpu,session,decode,counter,period)
        ctx=(core.__name__,mode,period,initial,deny);counts['scenarios']+=1
        def snapshot():return (cpu.steps,cpu.pc,cpu.ccr(),cpu.a,bytes(counter.data),bytes(latch.data),list(cpu.data_bus.trace),list(run.events),run.known,run.coordinate,run.completed)
        def call(admitted,expected,code,known,coordinate,completed,appended):
            prior=snapshot();row=run.dispatch(admitted);counts['decisions']+=1
            check(row['outcome']==expected and row['code']==code,ctx+('outcome',row))
            check((row['knownSubtotal'],row['coordinate'],row['completed'])==(known,coordinate,completed),ctx+('ledger',row))
            check(len(row['accesses'])==appended and all(x['nominalAccessClt'] is None and x['observedAccessClt'] is None for x in row['accesses']),ctx+('trace',row))
            check(row['observedClt'] is None and row['physicalClt'] is None,ctx+('unmeasured',))
            check(run.events==list(range(period,known+1,period)),ctx+('events',))
            check(counter.data[0]==(initial+known//period)&255,ctx+('counter',))
            if expected in ('denied','latched_denial'):check(snapshot()==prior,ctx+('denial changed state',))
            if expected=='boundary_fault':check(snapshot()[:9]==prior[:9] and snapshot()[10:]==prior[10:],ctx+('boundary effects',))
            check(bytes(cpu.mem[:len(IMAGE)])==IMAGE,ctx+('program',))
        if deny:call(False,'denied','admission_denied',0,0,0,0)
        call(True,'completed',None,6,6,1,1);check(cpu.a==initial,ctx+('first read',))
        if mode=='boundary':
            cpu.pc=4;call(True,'boundary_fault','external_boundary_change',6,None,1,0)
        else:
            if deny:call(False,'denied','admission_denied',6,6,1,0)
            if mode in ('route','mutating_write','internal'):
                kind='internal_fault' if mode=='internal' else 'access_fault'
                code={'route':'permission_or_width','mutating_write':'device_fault','internal':'RuntimeError'}[mode]
                call(True,kind,code,6,None,1,0)
                check(latch.data[0]==(0x55 if mode=='route' else initial),ctx+('write effect',))
                if mode!='route':counts['untracedMutations']+=1
            else:
                call(True,'completed',None,10,10,2,1);check(latch.data[0]==initial,ctx+('latch',))
                if deny:call(False,'denied','admission_denied',10,10,2,0)
                if mode=='invalid_read':
                    call(True,'access_fault','device_read_value',10,None,2,0);check(latch.data[0]==initial^1,ctx+('read effect',));counts['untracedMutations']+=1
                else:
                    call(True,'completed',None,16,16,3,1);check(cpu.a==initial,ctx+('readback',))
                    if deny:call(False,'denied','admission_denied',16,16,3,0)
                    call(True,'completed',None,18,18,4,0)
        if mode!='normal':
            call(True,'latched_denial','session_faulted',run.known,None,run.completed,0)
            call(False,'latched_denial','session_faulted',run.known,None,run.completed,0)
        check(session.totals['attempts']==cpu.steps,ctx+('attempts',))
        check(session.totals['completed']==run.completed,ctx+('completed',))
        check(session.totals['decisions']==len(run.rows),ctx+('decisions',))
        check(len(cpu.data_bus.trace)==sum(len(x['accesses']) for x in run.rows),ctx+('trace conservation',))
        for key,k in [('dispatchAttempts','attempts'),('completed','completed'),('accessFaults','access_fault'),('internalFaults','internal_fault'),('boundaryFaults','boundary_fault'),('denied','denied'),('latchedDenials','latched_denial')]:counts[key]+=session.totals[k]
        counts['traceEntries']+=len(cpu.data_bus.trace);counts['events']+=len(run.events);counts['referenceClt']+=run.known
        summaries.append(dict(cpu=core.__name__,mode=mode,period=period,initial=initial,denialControls=deny,knownSubtotal=run.known,coordinate=run.coordinate,completed=run.completed,outcomes=[r['outcome'] for r in run.rows],events=len(run.events),traceEntries=len(cpu.data_bus.trace)))
    report=dict(id='CPU16-MMIO-CLOCK-BINDING01-20261216',status='PASS',python=sys.version,inputs=inputs,runner=fp(Path(__file__)),counts=counts,scenarios=summaries,observedClt=None,physicalClt=None,fixedFormCredit=0,newUniqueSemanticCoverage=0,scope='Pinned host MMIO routing and replacement fault session, toy byte registers, nominal event delivery after successful dispatch. Fault invalidates coordinate; no inferred access timestamps or rollback. No real devices, reset, IRQ or hardware timing.')
    (ROOT/'report'/'binding.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(counts,sort_keys=True));print('MMIO_CLOCK_BINDING01 PASS')
if __name__=='__main__':main()

import itertools,json,sys
from collections import Counter
from dataclasses import replace
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path[:0]=[str(root/'core'),str(root/'dependencies')]
from cpu16 import decode
from cpu16frames import RawFrameCPU
from mmio_routing import Region,Kind,AddressMap,RouteError
from mmio_integration import RoutedDataMixin,RegisterFixture
import run_mmio_clock_binding as ledger
from iack_coordinator import VectorCoordinator,AdmissionError
from hardened import ReentryError
ledger.DUR={'274C':2,'2777':12}
counts=Counter()
def ck(ok,msg):
    if not ok:raise AssertionError(msg)
    counts['assertions']+=1
class Routed(RoutedDataMixin,RawFrameCPU):pass
class Vectors(RegisterFixture):
    def read(self,o,w):
        if o==self.fail:raise RouteError('vector_fixture_fault')
        return super().read(o,w)
def make(level,case,bank):
    c=Routed(b'');start=(bank<<16)|0x1000;c.mem[start:start+4]=bytes.fromhex('274c274c');c.mem[0x3000:0x3004]=bytes.fromhex('274c2777');c.mem[0x2000:0x2002]=bytes.fromhex('274c');c.jump(start);c.set_ccr(0x1100|bank);c.set20('S',0x9000);c.mem[0x8ffe:0x9002]=b'\xa5'*4
    vectors=Vectors(bytearray(512));vectors.data[:8]=bytes.fromhex('0000200092003456');vectors.fail=None
    kind,number=('avec',None) if case in ('avec','read_fault','first','second') else ('berr',None) if case=='berr' else ('device',55 if case=='reserved' else 56)
    v=16+level if kind=='avec' else 24 if kind=='berr' else number;a=v*2
    vectors.data[a:a+2]=(0x3001 if case=='odd' else 0x3000).to_bytes(2,'big')
    if case=='read_fault':vectors.fail=a
    two=frozenset({2});none=frozenset();c.bind_data_bus(AddressMap((Region('vectors',0,512,Kind.MMIO,two,none,True),Region('low',0x8ffe,0x9000,Kind.RAM,two,none if case=='second' else two,True),Region('high',0x9000,0x9002,Kind.RAM,two,none if case=='first' else two,True))),{'vectors':vectors})
    timer=RegisterFixture([253]);x=VectorCoordinator(c,lambda s:ledger.Ledger(c,s,decode,timer,2),{n:'source'+str(n) for n in range(1,8)})
    return x,vectors,timer,kind,number,a,start
def reject(x,fn,code=None):
    before=x._fingerprint()
    try:fn()
    except ValueError as e:ck(code is None or str(e)==code,('reject',str(e),code))
    else:raise AssertionError('unexpected admission')
    ck(before==x._fingerprint(),'rejection mutated');counts['denials']+=1
def ready(x,level):
    for s in (False,True,True):x.sample(0 if level==7 else 1<<level,s if level==7 else False)
for level,case,bank in itertools.product(range(1,8),('device','avec','berr','reserved','odd','read_fault','first','second'),(0,1)):
    x,v,t,kind,num,a,start=make(level,case,bank);c=x.cpu;old=x.active
    ck(x.cycle()==('step','completed'),'prefix');ready(x,level);o=x.offer();ck(o.level==level,'selection');initial=c.ccr();seed=t.data[0];p=c.pc
    try:tag,ticket=x.cycle()
    except RouteError:
        ck(case in ('first','second') and x.state=='fault' and x.active is None,'frame fault');ck(x.tx.logical_iack==0 and x.tx.logical_fetch==0 and x.total==1,'no iack');ck(len(c.data_bus.trace)==int(case=='second'),'frame prefix');counts['frame_faults']+=1
        reject(x,lambda:x.acknowledge(x.ticket,x.ticket.origin,kind,num),'phase')
    else:
        ck(case not in ('first','second') and tag=='irq' and ticket.level==level,'entry');ck(x.state=='await_iack' and x.active is None and c.steps==1 and c.pc==p and c.pk==0 and c.sp==0x8ffc,'frame state');ck([q['address'] for q in c.data_bus.trace]==[0x9000,0x8ffe],'frame trace');ck(t.data[0]==seed and old.known==2 and x.total==1,'entry no retirement')
        reject(x,x.cycle,'closed');reject(x,lambda:x.fetch(ticket),'phase');reject(x,lambda:x.acknowledge(replace(ticket),ticket.origin,kind,num),'ticket');reject(x,lambda:x.acknowledge(ticket,'wrong',kind,num),'origin');reject(x,lambda:x.acknowledge(ticket,ticket.origin,'device',256))
        for _ in range(2):ck(x.acknowledge(ticket,ticket.origin,'pending') is x.tx and x.tx.logical_iack==0 and len(c.data_bus.trace)==2,'pending');counts['pending']+=1
        s=x.acknowledge(ticket,ticket.origin,kind,num);ck(s.logical_iack==1 and s.address==a,'terminal response');counts['iack']+=1
        reject(x,lambda:x.acknowledge(ticket,ticket.origin,kind,num),'phase');reject(x,x.cycle,'closed')
        if case=='reserved':ck(x.state=='fault' and s.logical_fetch==0,'reserved');reject(x,lambda:x.fetch(ticket),'phase');counts['blocked']+=1
        else:
            s=x.fetch(ticket);ck(s.logical_fetch==1,'fetch count');counts['fetch']+=1
            if case in ('odd','read_fault'):
                ck(x.state=='fault' and s.phase=='blocked' and x.active is None,'blocked fetch');ck(len(c.data_bus.trace)==2+int(case=='odd'),'fetch trace');reject(x,x.cycle,'closed');counts['blocked']+=1
            else:
                ck(s.handler==0x3000 and x.state=='running' and c.pc==0x3000,'transfer');ck(x.active.known==0 and x.total==1 and t.data[0]==seed,'new ledger');ck(x.offer().level is None,'handler guard');ck(x.cycle()==('step','completed'),'handler NOP');ck(x.cycle()==('step','completed') and c.pk==bank and c.pc==p and c.sp==0x9000 and c.ccr()==initial,'RTI');ck(x.active.known==14 and x.total==3,'handler subtotal');counts['transfers']+=1;counts['handler_completed']+=2
            reject(x,lambda:x.fetch(ticket),'phase')
    prior=x.ticket;before=json.dumps(old.rows,sort_keys=True);frame=bytes(c.mem[0x8ffe:0x9002]);v.fail=None
    ck(x.reset('warm').phase=='ready' and x.ticket is None,'reset');ck(bytes(c.mem[0x8ffe:0x9002])==frame and json.dumps(old.rows,sort_keys=True)==before,'history');reject(x,lambda:x.acknowledge(prior,prior.origin,'pending'),'ticket');ck(x.cycle()==('step','completed') and x.active.known==2 and x.absolute is None,'recovery');counts['scenarios']+=1;counts['completed']+=x.total
# Reset while a transaction is still pending or awaiting its vector; old ticket never reusable.
for phase in ('await_iack','await_fetch'):
    x,v,t,k,n,a,start=make(7,'avec',0);ready(x,7);ticket=x.cycle()[1]
    if phase=='await_fetch':x.acknowledge(ticket,ticket.origin,k,n)
    ck(x.state==phase,'phase');ck(x.reset('warm').phase=='ready','cancel');ck(x.transactions[-1][0] is ticket and x.transactions[-1][2]==phase,'archive pending');reject(x,lambda:x.fetch(ticket),'ticket');counts['cancel_cases']+=1
# No source for the selected level: reject before frame or retirement.
x,v,t,k,n,a,start=make(7,'avec',0);x.origins=();x._expected=x._fingerprint();ready(x,7);reject(x,x.cycle,'unbound level');counts['unbound_cases']+=1
# Pending integrity violation must not admit acknowledgement or vector fetch.
for phase in ('await_iack','await_fetch'):
    x,v,t,k,n,a,start=make(7,'avec',0);ready(x,7);ticket=x.cycle()[1]
    if phase=='await_fetch':x.acknowledge(ticket,ticket.origin,k,n)
    x.cpu.mem[0x4444]^=1;trace=list(x.cpu.data_bus.trace)
    try:x.fetch(ticket) if phase=='await_fetch' else x.acknowledge(ticket,ticket.origin,k,n)
    except AdmissionError as e:ck(str(e)=='integrity' and x.state=='fault' and x.cpu.data_bus.trace==trace,'pending integrity')
    else:raise AssertionError('pending mutation admitted')
    counts['integrity_cases']+=1
# Vector callback cannot recursively change transaction or reset the coordinator.
for swallow in (False,True):
    x,v,t,k,n,a,start=make(7,'avec',0);ready(x,7);ticket=x.cycle()[1];x.acknowledge(ticket,ticket.origin,k,n);read=v.read
    def hook(o,w):
        word=read(o,w)
        try:x.reset('warm')
        except ReentryError:
            counts['reentry_denials']+=1
            if not swallow:raise
        else:raise AssertionError('nested reset')
        return word
    v.read=hook
    try:s=x.fetch(ticket)
    except ReentryError:ck(not swallow and x.state=='fault' and x.active is None,'callback seal')
    else:ck(swallow and s.phase=='ready' and x.state=='running','caught callback')
    ck(x.total==0 and not x._busy,'no callback retirement');counts['callback_cases']+=1
# POR retains a qualified logical IRQ offer but cannot enter with unknown CCR.
x,v,t,k,n,a,start=make(7,'avec',0);ck(x.reset('por').phase=='ready','POR');ready(x,7);ck(x.offer().level==7,'POR offer');reject(x,x.cycle,'unknown_ccr');counts['por_cases']+=1
print(json.dumps(dict(status='PASS',counts=dict(counts),newISAForms=0,observedClt=None,physicalClt=None),sort_keys=True))

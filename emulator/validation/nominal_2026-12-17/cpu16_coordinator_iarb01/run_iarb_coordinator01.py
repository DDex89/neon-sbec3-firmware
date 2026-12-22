import itertools,json,sys
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parent
sys.path[:0]=[str(root/'core'),str(root/'dependencies')]
from cpu16 import decode
from cpu16frames import RawFrameCPU
from mmio_routing import Region,Kind,AddressMap,RouteError
from mmio_integration import RoutedDataMixin,RegisterFixture
import run_mmio_clock_binding as ledger
from iarb_coordinator import IarbCoordinator
from iarb_contract_excerpt import Module
from ownership_runtime import Ownership
ledger.DUR={'274C':2,'2777':12}
counts=Counter();rows=[]
def ck(ok,msg):
    if not ok:raise AssertionError(msg)
    counts['assertions']+=1
class Routed(RoutedDataMixin,RawFrameCPU):pass
class Vectors(RegisterFixture):
    def read(self,o,w):
        if o==self.fail:raise RouteError('vector_fixture_fault')
        return super().read(o,w)
def make(level,mods,case):
    c=Routed(b'');c.mem[0x1000:0x1004]=bytes.fromhex('274c274c');c.mem[0x3000:0x3004]=bytes.fromhex('274c2777');c.mem[0x2000:0x2002]=bytes.fromhex('274c');c.jump(0x1000);c.set20('S',0x9000);c.set_ccr(0)
    v=Vectors(bytearray(512));v.data[:8]=bytes.fromhex('0000200092003456');v.fail=None
    for a in (2*(16+level),48,112):v.data[a:a+2]=(0x3001 if case=='odd' else 0x3000).to_bytes(2,'big')
    if case=='fault':v.fail=112
    two=frozenset({2});none=frozenset();c.bind_data_bus(AddressMap((Region('vectors',0,512,Kind.MMIO,two,none,True),Region('stack',0x8ffe,0x9002,Kind.RAM,two,two,True))),{'vectors':v})
    t=RegisterFixture([253]);x=IarbCoordinator(c,lambda s:ledger.Ledger(c,s,decode,t,2),mods);return x,v,t
def ready(x,l):
    for s in (False,True,True):x.sample(0 if l==7 else 1<<l,s if l==7 else False)
def reject(x,fn):
    before=x._fingerprint()
    try:fn()
    except ValueError:pass
    else:raise AssertionError('admitted')
    ck(before==x._fingerprint(),'rejection mutation');counts['denials']+=1
for l,case in itertools.product(range(1,8),('device','avec','berr','withdraw','zero','mixed','duplicate','empty','odd','fault','reserved')):
    a=Module('A',l,2,True);b=Module('B',l,12,True);other=Module('C',l%7+1,15,True)
    mods=(a,b,other);x,v,t=make(l,mods,case);c=x.cpu
    ck(x.cycle()==('step','completed'),'prefix');ready(x,l);old=x.offer();x.configure(mods[::-1]);reject(x,lambda:x.accept(old));ticket=x.cycle()[1];o=x.owner_offer(ticket)
    ck(o.decision.owner=='B' and x.total==1 and x.active is None,'frame owner');ck(len(c.data_bus.trace)==2,'frame prefix')
    reject(x,lambda:x.acknowledge(ticket,Ownership(l,mods).offer(),'B','device',56));reject(x,lambda:x.acknowledge(ticket,o,'A','device',56));reject(x,lambda:x.acknowledge(ticket,o,'B','pending'));reject(x,x.cycle)
    before=x.owner.snapshot();ck(x.acknowledge(ticket,o,None,'pending').logical_iack==0 and x.owner.snapshot()==before,'pending');counts['pending']+=1
    changes={'withdraw':(a,Module('B',l,12,False),other),'zero':(Module('A',l,0,True),Module('B',l,0,True)), 'mixed':(a,Module('B',l,0,True)), 'duplicate':(a,Module('B',l,2,True)), 'empty':(other,)}
    if case in changes:
        x.configure(changes[case]);reject(x,lambda:x.acknowledge(ticket,o,'B','device',56));o=x.owner_offer(ticket)
    expected={'withdraw':'owner','zero':'zero_no_contention','mixed':'mixed_zero_blocked','duplicate':'duplicate_positive_blocked','empty':'empty_unqualified'}.get(case,'owner')
    ck(o.decision.outcome==expected and o.decision.owner==('A' if case=='withdraw' else 'B' if expected=='owner' else None),'arbitration');counts[expected]+=1
    reject(x,lambda:x.configure((a,a)))
    if case in ('mixed','duplicate','empty'):
        for origin,kind,num in [('A','device',56),(None,'berr',None),(None,'avec',None)]:reject(x,lambda:x.acknowledge(ticket,o,origin,kind,num))
        ck(x.state=='await_iack' and x.tx.logical_iack==0,'unqualified remains pending');counts['unresolved']+=1
    else:
        origin=o.decision.owner;kind='device';num=55 if case=='reserved' else 56
        if case in ('berr','zero'):origin=None;kind='berr';num=None
        if case=='avec':kind='avec';num=None
        s=x.acknowledge(ticket,o,origin,kind,num);ck(s.logical_iack==1 and x.owner.snapshot()['origin']==origin,'terminal owner');counts['iack']+=1
        reject(x,lambda:x.acknowledge(ticket,o,origin,kind,num))
        if case=='reserved':ck(x.state=='fault' and s.logical_fetch==0,'reserved');counts['blocked']+=1
        else:
            reject(x,lambda:x.configure(mods));s=x.fetch(ticket);ck(s.logical_fetch==1 and x.owner._state==x.tx,'canonical fetch');counts['fetch']+=1
            if case in ('odd','fault'):ck(x.state=='fault' and s.phase=='blocked','blocked fetch');counts['blocked']+=1
            else:
                ck(x.state=='running' and c.pc==0x3000 and x.total==1,'transfer');ck(x.cycle()==('step','completed'),'handler NOP');ck(x.cycle()==('step','completed') and c.pc==0x1002 and c.sp==0x9000,'return');counts['transfers']+=1
            reject(x,lambda:x.fetch(ticket))
    final=x.owner.snapshot();state=x.state;v.fail=None;ck(x.reset('warm').phase=='ready','reset');ck(x.ownership_history[-1][0] is ticket and json.loads(x.ownership_history[-1][1])==json.loads(json.dumps(final)) and x.ownership_history[-1][2]==state,'archive');reject(x,lambda:x.owner_offer(ticket));ck(x.cycle()==('step','completed') and x.absolute is None,'fresh NOP');counts['scenarios']+=1;counts['completed']+=x.total
    rows.append(dict(level=l,case=case,outcome=expected,owner=final['decision']['owner'],origin=final['origin'],phase=final['state']['phase'],completed=x.total))
# A second transaction after RTI supersedes the old ownership; old offers/tickets fail independently.
for l in (1,7):
    mods=(Module('A',l,2,True),);x,v,t=make(l,mods,'device');ready(x,l);t1=x.cycle()[1];o1=x.owner_offer(t1);x.acknowledge(t1,o1,'A','device',56);x.fetch(t1);x.cycle();x.cycle();t2=x.cycle()[1];o2=x.owner_offer(t2)
    ck(t1 is not t2 and x.ownership_history[-1][0] is t1 and x.ownership_history[-1][3]=='superseded','supersede');reject(x,lambda:x.acknowledge(t1,o2,'A','device',56));reject(x,lambda:x.acknowledge(t2,o1,'A','device',56));ck(x.acknowledge(t2,o2,'A','device',56).logical_iack==1,'new owner');counts['supersede_cases']+=1
print(json.dumps(dict(status='PASS',counts=dict(counts),rows=rows,newISAForms=0,observedClt=None,physicalClt=None),sort_keys=True))

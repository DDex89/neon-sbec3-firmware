import itertools,json,sys
from pathlib import Path
from collections import Counter
from dataclasses import replace
root=Path(__file__).resolve().parent
sys.path[:0]=[str(root/'core'),str(root/'dependencies')]
from cpu16 import decode
from cpu16frames import RawFrameCPU
from mmio_routing import Region,Kind,AddressMap,RouteError
from mmio_integration import RoutedDataMixin,RegisterFixture
import run_mmio_clock_binding as ledger
from iarb_contract_excerpt import Module
from audit import verify
from unified_audit import UnifiedAudit,AuditFailure,AdmissionError,ReentryError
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
def make(l,case):
    c=Routed(b'');c.mem[0x1000:0x1004]=bytes.fromhex('274c274c');c.mem[0x3000:0x3004]=bytes.fromhex('274c2777');c.mem[0x2000:0x2002]=bytes.fromhex('274c');c.jump(0x1000);c.set20('S',0x9000);c.set_ccr(0)
    v=Vectors(bytearray(512));v.data[:8]=bytes.fromhex('0000200092003456');v.fail=112 if case=='fault' else None
    for a in (2*(16+l),48,112):v.data[a:a+2]=(0x3001 if case=='odd' else 0x3000).to_bytes(2,'big')
    two=frozenset({2});none=frozenset();c.bind_data_bus(AddressMap((Region('vectors',0,512,Kind.MMIO,two,none,True),Region('stack',0x8ffe,0x9002,Kind.RAM,two,two,True))),{'vectors':v})
    t=RegisterFixture([253]);mods=(Module('A',l,2,True),Module('B',l,12,True));x=UnifiedAudit(c,lambda s:ledger.Ledger(c,s,decode,t,2),mods)
    return x,v

def ready(x,l):
    for s in (False,True,True):x.sample(0 if l==7 else 1<<l,s if l==7 else False)
def reject(fn,exc=ValueError):
    try:fn()
    except exc:pass
    else:raise AssertionError('unexpected admission')

for l,case,kind in itertools.product((1,6,7),('device','avec','berr','withdraw','zero','mixed','duplicate','empty','odd','fault','reserved'),('warm','por')):
    x,v=make(l,case);ck(x.cycle()==('step','completed'),'prefix');ready(x,l);t=x.cycle()[1];o=x.owner_offer(t)
    ck(x.receipts[-2].read()['after']['transaction']['phase']=='await_iack','frame receipt')
    reject(lambda:x.acknowledge(t,o,'A','device',56));r=x.receipts[-1].read();ck(r['error'] is not None and r['response']['origin']=='A' and r['before']==r['after'],'wrong origin')
    x.acknowledge(t,o,None,'pending');r=x.receipts[-1].read();ck(r['response']['kind']=='pending' and r['before']==r['after'],'pending receipt')
    a,b=x.modules;changes={'withdraw':(a,replace(b,asserted=False)),'zero':(replace(a,iarb=0),replace(b,iarb=0)),'mixed':(a,replace(b,iarb=0)),'duplicate':(a,replace(b,iarb=2)),'empty':()}
    if case in changes:
        x.configure(changes[case]);r=x.receipts[-1].read();ck(r['before']['modules']!=r['after']['modules'],'refresh receipt');reject(lambda:x.acknowledge(t,o,'B','device',56));o=x.owner_offer(t)
    if case in ('mixed','duplicate','empty'):
        reject(lambda:x.acknowledge(t,o,None,'berr'));ck(x.receipts[-1].read()['after']['transaction']['logical_iack']==0,'unresolved');counts['unresolved']+=1
    else:
        origin=o.decision.owner;response='device';num=55 if case=='reserved' else 56
        if case in ('berr','zero'):origin=None;response='berr';num=None
        if case=='avec':response='avec';num=None
        s=x.acknowledge(t,o,origin,response,num);r=x.receipts[-1].read();ck(r['response']['origin']==origin and r['after']['transaction']['logical_iack']==1 and r['after']['ownership']['origin']==origin,'terminal receipt');counts['terminal']+=1
        if s.phase=='await_fetch':
            s=x.fetch(t);r=x.receipts[-1].read();ck(r['after']['transaction']['logical_fetch']==1 and r['retired']==0,'fetch receipt');counts['fetch']+=1
            if s.phase=='ready':
                ck(x.cycle()==('step','completed') and x.cycle()==('step','completed'),'handler and RTI');counts['transfers']+=1
        if s.phase=='blocked':counts['blocked']+=1
    prefix=x.receipts;head=verify(prefix);v.fail=None;ck(x.reset(kind).phase=='ready','reset');r=x.receipts[-1].read();ck(r['resetKind']==kind and r['resetPhase']=='ready' and r['after']['ticket'] is None and r['after']['archives']==1 and r['retired']==0,'reset receipt')
    reject(lambda:x.owner_offer(t));ck(x.receipts[-1].read()['error'] is not None,'stale ticket')
    if kind=='warm':ck(x.cycle()==('step','completed'),'warm')
    else:reject(x.cycle,AdmissionError)
    chain=x.receipts;ck(verify(chain[:len(prefix)],head)==head and verify(chain)==chain[-1].sha256,'chain');rr=[a.read() for a in chain];ck(sum(a['retired'] for a in rr)==x.total and sum(row['outcome']=='completed' for a in rr for row in a['dispatchRows'])==x.total,'retirement conservation')
    ck(all(a['retired']==0 for a in rr if a['operation']!='cycle_vector'),'nonstep credit');ck(all(a['after']['absoluteClt'] is None for a in rr),'unknown absolute');counts['cases']+=1;counts['receipts']+=len(chain);counts['completed']+=x.total
# Callback rejection cannot create an extra receipt.
for swallow in (False,True):
    x,v=make(7,'device');ready(x,7);t=x.cycle()[1];o=x.owner_offer(t);x.acknowledge(t,o,'B','device',56);read=v.read
    def hook(a,w):
        before=x.receipts
        try:x.reset('warm')
        except ReentryError:
            ck(x.receipts==before,'nested receipt')
            if not swallow:raise
        else:raise AssertionError('nested admitted')
        return read(a,w)
    v.read=hook;before=len(x.receipts)
    if swallow:ck(x.fetch(t).phase=='ready','outer success')
    else:reject(lambda:x.fetch(t),ReentryError);ck(x.state=='fault','outer seal')
    ck(len(x.receipts)==before+1 and verify(x.receipts)==x.receipts[-1].sha256,'outer only');counts['callback_cases']+=1
# Inject audit append failure before and after a successful retirement or rejected request.
for mode in ('preflight','append_success','append_error'):
    x,v=make(1,'device');old=x.receipts
    def fail(*a):raise RuntimeError('injected audit fault')
    if mode=='preflight':x._summary=fail
    else:x._append=fail
    if mode=='append_error':reject(lambda:x.accept(None),AdmissionError)
    else:reject(x.cycle,AuditFailure)
    ck(x.audit_failed and x.state=='audit_fault' and x.active is None and x.receipts==old,'audit seal')
    ck(x.total==int(mode=='append_success'),'no invented rollback');reject(lambda:x.reset('warm'),AuditFailure);reject(x.cycle,AuditFailure);counts['audit_failure_cases']+=1
print(json.dumps(dict(status='PASS',counts=dict(counts),newISAForms=0,observedClt=None,physicalClt=None),sort_keys=True))

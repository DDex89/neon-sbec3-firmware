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
from iarb_contract_excerpt import Module
from audit import verify
from lowpower_coordinator import LowPower as WaiCoordinator,LowLedger,AdmissionError
ledger.DUR={'27F3':8,'274C':2,'2777':12}
counts=Counter()
def ck(ok,msg):
    if not ok:raise AssertionError(msg)
    counts['assertions']+=1
class Routed(RoutedDataMixin,RawFrameCPU):pass
class Vectors(RegisterFixture):
    def read(self,o,w):
        if o==self.fail:raise RouteError('vector_fixture_fault')
        return super().read(o,w)
def make(ip,l,case):
    c=Routed(b'');p=0x1fffe;c.mem[p:p+4]=bytes.fromhex('27f3274c');c.mem[0x3000:0x3004]=bytes.fromhex('274c2777');c.mem[0x2000:0x2002]=bytes.fromhex('274c');c.jump(p);c.set_ccr(0x1101|ip<<5);c.set20('S',0x9000)
    v=Vectors(bytearray(512));v.data[:8]=bytes.fromhex('0000200092003456');a=2*(16+l);v.data[a:a+2]=(0x3001 if case=='odd' else 0x3000).to_bytes(2,'big');v.fail=a if case=='fault' else None
    two=frozenset({2});none=frozenset();c.bind_data_bus(AddressMap((Region('vectors',0,512,Kind.MMIO,two,none,True),Region('low',0x8ffe,0x9000,Kind.RAM,two,none if case=='second' else two,True),Region('high',0x9000,0x9002,Kind.RAM,two,none if case=='first' else two,True))),{'vectors':v})
    timer=RegisterFixture([253]);x=WaiCoordinator(c,lambda s:LowLedger(c,s,decode,timer,2),(Module('A',l,2,True),Module('B',l,12,True)));return x,v,timer

def reject(fn,code):
    try:fn()
    except AdmissionError as e:ck(str(e)==code,('code',str(e),code))
    else:raise AssertionError('admitted '+code)

def waiting(x,timer,admitted=True):
    before=x._fingerprint();n=len(x.receipts);seed=timer.data[0]
    ck(x.cycle(admitted)==('wait','WAI'),'wait');ck(x._fingerprint()==before and timer.data[0]==seed,'wait unchanged')
    r=x.receipts[-1].read();ck(len(x.receipts)==n+1 and r['retired']==0 and not r['dispatchRows'] and r['before']==r['after'],'wait receipt');counts['waits']+=1

for ip,l,case in itertools.product(range(8),range(1,8),('ok','first','second','odd','fault')):
    # Only success/masked matrix for non-waking combinations; entry faults are meaningful on qualified wakes.
    if l<=ip and case!='ok':continue
    x,v,timer=make(ip,l,case);c=x.cpu;old=x.active
    ck(x.cycle()==('step','completed') and c.suspended=='WAI' and c.pc==0 and c.pk==2 and c.steps==1,'WAI retirement')
    ck(old.known==8 and old.completed==1 and timer.data[0]==1 and not c.data_bus.trace,'WAI entry ledger')
    ck(x.receipts[-1].read()['after']['suspended']=='WAI','audit WAI');waiting(x,timer)
    bits=1<<l if l<7 else 0;seven=l==7
    x.sample(0,False);x.sample(bits,seven);stale=x.offer();ck(stale.level is None,'first sample');waiting(x,timer)
    x.sample(bits,seven);o=x.offer();ck(o.level==(l if l>ip or l==7 else None),'recognition');reject(lambda:x.accept(stale),'stale');waiting(x,timer,False)
    if l<=ip:
        reject(lambda:x.accept(o),'wake priority');waiting(x,timer);ck(c.suspended=='WAI' and c.steps==1,'still suspended');counts['deferred' if l==7 else 'masked']+=1
    else:
        try:tag,t=x.cycle()
        except RouteError:
            ck(case in ('first','second') and x.state=='fault' and c.suspended is None and x.total==1,'frame failure');ck(len(c.data_bus.trace)==int(case=='second'),'partial frame');counts['frame_faults']+=1
        else:
            ck(case not in ('first','second') and tag=='irq' and x.state=='await_iack' and c.suspended is None,'wake');ck(c.steps==1 and x.total==1 and c.sp==0x8ffc,'wake not retirement');ck([q['address'] for q in c.data_bus.trace]==[0x9000,0x8ffe],'frame trace');ck(bytes(c.mem[0x8ffe:0x9002])==(0x1102|ip<<5).to_bytes(2,'big')+b'\x00\x06','frame bytes');counts['wakes']+=1
            reject(x.cycle,'closed');o=x.owner_offer(t);ck(o.decision.owner=='B','owner');x.acknowledge(t,o,None,'pending');x.acknowledge(t,o,'B','avec');s=x.fetch(t);counts['fetch']+=1
            if case in ('odd','fault'):ck(s.phase=='blocked' and x.state=='fault','blocked vector');counts['vector_faults']+=1
            else:
                ck(s.phase=='ready' and x.active.known==0 and x.total==1,'handler');x.sample(0,False);ck(x.cycle()==('step','completed') and x.cycle()==('step','completed'),'handler return');ck(c.pk==2 and c.pc==0 and c.sp==0x9000 and c.ccr()==(0x1102|ip<<5),'RTI');ck(x.cycle()==('step','completed') and c.pc==2 and x.active.known==16 and x.total==4,'resume');counts['returned']+=1
    prior=x.receipts;head=verify(prior);v.fail=None;ck(x.reset('warm').phase=='ready' and c.suspended is None,'reset');ck(x.cycle()==('step','completed'),'reset NOP');ck(verify(x.receipts[:len(prior)],head)==head and verify(x.receipts)==x.receipts[-1].sha256,'audit chain');ck(sum(r.read()['retired'] for r in x.receipts)==x.total,'retirement conservation');counts['cases']+=1;counts['completed']+=x.total
print(json.dumps(dict(status='PASS',counts=dict(counts),newISAForms=0,observedClt=None,physicalClt=None),sort_keys=True))

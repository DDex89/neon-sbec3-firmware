import itertools,json,sys
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parent
sys.path[:0]=[str(root/'core'),str(root/'dependencies')]
from cpu16 import decode
from cpu16frames import RawFrameCPU
from mmio_routing import Region,Kind,AddressMap
from mmio_integration import RoutedDataMixin,RegisterFixture
import run_mmio_clock_binding as ledger
from lowpower_coordinator import LowLedger
from peripheral_clock import PeripheralClock,Timer,AdmissionError
from audit import verify
ledger.DUR={'274C':2,'2777':12,'27F3':8}
counts=Counter()
def ck(ok,msg):
    if not ok:raise AssertionError(msg)
    counts['assertions']+=1
class Routed(RoutedDataMixin,RawFrameCPU):pass

def make(mode,level,policy,ip=0):
    c=Routed(b'');op={'running':'274c','WAI':'27f3','LPSTOP':'27f1','BGND':'37a6'}[mode]
    c.mem[0x1000:0x1006]=bytes.fromhex(op+'274c274c');c.mem[0x3000:0x3004]=bytes.fromhex('274c2777');c.mem[0x2000:0x2002]=bytes.fromhex('274c');c.jump(0x1000);c.set20('S',0x9000);c.set_ccr(ip<<5);c.bdm_enabled=True
    v=RegisterFixture(bytearray(512));v.data[:8]=bytes.fromhex('0000200092003456');a=2*(16+level);v.data[a:a+2]=b'\x30\x00';two=frozenset({2});none=frozenset();c.bind_data_bus(AddressMap((Region('vectors',0,512,Kind.MMIO,two,none,True),Region('stack',0x8ffe,0x9002,Kind.RAM,two,two,True))),{'vectors':v})
    t=RegisterFixture([253]);x=PeripheralClock(c,lambda s:LowLedger(c,s,decode,t,2),(Timer('A',level,2,3),Timer('B',level,12,5)),policy);return x,t

def reject(x,fn):
    before=x._fingerprint()
    try:fn()
    except ValueError:pass
    else:raise AssertionError('admitted')
    ck(x._fingerprint()==before,'rejection changed state');counts['denials']+=1

def advance(x,t,n,clear=()):
    before=(x.total,x.cpu.steps,x.cpu.pc,x.active.known,x.active.coordinate,bytes(t.data),len(x.cpu.data_bus.trace));old=x.tick_count
    ck(x.tick(clear)==old+1,'tick');ck(before==(x.total,x.cpu.steps,x.cpu.pc,x.active.known,x.active.coordinate,bytes(t.data),len(x.cpu.data_bus.trace)),'clock isolation')
    ck(x.tick_count==n and all(q.expirations==n//q.period for q in x.timers),'expiration oracle');ck(x.modules==x._modules(),'source coherence');r=x.receipts[-1].read();ck(r['retired']==0 and not r['dispatchRows'] and r['after']['peripheralTick']==n,'audit tick');counts['ticks']+=1

for mode,level,policy,kind in itertools.product(('running','WAI','LPSTOP','BGND'),(1,6,7),('clear','retain'),('warm','por')):
    x,t=make(mode,level,policy);c=x.cpu;ck(x.cycle()==('step','completed') and x.tick_count==0,'CPU independent');old=x.active
    reject(x,lambda:x.sample(0,False));reject(x,lambda:x.configure(()));reject(x,lambda:x.tick(('unknown',)))
    for n in range(1,7):
        advance(x,t,n)
        ck([q.asserted for q in x.timers]==[n>=3,n>=5],'sticky flags')
        expected=level if n>=4 and mode!='BGND' and not(mode=='LPSTOP' and level==7) else None
        ck(x.offer().level==expected,'qualification')
    o=x.offer();allowed=mode!='BGND' and not(mode=='LPSTOP' and level==7)
    if allowed:
        tag,ticket=x.cycle();ck(tag=='irq' and x.tick_count==6 and x.total==1,'entry without clock');owner=x.owner_offer(ticket);ck(owner.decision.owner=='B','priority');reject(x,x.tick);x.acknowledge(ticket,owner,'B','avec');reject(x,x.tick);ck(x.fetch(ticket).phase=='ready' and x.tick_count==6,'fetch independent');advance(x,t,7,('A','B'));ck(not any(q.asserted for q in x.timers),'clear');ck(x.cycle()==('step','completed') and x.cycle()==('step','completed') and x.tick_count==7,'RTI');counts['entries']+=1
    else:
        ck(x.cycle()==('wait',mode) and x.tick_count==6 and x.total==1,'wait no inferred ticks');advance(x,t,7);counts['blocked_wakes']+=1
    flags=tuple(q.asserted for q in x.timers);prior=x.receipts;head=verify(prior);ck(x.reset(kind).phase=='ready' and x.tick_count==7,'reset clock monotonic');ck(tuple(q.asserted for q in x.timers)==(flags if policy=='retain' else (False,False)) and x.m.sample_count==x.n.samples==0,'reset flags and histories');ck(verify(x.receipts[:len(prior)],head)==head,'prefix');advance(x,t,8);ck(x.offer().level is None,'first sample after reset');advance(x,t,9);ck(x.timers[0].asserted,'new expiry');ck(verify(x.receipts)==x.receipts[-1].sha256 and sum(r.read()['retired'] for r in x.receipts)==x.total,'audit conservation');counts['cases']+=1
# Explicit clear/expiry collision and masked priority.
for l in (1,6):
    x,t=make('WAI',l,'retain',ip=l);x.cycle()
    for n in range(1,7):advance(x,t,n,('A','B') if n in (3,5,6) else ())
    ck(x.timers[0].asserted and not x.timers[1].asserted,'expiry wins clear');ck(x.offer().level is None and x.cycle()==('wait','WAI'),'masked');counts['collision_cases']+=1
print(json.dumps(dict(status='PASS',counts=dict(counts),newISAForms=0,observedClt=None,physicalClt=None),sort_keys=True))

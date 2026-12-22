"""Native execution fixtures; synthetic registers and explicit sample order."""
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
from lowpower_coordinator import LowLedger
from timer_mmio import TimerMMIO,TimerBank,TimerSpec,AdmissionError
from audit import verify
ledger.DUR={'274C':2,'2777':12,'27F3':8,'75':2,'45':6,'4A':4,'85':6,'8A':4}
C=Counter()
BASE=0x34000
class Routed(RoutedDataMixin,RawFrameCPU):pass
def ck(v,label):
    if not v:raise AssertionError(label)
    C['assertions']+=1
def make(program,specs,policy='clear',handler='75014a022777',ip=0):
    c=Routed(b'')
    c.mem[0x1000:0x1000+len(bytes.fromhex(program))]=bytes.fromhex(program)
    c.mem[0x3000:0x3000+len(bytes.fromhex(handler))]=bytes.fromhex(handler)
    c.mem[0x2000:0x2002]=bytes.fromhex('274c')
    c.jump(0x1000);c.set20('S',0x9000);c.set20('X',BASE);c.set_ccr(ip<<5);c.bdm_enabled=True
    v=RegisterFixture(bytearray(512));v.data[:8]=bytes.fromhex('0000200092003456')
    for level in range(1,8):a=2*(16+level);v.data[a:a+2]=b'\x30\x00'
    b=TimerBank(specs);two=frozenset({2});one=frozenset({1});none=frozenset()
    c.bind_data_bus(AddressMap((Region('vectors',0,512,Kind.MMIO,two,none,True),
        Region('stack',0x8ffe,0x9002,Kind.RAM,two,two,True),
        Region('timer',BASE,BASE+3,Kind.MMIO,one,one,False))),{'vectors':v,'timer':b})
    t=RegisterFixture([253]);x=TimerMMIO(c,lambda s:LowLedger(c,s,decode,t,2),b,policy)
    return x,t
def step(x,expected=('step','completed'),trace=None,admitted=True):
    b=x.bank;tick=b.tick_count;n=x.total;pc=x.cpu.pc
    out=x.cycle(admitted);ck(out==expected,'step '+str((out,expected,hex(pc))))
    ck(b.tick_count==tick,'inferred tick')
    r=x.receipts[-1].read();ck(r['retired']==int(expected==('step','completed')),'retirement')
    if trace is not None:
        ck([(a['operation'],a['address']-BASE,a['value']) for a in r['trace']]==trace,'trace '+str(r['trace']))
    ck(x.total==n+r['retired'],'total');C['cycles']+=1
def tick(x,t):
    b=x.bank;before=(x.total,x.cpu.steps,x.cpu.pc,x.active.known,x.active.coordinate,bytes(t.data),len(x.cpu.data_bus.trace),x.m.sample_count)
    old=b.tick_count;ck(x.tick()==b.tick_count==old+1,'tick return');ck(before[:-1]==(x.total,x.cpu.steps,x.cpu.pc,x.active.known,x.active.coordinate,bytes(t.data),len(x.cpu.data_bus.trace)),'tick isolation')
    ck(x.m.sample_count==x.n.samples==before[-1]+1,'clock sample')
    ck(b.expirations==tuple(b.tick_count//s.period for s in b.specs),'expiry oracle')
    r=x.receipts[-1].read();ck(not r['trace'] and not r['dispatchRows'] and r['retired']==0,'tick receipt');ck(x.modules==b.modules(),'tick projection');C['ticks']+=1
def deny(x,fn):
    before=x._fingerprint()
    try:fn()
    except (ValueError,TypeError):pass
    else:raise AssertionError('unexpected admission')
    ck(before==x._fingerprint(),'rejected mutation');C['denials']+=1
def finish(x):
    ck(verify(x.receipts)==x.receipts[-1].sha256,'audit chain')
    ck(sum(r.read()['retired'] for r in x.receipts)==x.total,'retirement conservation')
    ck(sum(len(r.read()['trace']) for r in x.receipts)==len(x.cpu.data_bus.trace),'trace conservation')
    C['cases']+=1
def enter(x,t,level,owner):
    old=x.bank.tick_count;tag,ticket=x.cycle();ck(tag=='irq' and ticket.level==level,'irq choice')
    ck(x.bank.tick_count==old,'entry tick');o=x.owner_offer(ticket);ck(o.decision.owner==owner,'owner')
    deny(x,x.tick);deny(x,lambda:x.configure(()))
    x.acknowledge(ticket,o,owner,'avec');deny(x,x.tick)
    ck(x.fetch(ticket).phase=='ready' and x.bank.tick_count==old,'vector');C['entries']+=1
    return ticket
# CPU reads disabled but sticky status, enables, qualification, handler W1C, RTI.
for level,policy,kind in itertools.product(range(1,8),('clear','retain'),('warm','por')):
    x,t=make('4500 7501 4a01 4501 274c 274c',(TimerSpec('A',level,5,3),),policy)
    b=x.bank
    deny(x,lambda:x.sample(0,False));deny(x,lambda:x.configure(()));deny(x,lambda:b.write(1,1,1))
    for _ in range(3):tick(x,t)
    ck(b.flags==1 and b.enabled==0 and x.offer().level is None,'disabled sticky')
    step(x,trace=[('read',0,1)]);ck(x.cpu.a==1,'status read')
    step(x);step(x,trace=[('write',1,1)])
    ck(x.write_samples==1 and b.enabled==1 and x.offer().level is None,'enable first sample')
    step(x,trace=[('read',1,1)]);ck(x.cpu.a==1,'enable read')
    tick(x,t);ck(x.offer().level==level,'second sample')
    enter(x,t,level,'A')
    step(x);step(x,trace=[('write',2,1)])
    ck(b.flags==0 and b.enabled==1 and x.write_samples==2 and x.offer().level is None,'handler clear')
    step(x);ck(x.cpu.pc==0x1008 and x.cpu.suspended is None,'RTI resume')
    tick(x,t);tick(x,t)
    ck(b.flags==1,'re-expire')
    old=(b.tick_count,b.expirations);head=verify(x.receipts);n=len(x.receipts)
    ck(x.reset(kind).phase=='ready','reset')
    ck((b.tick_count,b.expirations)==old and (b.flags,b.enabled)==((1,1) if policy=='retain' else (0,0)),'reset registers')
    ck(x.m.sample_count==x.n.samples==0 and x.modules==b.modules(),'reset projection')
    ck(verify(x.receipts[:n],head)==head,'audit prefix')
    finish(x)
# Same line: enabling second active module changes IARB owner but must not create
# another pin sample. Mixed levels: highest CPU level then same-level IARB priority.
for a,b_level in ((1,1),(6,6),(7,7),(1,6),(6,1),(1,7),(7,6)):
    x,t=make('7501 4a01 7503 4a01 274c 274c',(TimerSpec('A',a,2,3),TimerSpec('B',b_level,12,3)),ip=7)
    b=x.bank
    for _ in range(3):tick(x,t)
    step(x);step(x,trace=[('write',1,1)]);first=x.m.sample_count
    step(x);step(x,trace=[('write',1,3)])
    ck(x.m.sample_count==first+int(a!=b_level),'same-level no phantom sample')
    ck(x.modules==b.modules() and all(m.asserted for m in x.modules),'both requests')
    # IP7 may still recognize IRQ7; switch to IP0 by a fresh fixture, never poke live state.
    finish(x)
    x,t=make('7503 4a01 274c 274c',(TimerSpec('A',a,2,3),TimerSpec('B',b_level,12,3)))
    for _ in range(3):tick(x,t)
    step(x);step(x);tick(x,t)
    expected=max(a,b_level);owner='B' if b_level==expected else 'A'
    enter(x,t,expected,owner);finish(x)
# WAI/LPSTOP/BGND sample and wake, including masked and IRQ7 LPSTOP deferral.
for mode,level in itertools.product(('WAI','LPSTOP','BGND'),(1,6,7)):
    op={'WAI':'27f3','LPSTOP':'27f1','BGND':'37a6'}[mode]
    x,t=make('7501 4a01 '+op+' 274c',(TimerSpec('A',level,4,3),))
    step(x);step(x);step(x);ck(x.cpu.suspended==mode,'suspend')
    for _ in range(4):tick(x,t)
    if mode=='BGND' or (mode=='LPSTOP' and level==7):
        step(x,('wait',mode));C['blocked_wakes']+=1
    else:
        enter(x,t,level,'A');step(x);step(x,trace=[('write',2,1)]);step(x)
        ck(x.bank.flags==0 and x.cpu.suspended is None and x.cpu.pc==0x1006,'wake return')
    finish(x)
# Invalid directions, reserved bits, word transfers. No successful MMIO effects.
for op,code in [('4a00','timer_write_permission'),('4502','timer_read_permission'),
                ('4a01','timer_reserved_bits'),('4a02','timer_reserved_bits'),
                ('8500','permission_or_width'),('8a01','permission_or_width')]:
    x,t=make('7580 '+op,(TimerSpec('A',1,3,2),))
    step(x);tick(x,t);tick(x,t);snap=x.bank.snapshot();old=x.m.sample_count
    step(x,('step','denied'),admitted=False)
    ck(x.bank.snapshot()==snap,'denial bank')
    step(x,('step','access_fault'),trace=[])
    r=x.receipts[-1].read();ck(r['dispatchRows'][0]['code']==code and x.state=='fault','fault code')
    ck(x.bank.snapshot()==snap and x.m.sample_count==old,'fault bank/sample')
    deny(x,x.tick);finish(x);C['faults']+=1
# CPU W1C precedes subsequent explicit expiry; zero clears nothing; disable
# deasserts without clearing status, no acknowledge or repeated sampling on read.
x,t=make('7501 4a01 7500 4a02 4a01 4500 7501 4a02 274c',(TimerSpec('A',6,3,2),),ip=6)
step(x);step(x);tick(x,t);tick(x,t);step(x);step(x,trace=[('write',2,0)])
ck(x.bank.flags==1 and x.write_samples==0,'zero W1C')
step(x,trace=[('write',1,0)]);ck(x.bank.flags==1 and x.write_samples==1,'disable sticky')
step(x,trace=[('read',0,1)]);step(x);step(x,trace=[('write',2,1)])
ck(x.bank.flags==0 and x.write_samples==1,'disabled clear')
tick(x,t);tick(x,t);ck(x.bank.flags==1,'later expiry');finish(x)
# A mutated bank must fail integrity instead of silently acknowledging stale owner.
x,t=make('274c',(TimerSpec('A',1,3,2),))
x.bank.flags=1
try:x.offer()
except AdmissionError:pass
else:raise AssertionError('tamper accepted')
ck(x.state=='fault' and x.receipts[-1].read()['inputChanged'],'integrity evidence');finish(x)
# Same-level priority change invalidates even an equal pin level offer.
for level in (1,6,7):
    x,t=make('7501 4a01 7503 4a01 274c',(TimerSpec('A',level,2,3),TimerSpec('B',level,12,3)),ip=7)
    for _ in range(3):tick(x,t)
    step(x);step(x);old=x.offer();first=x.m.sample_count
    step(x);step(x,trace=[('write',1,3)])
    ck(x.m.sample_count==first and x.offer().revision>old.revision,'owner revision')
    deny(x,lambda:x.accept(old));finish(x)
# Pending reset never reuses a ticket, and retained register flags do not
# bypass the new epoch's two-sample qualification.
for level,policy,kind,phase in itertools.product((1,7),('clear','retain'),('warm','por'),('await_iack','await_fetch')):
    x,t=make('7501 4a01 274c',(TimerSpec('A',level,4,3),),policy)
    step(x);step(x)
    for _ in range(4):tick(x,t)
    tag,ticket=x.cycle();ck(tag=='irq','pending reset entry')
    o=x.owner_offer(ticket)
    if phase=='await_fetch':x.acknowledge(ticket,o,'A','avec')
    ck(x.state==phase,'pending phase')
    deny(x,x.tick);old=(x.bank.tick_count,x.bank.expirations)
    ck(x.reset(kind).phase=='ready','pending reset')
    ck((x.bank.tick_count,x.bank.expirations)==old,'pending reset tick')
    ck((x.bank.flags,x.bank.enabled)==((1,1) if policy=='retain' else (0,0)),'pending reset flags')
    deny(x,lambda:x.owner_offer(ticket));deny(x,lambda:x.fetch(ticket))
    ck(x.offer().level is None and x.m.sample_count==0,'fresh epoch')
    tick(x,t);ck(x.offer().level is None,'first post reset sample')
    finish(x);C['pending_resets']+=1
print(json.dumps(dict(status='PASS',counts=dict(C),newISAForms=0,observedClt=None,physicalClt=None),sort_keys=True))

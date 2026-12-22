"""Native synthetic pending-clock matrix. Explicit phase/tick boundaries."""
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
from lowpower_coordinator import LowLedger
from timer_mmio import TimerBank,TimerSpec,AdmissionError
from auto_iack import Response
from pending_clock import PendingClock
from audit import verify
from coordinator import mask,nmi
ledger.DUR={'274C':2,'2777':12,'27F3':8,'75':2,'45':6,'4A':4}
C=Counter()
BASE=0x34000
class Routed(RoutedDataMixin,RawFrameCPU):pass
class VectorDevice(RegisterFixture):
    def __init__(self,data,fault):
        super().__init__(data);self.fault=fault
    def read(self,offset,width):
        if self.fault is not None and offset==2*self.fault:raise RouteError('fixture_vector_fault')
        return super().read(offset,width)
def ck(ok,label):
    if not ok:raise AssertionError(label)
    C['assertions']+=1
def make(specs,responses,mode='running',policy='clear',enable=None,fault=None,odd=None):
    c=Routed(b'');bits=(1<<len(specs))-1 if enable is None else enable
    halt={'running':'','WAI':'27f3','LPSTOP':'27f1'}[mode]
    program=bytes.fromhex(f'75{bits:02x}4a01'+halt+'274c274c')
    c.mem[0x1000:0x1000+len(program)]=program
    c.mem[0x3000:0x3006]=bytes.fromhex('75014a022777')
    c.mem[0x3100:0x3106]=bytes.fromhex('75024a022777')
    c.mem[0x2000:0x2002]=bytes.fromhex('274c')
    c.jump(0x1000);c.set20('S',0x9000);c.set20('X',BASE);c.set_ccr(0);c.bdm_enabled=True
    data=bytearray(b'\x30\x00'*256);data[:8]=bytes.fromhex('0000200092003456')
    data[0x80:0x82]=b'\x31\x00'
    if odd is not None:data[2*odd:2*odd+2]=b'\x30\x01'
    v=VectorDevice(data,fault);b=TimerBank(specs);one=frozenset({1});two=frozenset({2});none=frozenset()
    c.bind_data_bus(AddressMap((Region('vectors',0,512,Kind.MMIO,two,none,True),
        Region('stack',0x8f00,0x9100,Kind.RAM,two,two,True),
        Region('timer',BASE,BASE+3,Kind.MMIO,one,one,False))),{'vectors':v,'timer':b})
    old=RegisterFixture([253])
    x=PendingClock(c,lambda s:LowLedger(c,s,decode,old,2),b,responses,policy);return x,old
def step(x,expected=('step','completed')):
    old=(x.bank.tick_count,x.total);out=x.cycle()
    ck(out==expected,'cycle '+str((out,expected)))
    ck((x.bank.tick_count,x.total)==(old[0],old[1]+int(expected==('step','completed'))),'CPU no tick')
    C['cycles']+=1
def deny(x,fn):
    f=x._fingerprint()
    try:fn()
    except (ValueError,TypeError):pass
    else:raise AssertionError('unexpected admission')
    ck(f==x._fingerprint(),'denial changed fingerprint')
    r=x.receipts[-1].read();ck(r['error'] is not None and not r['trace'] and r['retired']==0,'denial receipt')
    C['denials']+=1
def prepare(x,old,mode='running'):
    step(x);step(x)
    if mode!='running':step(x);ck(x.cpu.suspended==mode,'suspended')
    for i in range(1,4):
        ck(x.tick()==i,'initial tick')
        ck(x.bank.expirations==tuple(i//s.period for s in x.bank.specs),'initial expiration')
    C['running_ticks']+=3
def enter(x,level,owner):
    ck(x.offer().level==level,'initial level')
    old=(x.total,x.bank.snapshot());tag,t=x.cycle()
    ck(tag=='irq' and t.level==level,'IRQ entry')
    ck((x.total,x.bank.snapshot())==old,'entry isolation')
    o=x.owner_offer(t);ck(o.decision.owner==owner,'initial owner')
    C['entries']+=1;return t,o
def immobile(x,old):
    c=x.cpu
    return (x.total,c.steps,c.pc,c.sp,c.ccr(),len(c.data_bus.trace),bytes(old.data),
        x.absolute,x.window,x.active,tuple(x.history),x.m.completed,x.n.retired,
        x.n.ip,x.n.acknowledged,x.m.post_mask_delay,x.n.delay,x.write_samples)
def wait_tick(x,old,t,owner,changed):
    b=x.bank;phase=x.state;tx=x.tx;before=x.owner.offer();snap=x.owner.snapshot()
    n=len(x.pending_ticks);prior=immobile(x,old);p=(x.m,x.n);mod=x.modules;tick0=b.tick_count
    ck(x.tick()==tick0+1,'tick increment')
    ck(x.bank.expirations==tuple(b.tick_count//s.period for s in b.specs),'expiration oracle')
    ck(immobile(x,old)==prior and x.ticket is t and x.tx is tx and x.state==phase,'pending isolation')
    bits,seven=b.lines()
    ck(x.m==mask.sample(p[0],epoch=str(x.epoch),index=p[0].sample_count,asserted=bits) and
       x.n==nmi.sample(p[1],epoch=str(x.epoch),index=p[1].samples,asserted=seven),'exact normalized sample')
    ck(x.modules==b.modules() and (mod!=x.modules)==changed,'bank projection')
    after=x.owner.offer();expected_refresh=phase=='await_iack' and changed
    ck(after.revision==before.revision+int(expected_refresh) and after.decision.owner==owner,'owner revision')
    if not expected_refresh:ck(x.owner.snapshot()==snap,'frozen owner snapshot')
    ck(len(x.pending_ticks)==n+1,'pending history count')
    q=x.pending_ticks[-1]
    ck((q.epoch,q.ticket_revision,q.level,q.phase,q.tick,q.flags,q.bits,q.seven,q.owner_revision_before,q.owner_revision_after,q.owner_after,q.vector)==
       (t.epoch,t.revision,t.level,phase,b.tick_count,b.flags,bits,seven,before.revision,after.revision,owner,tx.vector),'history identity')
    r=x.receipts[-1].read();ck(r['operation']=='tick' and r['retired']==0 and not r['trace'] and not r['dispatchRows'] and
        r['after']['pendingTicks']==n+1 and r['after']['maskSamples']==p[0].sample_count+1,'audit tick')
    ck(x.offer().level is None,'no nested entry while waiting')
    deny(x,x.cycle);C['pending_ticks']+=1
def ack(x,t,kind,vector,owner,offer=None):
    old=(x.bank.snapshot(),x.total,x.cpu.steps,len(x.cpu.data_bus.trace),x.m,x.n)
    tx=x.auto_acknowledge(t) if offer is None else x.checked_auto_acknowledge(t,offer)
    ck((x.bank.snapshot(),x.total,x.cpu.steps,len(x.cpu.data_bus.trace),x.m,x.n)==old,'ACK no clock/sample/dispatch')
    ck(tx.phase==('await_iack' if kind=='pending' else 'await_fetch') and tx.source==(None if kind=='pending' else kind) and tx.vector==vector,'ACK response')
    ck(x.attempts[-1].selected==owner,'ACK selected module');C['acks']+=1
    return tx
def fetch(x,t,handler=0x3000,reason=None):
    old=(x.bank.snapshot(),x.total,x.cpu.steps,x.m,x.n);address=x.tx.address
    tx=x.fetch(t)
    ck((x.bank.snapshot(),x.total,x.cpu.steps,x.m,x.n)==old,'fetch no clock/sample/dispatch')
    ck(tx.phase==('ready' if reason is None else 'blocked') and tx.reason==reason,'fetch')
    r=x.receipts[-1].read()
    if reason=='vector_fetch_fault_unqualified':ck(not r['trace'],'fault no successful trace')
    else:ck(len(r['trace'])==1 and r['trace'][0]['address']==address and r['trace'][0]['width']==2,'exact routed vector')
    if reason is None:ck(x.cpu.pc==handler and x.offer().level is None,'protected first handler')
    C['fetches']+=1
def finish(x):
    rs=x.receipts
    ck(verify(rs)==rs[-1].sha256,'audit chain')
    ck(sum(r.read()['retired'] for r in rs)==x.total,'retirement conservation')
    ck(sum(len(r.read()['trace']) for r in rs)==len(x.cpu.data_bus.trace),'trace conservation')
    ticks=[r.read() for r in rs if r.read()['operation']=='tick' and r.read()['error'] is None and r.read()['before']['state'] in ('await_iack','await_fetch')]
    ck(len(ticks)==len(x.pending_ticks),'pending history conservation')
    ck([r['after']['pendingTicks'] for r in ticks]==list(range(1,len(ticks)+1)),'pending history ordinal')
    C['cases']+=1
# Late same-level priority; pending configured A does not prevent newly asserted B
# from responding before the ACK. Lower-priority B retains current owner.
for level,mode,late_priority in itertools.product(range(1,8),('running','WAI'),(1,12)):
    specs=(TimerSpec('A',level,5,2),TimerSpec('B',level,late_priority,5))
    config=(Response('A','pending'),Response('B','device',0x40))
    x,old=make(specs,config,mode);prepare(x,old,mode);t,o=enter(x,level,'A')
    ack(x,t,'pending',None,'A',o)
    wait_tick(x,old,t,'A',False) # tick4 A expires again, same module projection
    ck(x.owner_offer(t)==o,'unchanged lease')
    ack(x,t,'pending',None,'A',o)
    winner='B' if late_priority>5 else 'A'
    wait_tick(x,old,t,winner,True) # tick5 B asserts
    deny(x,lambda:x.checked_auto_acknowledge(t,o))
    deny(x,lambda:x.acknowledge(t,x.owner_offer(t),winner,'avec'))
    if winner=='B':
        ack(x,t,'device',0x40,'B');wait_tick(x,old,t,'B',False);fetch(x,t,0x3100)
        step(x);step(x);ck(x.bank.flags==1,'B W1C preserves A')
        step(x);ck(x.cpu.pc==(0x1006 if mode=='WAI' else 0x1004),'return')
        C['handover']+=1
    else:
        ack(x,t,'pending',None,'A',x.owner_offer(t));C['unchanged_winner']+=1
    finish(x)
# Ambiguous contenders arriving before completion never guess a sender.
for level,iarbs in itertools.product((1,6,7),((5,5),(5,0),(0,5),(0,0))):
    specs=(TimerSpec('A',level,iarbs[0],2),TimerSpec('B',level,iarbs[1],4))
    config=(Response('A','avec'),Response('B','device',0x40))
    x,old=make(specs,config);prepare(x,old);t,o=enter(x,level,'A' if iarbs[0] else None)
    wait_tick(x,old,t,None,True)
    deny(x,lambda:x.checked_auto_acknowledge(t,o))
    if any(iarbs):
        deny(x,lambda:x.auto_acknowledge(t));ck(x.tx.logical_iack==0 and x.state=='await_iack','ambiguous pending')
        C['ambiguity']+=1
    else:
        ack(x,t,'berr',0x18,None);fetch(x,t);C['zero_contention']+=1
    finish(x)
# Completed IACK freezes winner/vector while a higher IARB timer at same level asserts.
for level,mode,kind in itertools.product(range(1,8),('running','WAI'),('avec','device','berr')):
    num=0x3f if kind=='device' else None
    v=0x10+level if kind=='avec' else 0x3f if kind=='device' else 0x18
    specs=(TimerSpec('A',level,2,2),TimerSpec('B',level,12,4))
    x,old=make(specs,(Response('A',kind,num),Response('B','device',0x40)),mode)
    prepare(x,old,mode);t,o=enter(x,level,'A');tx=ack(x,t,kind,v,'A')
    wait_tick(x,old,t,'A',True);wait_tick(x,old,t,'A',False)
    ck(x.owner.offer()==o and x.tx is tx and x.bank.flags==3,'completed ACK frozen/live flags')
    deny(x,lambda:x.checked_auto_acknowledge(t,o));deny(x,lambda:x.auto_acknowledge(t))
    fetch(x,t);step(x);step(x);ck(x.bank.flags==2,'A W1C');step(x)
    # IRQ7's existing IP transition policy can qualify a held request after RTI.
    ck(x.offer().level==level,'B eligible after A')
    t2,o2=enter(x,level,'B');deny(x,lambda:x.checked_auto_acknowledge(t2,o))
    deny(x,lambda:x.auto_acknowledge(t));ack(x,t2,'device',0x40,'B',o2)
    fetch(x,t2,0x3100);step(x);step(x);step(x)
    ck(x.bank.flags==0 and x.bank.tick_count==5,'two returns no implicit ticks')
    finish(x);C['frozen_ack_cases']+=1
# Late higher IRQ qualifies during either pending phase, never retargets the
# current accepted level; only becomes eligible after protected first instruction.
for lo,hi,phase in itertools.product((1,3),(6,7),('await_iack','await_fetch')):
    specs=(TimerSpec('A',lo,2,2),TimerSpec('B',hi,12,4))
    x,old=make(specs,(Response('A','avec'),Response('B','device',0x40)))
    prepare(x,old);t,o=enter(x,lo,'A')
    if phase=='await_fetch':ack(x,t,'avec',0x10+lo,'A')
    wait_tick(x,old,t,'A',True);wait_tick(x,old,t,'A',False)
    ck(x.ticket.level==lo and (x.n.pending if hi==7 else bool(x.m.qualified&(1<<hi))),'late level qualified')
    if phase=='await_iack':
        deny(x,lambda:x.checked_auto_acknowledge(t,o));ack(x,t,'avec',0x10+lo,'A')
    fetch(x,t);step(x);ck(x.offer().level==hi,'after first handler instruction')
    t2,o2=enter(x,hi,'B');ack(x,t2,'device',0x40,'B');fetch(x,t2,0x3100)
    ck(x.bank.flags==3,'no implicit clear on nested delivery')
    finish(x);C['late_higher_level']+=1
# Disabled late timer expires but cannot participate; no lease refresh.
for level,phase in itertools.product((1,6,7),('await_iack','await_fetch')):
    specs=(TimerSpec('A',level,2,2),TimerSpec('B',level,15,4))
    x,old=make(specs,(Response('A','avec'),Response('B','device',0x40)),enable=1)
    prepare(x,old);t,o=enter(x,level,'A')
    if phase=='await_fetch':ack(x,t,'avec',0x10+level,'A',o)
    wait_tick(x,old,t,'A',False);ck(x.bank.flags==3 and x.bank.enabled==1 and x.owner.offer()==o,'disabled sticky')
    if phase=='await_iack':ack(x,t,'avec',0x10+level,'A',o)
    fetch(x,t);finish(x);C['disabled_cases']+=1
# RESET at each pending phase after progression, across clear/retain and epochs.
for level,phase,policy,kind in itertools.product((1,7),('await_iack','await_fetch'),('clear','retain'),('warm','por')):
    specs=(TimerSpec('A',level,2,2),TimerSpec('B',level,12,4))
    x,old=make(specs,(Response('A','avec'),Response('B','device',0x40)),policy=policy)
    prepare(x,old);t,o=enter(x,level,'A')
    if phase=='await_fetch':ack(x,t,'avec',0x10+level,'A')
    wait_tick(x,old,t,'B' if phase=='await_iack' else 'A',True)
    prefix=x.receipts;before=(x.bank.tick_count,x.bank.expirations,x.pending_ticks,x.attempts)
    ck(x.reset(kind).phase=='ready','reset')
    ck((x.bank.tick_count,x.bank.expirations,x.pending_ticks,x.attempts)==before,'monotonic tick/history')
    ck((x.bank.flags,x.bank.enabled)==((3,3) if policy=='retain' else (0,0)),'reset registers')
    ck(x.m.sample_count==x.n.samples==0 and x.offer().level is None,'new epoch')
    deny(x,lambda:x.auto_acknowledge(t));deny(x,lambda:x.checked_auto_acknowledge(t,o));deny(x,lambda:x.fetch(t))
    ck(verify(x.receipts[:len(prefix)])==prefix[-1].sha256,'history prefix')
    ck(x.tick()==5 and x.m.sample_count==1 and x.offer().level is None,'fresh tick qualification')
    finish(x);C['pending_resets']+=1
# Fetch failure after clock progression seals without rolling back timer effects.
for level,failure in itertools.product((1,6,7),('odd','fault')):
    specs=(TimerSpec('A',level,2,2),TimerSpec('B',level,12,4))
    vector=0x10+level
    x,old=make(specs,(Response('A','avec'),Response('B','device',0x40)),
       odd=vector if failure=='odd' else None,fault=vector if failure=='fault' else None)
    prepare(x,old);t,o=enter(x,level,'A');ack(x,t,'avec',vector,'A')
    wait_tick(x,old,t,'A',True)
    fetch(x,t,reason='odd_handler_out_of_scope' if failure=='odd' else 'vector_fetch_fault_unqualified')
    ck(x.state=='fault' and x.bank.flags==3 and x.bank.tick_count==4,'fault retains clock')
    deny(x,x.tick);finish(x);C['fetch_faults']+=1
# LPSTOP allowed maskable wake; the explicit pending tick does not re-enter stop.
for level in (1,6):
    x,old=make((TimerSpec('A',level,2,2),TimerSpec('B',level,12,4)),
               (Response('A','avec'),Response('B','device',0x40)),'LPSTOP')
    prepare(x,old,'LPSTOP');t,o=enter(x,level,'A')
    ck(x.cpu.suspended is None,'awake')
    wait_tick(x,old,t,'B',True);ack(x,t,'device',0x40,'B');fetch(x,t,0x3100);step(x);step(x);step(x)
    ck(x.cpu.pc==0x1006 and x.bank.flags==1,'LPSTOP resume')
    finish(x);C['lpstop_wakes']+=1
# Maximum-width bank: multiple owner revisions, coincident expirations,
# disabled status, higher-level qualification and frozen post-ACK winner.
specs=(TimerSpec('A',3,3,2),TimerSpec('B',3,6,4),TimerSpec('C',3,12,5),
       TimerSpec('D',6,5,5),TimerSpec('E',7,5,6),TimerSpec('F',3,15,6),
       TimerSpec('G',1,5,7),TimerSpec('H',3,15,4))
cfg=(Response('A','pending'),Response('B','pending'),Response('C','device',0x40))+tuple(
       Response(n,'avec') for n in 'DEFGH')
x,old=make(specs,cfg,enable=0x7f);prepare(x,old);t,a=enter(x,3,'A')
ack(x,t,'pending',None,'A',a)
wait_tick(x,old,t,'B',True);b=x.owner_offer(t)
deny(x,lambda:x.checked_auto_acknowledge(t,a));ack(x,t,'pending',None,'B',b)
ck(x.bank.flags==0x83,'disabled H expiry')
wait_tick(x,old,t,'C',True);c=x.owner_offer(t)
deny(x,lambda:x.checked_auto_acknowledge(t,b));ack(x,t,'device',0x40,'C',c)
wait_tick(x,old,t,'C',True);wait_tick(x,old,t,'C',True)
ck(x.bank.flags==0xff and x.bank.enabled==0x7f and x.owner.offer()==c and x.n.pending,'8-bit bank/frozen/late IRQ7')
fetch(x,t,0x3100);step(x);ck(x.offer().level==7,'late NMI only after protected instruction')
finish(x);C['eight_timer_cases']+=1
# Foreign ownership lease with same revision and decision is not current.
specs=(TimerSpec('A',1,2,2),);cfg=(Response('A','avec'),)
x,old=make(specs,cfg);y,yold=make(specs,cfg)
prepare(x,old);prepare(y,yold)
t,o=enter(x,1,'A');u,foreign=enter(y,1,'A')
ck(o.revision==foreign.revision and o.decision==foreign.decision and o!=foreign,'foreign session')
wait_tick(x,old,t,'A',False);deny(x,lambda:x.checked_auto_acknowledge(t,foreign))
deny(x,lambda:x.auto_acknowledge(u));ack(x,t,'avec',0x11,'A',o);fetch(x,t)
ack(y,u,'avec',0x11,'A',foreign);fetch(y,u);finish(x);finish(y);C['foreign_lease_cases']+=2
# A refreshed winner may supply an out-of-scope vector; no vector fetch
# or additional tick after the logical IACK seals the boundary.
for level in (1,7):
    x,old=make((TimerSpec('A',level,2,2),TimerSpec('B',level,12,4)),
               (Response('A','pending'),Response('B','device',0x11)))
    prepare(x,old);t,o=enter(x,level,'A');wait_tick(x,old,t,'B',True)
    tx=x.auto_acknowledge(t)
    ck(tx.phase=='blocked' and tx.reason=='device_vector_out_of_scope' and
       tx.logical_iack==1 and x.state=='fault' and x.bank.tick_count==4 and x.bank.flags==3,'blocked late vector')
    deny(x,x.tick);deny(x,lambda:x.fetch(t));finish(x);C['late_blocked_vectors']+=1
# External direct mutation is detected at pending boundary.
for phase in ('await_iack','await_fetch'):
    x,old=make((TimerSpec('A',1,2,2),),(Response('A','avec'),))
    prepare(x,old);t,o=enter(x,1,'A')
    if phase=='await_fetch':ack(x,t,'avec',0x11,'A')
    x.bank.flags=0
    try:x.tick()
    except AdmissionError:pass
    else:raise AssertionError('tamper accepted')
    ck(x.state=='fault' and not x.pending_ticks and x.receipts[-1].read()['inputChanged'],'tamper seal')
    finish(x);C['tamper_cases']+=1
print(json.dumps(dict(status='PASS',counts=dict(C),newISAForms=0,observedClt=None,physicalClt=None),sort_keys=True))

"""Native delayed ACK and inclusive deadline fixtures."""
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
from delayed_iack import DelayedIACK,Delay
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
def make(specs,responses,delays,timeout,mode='running',policy='clear',enable=None,fault=None,odd=None):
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
    x=DelayedIACK(c,lambda s:LowLedger(c,s,decode,old,2),b,responses,delays,timeout,policy);return x,old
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
def advance(x,old,t,timeout=False):
    phase=x.state;tx=x.tx;w=x.ack_window;before=x.owner.offer()
    prior=immobile(x,old);p=(x.m,x.n);n=len(x.pending_ticks);clock=x.bank.tick_count
    trace=len(x.cpu.data_bus.trace);events=len(x.timing_events)
    ck(x.tick()==clock+1,'tick increment')
    bits,seven=x.bank.lines()
    ck(x.m==mask.sample(p[0],epoch=str(x.epoch),index=p[0].sample_count,asserted=bits) and
       x.n==nmi.sample(p[1],epoch=str(x.epoch),index=p[1].samples,asserted=seven),'exact pending sample')
    # A timeout seals active/absolute but pending phases already have no active
    # retirement ledger. No CPU/bus/retirement delta permitted.
    ck(immobile(x,old)==prior and x.ticket is t and x.tx is tx,'pending isolation')
    ck(x.bank.expirations==tuple(x.bank.tick_count//s.period for s in x.bank.specs),'expiry oracle')
    ck(x.modules==x.bank.modules() and len(x.pending_ticks)==n+1,'live projection')
    after=x.owner.offer();refresh=phase=='await_iack' and before.revision!=after.revision
    if refresh:
        ck(x.ack_window==replace(w,owner_revision=after.revision,selected=after.decision.owner,selected_at=clock+1),'new lease age')
    else:ck(x.ack_window==w,'no lease change')
    ck(len(x.timing_events)==events+int(refresh)+int(timeout),'timing events')
    r=x.receipts[-1].read()
    ck(r['operation']=='tick' and r['retired']==0 and not r['trace'] and not r['dispatchRows'] and
       r['after']['pendingTicks']==n+1 and len(x.cpu.data_bus.trace)==trace,'tick audit')
    if timeout:
        ck(phase=='await_iack' and x.bank.tick_count==w.deadline+1 and x.state=='fault' and x.tx.logical_iack==0 and
           x.tx.vector is None and x.timing_events[-1].kind=='timeout','timeout no synthetic response')
        deny(x,lambda:x.auto_acknowledge(t));deny(x,lambda:x.fetch(t));deny(x,x.tick);C['timeouts']+=1
    else:
        ck(x.state==phase and x.offer().level is None,'no nested acceptance')
        deny(x,x.cycle)
    C['pending_ticks']+=1
def check_entry(x,t,owner,timeout):
    w=x.ack_window
    ck((w.epoch,w.ticket_revision,w.entered,w.deadline,w.selected,w.selected_at)==
       (t.epoch,t.revision,x.bank.tick_count,x.bank.tick_count+timeout,owner,x.bank.tick_count),'new transaction window')
    ck(x.timing_events[-1].kind=='entry','entry event')
def respond(x,t,kind,vector,owner,offer=None):
    n=len(x.timing_events);w=x.ack_window;before=x.tx
    tx=ack(x,t,kind,vector,owner,offer)
    ck(x.ack_window==w and len(x.timing_events)==n+int(kind!='pending'),'ACK timing history')
    if kind=='pending':ck(tx==before and tx.logical_iack==0,'poll does not consume ACK')
    else:ck(x.timing_events[-1].kind=='ack' and tx.logical_iack==1,'terminal ACK')
    C['poll_pending' if kind=='pending' else 'completed_ack']+=1
    return tx
def end(x):
    finish(x)
    events=x.timing_events;rs=x.receipts
    ck(all(a.tick<=b.tick for a,b in zip(events,events[1:])),'monotonic timing events')
    ck(rs[-1].read()['after']['timingEvents']==len(events),'timing event conservation')
# Every IRQ level, delay at zero or exact inclusive deadline, both running and
# WAI, AVEC/DEVICE/BERR. Polling never advances time; checked and unchecked
# paths must both honor delay. Post-ACK clocks can pass the old deadline.
for level,mode,kind,delay in itertools.product(range(1,8),('running','WAI'),('avec','device','berr'),(0,1,3)):
    number=0x3f if kind=='device' else None
    vector=0x10+level if kind=='avec' else number if kind=='device' else 0x18
    x,old=make((TimerSpec('A',level,4,2),),(Response('A',kind,number),),(Delay('A',delay),),delay,mode)
    prepare(x,old,mode);t,o=enter(x,level,'A');check_entry(x,t,'A',delay)
    for i in range(delay):
        respond(x,t,'pending',None,'A',o)
        respond(x,t,'pending',None,'A')
        ck(x.owner_offer(t)==o,'stable lease despite polls')
        advance(x,old,t)
    ck(x.bank.tick_count==x.ack_window.deadline,'exact deadline')
    respond(x,t,kind,vector,'A',o if delay!=1 else None)
    deny(x,lambda:x.auto_acknowledge(t))
    advance(x,old,t);advance(x,old,t)
    fetch(x,t);step(x);step(x);ck(x.bank.flags==0,'handler W1C');step(x)
    ck(x.cpu.pc==(0x1006 if mode=='WAI' else 0x1004),'RTI')
    end(x);C['deadline_success']+=1
# Delayed beyond deadline, indefinite pending, ready but unpolled and
# unresolved contention: none synthesizes BERR on timeout.
for level,timeout,reason in itertools.product((1,6,7),(0,1,3),('late','permanent','unpolled')):
    kind='pending' if reason=='permanent' else 'avec'
    delay=timeout+1 if reason=='late' else 0
    x,old=make((TimerSpec('A',level,4,2),),(Response('A',kind),),(Delay('A',delay),),timeout)
    prepare(x,old);t,o=enter(x,level,'A');check_entry(x,t,'A',timeout)
    for i in range(timeout):
        if reason!='unpolled':respond(x,t,'pending',None,'A',o)
        advance(x,old,t)
    if reason!='unpolled':respond(x,t,'pending',None,'A')
    advance(x,old,t,True);end(x)
# Late same-level higher-priority winner resets its local age, absolute
# deadline unchanged. Success at deadline or timeout according to budget.
for level,timeout in itertools.product((1,6,7),(2,3,4)):
    cfg=(Response('A','pending'),Response('B','device',0x40))
    x,old=make((TimerSpec('A',level,2,2),TimerSpec('B',level,12,4)),cfg,
               (Delay('A',0),Delay('B',2)),timeout)
    prepare(x,old);t,o=enter(x,level,'A');check_entry(x,t,'A',timeout)
    respond(x,t,'pending',None,'A',o);advance(x,old,t);b=x.owner_offer(t)
    ck(b.decision.owner=='B' and x.ack_window.selected_at==4 and x.ack_window.deadline==3+timeout,'handover absolute deadline')
    deny(x,lambda:x.checked_auto_acknowledge(t,o));respond(x,t,'pending',None,'B',b)
    advance(x,old,t);respond(x,t,'pending',None,'B')
    if timeout==2:advance(x,old,t,True)
    else:
        advance(x,old,t);respond(x,t,'device',0x40,'B',b)
        fetch(x,t,0x3100);step(x);step(x);step(x);ck(x.bank.flags==1,'B W1C only')
    end(x);C['handover_cases']+=1
# Same winner but changed full ownership revision conservatively resets delay.
# A newly asserted different-level source cannot retarget the accepted ticket.
for level,other in ((1,6),(3,7),(6,1),(7,6)):
    x,old=make((TimerSpec('A',level,4,2),TimerSpec('B',other,12,4)),
               (Response('A','avec'),Response('B','device',0x40)),
               (Delay('A',2),Delay('B',0)),3)
    prepare(x,old);t,o=enter(x,level,'A');respond(x,t,'pending',None,'A')
    advance(x,old,t);fresh=x.owner_offer(t)
    ck(fresh.decision.owner=='A' and fresh.revision!=o.revision and x.ack_window.selected_at==4,'same-owner lease refresh')
    deny(x,lambda:x.checked_auto_acknowledge(t,o));advance(x,old,t)
    respond(x,t,'pending',None,'A',fresh);advance(x,old,t)
    respond(x,t,'avec',0x10+level,'A',fresh);fetch(x,t)
    end(x);C['same_winner_refresh']+=1
# Zero contention is the existing explicit spurious policy, not timeout.
# Duplicate/mixed contenders deny even at deadline, then seal without BERR.
for level,iarbs in itertools.product((1,6,7),((0,0),(2,2),(2,0),(0,2))):
    specs=tuple(TimerSpec(n,level,a,2) for n,a in zip('AB',iarbs))
    x,old=make(specs,(Response('A','avec'),Response('B','avec')),(Delay('A',9),Delay('B',9)),1)
    prepare(x,old);t,o=enter(x,level,None)
    if not any(iarbs):
        respond(x,t,'berr',0x18,None,o);advance(x,old,t);fetch(x,t);C['zero_contention']+=1
    else:
        deny(x,lambda:x.auto_acknowledge(t));advance(x,old,t)
        deny(x,lambda:x.checked_auto_acknowledge(t,o));advance(x,old,t,True);C['ambiguity']+=1
    end(x)
# RESET explicitly ordered before/equal/after the deadline or after ACK.
for level,policy,kind,when in itertools.product((1,7),('clear','retain'),('warm','por'),('before','exact','after','acked')):
    x,old=make((TimerSpec('A',level,3,2),),(Response('A','avec'),),(Delay('A',2),),2,policy=policy)
    prepare(x,old);t,o=enter(x,level,'A')
    advance(x,old,t)
    if when!='before':advance(x,old,t)
    if when=='after':advance(x,old,t,True)
    if when=='acked':respond(x,t,'avec',0x10+level,'A',o)
    w=x.ack_window;before=(x.bank.tick_count,x.bank.expirations,x.attempts,x.pending_ticks);prefix=x.receipts
    ck(x.reset(kind).phase=='ready','reset')
    ck(x.ack_window is None and x.timing_events[-1].kind=='reset' and x.timing_events[-1].window==w,'reset archives timing window')
    ck((x.bank.tick_count,x.bank.expirations,x.attempts,x.pending_ticks)==before,'reset no inferred tick')
    ck((x.bank.flags,x.bank.enabled)==((1,1) if policy=='retain' else (0,0)) and x.m.sample_count==x.n.samples==0,'reset registers/history')
    deny(x,lambda:x.auto_acknowledge(t));deny(x,lambda:x.checked_auto_acknowledge(t,o));deny(x,lambda:x.fetch(t))
    ck(verify(x.receipts[:len(prefix)])==prefix[-1].sha256,'audit prefix')
    end(x);C['reset_cases']+=1
# Terminal invalid vector and failed fetch after delayed ACK, without deadline
# rollback or inferred fault response.
for level,failure in itertools.product((1,6,7),('reserved','odd','route')):
    number=0x11 if failure=='reserved' else 0x3f
    x,old=make((TimerSpec('A',level,3,2),),(Response('A','device',number),),(Delay('A',1),),1,
               fault=number if failure=='route' else None,odd=number if failure=='odd' else None)
    prepare(x,old);t,o=enter(x,level,'A');respond(x,t,'pending',None,'A',o);advance(x,old,t)
    if failure=='reserved':
        tx=x.checked_auto_acknowledge(t,o)
        ck(tx.phase=='blocked' and tx.reason=='device_vector_out_of_scope' and tx.logical_iack==1 and
           x.timing_events[-1].kind=='ack' and x.state=='fault','reserved terminal')
    else:
        respond(x,t,'device',number,'A');advance(x,old,t)
        fetch(x,t,reason='odd_handler_out_of_scope' if failure=='odd' else 'vector_fetch_fault_unqualified')
    ck(x.state=='fault' and x.bank.flags==1,'fault retains flags');deny(x,x.tick);end(x);C['terminal_faults']+=1
# A second transaction starts a fresh absolute deadline even with unchanged
# clock and a previous lease. Old tickets cannot acknowledge it.
for level in (1,6,7):
    x,old=make((TimerSpec('A',level,2,2),TimerSpec('B',level,12,2)),
               (Response('A','avec'),Response('B','device',0x40)),(Delay('A',1),Delay('B',1)),1)
    prepare(x,old);t,o=enter(x,level,'B');advance(x,old,t);respond(x,t,'device',0x40,'B',o);fetch(x,t,0x3100)
    step(x);step(x);step(x);ck(x.bank.flags==1 and x.offer().level==level,'second source')
    u,p=enter(x,level,'A');check_entry(x,u,'A',1)
    deny(x,lambda:x.checked_auto_acknowledge(u,o));deny(x,lambda:x.auto_acknowledge(t))
    respond(x,u,'pending',None,'A',p);advance(x,old,u);respond(x,u,'avec',0x10+level,'A',p)
    fetch(x,u);step(x);step(x);step(x);ck(x.bank.flags==0,'second W1C')
    end(x);C['fresh_windows']+=1
# Eligibility arrives exactly at inclusive deadline vs first expired tick.
# Refresh is recorded before timeout but never extends the transaction budget.
for level,timeout in itertools.product((1,6,7),(0,1)):
    x,old=make((TimerSpec('A',level,2,2),TimerSpec('B',level,12,4)),
       (Response('A','pending'),Response('B','device',0x40)),(Delay('A',0),Delay('B',0)),timeout)
    prepare(x,old);t,o=enter(x,level,'A')
    respond(x,t,'pending',None,'A')
    advance(x,old,t,timeout==0)
    ck(x.ack_window.selected=='B' and x.ack_window.selected_at==4,'late boundary refresh')
    if timeout==1:
        deny(x,lambda:x.checked_auto_acknowledge(t,o))
        respond(x,t,'device',0x40,'B');fetch(x,t,0x3100)
    else:
        ck(x.timing_events[-2].kind=='refresh' and x.timing_events[-1].kind=='timeout' and
           x.timing_events[-2].tick==x.timing_events[-1].tick,'refresh then timeout ordering')
    end(x);C['arrival_boundary_cases']+=1
# Delayed IACK after the existing maskable LPSTOP wake policy.
for level in (1,6):
    x,old=make((TimerSpec('A',level,3,2),),(Response('A','avec'),),(Delay('A',1),),1,'LPSTOP')
    prepare(x,old,'LPSTOP');t,o=enter(x,level,'A');ck(x.cpu.suspended is None,'awake')
    respond(x,t,'pending',None,'A',o);advance(x,old,t);respond(x,t,'avec',0x10+level,'A',o)
    fetch(x,t);step(x);step(x);step(x);ck(x.cpu.pc==0x1006,'LPSTOP return')
    end(x);C['lpstop_wakes']+=1
# Invalid configuration and mutation boundary.
specs=(TimerSpec('A',1,3,2),);cfg=(Response('A','avec'),)
for ds,tm in (((),1),((Delay('B',1),),1),((Delay('A',-1),),1),((Delay('A',True),),1),
              ([Delay('A',1)],1),((Delay('A',1),),-1),((Delay('A',1),),True),((Delay('A',1),),1.0)):
    try:make(specs,cfg,ds,tm)
    except ValueError:ck(True,'invalid delay');C['config_denials']+=1
    else:raise AssertionError('invalid config admitted')
for field in ('timeout_ticks','ack_window','timing_events'):
    x,old=make(specs,cfg,(Delay('A',1),),1);prepare(x,old);t,o=enter(x,1,'A')
    if field=='timeout_ticks':x.timeout_ticks=9
    elif field=='ack_window':x.ack_window=replace(x.ack_window,deadline=99)
    else:x.timing_events=()
    try:x.auto_acknowledge(t)
    except (AdmissionError,RuntimeError):pass
    else:raise AssertionError('mutation admitted')
    ck(x.state in ('fault','audit_fault') and x.tx.logical_iack==0 and x.bank.tick_count==3,'tamper fail closed')
    C['tamper_cases']+=1;C['cases']+=1
print(json.dumps(dict(status='PASS',counts=dict(C),newISAForms=0,observedClt=None,physicalClt=None),sort_keys=True))

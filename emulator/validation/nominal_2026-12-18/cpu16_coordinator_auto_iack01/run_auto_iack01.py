"""Explicit timer-owned IACK native emulator matrix; no physical timing."""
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
from auto_iack import AutoIACK,Response
from audit import verify
ledger.DUR={'274C':2,'2777':12,'27F3':8,'75':2,'45':6,'4A':4}
C=Counter()
BASE=0x34000
class Routed(RoutedDataMixin,RawFrameCPU):pass
class VectorDevice(RegisterFixture):
    def __init__(self,data,fault):
        super().__init__(data);self.fault=fault
    def read(self,offset,width):
        if self.fault is not None and offset==self.fault*2:
            raise RouteError('fixture_vector_fault')
        return super().read(offset,width)
def ck(ok,msg):
    if not ok:raise AssertionError(msg)
    C['assertions']+=1
def make(specs,responses,mode='running',policy='clear',enable=None,odd=None,fault=None,vector_handlers=()):
    mask=(1<<len(specs))-1 if enable is None else enable
    halt={'running':'','WAI':'27f3','LPSTOP':'27f1','BGND':'37a6'}[mode]
    program=bytes.fromhex(f'75{mask:02x}4a01'+halt+'274c274c')
    handler=bytes.fromhex(f'75{mask:02x}4a022777')
    c=Routed(b'');c.mem[0x1000:0x1000+len(program)]=program
    c.mem[0x3000:0x3000+len(handler)]=handler;c.mem[0x2000:0x2002]=b'\x27\x4c'
    c.jump(0x1000);c.set20('X',BASE);c.set20('S',0x9000);c.set_ccr(0);c.bdm_enabled=True
    data=bytearray(b'\x30\x00'*256);data[:8]=bytes.fromhex('0000200092003456')
    for vector,address,code in vector_handlers:
        code=bytes.fromhex(code);c.mem[address:address+len(code)]=code
        data[2*vector:2*vector+2]=address.to_bytes(2,'big')
    if odd is not None:data[2*odd:2*odd+2]=b'\x30\x01'
    v=VectorDevice(data,fault);b=TimerBank(specs)
    one=frozenset({1});two=frozenset({2});none=frozenset()
    c.bind_data_bus(AddressMap((Region('vectors',0,512,Kind.MMIO,two,none,True),
        Region('stack',0x8ffe,0x9002,Kind.RAM,two,two,True),
        Region('timer',BASE,BASE+3,Kind.MMIO,one,one,False))),{'vectors':v,'timer':b})
    old=RegisterFixture([253])
    return AutoIACK(c,lambda s:LowLedger(c,s,decode,old,2),b,responses,policy),old
def step(x,expected=('step','completed')):
    old=(x.bank.tick_count,x.total);out=x.cycle()
    ck(out==expected,'cycle '+str((out,expected)))
    ck((x.bank.tick_count,x.total)==(old[0],old[1]+int(expected==('step','completed'))),'retirement/tick')
    C['cpu_cycles']+=1
def prepare(x,old,mode):
    step(x);step(x)
    if mode!='running':step(x);ck(x.cpu.suspended==mode,'suspend')
    for i in range(1,5):
        b=x.bank;before=(x.total,x.cpu.steps,x.cpu.pc,x.active.known,bytes(old.data),len(x.cpu.data_bus.trace),x.m.sample_count)
        ck(x.tick()==b.tick_count==i,'tick')
        ck(before[:-1]==(x.total,x.cpu.steps,x.cpu.pc,x.active.known,bytes(old.data),len(x.cpu.data_bus.trace)),'independent tick')
        ck(x.m.sample_count==x.n.samples==before[-1]+1,'sample count')
        C['ticks']+=1
def deny(x,fn):
    before=x._fingerprint()
    try:fn()
    except (ValueError,TypeError):pass
    else:raise AssertionError('unexpected admission')
    ck(x._fingerprint()==before,'denial mutated')
    r=x.receipts[-1].read();ck(r['error'] is not None and not r['trace'] and r['retired']==0,'denial receipt')
    C['denials']+=1
def enter(x,level,owner,outcome='owner'):
    old=(x.bank.snapshot(),x.total);o=x.offer()
    ck(o.level==level,'selected level')
    tag,t=x.cycle();ck(tag=='irq' and t.level==level,'entry')
    ck((x.bank.snapshot(),x.total)==old,'entry bank/retirement')
    offer=x.owner_offer(t);ck(offer.decision.owner==owner and offer.decision.outcome==outcome,'ownership')
    deny(x,x.tick);deny(x,lambda:x.fetch(t));deny(x,lambda:x.acknowledge(t,offer,owner,'avec'))
    C['irq_entries']+=1;return t
def auto(x,t,kind,number,phase,selected,origin,contention='owner'):
    old=(x.bank.snapshot(),x.total,x.cpu.steps,x.cpu.pc,x.cpu.sp,len(x.cpu.data_bus.trace),x.m,x.n)
    n=len(x.attempts);state=x.auto_acknowledge(t)
    ck(state.phase==phase and x.tx==state,'response phase')
    ck(old==(x.bank.snapshot(),x.total,x.cpu.steps,x.cpu.pc,x.cpu.sp,len(x.cpu.data_bus.trace),x.m,x.n),'no IACK side clock/dispatch/bus')
    ck(len(x.attempts)==n+1,'attempt increment');a=x.attempts[-1]
    ck((a.epoch,a.ticket_revision,a.level,a.selected,a.origin,a.kind,a.number,a.contention)==(t.epoch,t.revision,t.level,selected,origin,kind,number,contention),'automatic attempt identity')
    ck(a.phase==phase and a.logical_iack==int(kind!='pending'),'logical IACK count')
    receipt=x.receipts[-1].read()
    ck(receipt['operation']=='auto_respond' and receipt['after']['lastAutomaticAttempt']['kind']==kind and receipt['after']['automaticAttempts']==n+1,'audit automatic response')
    ck(receipt['retired']==0 and not receipt['trace'] and not receipt['dispatchRows'],'no inferred IO')
    if kind=='pending':
        ck(state.source is None and state.vector is None and state.address is None and state.logical_iack==0,'pending no completion')
        C['pending_attempts']+=1
    else:
        vector=number if kind=='device' else 0x10+t.level if kind=='avec' else 0x18
        ck((state.source,state.vector,state.address,state.logical_iack)==(kind,vector,2*vector,1),'vector projection')
        C['logical_iack']+=1
    C['automatic_attempts']+=1;return state
def fetch(x,t,expected='ready',reason=None,handler=0x3000):
    old=(x.bank.snapshot(),x.total,x.cpu.steps);address=x.tx.address
    tx=x.fetch(t);ck(tx.phase==expected and tx.logical_fetch==1 and tx.reason==reason,'fetch result')
    ck(old==(x.bank.snapshot(),x.total,x.cpu.steps),'fetch no retirement/tick')
    traces=x.receipts[-1].read()['trace']
    if reason=='vector_fetch_fault_unqualified':ck(traces==[] and x.state=='fault','route fault trace')
    else:
        ck(len(traces)==1 and traces[0]['address']==address and traces[0]['width']==2 and traces[0]['operation']=='read','exact vector fetch')
        ck(traces[0]['value']==(0x3001 if reason=='odd_handler_out_of_scope' else handler),'vector word')
    C['fetches']+=1
def finish(x):
    receipts=x.receipts
    ck(verify(receipts)==receipts[-1].sha256,'audit chain')
    ck(sum(r.read()['retired'] for r in receipts)==x.total,'retirement conservation')
    ck(sum(len(r.read()['trace']) for r in receipts)==len(x.cpu.data_bus.trace),'trace conservation')
    successes=[r.read() for r in receipts if r.read()['operation']=='auto_respond' and r.read()['error'] is None]
    ck(len(successes)==len(x.attempts),'attempt conservation')
    ck([r['after']['automaticAttempts'] for r in successes]==list(range(1,len(x.attempts)+1)),'attempt ordinal')
    C['cases']+=1
# Every level, CPU running/WAI, complete vector/AVEC/BERR/pending/blocked response.
for level,mode,(kind,number) in itertools.product(range(1,8),('running','WAI'),
        (('avec',None),('device',0x0f),('device',0x38),('device',0xff),
         ('device',0),('device',0x11),('device',0x37),('berr',None),('pending',None))):
    specs=(TimerSpec('A',level,3,3),)
    x,old=make(specs,(Response('A',kind,number),),mode);prepare(x,old,mode)
    t=enter(x,level,'A')
    deny(x,lambda:x.auto_acknowledge(replace(t))) # equal data, distinct ticket
    blocked=kind=='device' and number in (0,0x11,0x37)
    phase='await_iack' if kind=='pending' else 'blocked' if blocked else 'await_fetch'
    origin='A' if kind in ('device','avec') else None
    tx=auto(x,t,kind,number,phase,'A',origin)
    if kind=='pending':
        ck(x.state=='await_iack','pending state');auto(x,t,kind,number,phase,'A',origin)
        deny(x,lambda:x.cycle());deny(x,lambda:x.fetch(t));deny(x,x.tick)
    elif blocked:
        ck(x.state=='fault' and tx.reason=='device_vector_out_of_scope','reserved blocked')
        deny(x,lambda:x.auto_acknowledge(t));deny(x,lambda:x.fetch(t));C['blocked_vectors']+=1
    else:
        ck(x.state=='await_fetch','await fetch isolated');deny(x,lambda:x.auto_acknowledge(t));deny(x,x.tick)
        fetch(x,t);ck(x.cpu.pc==0x3000 and x.bank.flags==1,'ready preserves STATUS')
        deny(x,lambda:x.auto_acknowledge(t));deny(x,lambda:x.fetch(t))
        step(x);step(x);ck(x.bank.flags==0,'handler W1C')
        step(x);ck(x.cpu.pc==(0x1006 if mode=='WAI' else 0x1004),'handler RTI')
        C['handler_returns']+=1
    finish(x)
# Same-level priority, mixed CPU levels, disabled high-priority source.
for levels,iarbs,mask,owner,selected in (
    ((1,1),(2,12),3,'B',1),((6,6),(12,2),3,'A',6),((7,7),(2,12),3,'B',7),
    ((1,6),(15,1),3,'B',6),((7,6),(1,15),3,'A',7),
    ((6,6),(2,12),1,'A',6),((1,7),(15,1),1,'A',1)):
    specs=tuple(TimerSpec(n,l,a,3) for n,l,a in zip('AB',levels,iarbs))
    x,old=make(specs,(Response('A','avec'),Response('B','device',0x40)),enable=mask)
    prepare(x,old,'running');t=enter(x,selected,owner)
    kind,number=('avec',None) if owner=='A' else ('device',0x40)
    auto(x,t,kind,number,'await_fetch',owner,owner);fetch(x,t);finish(x);C['routing_cases']+=1
# Zero IARB produces spurious under existing contract; ambiguous contenders fail closed.
for level,iarbs in itertools.product((1,6,7),((0,), (0,0),(2,2),(0,3))):
    specs=tuple(TimerSpec(n,level,a,3) for n,a in zip('AB',iarbs))
    x,old=make(specs,tuple(Response(s.name,'device',0x40) for s in specs))
    prepare(x,old,'running')
    outcome='zero_no_contention' if not any(iarbs) else 'duplicate_positive_blocked' if iarbs==(2,2) else 'mixed_zero_blocked'
    t=enter(x,level,None,outcome)
    if not any(iarbs):
        auto(x,t,'berr',None,'await_fetch',None,None,outcome);fetch(x,t);C['zero_iarb']+=1
    else:
        deny(x,lambda:x.auto_acknowledge(t))
        ck(x.state=='await_iack' and x.tx.logical_iack==0 and not x.attempts,'no guessed owner')
        deny(x,lambda:x.fetch(t));C['ambiguous_iarb']+=1
    finish(x)
# Vector fetch faults and odd handlers, independently from automatic ACK.
for level,kind,failure in itertools.product((1,6,7),('avec','device','berr'),('odd','fault')):
    number=0x40 if kind=='device' else None
    vector=number if kind=='device' else 16+level if kind=='avec' else 0x18
    x,old=make((TimerSpec('A',level,3,3),),(Response('A',kind,number),),
        odd=vector if failure=='odd' else None,fault=vector if failure=='fault' else None)
    prepare(x,old,'running');t=enter(x,level,'A')
    auto(x,t,kind,number,'await_fetch','A','A' if kind!='berr' else None)
    fetch(x,t,'blocked','odd_handler_out_of_scope' if failure=='odd' else 'vector_fetch_fault_unqualified')
    ck(x.state=='fault' and x.bank.flags==1,'fault seals without clearing STATUS');finish(x);C['vector_faults']+=1
# RESET in pending or completed ACK phase, stale tickets cannot drive new epoch.
for level,policy,reset_kind,kind in itertools.product((1,7),('clear','retain'),('warm','por'),('pending','avec')):
    x,old=make((TimerSpec('A',level,3,3),),(Response('A',kind),),policy=policy)
    prepare(x,old,'running');t=enter(x,level,'A')
    auto(x,t,kind,None,'await_iack' if kind=='pending' else 'await_fetch','A',None if kind=='pending' else 'A')
    before=(x.bank.tick_count,x.bank.expirations,x.attempts,x.responses);prefix=x.receipts
    ck(x.reset(reset_kind).phase=='ready','reset')
    ck((x.bank.tick_count,x.bank.expirations,x.attempts,x.responses)==before,'reset monotonic history/config')
    ck((x.bank.flags,x.bank.enabled)==((1,1) if policy=='retain' else (0,0)),'reset register policy')
    deny(x,lambda:x.auto_acknowledge(t));deny(x,lambda:x.fetch(t))
    ck(x.m.sample_count==x.n.samples==0 and x.offer().level is None,'reset qualification')
    ck(verify(x.receipts[:len(prefix)])==prefix[-1].sha256,'reset prefix')
    finish(x);C['pending_resets']+=1
# Sleep policy retained: allowed LPSTOP, IRQ7 LPSTOP and all BGND deferred.
for mode,level in itertools.product(('LPSTOP','BGND'),(1,6,7)):
    x,old=make((TimerSpec('A',level,3,3),),(Response('A','avec'),),mode)
    prepare(x,old,mode)
    if mode=='BGND' or level==7:
        step(x,('wait',mode));ck(not x.attempts,'blocked wake has no IACK');C['blocked_wakes']+=1
    else:
        t=enter(x,level,'A');auto(x,t,'avec',None,'await_fetch','A','A');fetch(x,t)
        step(x);step(x);step(x);ck(x.cpu.pc==0x1006,'stop return');C['handler_returns']+=1
    finish(x)
# Two consecutive actual handler executions, distinct vectors and per-source W1C.
# Same-level owner handover requires no extra line sample. Mixed-level delivery
# must preserve the lower qualified request without an inferred timer tick.
for low,high in ((1,1),(6,6),(1,6),(2,5)):
    specs=(TimerSpec('A',low,2,3),TimerSpec('B',high,12,3))
    config=(Response('A','avec'),Response('B','device',0x40))
    x,old=make(specs,config,vector_handlers=((0x10+low,0x3000,'75014a022777'),
        (0x40,0x3100,'75024a022777')))
    prepare(x,old,'running');tick0=x.bank.tick_count;sample0=x.m.sample_count
    first=enter(x,high,'B')
    auto(x,first,'device',0x40,'await_fetch','B','B')
    fetch(x,first,handler=0x3100);ck(x.cpu.pc==0x3100,'B handler')
    step(x);step(x);ck(x.bank.flags==1,'B clears own flag only')
    ck(x.m.sample_count==sample0+int(high!=low),'exact line change sampling')
    step(x);ck(x.cpu.pc==0x1004 and x.offer().level==low,'A remains qualified')
    second=enter(x,low,'A');deny(x,lambda:x.auto_acknowledge(first))
    deny(x,lambda:x.fetch(first));ck(second is not first,'new ticket')
    auto(x,second,'avec',None,'await_fetch','A','A');fetch(x,second)
    step(x);step(x);step(x)
    ck(x.cpu.pc==0x1004 and x.bank.flags==0 and x.bank.tick_count==tick0,'second return, no inferred ticks')
    ck(len(x.attempts)==2 and len(x.ownership_history)==1,'sequential ownership archive')
    finish(x);C['multi_delivery_cases']+=1;C['handler_returns']+=2
# Constructor admission and tamper detection at a pending boundary.
for response in ((),(Response('B','avec'),),(Response('A','avec',1),),
    (Response('A','device',None),),(Response('A','device',256),),(Response('A','device',True),),
    (Response('A','invalid'),),(Response('A','pending',0),),[Response('A','avec')]):
    try:make((TimerSpec('A',1,3,3),),response)
    except ValueError:ck(True,'constructor rejected');C['config_denials']+=1
    else:raise AssertionError('invalid response config')
for corruption in ('responses','attempts'):
    x,old=make((TimerSpec('A',1,3,3),),(Response('A','avec'),));prepare(x,old,'running')
    t=enter(x,1,'A')
    if corruption=='responses':x.responses=(Response('A','berr'),)
    else:x.attempts=('invalid',)
    # Corrupt attempt summaries may fail audit preflight rather than integrity.
    try:x.auto_acknowledge(t)
    except (AdmissionError,RuntimeError):pass
    else:raise AssertionError('tampered state admitted')
    ck(x.state in ('fault','audit_fault') and x.tx.logical_iack==0,'fail closed')
    C['tamper_cases']+=1;C['cases']+=1
print(json.dumps(dict(status='PASS',counts=dict(C),newISAForms=0,observedClt=None,physicalClt=None),sort_keys=True))

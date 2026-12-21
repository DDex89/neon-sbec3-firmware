#!/usr/bin/env python3
"""CPU16RM level arbitration, serialized host contract, no CPU/IACK."""
from dataclasses import dataclass, replace
from itertools import product
from pathlib import Path
import argparse, hashlib, json, sys, types
import run_irq as source
import run_irq7_contract as nmi

ID='CPU16-G05-IRQ-ARBITRATION-CONTRACT-01-20261212'
PINS={'run_irq.py':'9c2162d0be9cae038bfa5ffcb527de9504090887d1032c98961bb3b3b6941da4',
      'run_requal.py':'7d03de20b52a0ede9086b1ec0c15dd04eab181ceeb2c1b8913bfd9a6e7254bbd',
      'run_irq7_contract.py':'26fc6eb770aa1ff30b317b43706c5cbb4e3f9b799155d39ee55d2a18e6721f11'}
def sha(b):return hashlib.sha256(b).hexdigest()
def require(ok,msg):
    if not ok:raise AssertionError(msg)
for name,h in PINS.items():
    require(sha((Path(__file__).resolve().parent/name).read_bytes())==h,('pin',name))
require(sha(source.IRQ_SOURCE.encode())==source.IRQ_SHA,'maskable contract pin')
mask=types.ModuleType('irq_recognition')
sys.modules[mask.__name__]=mask
exec(compile(source.IRQ_SOURCE,'irq_recognition.py','exec'),mask.__dict__)

@dataclass(frozen=True)
class Snapshot:
    epoch:str
    m:mask.RecognitionState
    n:nmi.State
    ccr:int
    known:int=0xffff
    mode:str='running'
    window:str='boundary'
    fault:bool=False
    lpstop_ip:int|None=None

def candidates(s):
    if (s.epoch!=s.m.epoch or s.epoch!=s.n.epoch or
        s.m.sample_count!=s.n.samples or s.m.completed!=s.n.retired or
        s.m.post_mask_delay!=s.n.delay):
        raise ValueError('incoherent recognition histories')
    md=mask.recognize(s.m,epoch=s.epoch,ccr=s.ccr,ccr_known=s.known,
                      mode=s.mode,window=s.window,fault_latched=s.fault,lpstop_ip=s.lpstop_ip)
    nd=nmi.decide(s.n,epoch=s.epoch,mode=s.mode,window=s.window,fault=s.fault)
    # Saved LPSTOP IP is a distinct domain; no combined admission until qualified.
    if s.mode=='LPSTOP':return (),('lpstop_unqualified',)
    if md.effective_ip!=s.n.ip:raise ValueError('incoherent IP history')
    common=tuple(b for b in md.blockers if b!='unknown_ip')
    if common!=tuple(nd['blockers']):raise ValueError('incoherent blockers')
    if common:return (),common
    # Unknown mask cannot affect level 7, but must suppress lower levels.
    levels=md.eligible+((7,) if nd['eligible'] else ())
    return levels,(() if levels or md.effective_ip is not None else ('unknown_ip',))

@dataclass(frozen=True)
class Offer:
    session:object
    boundary:int
    revision:int
    candidates:tuple
    level:int|None
    blockers:tuple

class Arbiter:
    """One commit per caller-established boundary, no actual IRQ acknowledgement."""
    def __init__(self,s):
        candidates(s)
        self._identity=object();self.snapshot=s;self.boundary=0;self.revision=0
        self.closed=False
    def offer(self):
        levels,blocks=candidates(self.snapshot)
        if self.closed:levels,blocks=(),('boundary_consumed',)
        return Offer(self._identity,self.boundary,self.revision,levels,max(levels,default=None),blocks)
    def refresh(self,s):
        candidates(s)
        if s.epoch!=self.snapshot.epoch or s.m.completed!=self.snapshot.m.completed:
            raise ValueError('refresh must stay in same epoch and retirement')
        if s.m.sample_count<self.snapshot.m.sample_count:raise ValueError('sample regression')
        if s.n.acknowledged!=self.snapshot.n.acknowledged:raise ValueError('external mock acceptance')
        self.snapshot=s;self.revision+=1
    def advance(self,s,*,boundary):
        candidates(s)
        if type(boundary) is not int or boundary!=self.boundary+1:
            raise ValueError('next boundary required')
        if s.epoch!=self.snapshot.epoch:raise ValueError('new epoch needs new session')
        if s.m.completed<=self.snapshot.m.completed:
            raise ValueError('new completed boundary required')
        if s.m.sample_count<self.snapshot.m.sample_count or s.n.acknowledged!=self.snapshot.n.acknowledged:
            raise ValueError('history regression or external acceptance')
        self.snapshot=s;self.boundary=boundary;self.revision+=1;self.closed=False
    def commit(self,offer):
        current=self.offer()
        if type(offer) is not Offer or current!=offer or current.level is None:
            raise ValueError('stale, empty or consumed offer')
        s=self.snapshot
        if current.level==7:
            s=replace(s,n=nmi.accept_mock(s.n,epoch=s.epoch,mode=s.mode,window=s.window,fault=s.fault))
        self.snapshot=s;self.closed=True;self.revision+=1
        return current.level

def sample(s,bits,irq7):
    return replace(s,m=mask.sample(s.m,epoch=s.epoch,index=s.m.sample_count,asserted=bits),
                   n=nmi.sample(s.n,epoch=s.epoch,index=s.n.samples,asserted=irq7))
def retire(s,mn,ip):
    return replace(s,ccr=0 if ip is None else ip<<5,known=0xff1f if ip is None else 0xffff,
        m=mask.retire(s.m,epoch=s.epoch,ordinal=s.m.completed+1,mnemonic=mn),
        n=nmi.retire(s.n,epoch=s.epoch,ordinal=s.n.retired+1,mnemonic=mn,ip_after=ip))
def ready(bits,ip,irq7,epoch='e1'):
    s=Snapshot(epoch,mask.begin_epoch(epoch),nmi.begin(epoch,ip),0 if ip is None else ip<<5,
               0xff1f if ip is None else 0xffff)
    for value in (False,irq7,irq7):s=sample(s,bits,value)
    return s

def qualify():
    counts={}
    def ck(ok,group,detail):
        require(ok,(group,detail));counts[group]=counts.get(group,0)+1
    def rejects(fn,group):
        try:fn()
        except ValueError:ck(True,group,'rejected')
        else:ck(False,group,'accepted')
    # All 64 masks x 8 IP levels x both states of a qualified IRQ7,
    # plus the same 128 cases with unknown IP.
    for raw,ip,seven in product(range(64),(*range(8),None),(False,True)):
        s=ready(raw*2,ip,seven);a=Arbiter(s);o=a.offer()
        expect=tuple(n for n in range(1,7) if ip is not None and n>ip and raw&(1<<(n-1)))+((7,) if seven else ())
        ck((o.candidates,o.level)==(expect,max(expect,default=None)),'priority_matrix',(raw,ip,seven))
        ck(a.offer()==o and a.snapshot==s,'read_only',(raw,ip,seven))
        if expect:
            ck(a.commit(o)==expect[-1] and a.snapshot.m==s.m and
               a.snapshot.n.acknowledged==int(seven),'commit',(raw,ip,seven))
            rejects(lambda:a.commit(o),'duplicate')
            ck(a.offer().level is None,'closed',(raw,ip,seven))
        else:rejects(lambda:a.commit(o),'empty')
    for mode,window,fault,delay in product(nmi.MODES,nmi.WINDOWS,(False,True),(False,True)):
        s=ready(0x7e,0,True)
        if delay:s=retire(s,'ORP',0)
        s=replace(s,mode=mode,window=window,fault=fault,lpstop_ip=0 if mode=='LPSTOP' else None)
        a=Arbiter(s);o=a.offer()
        allowed=mode in ('running','WAI') and window=='boundary' and not fault and not delay
        ck(o.level==(7 if allowed else None),'context_matrix',(mode,window,fault,delay))
        if not allowed:rejects(lambda:a.commit(o),'blocked_commit')
    # A higher request appearing before commit invalidates the old offer.
    a=Arbiter(ready(2,0,False));o=a.offer()
    a.refresh(sample(sample(a.snapshot,0x42,True),0x42,True))
    rejects(lambda:a.commit(o),'stale_offer')
    ck(a.offer().level==7,'new_highest',0)
    o=a.offer();a.commit(o)
    ck(a.snapshot.m.qualified==0x42 and not a.snapshot.n.pending,'losers_retained',0)
    a.refresh(sample(a.snapshot,0x42,True))
    rejects(lambda:a.commit(o),'duplicate_after_refresh')
    ck(a.offer().level is None,'refresh_stays_closed',0)
    rejects(lambda:a.advance(a.snapshot,boundary=1),'advance_without_retire')
    a.advance(retire(a.snapshot,'NOP',0),boundary=1)
    ck(a.offer().level==6,'next_boundary',0)
    a.commit(a.offer())
    # Held maskable level remains level-sensitive; not a permanent consume.
    a.advance(retire(a.snapshot,'NOP',0),boundary=2)
    ck(a.offer().level==6,'held_maskable',0)
    # Release before commit invalidates earlier offer.
    o=a.offer();a.refresh(sample(a.snapshot,0,False))
    rejects(lambda:a.commit(o),'withdrawn_offer')
    ck(a.offer().level is None,'withdrawn_level',0)
    s=ready(0x7e,7,True);a=Arbiter(s);o=a.offer()
    b=Arbiter(s);rejects(lambda:b.commit(o),'foreign_offer')
    rejects(lambda:a.refresh(ready(0x7e,7,True,'e2')),'stale_epoch')
    rejects(lambda:Arbiter(replace(s,n=replace(s.n,epoch='e2'))),'incoherent_epoch')
    rejects(lambda:Arbiter(replace(s,n=replace(s.n,samples=2))),'incoherent_sample')
    rejects(lambda:Arbiter(replace(s,n=replace(s.n,ip=0))),'incoherent_ip')
    rejects(lambda:Arbiter(replace(s,n=replace(s.n,retired=1))),'incoherent_retire')
    rejects(lambda:Arbiter(replace(retire(s,'ORP',7),n=replace(retire(s,'ORP',7).n,delay=False))),'incoherent_delay')
    a.commit(o);a.advance(retire(a.snapshot,'RTI',0),boundary=1)
    ck(a.offer().level==7,'held_irq7_ip_drop',0)
    # LPSTOP left unresolved even with eligible lower candidates.
    s=replace(ready(0x7e,0,False),mode='LPSTOP',lpstop_ip=0)
    ck(Arbiter(s).offer().blockers==('lpstop_unqualified',),'lpstop_conservative',0)
    return counts

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    a.report.mkdir(parents=True,exist_ok=True)
    require(not (a.report/'unit.json').exists(),'refuse overwrite')
    counts=qualify()
    result=dict(id=ID,status='CONTRACT_UNIT_PASS',counts=counts,assertions=sum(counts.values()),
        runnerSha256=sha(Path(__file__).read_bytes()),pins=PINS,maskableSourceSha256=source.IRQ_SHA,python=sys.version,
        newCPUExecutions=0,newISAForms=0,nominalClt=None,observedClt=None,physicalClt=None,
        irqEntryCount=0,hardwareWakeCount=0,
        limits=['serialized host boundary','trusted caller history','no same-level IARB or vectors','LPSTOP excluded','CPU16RM IRQ7 profile only'])
    (a.report/'unit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(ID,'PASS',json.dumps(counts,sort_keys=True),'assertions',result['assertions'])

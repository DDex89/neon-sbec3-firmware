#!/usr/bin/env python3
"""Group 05: offline, explicitly normalized IRQ7 LPSTOP host seam only."""
from dataclasses import replace
from collections import Counter
from itertools import product
from pathlib import Path
import hashlib,json
import run_arbitration as arb
import run_entry as entry
from run_lpstop_cpu import Fixture
from cpu16sim import CPU,Halt
from cpu16frames import RawFrameCPU

ID='CPU16-G05-IRQ7-LPSTOP-HOST01-20261213'
ROOT=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
for line in (ROOT/'SOURCE_SHA256SUMS.txt').read_text().splitlines():
    h,n=line.split();assert sha((ROOT/n).read_bytes())==h,n
# Each sample is an externally supplied normalized observation, not a CPU clock.
HIST={
 'fresh':((),(0,1,1),0),
 'cross_boundary':((0,1),(1,),0),
 'unknown_baseline':((),(1,1,1),0),
 'short':((),(0,1),0),
 'withdrawn':((),(0,1,1,0),0),
 'reasserted':((),(0,1,1,0,1,1),0),
 'mixed':((),(0,1,1),126),
}

def decision(s,c):
    # This is a conservative fixture policy, not an implementation of SIM.
    if (s.mode!='LPSTOP' or c.suspended!='LPSTOP' or s.lpstop_ip!=c._lpstop_ip
        or s.lpstop_ip!=(c.ccr()>>5)&7 or s.n.ip!=s.lpstop_ip or s.known!=65535
        or s.window!='boundary' or s.fault or s.m.post_mask_delay or s.n.delay):
        return 'context_deferred'
    if not (s.n.pending and s.n.qualified):
        return 'no_irq7_token'  # no lower-level dispatch attempted by this fixture
    if s.lpstop_ip==7:return 'ip7_reference_deferred'
    return 'admitted'

class Seam(Fixture):
    def __init__(self,c):
        super().__init__(c)
        self.a=arb.Arbiter(arb.Snapshot('irq7-lpstop',arb.mask.begin_epoch('irq7-lpstop'),arb.nmi.begin('irq7-lpstop',(c.ccr()>>5)&7),c.ccr()))
    def sample(self,bits,seven):self.a.refresh(arb.sample(self.a.snapshot,bits,bool(seven)))
    def enter(self):
        super().enter();s=self.a.snapshot
        self.a.advance(replace(arb.retire(s,'LPSTOP',(self.c.ccr()>>5)&7),ccr=self.c.ccr(),mode='LPSTOP',lpstop_ip=self.c._lpstop_ip),boundary=1)
    def offer7(self):return (self.a.offer(),decision(self.a.snapshot,self.c))
    def wake7(self,o):
        if self.phase!='waiting' or o!=self.offer7() or o[1]!='admitted':raise ValueError('IRQ7 host admission')
        # Explicit post-wake projection of already qualified request. The original
        # combined LPSTOP gate remains closed; no actual SIM or clock is modeled.
        s=self.a.snapshot
        self.accepted=arb.nmi.accept_mock(s.n,epoch=s.epoch,mode='running')
        self.c.suspended=None;self.c._lpstop_ip=None;self.t.start(7);self.phase='iack'
    def reject7(self,o):
        before=(self.state(),self.a.snapshot,self.a.offer())
        try:self.wake7(o)
        except ValueError:pass
        else:raise AssertionError('unexpected wake')
        assert before==(self.state(),self.a.snapshot,self.a.offer())

def run():
    rows=[];counts=Counter()
    def ck(ok,k):
        if not ok:raise AssertionError(k)
        counts[k]+=1
    for cls in (CPU,RawFrameCPU):
        class Traced(cls):
            def __init__(self):super().__init__(b'');self.trace=[]
            def ww(self,a,v):super().ww(a,v);self.trace.append(['write',a&0xfffff,v&65535])
            def rw(self,a):
                v=super().rw(a);self.trace.append(['read',a&0xfffff,v]);return v
        for ip,name in product(range(8),HIST):
            pre,post,bits=HIST[name];c=Traced();p=0x2000;sp=0x90000;h=0x3070;ccr=0x1100|(ip<<5)
            c.jump(p);c.set_ccr(ccr);c.set20('S',sp);c.d=0x1234;c.e=0xabcd
            c.mem[p:p+4]=bytes.fromhex('27f1274c');c.mem[h:h+4]=bytes.fromhex('274c2777');c.mem[46:48]=h.to_bytes(2,'big')
            initial=sha(c.mem);x=Seam(c);observations=[];stale=0
            for v in pre:
                x.sample(bits,v);ck(not x.a.snapshot.n.pending,'not_qualified_before_stop')
            x.enter();ck((c.suspended,c._lpstop_ip,c.steps,entry.pc(c),entry.sp(c),sha(c.mem),c.trace)==('LPSTOP',ip,1,p+2,sp,initial,[]),'stop')
            def observe(v):
                s=x.a.snapshot;o=x.offer7();ck(o[0].blockers==('lpstop_unqualified',),'original_gate')
                ck(s.n.ip==ip and s.m.completed==s.n.retired==1,'coherence')
                ck(c.steps==1 and not c.trace and sha(c.mem)==initial,'no_early_frame')
                observations.append([v,s.n.qualified,s.n.pending,s.m.qualified,o[1]])
                return o
            o=observe(None)
            for v in post:
                previous=o;x.sample(bits,v);o=observe(v);x.reject7(previous);stale+=1;counts['stale_rejection']+=1
            if o[1]=='admitted':
                x.wake7(o);ck(x.accepted.acknowledged==1 and not x.accepted.pending,'consume_once');x.reject7(o);counts['duplicate_rejection']+=1
                frame=[['write',sp,p+8],['write',sp-2,ccr]]
                ck(c.trace==frame and c.ccr()==0x11e0 and entry.sp(c)==sp-4 and c.steps==1,'frame')
                before=x.state();x.ack('pending');ck(x.state()==before,'pending');x.ack('avec');ck(c.trace==frame,'logical_ack');x.fetch()
                ck(c.trace==frame+[['read',46,h]] and entry.pc(c)==h,'vector')
                # External release after logical acknowledge is a separate normalized input.
                released=arb.nmi.sample(x.accepted,epoch=x.accepted.epoch,index=x.accepted.samples,asserted=False)
                ck(not released.pending and not released.qualified,'release')
                x.step('NOP');x.step('RTI');ck((entry.pc(c),entry.sp(c),c.ccr(),c.steps)==(p+2,sp,ccr,3),'RTI')
                x.step('NOP');ck(c.steps==4 and entry.pc(c)==p+4 and c.trace==frame+[['read',46,h],['read',sp-2,ccr],['read',sp,p+8]],'resume');out='returned'
            else:
                x.reject7(o);counts['blocked_rejection']+=1;x.reject(lambda:c.step(p+2),'still_stopped',Halt)
                ck(c.steps==1 and c.suspended=='LPSTOP' and c._lpstop_ip==ip and not c.trace and sha(c.mem)==initial,'held');out=o[1]
            rows.append(dict(cpu=cls.__name__,ip=ip,history=name,observations=observations,stale=stale,outcome=out,steps=c.steps,pc=entry.pc(c),sp=entry.sp(c),ccr=c.ccr(),saved=c._lpstop_ip,trace=c.trace,memory=sha(c.mem)))
    pairs={}
    for r in rows:
        key=(r['ip'],r['history']);v={k:v for k,v in r.items() if k!='cpu'}
        if key in pairs:ck(pairs[key]==v,'pair')
        else:pairs[key]=v
    ck(len(rows)==112 and len(pairs)==56,'domain')
    return dict(id=ID,status='SCOPED_HOST_NATIVE_PASS',firmware=entry.REV,assertions=sum(counts.values()),checks=dict(counts),cases=rows,pairs=len(pairs),outcomes=dict(Counter(r['outcome'] for r in rows)),steps=sum(r['steps'] for r in rows),newISAForms=0,physicalWakeCount=0)
if __name__=='__main__':
    d=run();Path('irq7.json').write_text(json.dumps(d,separators=(',',':'))+'\n');print({k:v for k,v in d.items() if k!='cases'})

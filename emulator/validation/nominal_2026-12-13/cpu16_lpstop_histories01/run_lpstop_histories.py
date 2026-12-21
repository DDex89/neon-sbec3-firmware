#!/usr/bin/env python3
"""Offline synthetic LPSTOP sample histories; no hardware or firmware deployment."""
from collections import Counter
from dataclasses import replace
from itertools import product
from pathlib import Path
import hashlib,json
import run_arbitration as arb
import run_entry as entry
import run_lpstop as lp
from run_lpstop_cpu import Fixture
from cpu16sim import CPU,Halt
from cpu16frames import RawFrameCPU

ID='CPU16-G05-LPSTOP-HISTORIES-01-20261213'
HIST={
 'stable_low':([2,2],[]),
 'cross_boundary':([64],[64]),
 'mixed_overlap':([66,6],[68,68]),
 'withdrawn':([64,64],[0,0]),
 'downgrade':([66,66],[2]),
 'upgrade':([2,2],[66,66]),
 'alternating':([84,42],[84,42]),
 'mid_switch':([24,24],[40,40]),
}
def sha(b):return hashlib.sha256(b).hexdigest()
ROOT=Path(__file__).resolve().parent
for line in (ROOT/'SOURCE_SHA256SUMS.txt').read_text().splitlines():
    h,n=line.split();assert sha((ROOT/n).read_bytes())==h,n

def run():
    rows=[];checks=Counter()
    def ck(ok,key):
        if not ok:raise AssertionError(key)
        checks[key]+=1
    for cls in (CPU,RawFrameCPU):
        class Traced(cls):
            def __init__(self):super().__init__(b'');self.trace=[]
            def ww(self,a,v):super().ww(a,v);self.trace.append(['write',a&0xfffff,v&0xffff])
            def rw(self,a):
                v=super().rw(a);self.trace.append(['read',a&0xfffff,v]);return v
        for mn,ip,name in product(('ANDP','ORP','TAP','TDP'),range(8),HIST):
            pre,post=HIST[name];old={'ANDP':7,'ORP':0,'TAP':ip,'TDP':7}[mn]
            c=Traced();p=0x2000;sp=0x90000;target=0x1100|(ip<<5)
            c.jump(p);c.set_ccr(0x1100|(old<<5));c.set20('S',sp);c.d=0x1234;c.e=0xabcd
            if mn=='ANDP':code=bytes.fromhex('373a')+(0xff1f|(ip<<5)).to_bytes(2,'big')
            elif mn=='ORP':code=bytes.fromhex('373b')+(ip<<5).to_bytes(2,'big')
            elif mn=='TAP':c.a=target>>8;code=bytes.fromhex('37fd')
            else:c.d=target;code=bytes.fromhex('372d')
            nextpc=p+len(code)+2;c.mem[p:nextpc+2]=code+bytes.fromhex('27f1274c')
            for n in range(1,7):
                h=0x3000+16*n;c.mem[h:h+4]=bytes.fromhex('274c2777');c.mem[2*(16+n):2*(16+n)+2]=h.to_bytes(2,'big')
            initial=sha(c.mem);a=arb.Arbiter(arb.Snapshot('history',arb.mask.begin_epoch('history'),arb.nmi.begin('history',old),c.ccr()))
            c.step(p);ck(c.ins.mn==mn and c.ccr()==target and c.steps==1,'mask_write')
            a.advance(replace(arb.retire(a.snapshot,mn,ip),ccr=c.ccr()),boundary=1)
            last=0;qual=0;observed=[]
            for bits in pre:
                qual=last&bits;last=bits;a.refresh(arb.sample(a.snapshot,bits,False));o=a.offer()
                ck(a.snapshot.m.qualified==qual and a.snapshot.m.last_asserted==last,'pre_samples')
                ck(o.level is None and o.blockers==('post_mask_delay',),'delay_block')
                observed.append(['pre',bits,qual,None])
            x=Fixture(c);x.enter();ck(c.steps==2 and entry.pc(c)==nextpc and c._lpstop_ip==ip,'stop')
            a.advance(replace(arb.retire(a.snapshot,'LPSTOP',ip),ccr=c.ccr(),mode='LPSTOP',lpstop_ip=c._lpstop_ip),boundary=2)
            ck(not a.snapshot.m.post_mask_delay and not a.snapshot.n.delay and a.snapshot.m.completed==a.snapshot.n.retired==2,'delay_consumed')
            stale=0
            def offer(bits,phase):
                q=arb.mask.recognize(a.snapshot.m,epoch='history',ccr=c.ccr(),ccr_known=65535,mode='LPSTOP',window='boundary',fault_latched=False,lpstop_ip=c._lpstop_ip)
                eligible=tuple(n for n in range(1,7) if n>ip and qual&(1<<n))
                level=max(eligible,default=None)
                ck(q.qualified==qual and q.effective_ip==ip and q.eligible==eligible and not q.blockers,'recognition')
                ck(a.offer().blockers==('lpstop_unqualified',),'combined_gate')
                x.update(q.qualified);o=x.offer()
                ck(o[2]==(('wake_admitted',level) if level else ('remain_stopped',None)),'decision')
                ck(c.steps==2 and c.suspended=='LPSTOP' and not c.trace and entry.sp(c)==sp and sha(c.mem)==initial,'no_early_frame')
                observed.append([phase,bits,qual,level]);return o
            o=offer(None,'entry')
            for bits in post:
                previous=o;qual=last&bits;last=bits;a.refresh(arb.sample(a.snapshot,bits,False));o=offer(bits,'post')
                x.reject(lambda:x.wake(previous),'stale_offer');stale+=1
                ck(c.steps==2 and not c.trace,'stale_rejected')
            level=observed[-1][3];trace=[]
            if level is None:
                x.reject(lambda:x.wake(o),'no_eligible');x.reject(lambda:c.step(nextpc),'held',Halt)
                ck(c.steps==2 and c.suspended=='LPSTOP' and c._lpstop_ip==ip and sha(c.mem)==initial and not c.trace,'held');out='held'
            else:
                x.wake(o);trace=[['write',sp,nextpc+6],['write',sp-2,target]]
                ck(c.trace==trace and entry.sp(c)==sp-4 and c.steps==2 and c.suspended is None,'frame')
                x.reject(lambda:x.wake(o),'duplicate');before=x.state();x.ack('pending');ck(x.state()==before,'pending');x.ack('avec');ck(c.trace==trace,'logical_ack')
                x.fetch();h=0x3000+16*level;trace.append(['read',2*(16+level),h]);ck(c.trace==trace and entry.pc(c)==h,'vector')
                x.step('NOP');x.step('RTI');trace.extend([['read',sp-2,target],['read',sp,nextpc+6]])
                ck((entry.pc(c),entry.sp(c),c.ccr(),c.steps)==(nextpc,sp,target,4),'return')
                x.step('NOP');ck(c.steps==5 and entry.pc(c)==nextpc+2 and c.trace==trace,'resume');out='returned'
            rows.append(dict(cpu=cls.__name__,mn=mn,ip=ip,history=name,observations=observed,stale=stale,outcome=out,steps=c.steps,pc=entry.pc(c),sp=entry.sp(c),ccr=c.ccr(),saved=c._lpstop_ip,trace=c.trace,memory=sha(c.mem),events=len(x.events)))
    pairs={}
    for r in rows:
        k=(r['mn'],r['ip'],r['history']);v={k:v for k,v in r.items() if k!='cpu'}
        if k in pairs:ck(pairs[k]==v,'pair')
        else:pairs[k]=v
    ck(len(rows)==512 and len(pairs)==256,'domain')
    return dict(id=ID,status='PASS',firmware=entry.REV,runnerSha256=sha(Path(__file__).read_bytes()),checks=dict(checks),assertions=sum(checks.values()),pairs=len(pairs),outcomes=dict(Counter(r['outcome'] for r in rows)),steps=sum(r['steps'] for r in rows),stale=sum(r['stale'] for r in rows),events=sum(r['events'] for r in rows),cases=rows,newISAForms=0,physicalWakeCount=0)
if __name__=='__main__':
    d=run();Path('history.json').write_text(json.dumps(d,separators=(',',':'))+'\n');print(ID,{k:v for k,v in d.items() if k not in ('cases','checks')})

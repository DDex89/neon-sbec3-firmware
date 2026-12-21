#!/usr/bin/env python3
"""Synthetic offline CCR write -> LPSTOP -> logical wake/return composition."""
from collections import Counter
from dataclasses import replace
from itertools import product
from pathlib import Path
import hashlib,json,sys
import run_arbitration as arb
import run_entry as entry
import run_lpstop as lp
from run_lpstop_cpu import Fixture
from cpu16sim import CPU,Halt
from cpu16frames import RawFrameCPU

ID='CPU16-G05-ANDP-ORP-TAP-LPSTOP-01-20261213'
def sha(b):return hashlib.sha256(b).hexdigest()
ROOT=Path(__file__).resolve().parent
for line in (ROOT/'SOURCE_SHA256SUMS.txt').read_text().splitlines():
    h,n=line.split();assert sha((ROOT/n).read_bytes())==h,n

def run():
    rows=[];counts=Counter();checks=Counter()
    def ck(ok,key):
        if not ok:raise AssertionError(key)
        checks[key]+=1
    for cls in (CPU,RawFrameCPU):
        class Traced(cls):
            def __init__(self):super().__init__(b'');self.trace=[]
            def ww(self,a,v):super().ww(a,v);self.trace.append(['write',a&0xfffff,v&0xffff])
            def rw(self,a):
                v=super().rw(a);self.trace.append(['read',a&0xfffff,v]);return v
        for mn,old,new,s0,s1 in product(('ANDP','ORP','TAP'),range(8),range(8),range(2),range(2)):
            if mn=='ANDP' and ((old&new)!=new or s1>s0):continue
            if mn=='ORP' and ((old|new)!=new or s1<s0):continue
            if mn=='TAP' and old!=new:continue
            c=Traced();p=0x2000;sp=0x90000;h=0x3000
            initial=0x1100|(old<<5)|(s0<<15);target=0x1100|(new<<5)|(s1<<15)
            c.jump(p);c.set_ccr(initial);c.set20('S',sp);c.d=0x1234;c.e=0xabcd
            if mn=='ANDP':code=bytes.fromhex('373a')+(0x7f1f|(new<<5)|(s1<<15)).to_bytes(2,'big')
            elif mn=='ORP':code=bytes.fromhex('373b')+((new<<5)|(s1<<15)).to_bytes(2,'big')
            else:c.a=target>>8;code=bytes.fromhex('37fd')
            nextpc=p+len(code)+2
            c.mem[p:nextpc+2]=code+bytes.fromhex('27f1274c');c.mem[h:h+4]=bytes.fromhex('274c2777')
            for l in range(1,7):c.mem[2*(16+l):2*(16+l)+2]=h.to_bytes(2,'big')
            before=sha(c.mem);a=arb.Arbiter(arb.Snapshot('mask',arb.mask.begin_epoch('mask'),arb.nmi.begin('mask',old),c.ccr()))
            c.step(p);ccr=c.ccr();ck(c.ins.mn==mn and c.steps==1 and ccr==target,'mask_instruction')
            a.advance(replace(arb.retire(a.snapshot,mn,new),ccr=ccr),boundary=1)
            for _ in range(2):a.refresh(arb.sample(a.snapshot,0x7e,False))
            o=a.offer();ck(o.level is None and 'post_mask_delay' in o.blockers and a.snapshot.m.qualified==0x7e,'delay_offer')
            ck(a.snapshot.m.post_mask_delay and a.snapshot.n.delay,'delay_histories')
            x=Fixture(c);x.enter();ck(c.steps==2 and entry.pc(c)==nextpc,'stop_instruction')
            ck(c._lpstop_ip==(None if s1 else new) and (c.suspended=='LPSTOP')==not_s(s1),'saved_ip')
            ck(sha(c.mem)==before and not c.trace and entry.sp(c)==sp,'no_early_frame')
            a.advance(replace(arb.retire(a.snapshot,'LPSTOP',new),ccr=c.ccr(),mode='running' if s1 else 'LPSTOP',lpstop_ip=c._lpstop_ip),boundary=2)
            ck(not a.snapshot.m.post_mask_delay and not a.snapshot.n.delay and a.snapshot.m.completed==a.snapshot.n.retired==2,'delay_consumed')
            q=arb.mask.recognize(a.snapshot.m,epoch='mask',ccr=c.ccr(),ccr_known=65535,mode=a.snapshot.mode,window='boundary',fault_latched=False,lpstop_ip=c._lpstop_ip)
            eligible=tuple(i for i in range(1,7) if i>new)
            ck(q.eligible==eligible and q.effective_ip==new,'eligibility')
            saved=c._lpstop_ip;decision=lp.decide(x.stop,q.qualified,live_ccr=c.ccr())
            if s1:
                ck(decision==('not_stopped',None) and a.offer().level==(6 if eligible else None),'inhibited')
                x.reject(lambda:x.wake(None),'inhibited');x.step('NOP');outcome='inhibited'
                ck(c.steps==3 and entry.pc(c)==nextpc+2 and not c.trace and sha(c.mem)==before,'inhibited_resume')
            else:
                ck(a.offer().blockers==('lpstop_unqualified',),'combined_gate')
                x.update(q.qualified);offer=x.offer();ck(offer[2]==decision,'handoff')
                if eligible:
                    ck(decision==('wake_admitted',6),'admission');x.wake(offer)
                    trace=[['write',sp,(nextpc+6)&0xffff],['write',sp-2,target]]
                    ck(c.trace==trace and c.steps==2 and entry.sp(c)==sp-4,'frame')
                    x.reject(lambda:x.wake(offer),'duplicate_wake');before_ack=x.state();x.ack('pending');ck(x.state()==before_ack,'pending');x.ack('avec');ck(c.trace==trace,'ack_no_bus')
                    x.fetch();trace.append(['read',44,h]);ck(entry.pc(c)==h and c.trace==trace,'vector')
                    x.step('NOP');x.step('RTI');trace.extend([['read',sp-2,target],['read',sp,(nextpc+6)&0xffff]])
                    ck((entry.pc(c),entry.sp(c),c.ccr(),c.steps)==(nextpc,sp,target,4),'rti')
                    x.step('NOP');ck(c.steps==5 and entry.pc(c)==nextpc+2 and c.trace==trace,'resume');outcome='returned'
                else:
                    ck(decision==('remain_stopped',None),'masked');x.reject(lambda:x.wake(offer),'masked_wake');x.reject(lambda:c.step(nextpc),'core_stopped',Halt)
                    ck(c.steps==2 and not c.trace and sha(c.mem)==before and c.suspended=='LPSTOP','held');outcome='masked'
            rows.append([cls.__name__,mn,old,new,s0,s1,ccr,saved,list(eligible),list(decision),outcome,c.steps,entry.pc(c),entry.sp(c),c.ccr(),c.trace,sha(c.mem),len(x.events)])
            counts[outcome]+=1
    pairs={}
    for r in rows:
        key=tuple(r[1:6]);v=r[6:]
        if key in pairs:ck(pairs[key]==v,'pair')
        else:pairs[key]=v
    ck(len(rows)==388 and len(pairs)==194,'domain')
    return {'id':ID,'status':'PASS','firmwareRevision':entry.REV,'runnerSha256':sha(Path(__file__).read_bytes()),'checks':dict(checks),'assertions':sum(checks.values()),'counts':dict(counts),'instructions':sum(r[11] for r in rows),'pairs':len(pairs),'fields':['cpu','mnemonic','oldIP','newIP','oldS','newS','maskCCR','savedIP','eligible','decision','outcome','steps','finalPC','finalSP','finalCCR','trace','memorySha256','fixtureEvents'],'cases':rows,'newISAForms':0,'physicalWakeCount':0}
def not_s(s):return s==0
if __name__=='__main__':
    r=run();Path('native.json').write_text(json.dumps(r,separators=(',',':'))+'\n');print(ID,r['status'],r['counts'],'cases',len(r['cases']),'steps',r['instructions'],'checks',r['assertions'],'pairs',r['pairs'])

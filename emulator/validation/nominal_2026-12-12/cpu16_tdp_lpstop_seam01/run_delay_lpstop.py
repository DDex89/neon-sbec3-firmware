#!/usr/bin/env python3
"""Directed TDP -> LPSTOP composition, not wake entry or clock timing."""
from dataclasses import asdict, replace
from itertools import product
from collections import Counter
from pathlib import Path
import argparse, hashlib, json
import run_arbitration as arb
import run_entry as entry
import run_lpstop as lp
from cpu16sim import CPU
from cpu16frames import RawFrameCPU

ID='CPU16-G05-TDP-LPSTOP-SEAM-01-20261212'
def sha(b): return hashlib.sha256(b).hexdigest()
root=Path(__file__).resolve().parent
for name,pin in entry.PINS.items():
    b=(root/name).read_bytes()
    assert (entry.blob(b),sha(b))==pin,name
assert sha((root/'run_arbitration.py').read_bytes())=='9e54115fca085fbd0663528c9df742258bc8344f7d4c1b35d09eae6ab9a68338'
assert sha((root/'run_lpstop.py').read_bytes())=='67da68d19cdbcbf51093df24428bfef92fc942f469afcfd990521cfa1d123f5b'

def qualify():
    rows=[];counts=Counter();checks=Counter()
    def ck(ok,key):
        if not ok:raise AssertionError(key)
        checks[key]+=1
    for cls in (CPU,RawFrameCPU):
        for old,new,inhibit in product(range(8),range(8),range(2)):
            c=cls(b'');c.jump(0x2000);c.set_ccr(0x1100|(old<<5));c.set20('S',0x90000)
            c.d=0x1100|(new<<5)|(inhibit<<15)
            c.mem[0x2000:0x2004]=bytes.fromhex('372d27f1')
            before=sha(c.mem);s=arb.Snapshot('delay',arb.mask.begin_epoch('delay'),arb.nmi.begin('delay',old),c.ccr())
            a=arb.Arbiter(s)
            c.step(0x2000);ck(c.ins.mn=='TDP' and c.steps==1 and ((c.ccr()>>5)&7)==new,'tdp')
            a.advance(replace(arb.retire(a.snapshot,'TDP',new),ccr=c.ccr()),boundary=1)
            for _ in range(2):a.refresh(arb.sample(a.snapshot,0x7e,False))
            offer=a.offer();ck(offer.level is None and 'post_mask_delay' in offer.blockers and a.snapshot.m.qualified==0x7e,'delayed_offer')
            ck(a.snapshot.m.post_mask_delay and a.snapshot.n.delay,'delay_coherence')
            state0=asdict(a.snapshot)
            c.step(0x2002);ck(c.ins.mn=='LPSTOP' and c.steps==2 and entry.pc(c)==0x2004,'lpstop')
            stopped=c.suspended=='LPSTOP';ck(stopped==(not inhibit) and c._lpstop_ip==(new if stopped else None),'saved_ip')
            a.advance(replace(arb.retire(a.snapshot,'LPSTOP',new),ccr=c.ccr(),mode='LPSTOP' if stopped else 'running',lpstop_ip=c._lpstop_ip),boundary=2)
            ck(not a.snapshot.m.post_mask_delay and not a.snapshot.n.delay and a.snapshot.m.completed==a.snapshot.n.retired==2,'delay_consumed')
            q=arb.mask.recognize(a.snapshot.m,epoch='delay',ccr=c.ccr(),ccr_known=65535,mode=a.snapshot.mode,window='boundary',fault_latched=False,lpstop_ip=c._lpstop_ip)
            expected=tuple(range(new+1,7)) if new<6 else ()
            ck(q.eligible==expected and q.effective_ip==new,'mask_oracle')
            d=lp.decide(lp.enter(c.ccr()),q.qualified,live_ccr=c.ccr())
            if stopped:
                ck(d==(('wake_admitted',6) if expected else ('remain_stopped',None)),'stop_admission')
                ck(a.offer().level is None and a.offer().blockers==('lpstop_unqualified',),'combined_gate')
                outcome=d[0]
            else:
                ck(d==('not_stopped',None),'inhibited_admission')
                ck(a.offer().level==(6 if expected else None),'running_gate')
                outcome='inhibited'
            ck(sha(c.mem)==before and not c.writes and entry.sp(c)==0x90000,'no_frame')
            rows.append(dict(cpu=cls.__name__,old=old,new=new,inhibit=inhibit,after_tdp=state0,after_lpstop=asdict(a.snapshot),decision=d,outcome=outcome))
            counts[outcome]+=1
    pairs={}
    for r in rows:
        key=(r['old'],r['new'],r['inhibit']);v={k:x for k,x in r.items() if k!='cpu'}
        if key in pairs:ck(pairs[key]==v,'pair')
        else:pairs[key]=v
    ck(len(rows)==256 and len(pairs)==128,'matrix')
    ck(counts=={'wake_admitted':96,'remain_stopped':32,'inhibited':128},'outcomes')
    return dict(id=ID,status='SEAM_PASS',counts=dict(counts),checks=dict(checks),assertions=sum(checks.values()),cases=rows,newISAForms=0,physicalWakeCount=0)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--report',type=Path,required=True);a=p.parse_args();r=qualify()
    r['runnerSha256']=sha(Path(__file__).read_bytes());r['firmwareRevision']=entry.REV
    a.report.write_text(json.dumps(r,indent=2)+'\n');print(ID,r['status'],r['counts'],r['assertions'])

#!/usr/bin/env python3
"""Independent report oracle; no emulator or runner import."""
import hashlib,json
from collections import Counter
from itertools import product
from pathlib import Path
r=json.loads(Path('irq7.json').read_text());counts=Counter();rows=r['cases'];keys=set();pairs={}
# Independent tabulation of observations at stop entry and after each sample.
# Each tuple is (last input, qualified, pending, qualified lower bits).
expected={
 'fresh':[(None,False,False,0),(0,False,False,0),(1,False,False,0),(1,True,True,0)],
 'cross_boundary':[(None,False,False,0),(1,True,True,0)],
 'unknown_baseline':[(None,False,False,0),(1,False,False,0),(1,True,False,0),(1,True,False,0)],
 'short':[(None,False,False,0),(0,False,False,0),(1,False,False,0)],
 'withdrawn':[(None,False,False,0),(0,False,False,0),(1,False,False,0),(1,True,True,0),(0,False,False,0)],
 'reasserted':[(None,False,False,0),(0,False,False,0),(1,False,False,0),(1,True,True,0),(0,False,False,0),(1,False,False,0),(1,True,True,0)],
 'mixed':[(None,False,False,0),(0,False,False,0),(1,False,False,126),(1,True,True,126)],
}
def ck(ok,k):
    if not ok:raise AssertionError(k)
    counts[k]+=1
for x in rows:
    ip=x['ip'];name=x['history'];k=(x['cpu'],ip,name)
    ck(k not in keys,'unique');keys.add(k)
    observations=[list(v)+['admitted' if v[2] and ip<7 else 'ip7_reference_deferred' if v[2] else 'no_irq7_token'] for v in expected[name]]
    ck(x['observations']==observations,'sample_oracle')
    ck(x['stale']==len(observations)-1,'stale_count')
    allowed=expected[name][-1][2] and ip<7
    outcome='returned' if allowed else 'ip7_reference_deferred' if expected[name][-1][2] else 'no_irq7_token'
    ck(x['outcome']==outcome,'outcome')
    ccr=0x1100+32*ip
    mem=bytearray(1048576);mem[0x2000:0x2004]=bytes.fromhex('27f1274c');mem[0x3070:0x3074]=bytes.fromhex('274c2777');mem[46:48]=bytes.fromhex('3070')
    if allowed:
        mem[0x8fffe:0x90002]=ccr.to_bytes(2,'big')+bytes.fromhex('2008')
        trace=[['write',0x90000,0x2008],['write',0x8fffe,ccr],['read',46,0x3070],['read',0x8fffe,ccr],['read',0x90000,0x2008]]
    else:trace=[]
    ck(x['trace']==trace,'trace');ck(x['memory']==hashlib.sha256(mem).hexdigest(),'memory')
    ck((x['pc'],x['sp'],x['ccr'],x['steps'],x['saved'])==(0x2004 if allowed else 0x2002,0x90000,ccr,4 if allowed else 1,None if allowed else ip),'final_state')
    pk=(ip,name);v={k:v for k,v in x.items() if k!='cpu'}
    if pk in pairs:ck(pairs[pk]==v,'pair')
    else:pairs[pk]=v
ck(keys==set(product(('CPU','RawFrameCPU'),range(8),expected)),'domain')
ck(r['outcomes']==dict(Counter(x['outcome'] for x in rows))=={'returned':56,'no_irq7_token':48,'ip7_reference_deferred':8},'aggregate_outcomes')
ck(r['steps']==sum(x['steps'] for x in rows)==280,'aggregate_steps')
ck(r['pairs']==len(pairs)==56,'aggregate_pairs')
ck(r['checks']['stale_rejection']==sum(x['stale'] for x in rows)==352,'aggregate_stale')
ck(r['checks']['consume_once']==r['checks']['frame']==r['checks']['vector']==56,'aggregate_wake')
ck(r['newISAForms']==r['physicalWakeCount']==0,'scope')
result=dict(status='DOCUMENTARY_PASS',assertions=sum(counts.values()),checks=dict(counts),cases=len(rows),pairs=len(pairs),nativeSha256=hashlib.sha256(Path('irq7.json').read_bytes()).hexdigest())
Path('irq7_review.json').write_text(json.dumps(result,indent=2)+'\n');print(result)

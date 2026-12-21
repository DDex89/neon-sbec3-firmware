#!/usr/bin/env python3
"""Independent offline review of compact observations; no core or runner import."""
from pathlib import Path
from itertools import product
from collections import Counter
import json,hashlib
r=json.loads(Path('history.json').read_text());checks=Counter();keys=set();pairs={};counts=Counter()
# Explicit expected successive intersections, independently tabulated.
H={
 'stable_low':([(2,0),(2,2)],[]),
 'cross_boundary':([(64,0)],[(64,64)]),
 'mixed_overlap':([(66,0),(6,2)],[(68,4),(68,68)]),
 'withdrawn':([(64,0),(64,64)],[(0,0),(0,0)]),
 'downgrade':([(66,0),(66,66)],[(2,2)]),
 'upgrade':([(2,0),(2,2)],[(66,2),(66,66)]),
 'alternating':([(84,0),(42,0)],[(84,0),(42,0)]),
 'mid_switch':([(24,0),(24,24)],[(40,8),(40,40)]),
}
def ck(ok,key):
    if not ok:raise AssertionError(key)
    checks[key]+=1
def priority(q,ip):
    return next((n for n in range(6,ip,-1) if q//(2**n)%2),None)
for row in r['cases']:
    cpu,m,ip,name=(row[k] for k in ('cpu','mn','ip','history'))
    key=(cpu,m,ip,name);ck(key not in keys,'unique');keys.add(key)
    pre,post=H[name];q=pre[-1][1]
    obs=[['pre',b,q0,None] for b,q0 in pre]+[['entry',None,q,priority(q,ip)]]+[['post',b,q0,priority(q0,ip)] for b,q0 in post]
    ck(row['observations']==obs,'sample_history')
    level=obs[-1][-1];returned=level is not None;want='returned' if returned else 'held';counts[want]+=1
    ck(row['outcome']==want and row['saved']==(None if returned else ip),'outcome')
    ck(row['stale']==len(post),'stale_count')
    code={'ANDP':b'\x37\x3a'+(0xff1f+32*ip).to_bytes(2,'big'),'ORP':b'\x37\x3b'+(32*ip).to_bytes(2,'big'),'TAP':b'\x37\xfd','TDP':b'\x37\x2d'}[m]
    nxt=8194+len(code);ccr=4352+32*ip
    ck((row['steps'],row['pc'],row['sp'],row['ccr'],row['events'])==(5 if returned else 2,nxt+2 if returned else nxt,589824,ccr,(11 if returned else 5)+3*len(post)),'final')
    mem=bytearray(1048576);mem[8192:nxt+2]=code+b'\x27\xf1\x27\x4c'
    for n in range(1,7):
        addr=12288+16*n;mem[addr:addr+4]=b'\x27\x4c\x27\x77';mem[32+2*n:34+2*n]=addr.to_bytes(2,'big')
    trace=[]
    if returned:
        mem[589824:589826]=(nxt+6).to_bytes(2,'big');mem[589822:589824]=ccr.to_bytes(2,'big')
        trace=[['write',589824,nxt+6],['write',589822,ccr],['read',32+2*level,12288+16*level],['read',589822,ccr],['read',589824,nxt+6]]
    ck(row['trace']==trace,'trace');ck(hashlib.sha256(mem).hexdigest()==row['memory'],'memory')
    k=key[1:];v={a:b for a,b in row.items() if a!='cpu'}
    if k in pairs:ck(pairs[k]==v,'pair')
    else:pairs[k]=v
ck(keys==set(product(('CPU','RawFrameCPU'),('ANDP','ORP','TAP','TDP'),range(8),H)),'domain')
ck(r['outcomes']==dict(counts),'outcome_total');ck(r['pairs']==len(pairs),'pair_total')
for k in ('steps','events','stale'):ck(r[k]==sum(x[k] for x in r['cases']),k+'_total')
ck(r['assertions']==sum(r['checks'].values()),'assertion_total')
result=dict(status='PASS',cases=len(keys),pairs=len(pairs),checks=dict(checks),assertions=sum(checks.values()),outcomes=dict(counts))
Path('history_review.json').write_text(json.dumps(result,indent=2)+'\n');print(result)

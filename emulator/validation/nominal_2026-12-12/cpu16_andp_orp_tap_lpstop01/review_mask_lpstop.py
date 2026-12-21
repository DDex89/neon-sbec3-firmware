#!/usr/bin/env python3
"""Independent serialized observation review, no core or runner import."""
from pathlib import Path
from itertools import product
from collections import Counter
import json,hashlib
r=json.loads(Path('native.json').read_text());checks=Counter();keys=set();pairs={};totals=Counter()
def ck(ok,key):
    if not ok:raise AssertionError(key)
    checks[key]+=1
for row in r['cases']:
    cpu,m,o,n,s,t,ccr,saved,eligible,decision,outcome,steps,pc,sp,final,trace,digest,events=row
    ck(cpu in ('CPU','RawFrameCPU') and m in ('ANDP','ORP','TAP'),'labels')
    key=(cpu,m,o,n,s,t);ck(key not in keys,'unique');keys.add(key)
    target=0x1100+32*n+32768*t
    ck(ccr==target and final==target,'ccr')
    ck(saved==(None if t else n) and eligible==list(range(n+1,7)),'saved_eligibility')
    want='inhibited' if t else 'returned' if n<6 else 'masked'
    ck(outcome==want,'outcome');totals[want]+=1
    ck(decision==({'inhibited':['not_stopped',None],'returned':['wake_admitted',6],'masked':['remain_stopped',None]}[want]),'decision')
    if m=='ANDP':code=bytes.fromhex('373a')+(0x7f1f+32*n+32768*t).to_bytes(2,'big')
    elif m=='ORP':code=bytes.fromhex('373b')+(32*n+32768*t).to_bytes(2,'big')
    else:code=bytes.fromhex('37fd')
    nxt=0x2000+len(code)+2
    ck((steps,pc,sp,events)==({'inhibited':(3,nxt+2,0x90000,3),'returned':(5,nxt+2,0x90000,11),'masked':(2,nxt,0x90000,5)}[want]),'final_state')
    mem=bytearray(1<<20);mem[0x2000:nxt+2]=code+bytes.fromhex('27f1274c');mem[0x3000:0x3004]=bytes.fromhex('274c2777')
    for i in range(34,46,2):mem[i:i+2]=bytes.fromhex('3000')
    exp=[]
    if want=='returned':
        mem[0x90000:0x90002]=(nxt+6).to_bytes(2,'big');mem[0x8fffe:0x90000]=target.to_bytes(2,'big')
        exp=[['write',0x90000,nxt+6],['write',0x8fffe,target],['read',44,0x3000],['read',0x8fffe,target],['read',0x90000,nxt+6]]
    ck(trace==exp,'trace');ck(hashlib.sha256(mem).hexdigest()==digest,'memory')
    k=tuple(row[1:6]);v=row[6:]
    if k in pairs:ck(pairs[k]==v,'pair')
    else:pairs[k]=v
expected=set()
for cpu,m,o,n,s,t in product(('CPU','RawFrameCPU'),('ANDP','ORP','TAP'),range(8),range(8),range(2),range(2)):
    a=32*o+32768*s;b=32*n+32768*t
    if (m=='ANDP' and a&b==b) or (m=='ORP' and a|b==b) or (m=='TAP' and o==n):expected.add((cpu,m,o,n,s,t))
ck(keys==expected,'domain');ck(dict(totals)==r['counts'],'totals');ck(sum(x[11] for x in r['cases'])==r['instructions'],'steps')
ck(len(pairs)==r['pairs'],'pair_count');ck(sum(r['checks'].values())==r['assertions'],'runner_check_total')
out={'status':'PASS','checks':dict(checks),'assertions':sum(checks.values()),'cases':len(keys),'pairs':len(pairs),'counts':dict(totals)}
Path('review.json').write_text(json.dumps(out,indent=2)+'\n');print(out)

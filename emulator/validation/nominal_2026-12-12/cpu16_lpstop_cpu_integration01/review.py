import json,hashlib
from collections import Counter
from pathlib import Path
r=json.loads(Path('report/native.json').read_text()); checks=Counter();counts=Counter();pairs={}
def ck(ok,key):
    if not ok:raise AssertionError(key)
    checks[key]+=1
for row in r['cases']:
    ip,case=row['ip'],row['case'];initial=row['initial'];prev=initial;mem=bytearray(1<<20)
    mem[0x1fffe:0x20002]=bytes.fromhex('27f1274c');mem[0x3000:0x3004]=bytes.fromhex('274c2777')
    for l in range(1,7):mem[2*(16+l):2*(16+l)+2]=bytes.fromhex('3000')
    ck(hashlib.sha256(mem).hexdigest()==initial['memory'],'initial memory')
    rd=set();wr=set();steps=0;trace=[];rev=0
    for e in row['events']:
        n=e['event'];counts[n]+=1;s=e['state'];c=s['cpu'];steps+=n in ('lpstop','step')
        ck(c['steps']==steps,'retirement');ck(c['registers']==initial['cpu']['registers'],'registers')
        ck(c['trace'][:len(trace)]==trace,'trace prefix')
        for op,a,v in c['trace'][len(trace):]:
            if op=='write':mem[a:a+2]=v.to_bytes(2,'big');wr.update((a,a+1))
            elif op=='read':ck(int.from_bytes(mem[a:a+2],'big')==v,'read word');rd.update((a,a+1))
            else:raise AssertionError(op)
        trace=c['trace'];ck(hashlib.sha256(mem).hexdigest()==s['memory'],'memory');ck(c['reads']==sorted(rd) and c['writes']==sorted(wr),'footprint')
        rev+=n=='request';ck(s['revision']==rev,'request revision')
        if n=='reject':ck(s==prev,'rejection')
        if n=='offer':
            bits,seven=s['request'];eligible=[l for l in range(1,7) if bits&(1<<l) and l>ip];decision=['irq7_deferred',None] if seven else ['wake_admitted',max(eligible)] if eligible else ['remain_stopped',None]
            ck(e['decision']==decision,'offer oracle');ck(s==prev,'offer read only')
        if n=='lpstop':ck(c['pc']==0x20000 and c['sp']==0x90000 and not trace and s['saved_ip']==(None if case=='inhibited' else ip),'stop entry')
        if n=='wake':ck(e['level']>ip and c['suspended'] is None and s['saved_ip'] is None and c['sp']==0x8fffc and c['steps']==1,'wake entry')
        if n=='ack':ck(c['trace']==prev['cpu']['trace'] and c['pc']==prev['cpu']['pc'],'ack no bus read')
        if n=='fetch':ck(c['pc']==0x3000 and c['transaction']['handler']==0x3000 and c['transaction']['address']==2*(16+c['transaction']['level']),'fetch')
        prev=s
    ck(row['final']==prev,'final snapshot');expected='inhibited' if case=='inhibited' else 'irq7_deferred' if case=='irq7' else 'withdrawn' if case=='withdrawn' else 'returned' if (6 if case=='multiple' else int(case[-1]))>ip else 'masked'
    ck(row['outcome']==expected,'outcome oracle');c=prev['cpu'];ck(c['steps']==(4 if expected=='returned' else 2 if expected=='inhibited' else 1),'final retirement');ck(c['pc']==(0x20002 if expected in ('returned','inhibited') else 0x20000) and c['sp']==0x90000 and c['ccr']==((initial['cpu']['ccr']&0xfff0)|2),'final context')
    key=(ip,case);v={k:x for k,x in row.items() if k!='cpu'}
    if key in pairs:ck(pairs[key]==v,'cross core')
    else:pairs[key]=v
ck(len(pairs)==80,'pair cardinality');ck(len(r['cases'])==160,'case count');ck(all(r['totals'][k]==v for k,v in counts.items()),'event recount');ck(sum(counts.values())==r['totals']['events'],'event total')
print('DOCUMENTARY PASS',sum(checks.values()),dict(checks));Path('report/review.json').write_text(json.dumps({'status':'PASS','checks':dict(checks),'assertions':sum(checks.values())},indent=2)+'\n')

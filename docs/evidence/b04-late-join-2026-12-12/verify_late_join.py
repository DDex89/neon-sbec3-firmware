"""Independent reconciliation of recorded trajectory keys, stage counts and digests; no CPU execution."""
from pathlib import Path
from collections import Counter
from hashlib import sha256
from itertools import product
import json,sys,re
lines=Path(sys.argv[1]).read_text().splitlines()
rows=[x.split() for x in lines if x.startswith('PASS ')]
assert len(rows)==1024 and all(len(x)==19 for x in rows)
keys=[tuple(x[1:6]) for x in rows]
assert len(set(keys))==len(keys) and set(keys)==set(product(('AI','AJ','F','G'),('00','55','AA','FF'),('4AB5','4AB6'),('00','08','10','18'),map(str,range(8))))
stages=('temp_steps','aux_steps','e3_steps','tps_steps','event_steps','deadtime_steps')
ends={'AI':'0DA90','AJ':'0DA90','F':'0DA96','G':'0DAC4'}
total=Counter()
for n in ends:
    rr=[x for x in rows if x[1]==n]
    report=next(x for x in lines if x.startswith('ROM TOTAL '+n+' '));body,digest=report.rsplit(' ',1);stats=json.loads(body.split(' ',3)[3])
    assert sha256(''.join(' '.join(x)+'\n' for x in rr).encode()).hexdigest()==digest
    assert all(x[12]==ends[n] and all(re.fullmatch('[0-9a-f]{64}',h) for h in x[13:]) for x in rr)
    assert all((int(x[8])==0)==(x[3]=='4AB5') and (x[14]==x[15] if x[3]=='4AB5' else True) for x in rr)
    assert all(all(int(x[i])>0 for i in (6,7,9,10,11)) for x in rr)
    count=Counter({k:sum(int(x[i]) for x in rr) for i,k in enumerate(stages,6)})
    count.update(cases=len(rr),steps=sum(count.values()),call_gate=sum(x[3]=='4AB6' for x in rr),skip=sum(x[3]=='4AB5' for x in rr),checkpoints=6*len(rr),joins=sum(4+(x[3]=='4AB6') for x in rr))
    assert all(stats[k]==v for k,v in count.items()),(n,stats,count)
    total.update(count);print(n,json.dumps(count,sort_keys=True))
reported=json.loads(next(x[6:] for x in lines if x.startswith('TOTAL ')))
assert all(reported[k]==v for k,v in total.items()) and lines[-1]=='EXIT=0'
print('PASS unique keys, row digests, endpoints, skip invariance, stage sums',json.dumps(total,sort_keys=True))

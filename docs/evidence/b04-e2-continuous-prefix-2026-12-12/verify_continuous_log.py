"""Reconcile recorded continuous-prefix log; does not execute ROM."""
from pathlib import Path
from collections import Counter
import json,re,sys
rows=set(); totals={}; by=Counter(); sums=Counter(); stage=[0]*6; all_hash=set(); exit_seen=False
for line in Path(sys.argv[1]).read_text().splitlines():
    if line.startswith('PASS '):
        x=line.split(); n=x[1]; key=tuple(x[1:5]); assert key not in rows; rows.add(key); by[n]+=1
        assert x[5]=='steps' and x[7]=='total' and x[9]=='polls' and x[13]=='state',x
        st=list(map(int,x[6].split(','))); assert len(st)==6 and sum(st)==int(x[8]); stage=[a+b for a,b in zip(stage,st)]
        h=x[14].split(','); assert len(h)==6 and all(re.fullmatch('[0-9a-f]{64}',i) for i in h)
        all_hash.update(h); sums.update(steps=int(x[8]),adc_polls=int(x[10]),qspi_polls=int(x[11])+int(x[12]),cases=1,joins=5,checkpoints=6)
    elif line.startswith('ROM TOTAL '):
        n,s=line[10:].split(' ',1); totals[n]=json.loads(s)
    elif line.startswith('TOTAL '): total=json.loads(line[6:])
    elif line=='EXIT=0': exit_seen=True
assert exit_seen and dict(sums)==total and len(rows)==256 and set(by.values())=={64}
assert set(by)==set(totals)=={'05032017AA','05269833AI','05269834AJ','05293190AC'}
for k,v in sums.items(): assert sum(t[k] for t in totals.values())==v
print(json.dumps({'status':'PASS','counts':dict(sums),'stage_steps':stage,'per_rom':totals,'distinct_state_hashes':len(all_hash)},indent=2,sort_keys=True))

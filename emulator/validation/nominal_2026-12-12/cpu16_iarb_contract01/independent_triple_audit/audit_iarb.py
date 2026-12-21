#!/usr/bin/env python3
"""Independent exhaustive three-module check of the published IARB selector."""
import hashlib, json, sys
from itertools import product, permutations
from collections import Counter
from pathlib import Path
import canonical as c

PIN='d3dbf081d2ab610efcbc4339840bf4909c83520f5a7f5c49c5cd59842ab72379'
assert hashlib.sha256(Path(c.__file__).read_bytes()).hexdigest()==PIN
counts=Counter(); outcomes=Counter()
for level in range(1,8):
    for values in product(range(16),repeat=3):
        positive=[v for v in values if v!=0]
        distinct=len(set(positive))==len(positive)
        if not positive: expected=('zero_no_contention',None)
        elif not distinct: expected=('duplicate_positive_blocked',None)
        elif len(positive)<3: expected=('mixed_zero_blocked',None)
        else: expected=('owner','ABC'[values.index(max(values))])
        modules=tuple(c.Module(n,level,v,True) for n,v in zip('ABC',values))
        outcomes[expected[0]]+=1
        for order in permutations(modules):
            actual=c.select(level,order)
            assert (actual.outcome,actual.owner,actual.contenders)==(*expected,('A','B','C'))
            counts['three_module_permutations']+=1
        assert tuple(m.iarb for m in modules)==values
        counts['input_preserved']+=1
        # Withdraw one contender; the two remaining determine precedence.
        for i in range(3):
            remaining=[(n,v) for j,(n,v) in enumerate(zip('ABC',values)) if j!=i]
            (a,x),(b,y)=remaining
            if x==y: exp=('zero_no_contention' if x==0 else 'duplicate_positive_blocked',None)
            elif min(x,y)==0: exp=('mixed_zero_blocked',None)
            else: exp=('owner',a if x>y else b)
            withdrawn=tuple(c.Module(n,level,v,j!=i) for j,(n,v) in enumerate(zip('ABC',values)))
            actual=c.select(level,withdrawn)
            assert (actual.outcome,actual.owner,actual.contenders)==(*exp,(a,b))
            counts['withdraw_one']+=1
r=dict(status='PASS',canonicalSha256=PIN,canonicalBlob='22146c7a712029274a898165a07ce9c97cd00443',
       auditSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
       tripleCases=sum(outcomes.values()),outcomes=dict(outcomes),checks=dict(counts),
       assertions=sum(counts.values()),python=sys.version,newISAForms=0,newCPUExecutions=0)
Path(sys.argv[1]).write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,sort_keys=True))

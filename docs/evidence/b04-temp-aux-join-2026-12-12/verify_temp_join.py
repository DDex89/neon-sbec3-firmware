from pathlib import Path
from collections import Counter
from hashlib import sha256
import sys
p=Path(sys.argv[1]); lines=p.read_text().splitlines(); rows=[x.split() for x in lines if x.startswith('PASS ')]
assert len({tuple(x[1:6]) for x in rows})==len(rows)==1024
assert all(len(x)==11 and len(x[9])==64 and len(x[10])==64 for x in rows)
counts=Counter(x[1] for x in rows); assert counts==dict.fromkeys(['AI','AJ','F','G'],256)
for n in counts:
    rr=[x for x in rows if x[1]==n]; h=sha256(''.join(' '.join(x)+'\n' for x in rr).encode()).hexdigest(); assert h==next(x.split()[-1] for x in lines if x.startswith('ROM TOTAL '+n+' '))
    assert sum(x[3]=='4AB6' for x in rr)==128
    assert all(int(x[8],16)==(0xd96e if x[3]=='4AB6' else 0xd972)+(0x3e if n=='G' else 0) for x in rr)
a,b=(sum(int(x[i]) for x in rows) for i in (6,7));assert (a,b)==(145152,87552)
assert lines[-1]=='EXIT=0'
print('PASS',len(rows),dict(counts),'stage instructions',a,b,'total',a+b)

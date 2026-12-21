import json,sys,zipfile
from run_group03_obd_mode02 import EXPECTED,require,catalogue
with zipfile.ZipFile(sys.argv[1]) as z:
    require(z.testzip() is None,'crc')
    results=json.loads(z.read('gap20.json'))
require(set(results)==set(EXPECTED),'profiles')
for pn,r in results.items():
    require(catalogue()[pn]['sha256']==r['sha256'],'identity')
    rows=r['rows']
    expected={(s,g,-1,0) for s in range(1,7) for g in range(17)}|{(0,0,p,m) for p in range(7) for m in (2,4,8,14)}
    for t in rows:
        s,g,p,m=[t[k] for k in ('split','gap','pos','error')]
        expected.remove((s,g,p,m))
        require(t['recovery'] and t['reply']==([72,107,64,66,2,0,0,0,55] if s and g<=12 else []),'reply')
        require(t['states']==[13 if i==13 else 14 for i in range(1,g+1)],'timer')
        if m:require(t['counts']==[i+1-int(i>=p) for i in range(7)],'discard')
    require(not expected,'matrix')
    print(pn,'PASS',len(rows))

#!/usr/bin/env python3
"""Independent inert audit of actual counter byte writes and TCC phase snapshots."""
import json,sys,hashlib
from pathlib import Path
p=Path(sys.argv[1]);raw=p.read_bytes();x=json.loads(raw)
def req(v,m):
    if not v:raise ValueError(m)
req(x['status']=='NATIVE_TCC_STARTUP_COUNTER_RESET_SCOPED_PASS' and x['source_commit']=='ad00ed9cdadcbedd02a4c4e3d37b2f8486296159','identity')
req(x['source_pins']['tools/cpu16sim.py']=='fc1b15e450d526cf81a9bdaf00ff4718e1f61e0f' and x['source_pins']['tools/crank_cam_fixture.py']=='0606c72040bd8cf16b8ea544c07c9cc3f644eca7','pins')
req(x['rom_sha256']=='aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38','ROM')
w=x['writes'];c=x['calls'];value=0;j=0;resets=[]
for i,r in enumerate(w):
    req(r['before']==value,'write continuity')
    if r['pc']==0xe680:
        req(r['address']==0xf810c and r['value']==((value+1)&255),'natural increment')
    else:
        req(r['pc'] in (0x508a,0x5130) and r['value']==0,'clear writer')
        if r['address']==0xf810b:
            req(i+1<len(w) and w[i+1]['pc']==r['pc'] and w[i+1]['clock']==r['clock'] and w[i+1]['address']==0xf810c,'two-byte clear')
            resets.append(dict(pc=hex(r['pc']),clock=r['clock'],before=value))
        else:req(i>0 and w[i-1]['address']==0xf810b,'low clear companion')
    value=(value&255)|(r['value']<<8) if r['address']==0xf810b else (value&0xff00)|r['value']
    req(value==r['after'],'byte application')
req(len(resets)==2,'reset count')
value=0
for r in c:
    while j<len(w) and w[j]['clock']<=r['clock']:
        value=w[j]['after'];j+=1
    req(value==r['counter'],'TCC sampled phase')
a=[r for r in c if r['pc']==0x1675c];jumps=[]
for q,r in zip(a,a[1:]):
    if (r['counter']-q['counter'])&255!=1:
        relevant=[v for v in resets if q['clock']<v['clock']<r['clock']]
        req(len(relevant)==1,'unattributed phase jump')
        jumps.append(dict(before=q['counter'],after=r['counter'],writer=relevant[0]))
req(len(jumps)==2,'jump count')
print(json.dumps(dict(status='INDEPENDENT_TCC_STARTUP_COUNTER_RESET_PASS',input_sha256=hashlib.sha256(raw).hexdigest(),writes=len(w),TCC_observations=len(c),control_entries=len(a),reset_pairs=len(resets),jumps=jumps,physical='DEFERRED',additive_global_coverage=0),indent=2))

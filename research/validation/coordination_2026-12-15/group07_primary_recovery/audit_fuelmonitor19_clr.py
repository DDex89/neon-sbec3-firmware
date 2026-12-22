#!/usr/bin/env python3
"""Independent archive-only FuelSenderMonitor threshold and low report audit."""
import argparse,hashlib,json,zipfile
from pathlib import Path
def require(x,m):
    if not x:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def audit(path):
    with zipfile.ZipFile(path) as z:
        require(z.testzip() is None and len(z.namelist())==len(set(z.namelist())),'CRC/member names')
        files={n:z.read(n) for n in z.namelist()}
    manifest=dict((n,h) for h,n in (l.split(maxsplit=1) for l in files.pop('SHA256SUMS.txt').decode().splitlines()))
    require(set(files)==set(manifest) and all(sha(files[n])==h for n,h in manifest.items()),'member hashes')
    s=json.loads(files['summary.json']);o=json.loads(files['observations.json']);require(o['summary']==s and s['runner_sha256']==manifest['runner.py'],'summary/runner')
    require(s['source_pins']['tools/cpu16sim.py']=='fc1b15e450d526cf81a9bdaf00ff4718e1f61e0f' and s['source_pins']['tools/crank_cam_fixture.py']=='0606c72040bd8cf16b8ea544c07c9cc3f644eca7','corrected dependency pins')
    require(s['source_pin']=='ad00ed9cdadcbedd02a4c4e3d37b2f8486296159' and s['rom_sha256']=='aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38','identity')
    b=o['bounds'];e=o['events'];w=s['counter_writes']
    require(len(b)==s['completed_passes'],'pass count')
    require(all(r['index']==i and r['counter_hi']==min(255,(i+1)//256) and r['counter_lo']==(i+1)%256 for i,r in enumerate(b)),'counter cadence')
    require(all(x['pc']==0xe6ac and x['lo']==0 and x['new']==x['old']+1 and x['index']==x['new']*256-1 for x in w),'counter writer')
    gates=[r for r in e if r['pc']==0x18be6]
    for r in gates:
        a=r['before']['counter_hi'];require(r['a']==a and r['next_pc']==(0x18d1c if a<12 else 0x18bea),'threshold')
    low=[r for r in e if r['pc']==0x18c58];high=[r for r in e if r['pc']==0x18c4c]
    for r in low+high:
        v=r['before'];require(v['counter_hi']>=12 and 202<=v['battery']<242,'monitor admission')
        if r['pc']==0x18c58:require(v['filtered']<5 and r['iy']==0x3ad7,'low report row')
        else:require(v['filtered']>=230 and r['iy']==0x3ae1,'high report row')
    admitted=[r for r in gates if r['before']['counter_hi']>=12];rejected=[r for r in gates if r['before']['counter_hi']<12]
    if s['status'].startswith('NATIVE_'):
        require(not s['cam_errors'] and not s['div_overflows'] and o['error'] is None,'native status')
        require(len(admitted)==s['admitted'] and len(rejected)==s['rejected'] and len(low)==s['low_report_calls'],'summary counts')
        require(admitted and rejected,'threshold both directions')
    return dict(status='INDEPENDENT_FUELMONITOR19_ARCHIVE_PASS',native_status=s['status'],archive_sha256=sha(Path(path).read_bytes()),manifest=manifest,passes=len(b),counter_writes=len(w),admitted=len(admitted),rejected=len(rejected),first_admitted_pass=admitted[0]['index'] if admitted else None,low_report_calls=len(low),high_report_calls=len(high),first_low_pass=low[0]['index'] if low else None,physical='DEFERRED',additive_global_coverage=0)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive');a=p.parse_args();print(json.dumps(audit(a.archive),indent=2))

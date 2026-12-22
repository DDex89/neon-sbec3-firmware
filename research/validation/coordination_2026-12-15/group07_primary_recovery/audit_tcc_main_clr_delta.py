#!/usr/bin/env python3
"""Compare historical and corrected-dependency TCC MAIN-OBS-01 archive inert data."""
import csv,hashlib,io,json,argparse,zipfile
from collections import Counter
from pathlib import Path
def need(v,m):
    if not v:raise ValueError(m)
def inspect(p,base,core,fixture):
    raw=Path(p).read_bytes()
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        need(z.testzip() is None and len(z.namelist())==len(set(z.namelist())),'archive CRC')
        files={n:z.read(n) for n in z.namelist()}
    s=json.loads(files['summary.json'])
    need(s['source_commit']==base and s['pins']['tools/cpu16sim.py']==core and s['pins']['tools/crank_cam_fixture.py']==fixture,'dependency pin')
    need(s['rom_sha256']=='aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38','ROM')
    need(s['runner_sha256']==hashlib.sha256(files['runner.py']).hexdigest(),'runner identity')
    rows=list(csv.DictReader(io.StringIO(files['trace.csv'].decode())))
    need(all(int(a['clock'])<=int(b['clock']) for a,b in zip(rows,rows[1:])),'trace chronology')
    need(dict(Counter(r['event'] for r in rows))==s['events'],'event histogram')
    starts=[i for i,r in enumerate(rows) if r['event']=='CONTROL_IN']
    anomalies=[];order_bad=[];normal=0
    for a,b in zip(starts,starts[1:]):
        x,y=rows[a],rows[b];phase=int(x['phase']);n=int(y['phase'])
        if n!=(phase+1)&255:anomalies.append(dict(clock=int(x['clock']),phase=phase,next_phase=n,next_clock=int(y['clock'])))
        else:normal+=1
        actual=[r for r in rows[a:b] if r['event'] in ('CONTROL_IN','CONTROL_OUT','MONITOR_IN','MONITOR_OUT')]
        expected=['CONTROL_IN','CONTROL_OUT']+(['MONITOR_IN','MONITOR_OUT'] if phase&1 else [])
        if [r['event'] for r in actual]!=expected or any(int(r['phase'])!=phase for r in actual):order_bad.append(dict(clock=int(x['clock']),phase=phase,events=[r['event'] for r in actual],phases=[r['phase'] for r in actual]))
    return dict(archive_sha256=hashlib.sha256(raw).hexdigest(),status=s['status'],boot_ok=s['boot_ok'],run_ok=s['run_ok'],cam_errors=s['cam_errors'],division_overflows=s['division_overflows'],events=s['events'],normal_phase_pairs=normal,phase_anomalies=anomalies,call_order_anomalies=order_bad,stages={str(k):v for k,v in sorted(Counter(int(r['stage']) for r in rows if r['event']=='CONTROL_IN').items())},control_tuples=dict(Counter('/'.join(r[k] for k in ('map','working_tps','baseline','relative_tps','speed')) for r in rows if r['event']=='CONTROL_OUT')),boot_clock=s['modeled_clock_boot'],end_clock=s['modeled_clock_end'])
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('historical');a.add_argument('corrected');p=a.parse_args()
    old=inspect(p.historical,'c1c27611af370f5a1e6a0342215c2caac6e066d6','6d3b53e241085d4f686af59a06cb5a3c05315d37','095e72114092887429cb8c0abbbee068cd15514f')
    new=inspect(p.corrected,'ad00ed9cdadcbedd02a4c4e3d37b2f8486296159','fc1b15e450d526cf81a9bdaf00ff4718e1f61e0f','0606c72040bd8cf16b8ea544c07c9cc3f644eca7')
    print(json.dumps(dict(status='INDEPENDENT_DEPENDENCY_DELTA_AUDIT',historical=old,corrected=new,physical='DEFERRED',additive_global_coverage=0),indent=2))

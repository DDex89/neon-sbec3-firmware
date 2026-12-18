#!/usr/bin/env python3
"""Five natural ADC sweeps with independently booted conditions on exact ROMs.

No ROM/RAM edits, counter seeding, external crank/cam edges, or semantic
renaming. Raw markers are host ADC fixture values, not physical voltages.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import zipfile

import run_group03_profile_adc_cadence as cadence
from group03_profile_loader import ROOT, catalogue, load_profile, new_profile_session, sha256, git_blob
from run_group03_profile_loader import CORE_PINS, defaults, find_images, owner_roots
from run_group03_profile_reset_entry import EXPECTED, FSYS, MAX_CLK
from run_group03_profile_mainloop import layout, require
from cpu16sim import RAM_BASE

PASSES=40
PINS=dict(CORE_PINS, **{
    'tools/qualification/run_group03_profile_mainloop.py':'f00b8021ce8e4009a48d05a7ac829e1f552d18b7',
    'tools/qualification/run_group03_profile_adc_cadence.py':'87fd0ec81c22d958aaf8ec762db60e5e2d8d1778'})
SCENARIOS=('nominal','cold_low_raw_battery','unresolved_mux_markers')

def conditions(profile,scenario):
    if scenario=='nominal':return {'MapRaw':77}
    if scenario=='cold_low_raw_battery':return {'MapRaw':64,'CoolantC':-10,'AirC':-5,'BatteryVolts':0xA8}
    if scenario=='unresolved_mux_markers':
        names=sorted({n for _,n in profile.adc_mux if n.startswith('$')})
        return dict({'MapRaw':77},**{n:0x61+7*i for i,n in enumerate(names)})
    raise ValueError(scenario)

def run_case(image,pn,spec,scenario):
    profile=load_profile(image,pn)
    lay=layout(image,pn,spec,profile)
    inputs=conditions(profile,scenario)
    def session():
        data=defaults(image);data['adc']=dict(inputs)
        return new_profile_session(data,pn)
    # Only this process's imported runner setting changes; pinned source untouched.
    original=cadence.PASSES
    cadence.PASSES=PASSES
    try:
        a=cadence.run_sequence(session(),lay,profile,True,True)
        b=cadence.run_sequence(session(),lay,profile,False,False)
    finally:
        cadence.PASSES=original
    observed=a['records'];baseline=b['records'];events=a.pop('watched');b.pop('watched')
    lifetime=cadence.cross_lifetime(observed,events,lay,profile)
    expected={(ch,sel,off) for (ch,sel),off in profile.raw_mux}
    sweeps=[]
    for start in range(0,PASSES,8):
        pairs={(s['channel'],s['select'],s['offset']) for r in observed[start:start+8] for s in r['trace']['stores'] if s['phase']==32}
        sweeps.append(dict(start=start,pairs=len(pairs),match=pairs==expected))
    names=dict(profile.adc_mux)
    stores=[s for r in observed for s in r['trace']['stores'] if s['phase']==32]
    marked=[(s,names[s['channel'],s['select']]) for s in stores if names[s['channel'],s['select']] in inputs]
    checks={
      'forty_consecutive_passes':len(observed)==len(baseline)==PASSES,
      'natural_selector_order':[[s['select'] for s in r['trace']['sequences'][1:]] for r in observed]==([[4],[6],[3],[5],[7],[],[],[]]*(PASSES//8)),
      'five_complete_mux_sweeps':all(x['match'] for x in sweeps),
      'exact_producer_counts':all(g['producer_writes']==(PASSES//8 if g['phase']==32 else PASSES) for g in lifetime['rows']),
      'all_observed_reads_match_latest_producer':lifetime['read_value_mismatches']==0,
      'traced_untraced_state_equal_every_pass':all(x['state']==y['state'] and x['steps']==y['steps'] and x['clocks']==y['clocks'] for x,y in zip(observed,baseline)),
      'unchanged_host_adc_inputs':all(r['host_adc_inputs_unchanged'] for r in observed+baseline),
      'cross_pass_observed_reads':lifetime['cross_pass_reads']>0}
    if scenario=='unresolved_mux_markers':
        marked_keys={(s['channel'],s['select']) for s,n in marked}
        expected_keys={key for key,n in profile.adc_mux if n in inputs}
        checks['all_raw_marker_pairs_delivered']=marked_keys==expected_keys and len(marked)==len(expected_keys)*(PASSES//8) and all(s['stored']==inputs[n] for s,n in marked)
    if scenario=='cold_low_raw_battery':
        battery=[s for r in observed for s in r['trace']['stores'] if s['phase']==48 and s['channel']==3]
        checks['low_raw_battery_input_delivered']=len(battery)>=PASSES and all(s['stored']==0xA8 for s in battery)
    # Retain all bus-observed RAM events for ADC lifetime destinations and counter.
    keep={RAM_BASE+off for (_,off) in profile.raw_mux}|{RAM_BASE+o for offs in lay['direct'].values() for o in offs}|{RAM_BASE+lay['counter'],RAM_BASE+lay['counter']+1}
    events=[[e for e in row if e['a'] in keep] for row in events]
    passed=sum(checks.values())+sum(r['passed'] for r in observed)
    total=len(checks)+sum(r['total'] for r in observed)
    return dict(scenario=scenario,inputs=inputs,sha256=profile.digest,layout=lay,candidate=a,untraced=b,lifetime=lifetime,
        sweep_cover=sweeps,marked_mux_writes=len(marked),checks=checks,passed=passed,total=total,status='PASS' if total==passed else 'FAIL'),events

def worker(task):
    pn,image,origin,spec,scenario=task
    try:
        r,e=run_case(image,pn,spec,scenario)
        return pn,scenario,dict(r,provenance=origin),e
    except Exception as exc:
        import traceback
        return pn,scenario,dict(status='FAIL',error=f'{type(exc).__name__}: {exc}',traceback=traceback.format_exc()),[]

def write_zip(target,payloads):
    raw={k:(json.dumps(v,separators=(',',':'),sort_keys=True)+'\n').encode() for k,v in payloads.items()}
    with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED) as z:
        for k,v in raw.items():z.writestr(k,v)
        z.writestr('SHA256SUMS.txt',''.join(f'{sha256(v)}  {k}\n' for k,v in raw.items()))
    return dict(filename=target.name,sha256=sha256(target.read_bytes()),size=target.stat().st_size)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--rom-dir',type=Path,action='append',default=[]);ap.add_argument('--owner-search',action='store_true')
    ap.add_argument('--out',type=Path,required=True);ap.add_argument('--workers',type=int,default=4)
    args=ap.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    stamp=datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%fZ')
    summary=dict(scope=__doc__,fsys=FSYS,passes_per_session=PASSES,max_model_clocks_per_pass=MAX_CLK,
        scenarios=SCENARIOS,historical_native_coverage=417,additive_coverage=0,runtime_profiles_qualified=0,
        core_blobs={k:git_blob((ROOT/k).read_bytes()) for k in PINS},runner_sha256=sha256(Path(__file__).read_bytes()),
        profiles={},python=sys.version)
    require(summary['core_blobs']==PINS,'core source pin mismatch')
    specs=catalogue()
    found,stats=find_images(args.rom_dir+(owner_roots() if args.owner_search else []),specs)
    summary['search']=stats
    tasks=[(pn,*found[pn],specs[pn],s) for pn in EXPECTED if pn in found for s in SCENARIOS]
    with ProcessPoolExecutor(max_workers=max(1,min(args.workers,9))) as ex:
        futs=[ex.submit(worker,x) for x in tasks]
        for f in as_completed(futs):
            pn,s,r,events=f.result()
            target=args.out/f'GROUP03_PROFILE_ADC_CONDITIONS_{stamp}_{pn}_{s}.zip'
            file=write_zip(target,{'result.json':r,'watched_events.json':events})
            compact={k:r[k] for k in ('status','passed','total','checks','inputs','error','traceback') if k in r}
            if 'lifetime' in r:
                compact['lifetime']=r['lifetime'];compact['completed_passes']=len(r['candidate']['records'])+len(r['untraced']['records'])
            summary['profiles'].setdefault(pn,{})[s]=dict(compact,evidence=file)
            print(pn,s,r['status'],r.get('passed'),r.get('total'),'mux=',r.get('lifetime',{}).get('mux_pairs_with_observed_reads'),file['size'],flush=True)
            if r['status']!='PASS':print(r.get('error') or [k for k,v in r['checks'].items() if not v],flush=True)
    for pn in EXPECTED:
        q=summary['profiles'].setdefault(pn,{})
        for s in SCENARIOS:q.setdefault(s,dict(status='BLOCKED_EXACT_ROM_MISSING'))
    cases=[r for p in summary['profiles'].values() for r in p.values()]
    summary['passed_checks']=sum(r.get('passed',0) for r in cases)
    summary['total_checks']=sum(r.get('total',0) for r in cases)
    summary['completed_mainloop_passes']=sum(r.get('completed_passes',0) for r in cases)
    summary['completed_sessions']=sum(2 for r in cases if 'completed_passes' in r)
    summary['status']='FAIL' if any(r['status']=='FAIL' for r in cases) else ('PASS' if all(r['status']=='PASS' for r in cases) else 'PARTIAL')
    target=args.out/f'GROUP03_PROFILE_ADC_CONDITIONS_{stamp}_SUMMARY.json'
    target.write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
    print(summary['status'],summary['passed_checks'],summary['total_checks'],summary['completed_sessions'],summary['completed_mainloop_passes'],flush=True)
    print(target,'SHA256='+sha256(target.read_bytes()),flush=True)
    return {'PASS':0,'PARTIAL':2,'FAIL':1}[summary['status']]
if __name__=='__main__':raise SystemExit(main())

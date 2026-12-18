#!/usr/bin/env python3
"""Bounded exact-image Reset -> pre-MainLoop entry candidate; no main-loop execution."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import zipfile

from group03_profile_loader import ROOT, catalogue, new_profile_session, sha256, git_blob
from run_group03_profile_loader import CORE_PINS, defaults, find_images, owner_roots
import crank_cam_fixture as fixture
from cpu16sim import RAM_BASE

# From each exact image's reset vector and Reset SLOCK branch; siblings also
# have independent port annotations for Reset and MainLoop.
EXPECTED = {
    '04887050': (0xC760, 0xD0AE),
    '04887051': (0xC760, 0xD0AE),
    '05293013AC': (0xC860, 0xD1EE),
    '05293014AC': (0xC860, 0xD1EE),
    '05269854': (0xC760, 0xD0AE),
}
FSYS = 16777216
MAX_CLK = FSYS // 2


def state(cpu, entry):
    return dict(entry=entry, pc=(cpu.pk<<16)|cpu.pc, steps=cpu.steps, clocks=cpu.clk,
        t0=cpu.t0, ram_sha256=sha256(bytes(cpu.mem[RAM_BASE:RAM_BASE+0x1000])),
        full_memory_sha256=sha256(bytes(cpu.mem)), registers=dict(
            a=cpu.a,b=cpu.b,e=cpu.e,ix=cpu.ix,iy=cpu.iy,iz=cpu.iz,sp=cpu.sp,k=cpu.k(),ccr=cpu.ccr()),
        flags=dict(tflg1=cpu.tflg1,tflg2=cpu.tflg2,pacnt=cpu.pacnt,pit_flag=cpu.pit_flag),
        isr_stack_depth=len(cpu.isr_stack),edges=len(cpu.edges),faults=cpu.faults,
        div_overflows=cpu.div_overflows)


def legacy(image,pn):
    eq=fixture.labels(pn)
    fixture.apply_image_profile(image,eq)
    d=defaults(image)
    return fixture.Bench(image,eq,d['init_pins'],d['edges'],fixture.Timeline(d['timeline_points'],FSYS),
                         d['start_deg'],d['adc'],FSYS)


def run_profile(pn,image):
    reset,entry=EXPECTED[pn]
    a=new_profile_session(defaults(image),pn)
    b=new_profile_session(defaults(image),pn)
    initial=a.steps==b.steps==0
    results=[]
    for cpu in (a,b):
        results.append(state(cpu,cpu.boot(MAX_CLK)))
    x,y=results
    checks={
        'exact_reset_vector': int.from_bytes(image[2:4],'big')==reset,
        'zero_steps_before_boot': initial,
        'reaches_exact_pre_mainloop': x['entry']==x['pc']==y['entry']==y['pc']==entry,
        'positive_cpu_steps': x['steps']>0 and y['steps']>0,
        'bounded_clocks': 0<x['clocks']<=MAX_CLK and 0<y['clocks']<=MAX_CLK,
        'time_origin_set_at_entry': x['t0']==x['clocks'] and y['t0']==y['clocks'],
        'no_active_isr': x['isr_stack_depth']==y['isr_stack_depth']==0,
        'no_crank_cam_edges': x['edges']==y['edges']==0,
        'exact_repeat_state': x==y,
        'distinct_memory': a.mem is not b.mem,
    }
    result=dict(sha256=sha256(image),reset_vector=reset,expected_mainloop=entry,
                candidate_boot_1=x,candidate_boot_2=y,executions=2)
    if pn in ('04887050','05293013AC','05269854'):
        old=legacy(image,pn)
        z=state(old,old.boot(MAX_CLK))
        result['legacy_boot']=z
        result['executions']+=1
        # Descriptive fault names are a host observation, not CPU architecture.
        checks['legacy_cpu_state_equal']={k:v for k,v in x.items() if k!='faults'}=={k:v for k,v in z.items() if k!='faults'}
        checks['legacy_fault_observation_equal']=x['faults']==z['faults']
    result.update(checks=checks,passed=sum(checks.values()),total=len(checks),status='PASS' if all(checks.values()) else 'FAIL')
    return result


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--rom-dir',type=Path,action='append',default=[])
    ap.add_argument('--owner-search',action='store_true')
    ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args()
    report=dict(scope='CPU16 model reset prefix to exact pre-MainLoop entry; no main loop or hardware qualification',
                fsys=FSYS,max_model_clocks=MAX_CLK,profiles={},historical_native_coverage=417,
                additive_coverage=0,runtime_profiles_qualified=0)
    try:
        report['core_blobs']={p:git_blob((ROOT/p).read_bytes()) for p in CORE_PINS}
        if report['core_blobs']!=CORE_PINS: raise ValueError('core blob mismatch')
        found,stats=find_images(args.rom_dir+(owner_roots() if args.owner_search else []),catalogue())
        report['search']=stats
        for pn in EXPECTED:
            if pn not in found:
                report['profiles'][pn]={'status':'BLOCKED_EXACT_ROM_MISSING'}
                continue
            image,origin=found[pn]
            try:
                report['profiles'][pn]=dict(run_profile(pn,image),provenance=origin)
            except Exception as exc:
                report['profiles'][pn]=dict(status='FAIL',error=f'{type(exc).__name__}: {exc}')
        results=list(report['profiles'].values())
        report['passed_checks']=sum(r.get('passed',0) for r in results)
        report['total_checks']=sum(r.get('total',0) for r in results)
        report['completed_execution_instances']=sum(r.get('executions',0) for r in results)
        report['distinct_candidate_cases']=sum(r['status']=='PASS' for r in results)
        report['status']='FAIL' if any(r['status']=='FAIL' for r in results) else ('PASS' if all(r['status']=='PASS' for r in results) else 'PARTIAL')
    except Exception as exc:
        report.update(status='FAIL',error=f'{type(exc).__name__}: {exc}')
    report['python']=sys.version
    for p in ('tools/qualification/group03_profile_loader.py','tools/qualification/group03_rom_catalogue.json',
              'tools/qualification/run_group03_profile_loader.py','tools/qualification/run_group03_profile_reset_entry.py'):
        report.setdefault('artifact_sha256',{})[p]=sha256((ROOT/p).read_bytes())
    args.out.mkdir(parents=True,exist_ok=True)
    stamp=datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%fZ')
    target=args.out/f'GROUP03_PROFILE_RESET_ENTRY_{stamp}.zip'
    raw=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode()
    with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED) as z:
        z.writestr('result.json',raw)
        z.writestr('SHA256SUMS.txt',sha256(raw)+'  result.json\n')
    print(json.dumps(report,indent=2,sort_keys=True))
    print(f'{target}  SHA256={sha256(target.read_bytes())}')
    return {'PASS':0,'FAIL':1,'PARTIAL':2}[report['status']]


if __name__=='__main__':
    raise SystemExit(main())

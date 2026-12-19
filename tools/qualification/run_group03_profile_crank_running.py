#!/usr/bin/env python3
"""Exact-stock Reset/MainLoop with candidate crank/cam edges; no hardware output.

Candidate pattern is research-only, physical polarity/phase not verified. Engine
speed is an external timeline, not a closed-loop mechanical engine simulation.
No host RAM seeding, code patch, or direct routine invocation. Observe natural
main-loop and IRQ execution; compare with independent uninstrumented session.
"""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from contextlib import contextmanager
from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import zipfile

from group03_profile_loader import ROOT, catalogue, load_profile, new_profile_session, sha256, git_blob
from run_group03_profile_loader import CORE_PINS, find_images, owner_roots, ROWS
from run_group03_profile_reset_entry import EXPECTED, FSYS, MAX_CLK
from run_group03_profile_mainloop import Trace, layout, boot, state_plus, check_scan, require
from run_group03_profile_adc_cadence import cross_lifetime, canonical_hash
from cpu16sim import RAM_BASE
from cpu16 import decode
from crank_cam_fixture import Timeline, edges_from_profile, LOCK_MAP, next_tdc

PATTERN='tools/qualification/fixtures/NEON_420A_CANDIDATE_01.json'
PINS=dict(CORE_PINS, **{
    PATTERN:'871b4bc3e744a8e79d1b9dbb78d709c1a030a873',
    'tools/qualification/run_group03_profile_mainloop.py':'f00b8021ce8e4009a48d05a7ac829e1f552d18b7',
    'tools/qualification/run_group03_profile_adc_cadence.py':'87fd0ec81c22d958aaf8ec762db60e5e2d8d1778'})
CYCLES=5
SCENARIOS={
    'steady_800':dict(points=[(0,800),(CYCLES*720,800)],faults=[],adc={'MapRaw':77}),
    'crank_ramp_150_1500':dict(points=[(0,150),(720,1500),(CYCLES*720,1500)],faults=[],adc={'MapRaw':77}),
    'cam_loss_cycle_3':dict(points=[(0,800),(CYCLES*720,800)],faults=[('dead','cam',1440)],adc={'MapRaw':77}),
}
MAX_PASSES=256

class RunningTrace(Trace):
    @contextmanager
    def observe(self):
        # Add previous executed instruction witness for the actual ReportFault entry.
        # If an IRQ intervenes, this is only a predecessor, not necessarily a caller.
        with super().observe():
            cpu=self.cpu
            wrapped=cpu.step
            prev=None
            def step(pc):
                nonlocal prev
                before=prev
                prev=pc
                out=wrapped(pc)
                if pc==self.profile.rf_addr:
                    c=self.fault_calls[-1]
                    c['previous_pc']=before
                    c['irq_depth']=len(cpu.isr_stack)
                    c['row_index']=(c['row']-self.profile.fault_start)//10 if c['valid_row'] else None
                    c['previous_is_direct_call']=False
                    if before is not None:
                        ins=decode(cpu.mem,before)
                        if ins is not None:
                            c['previous_opcode']=ins.mn
                            c['previous_is_direct_call']=ins.mn=='JSR' and ins.target()==pc
                return out
            cpu.step=step
            try:yield self
            finally:cpu.step=wrapped

def run_pass(cpu,entry,deadline):
    # An interrupt may be accepted before the first instruction at MainLoop.
    # If that happens, drain only to the untouched original entry and retry.
    # Do not count an IRQ-only interval as a MainLoop iteration.
    require(((cpu.pk<<16)|cpu.pc)==entry and not cpu.isr_stack,'not at main boundary')
    attempts=0
    while True:
        require(cpu.clk<deadline and attempts<100,'entry starvation')
        attempts+=1
        cpu.run(cpu.clk+1)
        if not cpu.isr_stack:
            break
        require(cpu.run(deadline,stop_pc=entry),'interrupt did not resume MainLoop')
        require(not cpu.isr_stack,'interrupted entry has active frame')
    require(cpu.run(deadline,stop_pc=entry),'main iteration did not return')
    require(not cpu.isr_stack,'active frame at main return')
    return attempts

def summary_state(cpu,entry):
    # Cumulative events are hashed at each boundary; no mutable list aliases.
    s=state_plus(cpu,entry)
    eq=cpu.eq
    def val(name,n=1):
        a=RAM_BASE+eq[name]
        return int.from_bytes(cpu.mem[a:a+n],'big')
    s['pins']=cpu.pin
    s['isr_frames']=cpu.isr_stack
    s['ram_fields']={n:val(n,width) for n,width in (
        ('CrankSyncFlags',1),('CylinderIndex',1),('CamCrankCount689',1),
        ('CamCrankFaultCounter',1),('EngineRpm',2),('RefPeriod',2),('ControlFlags943',1))}
    return dict(hash=canonical_hash(s), pc=s['pc'],steps=s['steps'],clocks=s['clocks'],
        ei=cpu.ei,irq_count=len(cpu.isr_log),fields=s['ram_fields'],
        ram_sha256=s['ram_sha256'],full_memory_sha256=s['full_memory_sha256'])

def sync_summary(cpu):
    first=None;prev=0;drops=[];resync=[];refs=[]
    for ev in cpu.events:
        if ev[0]!='state':continue
        _,ang,vec,flags,cyl,cce=ev
        synced=flags>>7&1
        if synced and first is None:first=ang
        if prev and not synced:drops.append(ang)
        if synced and not prev and drops:resync.append(ang-drops[-1])
        prev=synced
        if vec==0x41:refs.append((ang,flags,cyl))
    per_tdc={};wrong=[]
    if first is not None:
        for i,(ang,flags,cyl) in enumerate(refs):
            if i and flags&0x87==0x84 and refs[i-1][1]&0x87==0x83 and ang>=first+720:
                tdc=next_tdc(ang-2)
                per_tdc.setdefault(tdc,set()).add(cyl)
                if cyl!=LOCK_MAP[0][tdc][0]:wrong.append(ang)
    return dict(first_sync_angle=first,drops=drops,resync_deg=resync,final_irq_sync=bool(prev),
        cyl_by_candidate_tdc={k:sorted(v) for k,v in per_tdc.items()},wrong_reference_index_angles=wrong,
        accepted_ic1_entries=sum(1 for e in cpu.events if e[0]=='isr' and e[2]==0x41),cam_error_events=cpu.cam_err_events,
        isr_counts=dict(Counter(v for v,_,_ in cpu.isr_log)),div_overflows=dict(Counter(cpu.div_overflows)),
        reported_first_clock=dict(cpu.faults),oc_transitions=len(cpu.oc_log))

def run_sequence(image,pn,profile,lay,scenario,pattern,observe):
    cfg=SCENARIOS[scenario]
    tl=Timeline(cfg['points'],FSYS)
    init,edges=edges_from_profile(pattern,1,1,0,tl,0,CYCLES,cfg['faults'])
    cpu=new_profile_session(dict(image=image,init_pins=init,edges=edges,timeline_points=cfg['points'],
        start_deg=0,adc=cfg['adc'],fsys=FSYS),pn)
    boot_steps,boot_clk=boot(cpu,lay)
    target=boot_clk+int(tl.clk(CYCLES*720))
    adc_snapshot=deepcopy(cpu.adc_in)
    records=[];watched=[]
    keep={RAM_BASE+off for _,off in profile.raw_mux}|{RAM_BASE+o for offs in lay['direct'].values() for o in offs}|{RAM_BASE+lay['counter'],RAM_BASE+lay['counter']+1}
    while cpu.clk<target:
        ix=len(records);require(ix<MAX_PASSES,'pass cap')
        start_steps,start_clk=cpu.steps,cpu.clk
        t=RunningTrace(cpu,lay,profile) if observe else None
        if t:
            with t.observe():attempts=run_pass(cpu,lay['entry'],start_clk+MAX_CLK)
        else:attempts=run_pass(cpu,lay['entry'],start_clk+MAX_CLK)
        rec=dict(index=ix,steps=cpu.steps-start_steps,clocks=cpu.clk-start_clk,
            entry_attempts=attempts,state=summary_state(cpu,lay['entry']))
        if t:
            tr=t.summary();events=tr.pop('watched_events')
            pos=RAM_BASE+lay['counter']
            reads=[e for e in events if e['op']=='R' and e['a'] in (pos,pos+1) and e['pc'] is not None and lay['start']<=e['pc']<lay['end'] and not e['irq']]
            c=(reads[0]['v']<<8|reads[1]['v']) if len(reads)==2 and reads[0]['a']==pos and reads[1]['a']==pos+1 else None
            mask=lay['masks'][c&7] if c is not None else None
            checks=check_scan(tr,lay,profile)
            checks.update({
                'one_main_iteration_and_scan':tr['entry_count']==tr['scan_entry_count']==1 and rec['state']['pc']==lay['entry'],
                'instruction_clock_accounting':tr['instructions']==rec['steps']>0 and 0<rec['clocks']<=MAX_CLK,
                'natural_counter':c==ix,
                'selector_follows_own_mask':c is not None and len(tr['sequences'])==(2 if mask else 1) and (not mask or tr['sequences'][1]['select']==mask&7),
                'aligned_own_report_fault_rows':all(q['valid_row'] for q in tr['fault_calls'])})
            rec.update(counter=c,mask=mask,checks=checks,passed=sum(checks.values()),total=len(checks),trace=tr)
            watched.append([e for e in events if e['a'] in keep])
        records.append(rec)
    expected_edges=[('edge',a,p,v) for _,p,v,a in edges]
    actual_edges=[e for e in cpu.events if e[0]=='edge']
    final=dict(boot_steps=boot_steps,boot_clock=boot_clk,target_clock=target,end_clock=cpu.clk,
        applied_edges=cpu.ei,scheduled_edges=len(edges),expected_edges_equal=actual_edges==expected_edges,
        host_adc_inputs_unchanged=cpu.adc_in==adc_snapshot,sync=sync_summary(cpu),
        final_state=summary_state(cpu,lay['entry']),records=records,
        event_sha256=canonical_hash(cpu.events),isr_sha256=canonical_hash(cpu.isr_log),oc_sha256=canonical_hash(cpu.oc_log))
    if observe:final.update(events=cpu.events,isr_log=cpu.isr_log,oc_log=cpu.oc_log,watched=watched,edge_schedule=edges)
    return final

def run_case(image,pn,spec,scenario,pattern):
    p=load_profile(image,pn);lay=layout(image,pn,spec,p)
    a=run_sequence(image,pn,p,lay,scenario,pattern,True)
    b=run_sequence(image,pn,p,lay,scenario,pattern,False)
    raw={k:a.pop(k) for k in ('events','isr_log','oc_log','watched','edge_schedule')}
    records=a['records'];base=b['records']
    lifetime=cross_lifetime(records,raw['watched'],lay,p)
    syn=a['sync'];cfg=SCENARIOS[scenario]
    natural_calls=[dict(q,pass_index=r['index']) for r in records for q in r['trace']['fault_calls']]
    checks={
        'exact_traced_untraced_every_pass':len(records)==len(base) and all(all(x[k]==y[k] for k in ('state','steps','clocks','entry_attempts')) for x,y in zip(records,base)),
        'exact_final_observed_event_digests':all(a[k]==b[k] for k in ('event_sha256','isr_sha256','oc_sha256','sync','final_state')),
        'all_edges_applied_in_order':all(x['expected_edges_equal'] and x['applied_edges']==x['scheduled_edges']>0 for x in (a,b)),
        'host_ADC_inputs_unchanged':a['host_adc_inputs_unchanged'] and b['host_adc_inputs_unchanged'],
        'target_crossed_at_natural_boundary':a['end_clock']>=a['target_clock'] and (len(records)==1 or records[-2]['state']['clocks']<a['target_clock']),
        'all_adc_mux_producers_observed':all(g['producer_writes']>0 for g in lifetime['rows'] if g['phase']==32),
        'live_adc_reads_match':lifetime['read_value_mismatches']==0,
        'ic1_irq_executed':syn['accepted_ic1_entries']>0 and syn['isr_counts'].get(0x41,0)>0,
    }
    if not cfg['faults']:
        checks['candidate_sync_observed']=syn['first_sync_angle'] is not None
        checks['no_sync_loss_in_healthy_input']=not syn['drops'] and syn['final_irq_sync']
        checks['all_candidate_cylinder_indices_match_after_settle']=syn['cyl_by_candidate_tdc']==LOCK_MAP[0] and not syn['wrong_reference_index_angles']
    # Faulted stimulus outcome intentionally observed, not predeclared as pass for
    # synchronization behavior. PASS only indicates observation consistency.
    passed=sum(checks.values())+sum(r['passed'] for r in records)
    total=len(checks)+sum(r['total'] for r in records)
    return dict(scenario=scenario,sha256=p.digest,config=cfg,layout=lay,candidate=a,untraced=b,
        lifetime=lifetime,natural_fault_calls=natural_calls,changed_row_calls=[q for q in natural_calls if q['row_index'] in ROWS],
        checks=checks,passed=passed,total=total,status='PASS' if passed==total else 'FAIL'),raw

def worker(task):
    pn,image,origin,spec,s,pattern=task
    try:
        r,e=run_case(image,pn,spec,s,pattern)
        return pn,s,dict(r,provenance=origin),e
    except Exception as exc:
        import traceback
        return pn,s,dict(status='FAIL',error=f'{type(exc).__name__}: {exc}',traceback=traceback.format_exc()),{}

def write_zip(target,items):
    raws={k:(json.dumps(v,separators=(',',':'),sort_keys=True)+'\n').encode() for k,v in items.items()}
    with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED) as z:
        for k,v in raws.items():z.writestr(k,v)
        z.writestr('SHA256SUMS.txt',''.join(f'{sha256(v)}  {k}\n' for k,v in raws.items()))
    return dict(filename=target.name,sha256=sha256(target.read_bytes()),size=target.stat().st_size)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--rom-dir',type=Path,action='append',default=[]);ap.add_argument('--owner-search',action='store_true')
    ap.add_argument('--out',type=Path,required=True);ap.add_argument('--workers',type=int,default=5)
    ap.add_argument('--pn',action='append',choices=EXPECTED);ap.add_argument('--scenario',action='append',choices=SCENARIOS)
    args=ap.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    stamp=datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%fZ')
    report=dict(scope=__doc__,fsys=FSYS,cycles=CYCLES,pattern_blob=PINS[PATTERN],core_blobs={k:git_blob((ROOT/k).read_bytes()) for k in PINS},
        runner_sha256=sha256(Path(__file__).read_bytes()),historical_native_coverage=417,additive_coverage=0,runtime_profiles_qualified=0,profiles={},python=sys.version)
    require(report['core_blobs']==PINS,'source pin mismatch')
    pattern=json.loads((ROOT/PATTERN).read_text())
    require(pattern['id']=='NEON_420A_CANDIDATE_01' and pattern['status']=='research-only' and not pattern['runnable'],'pattern gates differ')
    specs=catalogue();found,stats=find_images(args.rom_dir+(owner_roots() if args.owner_search else []),specs);report['search']=stats
    pns=args.pn or list(EXPECTED);scenarios=args.scenario or list(SCENARIOS)
    tasks=[(pn,*found[pn],specs[pn],s,pattern) for pn in pns if pn in found for s in scenarios]
    with ProcessPoolExecutor(max_workers=max(1,min(args.workers,9))) as ex:
        for f in as_completed([ex.submit(worker,t) for t in tasks]):
            pn,s,r,e=f.result()
            file=write_zip(args.out/f'GROUP03_PROFILE_CRANK_RUNNING_{stamp}_{pn}_{s}.zip',{'result.json':r,'observations.json':e})
            compact={k:r[k] for k in ('status','passed','total','checks','error','traceback','lifetime','changed_row_calls') if k in r}
            if 'candidate' in r:
                compact.update(sync=r['candidate']['sync'],passes=len(r['candidate']['records'])+len(r['untraced']['records']),
                    fault_calls=len(r['natural_fault_calls']),edges=r['candidate']['applied_edges'],
                    failed_pass_checks=[dict(index=z['index'],failed=[k for k,v in z['checks'].items() if not v]) for z in r['candidate']['records'] if z['passed']!=z['total']])
            report['profiles'].setdefault(pn,{})[s]=dict(compact,evidence=file)
            print(pn,s,r['status'],r.get('passed'),r.get('total'),'passes=',compact.get('passes'),'mux=',r.get('lifetime',{}).get('mux_pairs_with_observed_reads'),
                'sync=',compact.get('sync',{}).get('first_sync_angle'),'drops=',compact.get('sync',{}).get('drops'),'faults=',compact.get('sync',{}).get('reported_first_clock'),flush=True)
            if r['status']!='PASS':print(r.get('error') or {'failed_case_checks':[k for k,v in r['checks'].items() if not v],'failed_pass_checks':compact.get('failed_pass_checks')},flush=True)
    for pn in pns:
        for s in scenarios:report['profiles'].setdefault(pn,{}).setdefault(s,dict(status='BLOCKED_EXACT_ROM_MISSING'))
    rs=[c for pp in report['profiles'].values() for c in pp.values()]
    report.update(passed_checks=sum(r.get('passed',0) for r in rs),total_checks=sum(r.get('total',0) for r in rs),
        completed_passes=sum(r.get('passes',0) for r in rs),completed_sessions=sum(2 for r in rs if 'passes' in r),
        natural_fault_calls=sum(r.get('fault_calls',0) for r in rs))
    report['status']='FAIL' if any(r['status']=='FAIL' for r in rs) else ('PASS' if all(r['status']=='PASS' for r in rs) else 'PARTIAL')
    target=args.out/f'GROUP03_PROFILE_CRANK_RUNNING_{stamp}_SUMMARY.json';target.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(report['status'],report['passed_checks'],report['total_checks'],report['completed_sessions'],report['completed_passes'],report['natural_fault_calls'],flush=True)
    print(target,'SHA256='+sha256(target.read_bytes()),flush=True)
    return {'PASS':0,'PARTIAL':2,'FAIL':1}[report['status']]
if __name__=='__main__':raise SystemExit(main())

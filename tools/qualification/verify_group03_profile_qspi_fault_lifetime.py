#!/usr/bin/env python3
"""Validate immutable extended natural QSPI evidence and replay its 5-cycle boundary.

The previous short reference stops scheduling edges at 3600 degrees; the
long run may deliver an extra edge before the next MainLoop entry. Compare
exact state, IRQ and OC digests, prove the full event-list difference against
the original long-run digest, and replay pending/call observation writes.
No longer run repeated, ROM edits or physical QSPI proof.
"""
import argparse
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor,as_completed
from datetime import datetime,timezone
import json
from pathlib import Path
import zipfile
from group03_profile_loader import ROOT,catalogue,load_profile,new_profile_session,sha256,git_blob
from run_group03_profile_loader import find_images,owner_roots
from run_group03_profile_reset_entry import EXPECTED,FSYS,MAX_CLK
from run_group03_profile_mainloop import layout,boot,require
from run_group03_profile_crank_running import PATTERN,run_pass,summary_state,canonical_hash
from run_group03_profile_qspi_fault_lifetime import PINS,CYCLES,INDEX,baseline,observe
from run_group03_profile_fault_consumer import family
from cpu16 import decode
from crank_cam_fixture import Timeline,edges_from_profile

def read_zip(path,obs_name):
    with zipfile.ZipFile(path) as z:
        require(z.testzip() is None,'archive CRC')
        for line in z.read('SHA256SUMS.txt').decode().splitlines():
            h,n=line.split('  ');require(h==sha256(z.read(n)),'archive manifest')
        return json.loads(z.read('result.json')),json.loads(z.read(obs_name))

def prefix_replay(image,pn,spec,pattern,long):
    p=load_profile(image,pn);lay=layout(image,pn,spec,p);fl=family(pn)
    old,meta=baseline(pn)
    oldpath=ROOT/'docs/evidence/b01-warm-pass-history-2026-12-11/originals'/meta['filename']
    _,oldraw=read_zip(oldpath,'observations.json')
    points=[(0,150),(720,1500),(720*CYCLES,1500)]
    tl=Timeline(points,FSYS);ini,edges=edges_from_profile(pattern,1,1,0,tl,0,CYCLES)
    cpu=new_profile_session(dict(image=image,init_pins=ini,edges=edges,timeline_points=points,start_deg=0,adc={'MapRaw':77},fsys=FSYS),pn)
    _,t0=boot(cpu,lay)
    checkpoint=t0+int(tl.clk(5*720));n=0
    obs=observe(cpu,p,fl)
    try:
        while cpu.clk<checkpoint:
            require(n<100,'prefix iteration bound');run_pass(cpu,lay['entry'],cpu.clk+MAX_CLK);n+=1
    finally:obs.pop('cleanup')()
    actual=summary_state(cpu,lay['entry'])
    actual.update(event_sha256=canonical_hash(cpu.events),isr_sha256=canonical_hash(cpu.isr_log),oc_sha256=canonical_hash(cpu.oc_log),passes=n)
    oldevents=oldraw['events'];oldei=old['candidate']['final_state']['ei']
    extra=[['edge',a,pin,v] for _,pin,v,a in edges[oldei:cpu.ei]]
    # Only concrete scheduled extra edges beyond the old 3600-degree endpoint
    # may be removed; no other event types or numerical state are discarded.
    retained=[];removed=[]
    for e in cpu.events:
        e=list(e)
        if e[0]=='edge' and e[1]>3600:removed.append(e)
        else:retained.append(e)
    max_delta=0.0;different_angles=0;event_equal=len(retained)==len(oldevents)
    for a,b in zip(retained,oldevents):
        if len(a)!=len(b) or a[0]!=b[0] or a[2:]!=b[2:]:event_equal=False;continue
        delta=abs(a[1]-b[1]);max_delta=max(max_delta,delta)
        if delta>0:different_angles+=1
        if delta>1e-9:event_equal=False
    checks=dict(
      exact_extended_prefix_digest_reproduced=actual==long['prefix'],
      original_reference_event_digest_reproduced=canonical_hash(oldevents)==old['candidate']['event_sha256'],
      extra_edges_are_exactly_future_schedule=removed==extra and len(extra)==cpu.ei-oldei>0 and all(e[1]>3600 for e in extra),
      all_remaining_events_equal_except_bounded_float_roundoff=event_equal,
      exact_IRQ_OC_digests_equal_reference=all(actual[k]==old['candidate'][k] for k in ('isr_sha256','oc_sha256')),
      exact_boundary_memory_register_observations=all(actual[k]==old['candidate']['final_state'][k] for k in ('ram_sha256','full_memory_sha256','steps','clocks','pc','fields','irq_count')),
      no_unreturned_fault_frames=not obs['frames'])
    return dict(checks=checks,status='PASS' if all(checks.values()) else 'FAIL',replayed_passes=n,
         actual=actual,old_event_count=len(oldevents),long_event_count=len(cpu.events),removed_extra_edges=removed,
         max_angle_delta=max_delta,differing_angles=different_angles,baseline=meta),dict(events=cpu.events,irq=cpu.isr_log,oc=cpu.oc_log)

def snapshot_map(s,fl,row):
    return {fl['latched']+row[5]:s['latched'],fl['active']+row[5]:s['active'],fl['mil']:s['mil'],fl['ff']:s['ff'],
            fl['diag']:s['diag'],fl['last']:s['last'],**dict(zip(fl['pending'],s['pending']))}

def pending_replay(image,pn,long,obs):
    fl=family(pn);row=long['row'];mask=row[4];calls=obs['calls'];writes=obs['writes'];require(calls,'empty natural call trace')
    starts=defaultdict(list);ends=defaultdict(list)
    for c in calls:
        require(0<=c['write_start']<=c['write_end']<=len(writes),'invalid write bounds')
        starts[c['write_start']].append(c['before']);ends[c['write_end']].append(c['after'])
    data=snapshot_map(calls[0]['before'],fl,row)
    first_seen=set()
    for w in writes:
        a=w['offset'];require(a in data,'unexpected write offset')
        if a not in first_seen:first_seen.add(a);data[a]=w['before']
    continuity=True;snapshots=True;age=[];pending_changes=[];target_age=[]
    p1,p2,n1,n2=fl['pending']
    age_pcs={0x1e33e,0x1e34c,0x1e344,0x1e352} if pn.startswith('052930') else {0x1ba22,0x1ba30,0x1ba28,0x1ba36}
    age_decodes=True
    for i in range(len(writes)+1):
        for s in starts[i]+ends[i]:snapshots &= data==snapshot_map(s,fl,row)
        if i==len(writes):break
        w=writes[i];a=w['offset'];continuity &= data[a]==w['before'] and w['requested']==w['after']
        if w['pc'] in age_pcs:
            ins=decode(image,w['pc']);age_decodes &= ins.mn in ('DEC','CLR') and dict(ins.vals).get('gggg')==a and w['after']==((w['before']-1)&255 if ins.mn=='DEC' else 0)
            q=dict(w,opcode=ins.mn,raw=ins.raw.hex(),slot_before=[data[p1],data[p2],data[n1],data[n2]])
            age.append(q)
            if a in (n1,n2) and data[p1 if a==n1 else p2]==INDEX:target_age.append(q)
        if a in fl['pending']:pending_changes.append(w)
        data[a]=w['after']
    target=[c for c in calls if c['index']==INDEX]
    enabled=long['enabled'];blocked=[];increments=[];other=[]
    def count(s):return max([s['pending'][k+2] for k in (0,1) if s['pending'][k]==INDEX] or [0])
    target_decodes=True
    for c in target:
        before,after=c['before']['pending'],c['after']['pending']
        if enabled and INDEX not in before[:2] and all(before[:2]) and before==after:blocked.append(c)
        elif enabled and count(c['after'])==count(c['before'])+1:
            increments.append(c)
            # Every observed increment has actual own INC instruction at the count slot.
            relevant=[w for w in writes[c['write_start']:c['write_end']] if w['offset'] in (n1,n2) and w['after']==(w['before']+1)&255]
            target_decodes &= len(relevant)==1
            for w in relevant:
                ins=decode(image,w['pc']);target_decodes &= ins.mn=='INC' and dict(ins.vals).get('gggg')==w['offset'] and w['fault_frame']==INDEX
        else:other.append(c)
    checks=dict(all_watched_byte_writes_continuous=bool(continuity),all_call_entry_return_snapshots_replay=bool(snapshots),
        replay_final_target_snapshot=data==snapshot_map(long['end_target'],fl,row),
        own_pending_aging_writes_decode_and_match=bool(age_decodes) and bool(age),
        target_increment_opcode_witnesses=bool(target_decodes),
        target_count_matches=long['target_count']==len(target),
        target_pending_max_matches=long['target_pending_max']==max([count(c['after']) for c in target] or [0]),
        no_successful_target_carry_or_latched_in_exact_observations=not any(c['carry'] or c['after']['active']&mask or c['after']['latched']&mask or c['freeze_calls'] for c in target),
        final_target_unlatched=not long['target_latched_end'] and not long['target_active_end'])
    if enabled:
        checks['blocked_entries_full_two_slot_queue']=len(blocked)>0
        checks['all_enabled_entries_explained']=len(other)==0 and len(increments)+len(blocked)==len(target)
        checks['target_aging_decrement_observed']=len(target_age)>0
        checks['increment_minus_decay_accounts_for_end_pending']=len(increments)-len(target_age)==count(long['end_target'])
    elif target:
        checks['disabled_target_no_pending_or_watched_writes']=all(c['before']==c['after'] and c['write_start']==c['write_end'] and c['entry_yk']==1 and c['target_gate']['yk']==0 for c in target)
    else:
        checks['all_variant_visits_skip']=bool(obs['variants']) and all(v['option']&1 and v['next_pc']==obs['variant_target'] for v in obs['variants'])
    return dict(status='PASS' if all(checks.values()) else 'FAIL',checks=checks,calls=len(target),enabled=enabled,blocked=len(blocked),
        increments=len(increments),other_entries=len(other),target_age_events=target_age,all_age_events=age,
        target_pending_max=long['target_pending_max'],end_pending=count(long['end_target']),writes=len(writes),pending_writes=len(pending_changes),
        call_snapshots_checked=2*len(calls),age_pc_witnesses=sorted(age_pcs))

def worker(task):
    pn,image,spec,pattern,archive,expected=task
    try:
        require(sha256(archive.read_bytes())==expected,'long evidence digest')
        long,obs=read_zip(archive,'observations.json');require(long['sha256']==sha256(image),'long ROM mismatch')
        p,raw=prefix_replay(image,pn,spec,pattern,long)
        q=pending_replay(image,pn,long,obs)
        failures=[k for k,v in long['checks'].items() if not v]
        require(failures==['exact_prefix_actual_event_digests'],'unexpected original failed checks; no replacement')
        corrected=long['passed']+int(p['status']=='PASS')
        r=dict(original=dict(status=long['status'],passed=long['passed'],total=long['total'],archive=archive.name,sha256=expected),
            corrected=dict(passed=corrected,total=long['total']),prefix=p,pending=q,
            status='PASS' if corrected==long['total'] and q['status']=='PASS' else 'FAIL')
        return pn,r,raw
    except Exception as e:
        import traceback
        return pn,dict(status='FAIL',error=str(e),traceback=traceback.format_exc()),{}

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--rom-dir',type=Path,action='append',default=[]);ap.add_argument('--owner-search',action='store_true')
    ap.add_argument('--summary',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--workers',type=int,default=5)
    args=ap.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    summary=json.loads(args.summary.read_text())
    require(summary['runner_sha256']==sha256((ROOT/'tools/qualification/run_group03_profile_qspi_fault_lifetime.py').read_bytes()),'long runner changed')
    require(all(git_blob((ROOT/k).read_bytes())==v for k,v in PINS.items()),'source pin mismatch')
    pattern=json.loads((ROOT/PATTERN).read_text());specs=catalogue()
    found,_=find_images(args.rom_dir+(owner_roots() if args.owner_search else []),specs)
    report=dict(scope=__doc__,input_summary_sha256=sha256(args.summary.read_bytes()),runner_sha256=sha256(Path(__file__).read_bytes()),
        historic_native_coverage=417,additive_coverage=0,runtime_profiles_qualified=0,profiles={})
    raw={}
    tasks=[]
    for pn in EXPECTED:
        if pn in found:
            a=summary['profiles'][pn]['archive'];tasks.append((pn,found[pn][0],specs[pn],pattern,args.summary.parent/a['filename'],a['sha256']))
    with ProcessPoolExecutor(max_workers=max(1,min(args.workers,5))) as ex:
        for f in as_completed([ex.submit(worker,t) for t in tasks]):
            pn,r,o=f.result();report['profiles'][pn]=r;raw[pn]=o
            print(pn,r['status'],r.get('corrected'), 'queue', {k:r.get('pending',{}).get(k) for k in ('blocked','increments','target_pending_max','end_pending')}, 'extra',r.get('prefix',{}).get('removed_extra_edges'),flush=True)
            if r['status']!='PASS':print(r.get('error') or {'prefix':{k:v for k,v in r['prefix']['checks'].items() if not v},'pending':{k:v for k,v in r['pending']['checks'].items() if not v}},flush=True)
    for pn in EXPECTED:report['profiles'].setdefault(pn,dict(status='BLOCKED_ROM_MISSING'))
    vals=list(report['profiles'].values())
    report.update(corrected_passed=sum(r.get('corrected',{}).get('passed',0) for r in vals),corrected_total=sum(r.get('corrected',{}).get('total',0) for r in vals),
        replay_sessions=sum('prefix' in r for r in vals),replayed_passes=sum(r.get('prefix',{}).get('replayed_passes',0) for r in vals),
        added_observation_checks=sum(len(r.get('pending',{}).get('checks',{})) for r in vals),
        added_observation_checks_passed=sum(sum(r.get('pending',{}).get('checks',{}).values()) for r in vals),
        status='PASS' if all(r['status']=='PASS' for r in vals) else 'PARTIAL_OR_FAIL')
    target=args.out/f'GROUP03_PROFILE_QSPI_FAULT_REVALIDATION_{datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%fZ")}.zip'
    raws={k:(json.dumps(v,separators=(',',':'),sort_keys=True)+'\n').encode() for k,v in {'result.json':report,'prefix_observations.json':raw}.items()}
    with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED) as z:
        for k,v in raws.items():z.writestr(k,v)
        z.writestr('SHA256SUMS.txt',''.join(f'{sha256(v)}  {k}\n' for k,v in raws.items()))
    print(report['status'],report['corrected_passed'],report['corrected_total'],report['added_observation_checks_passed'],report['added_observation_checks'],report['replayed_passes'],target,flush=True)
    return 0 if report['status']=='PASS' else 1
if __name__=='__main__':raise SystemExit(main())

#!/usr/bin/env python3
"""Two natural ADC selector sweeps on exact ROMs; cross-pass access lifetime.

Runs 16 continuous MainLoop iterations per fresh session under unchanged
fixture inputs. No counter seeding, marker injection, or other host RAM edits.
Address-observation evidence, not full data-flow taint or semantic proof.
"""
import argparse
from collections import Counter, defaultdict
from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import zipfile

from group03_profile_loader import ROOT, catalogue, load_profile, new_profile_session, sha256, git_blob
from run_group03_profile_loader import CORE_PINS, defaults, find_images, owner_roots
from run_group03_profile_reset_entry import EXPECTED, FSYS, MAX_CLK, legacy
from run_group03_profile_mainloop import Trace, layout, boot, state_plus, architectural, check_scan, require, BASES
from cpu16sim import RAM_BASE

PASSES=16
PRECEDING_RUNNER='tools/qualification/run_group03_profile_mainloop.py'
PRECEDING_BLOB='f00b8021ce8e4009a48d05a7ac829e1f552d18b7'


def canonical_hash(obj):
    return sha256(json.dumps(obj,sort_keys=True,separators=(',',':')).encode())


def pass_state(cpu,entry):
    # A state snapshot must not alias cumulative mutable CPU event lists.
    s=deepcopy(state_plus(cpu,entry))
    return dict(architectural_sha256=canonical_hash(architectural(s)),
                full_observed_state_sha256=canonical_hash(s),pc=s['pc'],steps=s['steps'],clocks=s['clocks'],
                ram_sha256=s['ram_sha256'],full_memory_sha256=s['full_memory_sha256'],
                faults=s['faults'],irq_depth=s['isr_stack_depth'],edge_count=s['edges'])


def run_sequence(cpu,lay,profile,observe,retain_events):
    boot_steps,boot_clk=boot(cpu,lay)
    input_snapshot=deepcopy(cpu.adc_in)
    records=[]
    watched=[]
    for ix in range(PASSES):
        start_steps,start_clk=cpu.steps,cpu.clk
        irq_before=len(cpu.isr_log)
        t=Trace(cpu,lay,profile) if observe else None
        def run():
            require(((cpu.pk<<16)|cpu.pc)==lay['entry'],'iteration did not start at entry')
            cpu.run(start_clk+1)
            require(cpu.run(start_clk+MAX_CLK,stop_pc=lay['entry']),'iteration did not return before bound')
        if t:
            with t.observe():
                run()
        else:
            run()
        rec=dict(index=ix,steps=cpu.steps-start_steps,clocks=cpu.clk-start_clk,
                 irq_returns=len(cpu.isr_log)-irq_before,state=pass_state(cpu,lay['entry']),
                 host_adc_inputs_unchanged=cpu.adc_in==input_snapshot)
        if t:
            tr=t.summary()
            events=tr.pop('watched_events')
            pos=RAM_BASE+lay['counter']
            reads=[e for e in events if e['op']=='R' and e['a'] in (pos,pos+1) and
                   e['pc'] is not None and lay['start']<=e['pc']<lay['end'] and not e['irq']]
            counter=(reads[0]['v']<<8|reads[1]['v']) if len(reads)==2 and reads[0]['a']==pos and reads[1]['a']==pos+1 else None
            mask=lay['masks'][counter&7] if counter is not None else None
            checks=check_scan(tr,lay,profile)
            checks.update({
                'entry_boundary_and_one_scan':tr['first_pc']==lay['entry'] and tr['entry_count']==tr['scan_entry_count']==1 and rec['state']['pc']==lay['entry'],
                'instruction_clock_accounting':tr['instructions']==rec['steps']>0 and 0<rec['clocks']<=MAX_CLK,
                'counter_matches_natural_progression':counter==ix,
                'own_mask_drives_observed_selector':counter is not None and len(tr['sequences'])==(2 if mask else 1) and (not mask or tr['sequences'][1]['select']==mask&7),
                'no_active_frame_or_crank_cam_edges':rec['state']['irq_depth']==0 and rec['state']['edge_count']==0,
                'host_adc_inputs_unchanged':rec['host_adc_inputs_unchanged'],
                'aligned_own_fault_rows':all(c['valid_row'] for c in tr['fault_calls']),
            })
            rec.update(counter=counter,mask=mask,checks=checks,trace=tr,passed=sum(checks.values()),total=len(checks),
                       status='PASS' if all(checks.values()) else 'FAIL')
            if retain_events:
                watched.append(events)
        records.append(rec)
    return dict(boot_steps=boot_steps,boot_clocks=boot_clk,records=records,
                elapsed_steps=cpu.steps-boot_steps,elapsed_clocks=cpu.clk-boot_clk,watched=watched)


def cross_lifetime(records,watched,lay,profile):
    """Track latest observed ADC producer by byte across the pass boundaries.

    Any observed RAM write invalidates the prior producer even if the value
    remains equal. Every read site is grouped by originating phase/channel/
    selector/offset. Observed call/IRQ context and cross-pass reads are retained.
    No claim about uninstrumented direct-memory access or downstream taint.
    """
    live={}
    groups={}
    producer_events=0
    read_events=0
    cross_pass_reads=0
    mismatch=0
    unknown_origin_reads=0
    mux_expected={(32,sel,ch,off) for (ch,sel),off in profile.raw_mux}
    direct_expected={(48,0,ch,off) for ch,offs in lay['direct'].items() for off in offs}
    expected=mux_expected|direct_expected
    watched_off={k[-1] for k in expected}
    for key in sorted(expected):
        groups[key]=dict(phase=key[0],select=key[1],channel=key[2],offset=key[3],
                         producer_writes=0,consumer_reads=0,cross_pass_reads=0,mismatches=0,sites={})
    for r,events in zip(records,watched):
        ix=r['index']
        producers={s['event']:s for s in r['trace']['stores']}
        for e in events:
            off=e['a']-RAM_BASE
            if off not in watched_off:
                continue
            if e['op']=='W':
                live.pop(off,None)
                if e['i'] in producers:
                    s=producers[e['i']]
                    key=(s['phase'],s['select'],s['channel'],s['offset'])
                    require(key in expected,'unexpected ADC producer key')
                    groups[key]['producer_writes']+=1
                    producer_events+=1
                    live[off]=(ix,key,s['stored'],s['event'])
                continue
            if e['pc'] is None or lay['start']<=e['pc']<lay['end']:
                continue
            if off not in live:
                unknown_origin_reads+=1
                continue
            origin,key,stored,producer_event=live[off]
            g=groups[key]
            cross=ix>origin
            bad=e['v']!=stored
            read_events+=1
            cross_pass_reads+=int(cross)
            mismatch+=int(bad)
            g['consumer_reads']+=1
            g['cross_pass_reads']+=int(cross)
            g['mismatches']+=int(bad)
            site=(e['pc'],e['irq'])
            q=g['sites'].setdefault(site,dict(pc=e['pc'],irq_depth=e['irq'],reads=0,cross_pass_reads=0,mismatches=0,
                first=dict(producer_pass=origin,producer_event=producer_event,consumer_pass=ix,consumer_event=e['i'],value=e['v'],stored=stored)))
            q['reads']+=1
            q['cross_pass_reads']+=int(cross)
            q['mismatches']+=int(bad)
    rows=[]
    for g in groups.values():
        g['sites']=[g['sites'][k] for k in sorted(g['sites'])]
        rows.append(g)
    return dict(producer_events=producer_events,read_events=read_events,cross_pass_reads=cross_pass_reads,
                read_value_mismatches=mismatch,unknown_origin_reads=unknown_origin_reads,rows=rows,
                mux_pairs_with_observed_reads=sum(g['phase']==32 and g['consumer_reads']>0 for g in rows),
                mux_pairs_without_observed_reads=sum(g['phase']==32 and g['consumer_reads']==0 for g in rows))


def run_profile(image,pn,spec):
    p=load_profile(image,pn)
    lay=layout(image,pn,spec,p)
    a=run_sequence(new_profile_session(defaults(image),pn),lay,p,True,True)
    b=run_sequence(new_profile_session(defaults(image),pn),lay,p,False,False)
    observed=a['records']; baseline=b['records']
    expected={(ch,sel,off) for (ch,sel),off in p.raw_mux}
    sweep_cover=[]
    for start in (0,8):
        covered={(s['channel'],s['select'],s['offset']) for r in observed[start:start+8] for s in r['trace']['stores'] if s['phase']==32}
        sweep_cover.append(dict(start=start,covered_pairs=len(covered),expected_pairs=len(expected),match=covered==expected))
    lifecycles=cross_lifetime(observed,a['watched'],lay,p)
    checks={
        'two_full_natural_sweeps':len(observed)==PASSES,
        'all_mux_pairs_observed_in_each_sweep':all(v['match'] for v in sweep_cover),
        'natural_skip_slots':all(len(observed[i]['trace']['sequences'])==1 for i in (5,6,7,13,14,15)),
        'natural_select_order':[[s['select'] for s in r['trace']['sequences'][1:]] for r in observed]==([ [4],[6],[3],[5],[7],[],[],[] ]*2),
        'all_expected_mux_producers_twice':all(g['producer_writes']==2 for g in lifecycles['rows'] if g['phase']==32),
        'all_expected_direct_producers_sixteen_times':all(g['producer_writes']==16 for g in lifecycles['rows'] if g['phase']==48),
        'all_observed_producer_value_reads_match':lifecycles['read_value_mismatches']==0,
        'untraced_state_equal_each_pass':all(a['state']==b['state'] and a['steps']==b['steps'] and a['clocks']==b['clocks'] for a,b in zip(observed,baseline)),
        'unchanged_host_inputs':all(r['host_adc_inputs_unchanged'] for r in observed+baseline),
        'positive_cross_pass_observed_read_evidence':lifecycles['cross_pass_reads']>0,
    }
    out=dict(sha256=p.digest,layout=lay,candidate=a,untraced=b,lifetime=lifecycles,sweep_cover=sweep_cover,executions=2)
    if pn in BASES:
        z=run_sequence(legacy(image,pn),lay,p,True,False)
        out['legacy']=z
        out['executions']+=1
        checks.update({
            'legacy_architectural_state_equal_each_pass':all(x['state']['architectural_sha256']==y['state']['architectural_sha256'] for x,y in zip(observed,z['records'])),
            'legacy_raw_trace_equal_each_pass':all(all(x['trace'][k]==y['trace'][k] for k in ('instruction_sha256','bus_sha256','stores','fault_calls')) for x,y in zip(observed,z['records'])),
            'legacy_fault_label_equal_or_854_own_table_extension':all(x['state']['faults']==y['state']['faults'] or
               (pn=='05269854' and list(x['state']['faults'].values())==list(y['state']['faults'].values())) for x,y in zip(observed,z['records'])),
        })
    top_passed=sum(checks.values())+sum(r['passed'] for r in observed)
    top_total=len(checks)+sum(r['total'] for r in observed)
    out.update(checks=checks,passed=top_passed,total=top_total,status='PASS' if top_passed==top_total else 'FAIL')
    return out


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--rom-dir',type=Path,action='append',default=[])
    ap.add_argument('--owner-search',action='store_true')
    ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args()
    report=dict(scope='16 consecutive natural MainLoop iterations, two ADC mux sweeps; address access lifetime only',
        fsys=FSYS,passes_per_session=PASSES,max_model_clocks_per_pass=MAX_CLK,profiles={},
        historical_native_coverage=417,additive_coverage=0,runtime_profiles_qualified=0)
    watched={}
    try:
        pins=dict(CORE_PINS)
        pins[PRECEDING_RUNNER]=PRECEDING_BLOB
        report['core_blobs']={path:git_blob((ROOT/path).read_bytes()) for path in pins}
        require(report['core_blobs']==pins,'source blob mismatch')
        specs=catalogue()
        found,stats=find_images(args.rom_dir+(owner_roots() if args.owner_search else []),specs)
        report['search']=stats
        for pn in EXPECTED:
            if pn not in found:
                report['profiles'][pn]={'status':'BLOCKED_EXACT_ROM_MISSING'}
                continue
            image,origin=found[pn]
            try:
                result=run_profile(image,pn,specs[pn])
                watched[pn]=result['candidate'].pop('watched')
                result['untraced'].pop('watched')
                if 'legacy' in result: result['legacy'].pop('watched')
                report['profiles'][pn]=dict(result,provenance=origin)
                print(pn,result['status'],f"{result['passed']}/{result['total']}",
                      'sweep=',result['sweep_cover'],'cross-pass reads=',result['lifetime']['cross_pass_reads'],
                      'mux consumers=',result['lifetime']['mux_pairs_with_observed_reads'],flush=True)
            except Exception as exc:
                import traceback
                report['profiles'][pn]=dict(status='FAIL',error=f'{type(exc).__name__}: {exc}',traceback=traceback.format_exc())
                print(pn,'FAIL',exc,flush=True)
        results=list(report['profiles'].values())
        report['passed_checks']=sum(r.get('passed',0) for r in results)
        report['total_checks']=sum(r.get('total',0) for r in results)
        report['completed_execution_instances']=sum(r.get('executions',0) for r in results)
        report['completed_mainloop_passes']=PASSES*report['completed_execution_instances']
        report['status']='FAIL' if any(r['status']=='FAIL' for r in results) else ('PASS' if all(r['status']=='PASS' for r in results) else 'PARTIAL')
    except Exception as exc:
        report.update(status='FAIL',error=f'{type(exc).__name__}: {exc}')
    report['python']=sys.version
    for path in ('tools/qualification/group03_profile_loader.py','tools/qualification/group03_rom_catalogue.json',
                 'tools/qualification/run_group03_profile_loader.py','tools/qualification/run_group03_profile_reset_entry.py',
                 PRECEDING_RUNNER,'tools/qualification/run_group03_profile_adc_cadence.py'):
        report.setdefault('artifact_sha256',{})[path]=sha256((ROOT/path).read_bytes())
    args.out.mkdir(parents=True,exist_ok=True)
    stamp=datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%fZ')
    target=args.out/f'GROUP03_PROFILE_ADC_CADENCE_{stamp}.zip'
    raw=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode()
    traces=(json.dumps(watched,separators=(',',':'),sort_keys=True)+'\n').encode()
    with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED) as z:
        z.writestr('result.json',raw)
        z.writestr('watched_events.json',traces)
        z.writestr('SHA256SUMS.txt',sha256(raw)+'  result.json\n'+sha256(traces)+'  watched_events.json\n')
    print(f"{report['status']} {report.get('passed_checks')}/{report.get('total_checks')} sessions={report.get('completed_execution_instances')} passes={report.get('completed_mainloop_passes')}")
    print(f'{target}  SHA256={sha256(target.read_bytes())}')
    return {'PASS':0,'FAIL':1,'PARTIAL':2}[report['status']]


if __name__=='__main__':
    raise SystemExit(main())

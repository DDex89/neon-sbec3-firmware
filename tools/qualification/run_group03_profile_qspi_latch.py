#!/usr/bin/env python3
"""Natural P1487 lifetime during an extended candidate run, not hardware DTC proof.

Observe exact ReportFault entries, actual frame returns, option branch, row gate,
and target/pending RAM transitions. No direct call, RAM/ROM edits or fast-forward.
Compare stage 13 CPU state and stage 14 natural call, write and pass histories.
"""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor,as_completed
from datetime import datetime,timezone
import json
from pathlib import Path
import sys
import zipfile

from group03_profile_loader import ROOT,catalogue,load_profile,new_profile_session,sha256,git_blob
from run_group03_profile_loader import CORE_PINS,find_images,owner_roots
from run_group03_profile_reset_entry import EXPECTED,FSYS,MAX_CLK
from run_group03_profile_mainloop import layout,boot,require
from run_group03_profile_crank_running import PATTERN,PINS as RUN_PINS,run_pass,summary_state,sync_summary,canonical_hash
from run_group03_profile_fault_consumer import family,snapshot
from cpu16sim import RAM_BASE
from cpu16 import decode
from crank_cam_fixture import Timeline,edges_from_profile

CYCLES=48
INDEX=139
MAX_PASSES=400
SOURCE13=ROOT/'docs/evidence/b01-warm-pass-history-2026-12-11/originals'
PIN_HEAD='c026a839f62ef63203b4947e27656ffddf05cfff'
PINS=dict(RUN_PINS,**{
 'tools/qualification/run_group03_profile_crank_running.py':'066e3012296bc3b4c79bc4a72a0f2bf0988cd1d1',
 'tools/qualification/run_group03_profile_fault_consumer.py':None})
# The controlled-run helper is also pinned in main against the published blob.
PINS['tools/qualification/run_group03_profile_fault_consumer.py']='f9cb6b2f01baf49a0c5be2fc3c973f4fe368d0fa'

def baseline(pn):
    path=next(SOURCE13.glob(f'GROUP03_PROFILE_CRANK_RUNNING_20261218_222843_502258Z_{pn}_crank_ramp_150_1500.zip'))
    with zipfile.ZipFile(path) as z:
        require(z.testzip() is None,'baseline CRC')
        for line in z.read('SHA256SUMS.txt').decode().splitlines():
            h,n=line.split('  ');require(h==sha256(z.read(n)),'baseline manifest')
        return json.loads(z.read('result.json')),dict(filename=path.name,sha256=sha256(path.read_bytes()))

def observe(cpu,p,lay):
    attr=p.fault_table[INDEX*10+3]
    row=p.fault_table[INDEX*10:INDEX*10+10]
    ptr=p.fault_start+10*INDEX
    g=p.rf_addr
    for _ in range(3):g+=decode(cpu.mem,g).size
    gate=decode(cpu.mem,g)
    require(gate.mn=='BRCLR' and dict(gate.vals).get('mm')==0x80,'own gate decode')
    variant=0x1700e if p.part_number.startswith('052930') else 0x13dec
    vc=decode(cpu.mem,variant)
    require(vc.mn=='BRSET' and dict(vc.vals).get('hhll')==0x31d,'variant gate decode')
    target_call=0x17048 if p.part_number.startswith('052930') else 0x13e26
    fn=decode(cpu.mem,target_call)
    require(fn.mn=='JSR' and fn.target()==p.rf_addr,'target call decode')
    watch=set(lay['pending'])|{lay['latched']+row[5],lay['active']+row[5],lay['mil'],lay['ff'],lay['diag'],lay['last']}
    watch={RAM_BASE+a for a in watch}
    origstep,origwb=cpu.step,cpu.wb
    pc=None;frames=[];calls=[];writes=[];variants=[]
    paths=[]
    def sp():return cpu.sk<<16|cpu.sp
    def curpc():return cpu.pk<<16|cpu.pc
    def read16(a):return int.from_bytes(cpu.mem[a:a+2],'big')
    def step(a):
        nonlocal pc
        pc=a
        depth=len(cpu.isr_stack)
        if a==p.rf_addr:
            ix=(cpu.iy-p.fault_start)//10
            valid=0<=ix<208 and cpu.iy==p.fault_start+ix*10
            require(valid,'invalid natural ReportFault row')
            s=sp()
            require(RAM_BASE<=s+2<s+6<=RAM_BASE+0x1000,'fault frame outside RAM')
            ret=(((read16(s+2)&15)<<16)|read16(s+4))-2
            q=dict(index=ix,ptr=cpu.iy,entry_yk=cpu.yk,attributes=p.fault_table[10*ix+3],entry_clock=cpu.clk,
                entry_step=cpu.steps,entry_sp=s,return_pc=ret,irq_depth=depth,before=snapshot(cpu,lay,row),
                target_gate=None,freeze_calls=0,write_start=len(writes))
            frames.append(q)
            if ix==INDEX:paths.append([])
        if frames and frames[-1]['index']==INDEX and depth==frames[-1]['irq_depth']:
            paths[-1].append(a)
        if frames and a==lay['freeze'] and depth==frames[-1]['irq_depth']:frames[-1]['freeze_calls']+=1
        try:out=origstep(a)
        finally:pc=None
        if a==variant and cpu.iy==ptr:
            variants.append(dict(clock=cpu.clk,pc=a,next_pc=curpc(),irq_depth=depth,option=cpu.mem[0x31d]))
        if frames:
            q=frames[-1]
            if a==g and depth==q['irq_depth']:
                q['target_gate']=dict(pc=a,next_pc=curpc(),yk=cpu.yk,branch_taken=curpc()==gate.target())
            if cpu.ins.mn=='RTS' and curpc()==q['return_pc'] and sp()==q['entry_sp']+4 and depth==q['irq_depth']:
                q.update(after=snapshot(cpu,lay,row),carry=cpu.c,return_clock=cpu.clk,return_step=cpu.steps,
                    return_sp=sp(),write_end=len(writes))
                calls.append(frames.pop())
        return out
    def wb(a,v):
        a&=0xfffff
        if a in watch:
            before=cpu.mem[a];out=origwb(a,v)
            writes.append(dict(clock=cpu.clk,step=cpu.steps,pc=pc,offset=a-RAM_BASE,before=before,after=cpu.mem[a],
                requested=v&255,irq_depth=len(cpu.isr_stack),fault_frame=frames[-1]['index'] if frames else None))
            return out
        return origwb(a,v)
    cpu.step,cpu.wb=step,wb
    return dict(paths=paths,calls=calls,writes=writes,variants=variants,frames=frames,gate_pc=g,gate_target=gate.target(),gate_fallthrough=g+gate.size,
        variant_pc=variant,variant_target=vc.target(),variant_fallthrough=variant+vc.size,target_call_pc=target_call,
        cleanup=lambda:(delattr(cpu,'step'),delattr(cpu,'wb')))

def run_case(pn,image,origin,spec,pattern):
    p=load_profile(image,pn);lay=layout(image,pn,spec,p);fl=family(pn)
    baseline_r,baseline_info=baseline(pn)
    require(baseline_r['sha256']==p.digest,'baseline ROM mismatch')
    points=[(0,150),(720,1500),(720*CYCLES,1500)]
    tl=Timeline(points,FSYS);init,edges=edges_from_profile(pattern,1,1,0,tl,0,CYCLES)
    cpu=new_profile_session(dict(image=image,init_pins=init,edges=edges,timeline_points=points,start_deg=0,adc={'MapRaw':77},fsys=FSYS),pn)
    _,t0=boot(cpu,lay)
    checkpoint=t0+int(tl.clk(5*720));end=t0+int(tl.clk(CYCLES*720))
    obs=observe(cpu,p,fl)
    prefix=None;passes=[];prefix_count=None
    try:
        while cpu.clk<end:
            require(len(passes)<MAX_PASSES,'natural pass cap')
            run_pass(cpu,lay['entry'],cpu.clk+MAX_CLK)
            passes.append(dict(index=len(passes),clock=cpu.clk,steps=cpu.steps))
            if len(passes)%50==0:print(pn,len(passes),cpu.clk,flush=True)
            if prefix is None and cpu.clk>=checkpoint:
                prefix=summary_state(cpu,lay['entry'])
                prefix.update(event_sha256=canonical_hash(cpu.events),isr_sha256=canonical_hash(cpu.isr_log),oc_sha256=canonical_hash(cpu.oc_log))
                prefix_count=len(obs['calls'])
                prefix['passes']=len(passes)
    finally:obs.pop('cleanup')()
    old=baseline_r['candidate'];target=[c for c in obs['calls'] if c['index']==INDEX]
    pre_target=[c for c in obs['calls'][:prefix_count] if c['index']==INDEX]
    old_target=baseline_r['changed_row_calls'];row=p.fault_table[INDEX*10:INDEX*10+10];mask=row[4];enabled=bool(row[3]&0x80)
    history=SOURCE13/'GROUP03_PROFILE_QSPI_FAULT_LIFETIME_20261219_071200_512183Z_SUMMARY.json'
    require(sha256(history.read_bytes())=='26e4a027b37dffb6989e3ce05a847c3f8753946cf23c17f4d49417a4a7a3b10b','history pin')
    ref=json.loads(history.read_text())['profiles'][pn]['archive']
    path=SOURCE13/ref['filename']
    require(sha256(path.read_bytes())==ref['sha256'],'stage 14 archive pin')
    with zipfile.ZipFile(path) as z:
        prev=json.loads(z.read('result.json'))
        prior=json.loads(z.read('observations.json'))
    checks={
      'same_first_40_cycles_pass_boundaries':passes[:len(prev['passes'])]==prev['passes'],
      'same_first_40_cycles_fault_history':all([x for x in obs[k] if x[t]<=prev['end_clock']]==prior[k] for k,t in [('calls','return_clock'),('variants','clock'),('writes','clock')]),
      'complete_target_paths':len(target)==len(obs['paths']) and all(path[0]==p.rf_addr and decode(image,path[-1]).mn=='RTS' and path.count(fl['freeze'])==a['freeze_calls'] for a,path in zip(target,obs['paths'])),
      'exact_prefix_memory_steps_clocks':all(prefix[k]==old['final_state'][k] for k in ('ram_sha256','full_memory_sha256','steps','clocks','pc','fields')),
      'exact_prefix_irq_oc_digests':all(prefix[k]==old[k] for k in ('isr_sha256','oc_sha256')),
      'prefix_passes_equal':prefix['passes']==len(old['records']),
      'prefix_target_calls_equal':len(pre_target)==len(old_target) and all(a['entry_clock']==old['boot_clock']+sum(x['clocks'] for x in old['records'][:b['pass_index']])+b['clock'] and a['attributes']==b['attributes'] for a,b in zip(pre_target,old_target)),
      'all_natural_fault_frames_return':not obs['frames'],
      'target_own_callsite_frame_returns':all(a['return_pc']==obs['target_call_pc']+4 and a['return_sp']==a['entry_sp']+4 for a in target),
      'target_row_gate_actual_branch':all(a['target_gate'] and a['target_gate']['yk']==0 and a['target_gate']['branch_taken']==(not enabled) and a['target_gate']['next_pc']==(obs['gate_fallthrough'] if enabled else obs['gate_target']) for a in target),
      'own_variant_branch_actual':all(a['next_pc']==(obs['variant_target'] if a['option']&1 else obs['variant_fallthrough']) for a in obs['variants']),
      'target_call_count_matches_open_variant_gate':len(target)==sum(not a['option']&1 for a in obs['variants']),
      'all_edges_delivered':cpu.ei==len(edges) and [e for e in cpu.events if e[0]=='edge']==[('edge',a,pin,v) for _,pin,v,a in edges],
      'time_bound_natural_completion':cpu.clk>=end and len(passes)>prefix['passes'],
    }
    if not enabled:
        checks['disabled_entries_return_no_target_state_change']=all(a['carry']==0 and a['before']==a['after'] and a['freeze_calls']==0 for a in target)
    # Validate the first transition separately from repeated reports.
    if enabled:
        checks['first_latch_with_carry']=any(a['carry'] and not a['before']['latched']&mask and a['after']['latched']&mask and a['after']['active']&mask for a in target)
    def counts(a):
        pend=a['after']['pending']
        return max([pend[i+2] for i in (0,1) if pend[i]==INDEX] or [0])
    end_state=snapshot(cpu,fl,row)
    result=dict(pn=pn,sha256=p.digest,provenance=origin,baseline=baseline_info,stage14=ref,cycles=CYCLES,points=points,boot_clock=t0,target_clock=end,end_clock=cpu.clk,
        prefix=prefix,passes=passes,scope='natural candidate extended QSPI trace; call return not physical fault',row=list(row),enabled=enabled,variant_option=image[0x31d],
        target_count=len(target),variant_gate_visits=len(obs['variants']),prefix_target_calls=len(pre_target),target_pending_max=max([counts(a) for a in target] or [0]),
        target_successful_calls=sum(a['carry'] for a in target),target_latched_end=bool(end_state['latched']&mask),target_active_end=bool(end_state['active']&mask),
        end_target=end_state,all_fault_calls=len(obs['calls']),sync=sync_summary(cpu),checks=checks,passed=sum(checks.values()),total=len(checks),
        status='PASS' if all(checks.values()) else 'FAIL')
    return result,obs

def worker(task):
    pn,image,origin,spec,pattern=task
    try:return pn,*run_case(pn,image,origin,spec,pattern)
    except Exception as e:
        import traceback
        return pn,dict(status='FAIL',error=str(e),traceback=traceback.format_exc()),{}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--rom-dir',type=Path,action='append',default=[]);ap.add_argument('--owner-search',action='store_true');ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--workers',type=int,default=5);args=ap.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    require(all(git_blob((ROOT/k).read_bytes())==v for k,v in PINS.items()),'source pin mismatch')
    pattern=json.loads((ROOT/PATTERN).read_text());specs=catalogue();found,_=find_images(args.rom_dir+(owner_roots() if args.owner_search else []),specs)
    stamp=datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%fZ');summary=dict(scope=__doc__,source_head=PIN_HEAD,core_blobs=PINS,
        runner_sha256=sha256(Path(__file__).read_bytes()),historical_native_coverage=417,additive_coverage=0,runtime_profiles_qualified=0,profiles={})
    with ProcessPoolExecutor(max_workers=max(1,min(args.workers,5))) as ex:
        for f in as_completed([ex.submit(worker,(pn,*found[pn],specs[pn],pattern)) for pn in EXPECTED if pn in found]):
            pn,r,o=f.result();raw={k:(json.dumps(v,sort_keys=True,separators=(',',':'))+'\n').encode() for k,v in {'result.json':r,'observations.json':o}.items()}
            target=args.out/f'GROUP03_PROFILE_QSPI_LATCH_{stamp}_{pn}.zip'
            with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED) as z:
                for k,v in raw.items():z.writestr(k,v)
                z.writestr('SHA256SUMS.txt',''.join(f'{sha256(v)}  {k}\n' for k,v in raw.items()))
            compact={k:r[k] for k in ('status','error','traceback','checks','passed','total','target_count','variant_gate_visits','target_pending_max','target_successful_calls','target_latched_end','target_active_end','all_fault_calls','prefix_target_calls','enabled','variant_option','end_target') if k in r}
            compact['passes']=len(r.get('passes',[]));compact['archive']=dict(filename=target.name,sha256=sha256(target.read_bytes()),size=target.stat().st_size)
            summary['profiles'][pn]=compact
            print(pn,r['status'],r.get('passed'),r.get('total'),'passes',compact['passes'],'target',r.get('target_count'),'pending_max',r.get('target_pending_max'),'success',r.get('target_successful_calls'),flush=True)
            if r['status']!='PASS':print(r.get('error') or {k:v for k,v in r['checks'].items() if not v},flush=True)
    for pn in EXPECTED:summary['profiles'].setdefault(pn,dict(status='BLOCKED_EXACT_ROM_MISSING'))
    rr=list(summary['profiles'].values())
    summary.update(passed=sum(r.get('passed',0) for r in rr),total=sum(r.get('total',0) for r in rr),passes=sum(r.get('passes',0) for r in rr),
        sessions=sum('target_count' in r for r in rr),status='PASS' if all(r['status']=='PASS' for r in rr) else 'PARTIAL_OR_FAIL')
    target=args.out/f'GROUP03_PROFILE_QSPI_LATCH_{stamp}_SUMMARY.json';target.write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
    print(summary['status'],summary['passed'],summary['total'],summary['sessions'],summary['passes'],target,flush=True)
    return 0 if summary['status']=='PASS' else 1
if __name__=='__main__':raise SystemExit(main())

#!/usr/bin/env python3
"""Controlled exact-ROM ReportFault routine admission/threshold/dedup matrix.
No monitor reachability claim: start at actual post-reset state then use the
existing RawFrameCPU synthetic call interface, without scheduler/IRQ timing.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime,timezone
import hashlib,json
from pathlib import Path
import struct
import sys
import zipfile
from group03_profile_loader import ROOT,catalogue,load_profile,new_profile_session,sha256,git_blob
from run_group03_profile_loader import CORE_PINS,defaults,find_images,owner_roots
from run_group03_profile_reset_entry import EXPECTED,MAX_CLK
from cpu16 import decode
from cpu16sim import RAM_BASE

DELTA=(96,114,137,139,152)
CONTROLS=(33,19,65)
ROWS=DELTA+CONTROLS
SENTINEL=0xFFFFE
MAX_STEPS=10000

def family(pn):
    if pn.startswith('052930'):
        return dict(latched=0x78,active=0x163,mil=0x103,ff=0xc2,diag=0xe7,
                    pending=(0x183,0x184,0x185,0x186),last=0x9f,freeze=0x1f904)
    return dict(latched=0x77,active=0x133,mil=0xe9,ff=0xba,diag=0xdf,
                pending=(0x14d,0x14e,0x14f,0x150),last=0x98,freeze=0x1f85a)

def b(cpu,off): return cpu.mem[RAM_BASE+off]

def snapshot(cpu,lay,row):
    return dict(latched=b(cpu,lay['latched']+row[5]),active=b(cpu,lay['active']+row[5]),
        mil=b(cpu,lay['mil']),ff=b(cpu,lay['ff']),diag=b(cpu,lay['diag']),
        pending=[b(cpu,x) for x in lay['pending']],last=b(cpu,lay['last']))

def preserved(cpu):
    return dict(a=cpu.a,b=cpu.b,e=cpu.e,ix=cpu.ix,iy=cpu.iy,iz=cpu.iz,k=cpu.k(),sk=cpu.sk,sp=cpu.sp)

def call_observed(cpu,profile,lay,row,ptr):
    orig=cpu.step,cpu.rb,cpu.wb
    pc=None;pcs=[];reads=[];writes=[];min_stack=cpu.sk<<16|cpu.sp
    stack_top=min_stack+2
    digest=hashlib.sha256()
    def step(a):
        nonlocal pc,min_stack
        pc=a;pcs.append(a)
        digest.update(struct.pack('>I',a))
        try:return orig[0](a)
        finally:
            min_stack=min(min_stack,cpu.sk<<16|cpu.sp)
            pc=None
    def rb(a):
        v=orig[1](a);a&=0xfffff
        if ptr<=a<ptr+10:reads.append([pc,a-ptr,v])
        return v
    def wb(a,v):
        out=orig[2](a,v);a&=0xfffff
        writes.append([pc,a,v&255,cpu.mem[a]])
        return out
    cpu.step,cpu.rb,cpu.wb=step,rb,wb
    pre=snapshot(cpu,lay,row);regs=preserved(cpu);preclk=cpu.clk
    try: steps=cpu.call(profile.rf_addr,max_steps=MAX_STEPS)
    finally:del cpu.step,cpu.rb,cpu.wb
    post=snapshot(cpu,lay,row)
    nonstack=[w for w in writes if not min_stack<=w[1]<stack_top]
    return dict(steps=steps,carry=cpu.c,pc=(cpu.pk<<16)|cpu.pc,registers_preserved=regs==preserved(cpu),
                clock_unchanged=cpu.clk==preclk,instruction_sha256=digest.hexdigest(),
                row_reads=reads,freeze_calls=pcs.count(lay['freeze']),pc_count=len(pcs),
                nonstack_writes=nonstack,stack_writes=len(writes)-len(nonstack),stack_low=min_stack,
                before=pre,after=post)

def case(image,pn,index):
    p=load_profile(image,pn);lay=family(pn)
    cpu=new_profile_session(defaults(image),pn)
    if cpu.boot(MAX_CLK)!=EXPECTED[pn][1]:raise ValueError('boot boundary')
    row=p.fault_table[10*index:10*(index+1)]
    ptr=p.fault_start+index*10
    enabled=bool(row[3]&0x80);mil=bool(row[3]&0x40);threshold=row[1];mask=row[4]
    if not 1<=threshold<=64 or not mask:raise ValueError('unsupported threshold/mask')
    # Check own decoded first test and corresponding source map where present.
    a=p.rf_addr
    ins=[]
    for _ in range(4):
        i=decode(image,a);ins.append(i);a+=i.size
    gate=ins[-1]
    if gate.mn!='BRCLR' or dict(gate.vals).get('gggg')!=3 or dict(gate.vals).get('mm')!=0x80:
        raise ValueError('own entry gate decode differs')
    own=p.equates()
    pairs={'MilFaultCount':lay['mil'],'FreezeFrameFault':lay['ff'],'DiagStatusFlags':lay['diag'],
           'FaultPending1':lay['pending'][0],'FaultPending2':lay['pending'][1],
           'FaultPendingCount1':lay['pending'][2],'FaultPendingCount2':lay['pending'][3]}
    if not all(own.get(k,v)==v for k,v in pairs.items()):raise ValueError('own variable map conflicts')
    cpu.iy=ptr;cpu.yk=0
    initial=snapshot(cpu,lay,row)
    calls=[]
    for _ in range(threshold+1):
        calls.append(call_observed(cpu,p,lay,row,ptr))
    # Input state is untouched after Reset apart from argument register Y.
    tr=calls[threshold-1];last=calls[-1]
    checks={
        'exact_entry_attribute_gate':gate.mn=='BRCLR' and dict(gate.vals)['mm']==0x80,
        'initial_target_bits_clear':not (initial['active']&mask or initial['latched']&mask),
        'initial_pending_slots_clear':initial['pending']==[0,0,0,0],
        'return_and_registers_preserved':all(c['pc']==SENTINEL and c['registers_preserved'] for c in calls),
        'bounded_instruction_count':all(0<c['steps']<=MAX_STEPS and c['pc_count']==c['steps'] for c in calls),
        'no_scheduler_clock_advance':all(c['clock_unchanged'] for c in calls),
        'own_attribute_value_read_every_call':all(any(o==3 and v==row[3] for _,o,v in c['row_reads']) for c in calls),
        'no_success_before_threshold':all(c['carry']==0 and not(c['after']['active']&mask or c['after']['latched']&mask) for c in calls[:threshold-1]),
        'threshold_carry_and_bits':tr['carry']==int(enabled) and bool(tr['after']['active']&mask)==enabled and bool(tr['after']['latched']&mask)==enabled,
        'mil_count_changes_once_if_enabled_and_requested':tr['after']['mil']==(initial['mil']+int(enabled and mil))&255 and last['after']['mil']==tr['after']['mil'],
        'freeze_frame_path_only_at_threshold_if_requested':sum(c['freeze_calls'] for c in calls)==int(enabled and mil and not row[3]&8),
        'duplicate_does_not_mutate_functional_state':last['after']==tr['after'] and not last['nonstack_writes'] and last['carry']==int(enabled),
        'exact_pending_progress_or_disabled_no_pending':all(c['after']['pending']==([index,0,n,0] if enabled else initial['pending']) for n,c in enumerate(calls[:threshold-1],1)),
        'no_freeze_frame_change_without_gate':enabled and mil and not row[3]&8 or all(c['after']['ff']==initial['ff'] and c['after']['diag']==initial['diag'] for c in calls),
    }
    if enabled:
        checks['own_fault_list_and_pending_clear_at_threshold']=tr['after']['last']==index and tr['after']['pending']==initial['pending']
        if mil and not row[3]&8:
            checks['own_freeze_frame_id_and_update_flag']=tr['after']['ff']==index and bool(tr['after']['diag']&4)
    else:
        checks['disabled_gate_returns_without_any_nonstack_write']=all(not c['nonstack_writes'] and c['after']==initial and c['steps']==7 for c in calls)
    return dict(index=index,pcode=f'P{int.from_bytes(row[6:8],"big"):04X}' if any(row[6:8]) else None,
        row_hex=row.hex(),attribute=row[3],enabled=enabled,mil_requested=mil,threshold=threshold,offset=ptr,gate=dict(pc=gate.addr,raw=gate.raw.hex(),operand=dict(gate.vals)),
        initial=initial,calls=calls,checks=checks,passed=sum(checks.values()),total=len(checks),status='PASS' if all(checks.values()) else 'FAIL')

def worker(args):
    pn,image,origin=args
    try:
        cases=[case(image,pn,i) for i in ROWS]
        return pn,dict(provenance=origin,sha256=sha256(image),cases=cases,passed=sum(c['passed'] for c in cases),
            total=sum(c['total'] for c in cases),sessions=len(cases),calls=sum(len(c['calls']) for c in cases),
            status='PASS' if all(c['status']=='PASS' for c in cases) else 'FAIL')
    except Exception as e:
        import traceback
        return pn,dict(status='FAIL',error=str(e),traceback=traceback.format_exc())

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--rom-dir',type=Path,action='append',default=[]);ap.add_argument('--owner-search',action='store_true')
    ap.add_argument('--out',type=Path,required=True);ap.add_argument('--workers',type=int,default=3)
    args=ap.parse_args()
    report=dict(scope='controlled post-reset ReportFault synthetic routine calls; no natural monitor or physical qualification',profiles={},
        historical_native_coverage=417,additive_coverage=0,runtime_profiles_qualified=0)
    try:
        report['core_blobs']={p:git_blob((ROOT/p).read_bytes()) for p in CORE_PINS}
        if report['core_blobs']!=CORE_PINS:raise ValueError('core pin mismatch')
        found,stats=find_images(args.rom_dir+(owner_roots() if args.owner_search else []),catalogue());report['search']=stats
        tasks=[(pn,*found[pn]) for pn in EXPECTED if pn in found]
        with ProcessPoolExecutor(max_workers=max(1,min(args.workers,5))) as ex:
            for pn,r in ex.map(worker,tasks):
                report['profiles'][pn]=r
                print(pn,r['status'],r.get('passed'),r.get('total'),r.get('calls'),flush=True)
                if r['status']!='PASS':print(r.get('error') or [(c['index'],[k for k,v in c['checks'].items() if not v]) for c in r['cases'] if c['status']!='PASS'],flush=True)
        for pn in EXPECTED:
            report['profiles'].setdefault(pn,dict(status='BLOCKED_EXACT_ROM_MISSING'))
        rs=list(report['profiles'].values())
        report['passed_checks']=sum(r.get('passed',0) for r in rs);report['total_checks']=sum(r.get('total',0) for r in rs)
        report['sessions']=sum(r.get('sessions',0) for r in rs);report['routine_calls']=sum(r.get('calls',0) for r in rs)
        report['status']='FAIL' if any(r['status']=='FAIL' for r in rs) else ('PASS' if all(r['status']=='PASS' for r in rs) else 'PARTIAL')
    except Exception as e:report.update(status='FAIL',error=str(e))
    report['python']=sys.version
    report['runner_sha256']=sha256(Path(__file__).read_bytes())
    args.out.mkdir(parents=True,exist_ok=True)
    target=args.out/f'GROUP03_PROFILE_FAULT_CONSUMER_{datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%fZ")}.zip'
    raw=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode()
    with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED) as z:
        z.writestr('result.json',raw);z.writestr('SHA256SUMS.txt',sha256(raw)+'  result.json\n')
    print(report['status'],report.get('passed_checks'),report.get('total_checks'),report.get('sessions'),report.get('routine_calls'))
    print(f'{target} SHA256={sha256(target.read_bytes())}')
    return {'PASS':0,'PARTIAL':2,'FAIL':1}[report['status']]
if __name__=='__main__':raise SystemExit(main())

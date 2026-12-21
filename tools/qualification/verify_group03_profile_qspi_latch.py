#!/usr/bin/env python3
"""Offline replay of ROM-PROFILE-15 P1487 snapshots, instruction paths and writes."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
from group03_profile_loader import catalogue, load_profile, sha256, ROOT, git_blob
from run_group03_profile_loader import find_images
from run_group03_profile_qspi_latch import INDEX, PIN_HEAD, PINS, SOURCE13
from run_group03_profile_fault_consumer import family
from verify_group03_profile_qspi_fault_lifetime import read_zip, snapshot_map
from cpu16 import decode, CALLS

RUNNER = '008ef8f5181fca3e29635ddc13f501a79cc4ab5ee6be08c0c9a734188f29d655'
ENABLED = {'04887050','05293014AC'}

def validate_path(image, path, entry):
    if not path or path[0] != entry:
        return False
    stack = []
    for pos, pc in enumerate(path):
        op = decode(image, pc)
        if op is None:
            return False
        if op.mn == 'RTS':
            if not stack:
                return pos == len(path)-1
            allowed = {stack.pop()}
        elif op.mn in CALLS:
            stack.append(pc + op.size)
            allowed = {op.target()}
        else:
            allowed = {op.target()}
            if op.falls_through():
                allowed.add(pc + op.size)
        if pos+1 >= len(path) or path[pos+1] not in allowed:
            return False
    return False

def verify(image, pn, r, obs):
    profile = load_profile(image,pn)
    row = list(profile.fault_table[10*INDEX:10*INDEX+10])
    mask = row[4]
    fl = family(pn)
    enabled = pn in ENABLED
    calls, writes, paths = obs['calls'], obs['writes'], obs['paths']
    target = [c for c in calls if c['index']==INDEX]
    checks = {}
    checks['identity'] = (r['pn']==pn and r['sha256']==sha256(image) and row==r['row']
        and row[0]==139 and row[1]==27 and row[3]==(195 if enabled else 3) and row[6:8]==[20,135])
    checks['paths'] = len(paths)==len(target) and all(validate_path(image,path,profile.rf_addr) for path in paths)
    checks['frame_returns'] = bool(calls) and not obs['frames'] and all(
        c['return_sp']==c['entry_sp']+4 and c['entry_step']<c['return_step']
        and c['entry_clock']<c['return_clock'] for c in calls)
    checks['variant'] = (len(obs['variants'])>35 and all(v['option']==image[0x31d] and
        v['next_pc']==(obs['variant_target'] if pn=='05269854' else obs['variant_fallthrough'])
        for v in obs['variants']) and len(target)==(0 if pn=='05269854' else len(obs['variants'])))
    history = defaultdict(list)
    for c in calls:
        for key, field in [('write_start','before'),('write_end','after')]:
            history[c[key]].append(snapshot_map(c[field],fl,row))
    data = snapshot_map(calls[0]['before'],fl,row)
    for w in reversed(writes):
        data[w['offset']] = w['before']
    snapshots = continuity = True
    age = []
    slots = fl['pending']
    for i,w in enumerate(writes):
        snapshots &= all(data==s for s in history[i])
        a = w['offset']
        continuity &= data[a]==w['before'] and w['after']==w['requested']
        if a in slots[2:] and data[slots[slots.index(a)-2]]==INDEX and w['fault_frame'] is None:
            age.append(w)
        data[a]=w['after']
    checks['snapshots'] = (snapshots and all(data==s for s in history[len(writes)])
        and max(history)<=len(writes) and data==snapshot_map(r['end_target'],fl,row))
    checks['write_chain'] = continuity and bool(writes)
    checks['decay'] = len(age)==int(enabled) and all(decode(image,w['pc']).mn=='DEC'
        and w['before']==w['after']+1 for w in age)
    checks['frame_write_ownership'] = all(all(w['fault_frame']==INDEX and
        w['irq_depth']==c['irq_depth'] and w['pc'] in path and c['entry_step']<=w['step']<=c['return_step']
        for w in writes[c['write_start']:c['write_end']]) for c,path in zip(target,paths))
    def marked(s):
        return bool(s['latched']&mask),bool(s['active']&mask)
    def changed(c):
        return writes[c['write_start']:c['write_end']]
    def incs(c):
        return [w for w in changed(c) if w['offset'] in slots[2:] and decode(image,w['pc']).mn=='INC']
    increments = [w for c in target for w in incs(c)]
    checks['counter_opcodes'] = all(w['after']==w['before']+1 and
        dict(decode(image,w['pc']).vals).get('gggg')==w['offset'] for w in increments)
    checks['freeze_entry'] = all(path.count(fl['freeze'])==c['freeze_calls'] for path,c in zip(paths,target))
    checks['final_bits'] = marked(r['end_target'])==(enabled,enabled)
    result = dict(calls=len(target), total_calls=len(calls), passes=len(r['passes']), visits=len(obs['variants']),
        watched_writes=len(writes), snapshots=2*len(calls), age=age, increments=len(increments),
        carries=sum(c['carry'] for c in target), freeze_calls=sum(c['freeze_calls'] for c in target))
    if enabled:
        transitions = [i for i,c in enumerate(target) if marked(c['before'])==(False,False)
            and marked(c['after'])==(True,True)]
        checks['single_transition'] = len(transitions)==1
        if transitions:
            k = transitions[0]
            hit = target[k]
            before, after = hit['before'], hit['after']
            path = paths[k]
            blocked = [c for c in target[:k] if not incs(c)]
            checks['full_slots'] = (blocked==target[:11] and [c['before']['pending'][:2] for c in blocked]==[[183,44]]*7+[[18,44]]*4
                and all(c['before']==c['after'] and not changed(c) for c in blocked))
            checks['no_early_success'] = all(not c['carry'] and not c['freeze_calls']
                and marked(c['after'])==(False,False) for c in target[:k])
            checks['threshold'] = (len(increments)-len(age)==row[1] and len(incs(hit))==1
                and incs(hit)[0]['before']==26 and incs(hit)[0]['after']==27 and hit['carry']==1)
            checks['clear_own_slot'] = (before['pending'][0]==INDEX and before['pending'][2]==26
                and after['pending']==[0,before['pending'][1],0,before['pending'][3]])
            checks['list_and_mil'] = (after['last']==INDEX and after['mil']==before['mil']+1
                and sum(w['offset']==fl['mil'] and decode(image,w['pc']).mn=='INC' for w in changed(hit))==1)
            checks['freeze_request'] = (after['ff']==INDEX and bool(after['diag']&4) and hit['freeze_calls']==1)
            checks['duplicate'] = k+1<len(target) and all(c['carry']==1 and not c['freeze_calls']
                and c['before']==c['after'] and not changed(c) for c in target[k+1:])
            f = fl['freeze']
            checks['capture_priority_exit'] = (f in path and f+10 in path and
                decode(image,f+10).mn=='LBLS' and path[path.index(f+10)+1]==decode(image,f+10).target()
                and f+14 not in path)
            checks['priority_instructions'] = (decode(image,f+8).mn=='CMPA'
                and dict(decode(image,f+8).vals).get('ff')==(0xd7 if pn.startswith('052930') else 0xcf)
                and decode(image,f+14).mn=='STAA' and decode(image,decode(image,f+10).target()).mn=='PULM')
            checks['single_mil_increment'] = sum(w['offset']==fl['mil'] for c in target for w in changed(c))==1
            checks['target_writes_at_threshold'] = all(any(w['offset']==offset and w['after']==value
                and decode(image,w['pc']).mn==mn for w in changed(hit)) for offset,value,mn in [
                (fl['latched']+row[5],before['latched']|mask,'STAB'),
                (fl['active']+row[5],before['active']|mask,'STAB'),
                (fl['ff'],INDEX,'STAA'), (slots[2],0,'CLR')])
            result.update(first_success=k+1, blocked=len(blocked), duplicates=len(target)-k-1,
                threshold_frame=hit, threshold_writes=changed(hit), capture_pc=f,
                capture_path=path[path.index(f):path.index(f)+7] if f in path else [],
                mainloop_pass_1based=next(p['index']+1 for p in r['passes'] if p['clock']>=hit['return_clock']))
    else:
        checks['control'] = (not increments and all(not c['carry'] and c['before']==c['after']
            and not changed(c) and not c['freeze_calls'] and c['target_gate']['branch_taken']
            and len(path)==7 for c,path in zip(target,paths)))
    return dict(result, checks=checks, status='PASS' if all(checks.values()) else 'FAIL')

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--rom-dir',type=Path,action='append',required=True)
    ap.add_argument('--summary',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args()
    summary=json.loads(args.summary.read_text())
    pins=dict(PINS)
    pins['tools/qualification/verify_group03_profile_qspi_fault_lifetime.py']='59632929e3a07593a3cc4814bb1355067246de03'
    if not all(git_blob((ROOT/k).read_bytes())==v for k,v in pins.items()):
        raise ValueError('source mismatch')
    if sha256(Path(__file__).with_name('run_group03_profile_qspi_latch.py').read_bytes())!=RUNNER or summary['runner_sha256']!=RUNNER or summary['source_head']!=PIN_HEAD:
        raise ValueError('runner mismatch')
    found,_=find_images(args.rom_dir,catalogue())
    profiles={}
    for pn in sorted(summary['profiles']):
        ref=summary['profiles'][pn]['archive']
        path=args.summary.parent/ref['filename']
        if sha256(path.read_bytes())!=ref['sha256']:
            raise ValueError('archive mismatch')
        r,obs=read_zip(path,'observations.json')
        profiles[pn]=q=verify(found[pn][0],pn,r,obs)
        print(pn,q['status'],[k for k,v in q['checks'].items() if not v])
    checks=[v for q in profiles.values() for v in q['checks'].values()]
    ok=all(checks) and set(profiles)=={'04887050','04887051','05293013AC','05293014AC','05269854'} and summary['status']=='PASS'
    receipt=dict(source_head=PIN_HEAD, verifier_sha256=sha256(Path(__file__).read_bytes()),
        input_sha256=sha256(args.summary.read_bytes()), profiles=profiles,passed=sum(checks),total=len(checks),
        status='PASS' if ok else 'FAIL',native_sessions_added_by_verifier=0,additive_coverage=0,runtime_profiles_qualified=0)
    args.out.write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
    print(receipt['status'],sum(checks),len(checks))
    return int(not ok)

if __name__=='__main__':
    raise SystemExit(main())

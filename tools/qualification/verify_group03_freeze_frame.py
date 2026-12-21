"""Replay the watched byte history and compare with stage 15 and controlled calls."""
import argparse
import json
from collections import Counter,defaultdict
from pathlib import Path
from zipfile import ZipFile
from run_group03_freeze_frame import (HEAD, SUMMARY, PIN, SOURCE13, sha256, catalogue,
    find_images, require, load_profile, family)
from cpu16 import decode

def read(path, member):
    with ZipFile(path) as z:
        require(z.testzip() is None,'CRC')
        raw=z.read(member)
        require(z.read('SHA256SUMS.txt').decode()==sha256(raw)+'  '+member+'\n','manifest')
        return json.loads(raw)

def audit(pn,image,r,m,ref):
    fl=family(pn)
    profile=load_profile(image,pn)
    b=pn.startswith('052930')
    base=0xd7 if b else 0xcf
    offsets=list(range(base,base+14))+[fl['ff']-1,fl['ff'],fl['diag'],fl['mil']]
    checks={}
    checks['identity']=r['pn']==pn and r['sha256']==sha256(image)==m['image_sha256'] and r['offsets']==offsets and r['source_head']==HEAD
    checks['runner']=r['runner_sha256']==sha256(Path(__file__).with_name('run_group03_freeze_frame.py').read_bytes())
    path=SOURCE13/ref['filename']
    require(sha256(path.read_bytes())==ref['sha256'],'baseline digest')
    with ZipFile(path) as z:
        old=json.loads(z.read('result.json'))
        obs=json.loads(z.read('observations.json'))
    passes=r['passes']
    checks['pass_history']=r['same_prefix'] and len(old['passes'])==332 and all(
        {k:new[k] for k in ('index','clock','steps')}==prior for new,prior in zip(passes,old['passes']))
    checks['completion']=(len(passes)>332 and passes[-2]['clock']<r['deadline']<=r['end_clock']==passes[-1]['clock']
        and r['edges'][0]==r['edges'][1]>0 and r['points'][-1]==[54*720,1500])
    writes=r['writes']
    watched={fl['ff'],fl['diag'],fl['mil']}
    checks['baseline_writes']=([w[:2]+w[3:] for w in writes if w[2] and w[2]<=332 and w[4] in watched]==
        [[w[k] for k in ('step','clock','pc','offset','before','after','requested')] for w in obs['writes'] if w['offset'] in watched])
    states=defaultdict(list)
    for record in passes+r['events']:
        states[record['write_index']].append(record['state'])
    data=r['initial'][:]
    valid=consistent=True
    for i,w in enumerate(writes):
        consistent &= all(data==s for s in states[i])
        step,clock,n,pc,off,pre,post,req=w
        j=offsets.index(off)
        valid &= data[j]==pre and post==req and (i==0 or step>=writes[i-1][0])
        data[j]=post
    checks['write_replay']=valid and data==r['final']
    checks['snapshots']=consistent and all(data==s for s in states[len(writes)]) and max(states)==len(writes)
    events=r['events']
    counts=Counter(e['event'] for e in events)
    captures=[e for e in events if e['event']=='capture']
    branches=[e for e in events if e['event']=='priority_branch']
    returns=[e for e in events if e['event']=='capture_rts']
    checks['balanced']=len(captures)==len(branches)==len(returns)
    checks['baseline_captures']=[e['b'] for e in captures if e['iteration']<=332]==[c['index'] for c in obs['calls'] if c['freeze_calls']]
    checks['no_unobserved_frame_writer']=sum(w[4] in offsets[:14] for w in writes)==(0 if pn=='05269854' else 14)
    results=[]
    decisions=True
    for en,br,ret in zip(captures,branches,returns):
        row=en['b']
        record=profile.fault_table[row*10:row*10+10]
        priority=en['a']
        before=en['state'][:14]
        after=ret['state'][:14]
        branch=decode(image,br['pc'])
        replaced=priority>before[0]
        ws=writes[en['write_index']:ret['write_index']]
        decisions &= (en['step']<br['step']<ret['step'] and en['sp']==ret['sp'] and
            en['pc']==fl['freeze'] and br['pc']==en['pc']+10 and branch.mn=='LBLS'
            and br['next']==(br['pc']+branch.size if replaced else branch.target())
            and decode(image,ret['pc']).mn=='RTS' and priority==record[3]&7==3
            and en['state'][15]==row and bool(en['state'][16]&4))
        if replaced:
            decisions &= sorted(w[4] for w in ws)==offsets[:14] and after[:2]==[priority,row] and all(
                decode(image,w[3]).mn in ('STAA','STAB') and dict(decode(image,w[3]).vals).get('ff',dict(decode(image,w[3]).vals).get('gggg'))==w[4] for w in ws)
        else:
            decisions &= not ws and before==after
        results.append(dict(iteration=en['iteration'],row=row,dtc='P'+bytes(record[6:8]).hex().upper(),
            priority=priority,previous_owner=before[1],owner=after[1],writes=len(ws),branch_next=br['next']))
    checks['priority_and_stores']=decisions
    checks['owner_retained']=all(p['state'][:14]==r['final'][:14] for p in passes if not captures or p['index']+1>=captures[0]['iteration'])
    checks['flag_lifetime']=all(bool(p['state'][16]&4)==bool(captures and p['index']+1>=captures[0]['iteration']) for p in passes)
    checks['zero_count']=all(p['state'][14]==0 for p in passes)
    checks['matrix']=m['counts']==dict(unchanged=56,replace=10,priority_only=6) and m['cases']==72 and m['calls']==209
    cases=[c for c in m['records'] if 'outcome' in c]
    seen=set()
    ok=True
    for c in cases:
        pre,post=c['before'],c['after']
        a,row=c['priority'],c['row']
        seen.add((pre[0],a,row))
        if a>=5 or a<=pre[0]:
            ok &= pre==post and not c['writes']
        elif row==pre[1]:
            ok &= post==[a]+pre[1:] and c['writes']==[0]
        else:
            ok &= post[:2]==[a,row] and c['writes']==list(range(14))
    checks['matrix_replay']=ok and len(seen)==len(cases)==72
    reset,clear=m['lifecycle'][-2:]
    checks['reset']=reset['after']['frame']==reset['before']['frame'] and not reset['frame_writes'] and not reset['after']['flags']&4 and reset['after']['request']==reset['before']['request']
    checks['clear']=clear['after']['frame']==[0]*14 and clear['frame_writes']==list(range(14)) and clear['after']['request']==clear['after']['count']==0
    return dict(checks=checks,passes=len(passes),events=counts,writes=len(writes),captures=results,final=r['final'],
        controlled_counts=m['counts'],controlled_reset=reset,controlled_clear=clear,
        status='PASS' if all(checks.values()) else 'FAIL')

def json_from_baseline(prior):
    with ZipFile(SOURCE13/prior['archive']['filename']) as z:
        return json.loads(z.read('observations.json'))['calls']

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--rom-dir',type=Path,action='append',required=True)
    ap.add_argument('--traces',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args()
    require(sha256(SUMMARY.read_bytes())==PIN,'stage 15 pin')
    found,_=find_images(args.rom_dir,catalogue())
    matrix=args.traces/'G03_FREEZE_PRIORITY.zip'
    m=read(matrix,'matrix.json')
    require(m['script_sha256']==sha256(Path(__file__).with_name('test_group03_freeze_priority.py').read_bytes()),'matrix script')
    response=args.traces/'G03_FREEZE_RESPONSE.json'
    probe=json.loads(response.read_bytes())
    require(probe['script_sha256']==sha256(Path(__file__).with_name('test_group03_freeze_response.py').read_bytes()),'response script')
    profiles={}
    hashes={f.name:sha256(f.read_bytes()) for f in (matrix,response)}
    for pn,prior in json.loads(SUMMARY.read_bytes())['profiles'].items():
        z=args.traces/f'G03_FREEZE_54_{pn}.zip'
        hashes[z.name]=sha256(z.read_bytes())
        r=read(z,'trace.json')
        q=audit(pn,found[pn][0],r,m['profiles'][pn],prior['archive'])
        block=probe['profiles'][pn]
        owner=r['final'][1]
        image=found[pn][0]
        p=load_profile(image,pn)
        addr=0xf827d if pn.startswith('052930') else 0xf8263
        q['checks']['controlled_response_identity']=(block['sha256']==r['sha256'] and
            block['owner']==owner and block['request']==r['final'][15] and block['frame'][:2]==r['final'][:2])
        q['checks']['response_buffer']=(block['response_address']==addr and {addr,addr+1}<=set(block['writes'])
            and block['response_word']==(p.fault_table[owner*10+6:owner*10+8].hex().upper() if owner else '0000'))
        q['checks']['response_reads']=(0xf8000+family(pn)['ff'] not in block['reads'] and
            (not owner or {0xf8000+r['base']+1,p.fault_start+10*owner+6,p.fault_start+10*owner+7}<=set(block['reads'])))
        q['checks']['no_extra_capture_or_clear']=(not any(q['events'].get(k) for k in ('obd','select','clear'))
            and len(q['captures'])==sum(c['freeze_calls'] for c in json_from_baseline(prior)))
        q['checks']['metadata_writes']=[w[6] for w in r['writes'] if w[2] and w[4]==family(pn)['ff']]==[c['row'] for c in q['captures']]
        q['checks']['boot_boundary']=r['boot']==[0]*18 and r['boot_clock']<r['passes'][0]['clock']
        q['status']='PASS' if all(q['checks'].values()) else 'FAIL'
        q['controlled_response_word']=block['response_word']
        profiles[pn]=q
        print(pn,q['status'],[k for k,v in q['checks'].items() if not v],q['captures'])
    checks=[v for q in profiles.values() for v in q['checks'].values()]
    result=dict(profiles=profiles,files=hashes,head=HEAD,verifier_sha256=sha256(Path(__file__).read_bytes()),
        passed=sum(checks),total=len(checks),status='PASS' if all(checks) else 'FAIL',
        historical_coverage=417,additive_coverage=0,runtime_profiles_qualified=0)
    args.out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(result['status'],sum(checks),len(checks))
    return int(not all(checks))

if __name__=='__main__':
    raise SystemExit(main())

#!/usr/bin/env python3
"""Read-only audit of exact RATIO08 R2 evidence; never executes archive code."""
import argparse, collections, csv, hashlib, io, json, zipfile
from pathlib import Path
ARCHIVE_SHA='87829338fbfb564d04f7b11acc2eda795b75d63aa05ab82f59d9222b1a0680fd'
RUNNER_BLOB='12dbca4818ba523846b9988b8502de180411b3c5'

def require(ok,msg):
    if not ok: raise ValueError(msg)
def sha(b): return hashlib.sha256(b).hexdigest()
def blob(b): return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def direction(a,b): return 'up' if a<b else 'down' if a>b else 'hold'
def reference(w,t,k):
    delta=t-w
    return w+(1 if delta>=0 else -1)*((abs(delta)*k+255)//256)

def audit(path, prior=None):
    raw=path.read_bytes();require(sha(raw)==ARCHIVE_SHA,'archive pin mismatch')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist(); require(len(names)==len(set(names))==6 and z.testzip() is None,'archive members/CRC')
        sums=[line.split() for line in z.read('SHA256SUMS.txt').decode().splitlines()]
        require(len(sums)==5 and {n for h,n in sums}==set(names)-{'SHA256SUMS.txt'},'member manifest coverage')
        require(all(sha(z.read(n))==h for h,n in sums),'member hash')
        require(blob(z.read('runner.py'))==RUNNER_BLOB,'runner pin')
        o=json.loads(z.read('tcc_ratio08_observations.json'));s=json.loads(z.read('summary.json'))
        rows=list(csv.DictReader(io.StringIO(z.read('trace.csv').decode())))
    require(s['status']=='NATIVE_TCC_RATIO_DOWNWARD_OBSERVATION_PASS' and s['newNativeExecutions']==1 and s['nativeAttempted'] and s['run_ok'],'original status/scope')
    require(dict(collections.Counter(r['event'] for r in rows))==s['events'],'trace histogram')
    require(all(int(a['clock'])<=int(b['clock']) for a,b in zip(rows,rows[1:])),'trace clock order')
    require(rows[0]['event']=='BOOT' and rows[-1]['event']=='END','complete episode boundaries')
    require(not s['cam_errors'] and not s['division_overflows'],'recorded execution errors')
    require(s['counts']['captures']==s['counts']['ic3_entries']==s['vector43_returns']==s['planned_captures']==780 and not s['counts'].get('capture_overruns',0),'capture chain')
    require(not o['incomplete_monitor'] and not o['incomplete_blends'] and not o['later_ratio_stores'],'incomplete or later store')
    pairs=o['monitor_pairs']; blends=o['blends']; bounds=[r for r in rows if r['event'] in ('MONITOR_IN','MONITOR_OUT')]
    require(len(pairs)==377 and len(blends)==len(bounds)==754,'record counts')
    groups={ch:[] for ch in ('ratio','tps')}
    for i,p in enumerate(pairs):
        a,b=bounds[2*i:2*i+2]; require(a['event']=='MONITOR_IN' and b['event']=='MONITOR_OUT','boundary order')
        require(int(a['clock'])==p['clock'] and int(b['clock'])==p['return_clock'] and int(a['stage'])==int(b['stage'])==p['stage'],'boundary clock/stage')
        require(p['records_start']==2*i and p['records_end']==2*i+2,'blend indexes')
        if i: require(pairs[i-1]['return_clock']<p['clock'],'monitor overlap')
        for r,ch,field,inp,off,pc in zip(blends[2*i:2*i+2],('tps','ratio'),('tps_word','ratio_word'),('relative','ratio'),(0x294,0x290),(0x168c0,0x168dc)):
            require(r['channel']==ch and r['offset']==off and r['call_pc']==pc and r['monitor_clock']==p['clock'] and r['stage']==p['stage'],'blend identity')
            require(p['clock']<=r['clock']<=r['store_clock']<=r['store_end_clock']<=p['return_clock'],'blend clock order')
            require(r['old_memory']==r['old_at_store']==p[field]==int(a['filtered_'+ch]),'old word disagreement')
            require(r['stored']==r['pre_store']==p[field+'_out']==int(b['filtered_'+ch]),'stored word disagreement')
            require(r['input_byte']==p[inp]==p[inp+'_out']==int(a[inp])==int(b[inp]),'target byte disagreement')
            require(r['target']==256*r['input_byte'] and r['coefficient']==25,'target/coefficient')
            require(r['old']==r['push_memory']==r['old_memory'] and r['pushed_target']==r['target'],'pre-push operands')
            require(r['push_pc']==pc-6 and p['clock']<=r['push_clock']<r['clock'],'push identity/clock')
            require(r['call_d']==((r['coefficient']<<8)|(r['old']&255)),'A/D alias pattern')
            require(r['comparable'] is True and r['match'] is True and r['reference']==reference(r['old'],r['target'],r['coefficient']) and r['direction']==direction(r['old'],r['stored']),'owner comparison')
            require(r['stored']==reference(r['old_memory'],r['target'],r['coefficient']),'recomputed output mismatch')
            groups[ch].append(r)
        require(blends[2*i]['store_end_clock']<=blends[2*i+1]['clock'],'channel order')
    result={}
    for ch,g in groups.items():
        require(all(a['stored']==b['old_memory'] for a,b in zip(g,g[1:])),'word continuity')
        result[ch]={'comparisons':len(g),'directions':dict(collections.Counter(direction(r['old_memory'],r['stored']) for r in g)), 'originalComparable':sum(r['comparable'] for r in g),'originalMatches':sum(r['match'] is True for r in g),'aliasPatternMatches':len(g),'continuity':len(g)-1,'inputs':sorted({r['input_byte'] for r in g}),'firstDown':next(({k:r[k] for k in ('clock','stage','old_memory','target','coefficient','stored')} for r in g if r['stored']<r['old_memory']),None),'stageDirections':{str(stage):dict(collections.Counter(direction(r['old_memory'],r['stored']) for r in g if r['stage']==stage)) for stage in sorted({r['stage'] for r in g})}}
    prior_comparison=None
    if prior is not None:
        with zipfile.ZipFile(prior) as z, zipfile.ZipFile(path) as r2:
            require(sha(prior.read_bytes())=='0622690d2cffccfbc6531083c6c17670a581c26ff9b7223b6c365763ea1f77e1','prior archive pin')
            require(z.read('trace.csv')==r2.read('trace.csv'),'trace differs from R1')
            old=json.loads(z.read('tcc_ratio08_observations.json'))
            require(old['monitor_pairs']==pairs,'monitor pairs differ from R1')
            fields=('channel','offset','call_pc','clock','stage','monitor_clock','target','coefficient','input_byte','old_memory','pre_store','store_clock','old_at_store','stored','store_end_clock')
            require(len(old['blends'])==len(blends) and all(all(a[k]==b[k] for k in fields) for a,b in zip(old['blends'],blends)),'common observations differ from R1')
            prior_comparison=dict(traceExact=True,monitorPairsExact=len(pairs),commonBlendRecordsExact=len(blends),fieldsPerBlend=len(fields))
    return dict(priorComparison=prior_comparison,status='INDEPENDENT_R2_OPERAND_STORE_PASS',originalStatus=s['status'],originalRunOk=s['run_ok'],archiveSHA256=sha(raw),archiveBlob=blob(raw),archiveBytes=len(raw),crcMembers=6,manifestMembers=5,traceRows=len(rows),monitorPairs=len(pairs),outputComparisons=len(blends),laterRatioStores=0,channels=result,ownerCompletedModelTrajectories=1,originalReportedNativeExecutions=s['newNativeExecutions'],reviewerNativeExecutions=0,additiveGlobalCoverage=0,scope='Uses actual recorded pre-push D/E and pre/post-store values; not a direct stack memory capture. No new unique scenario or physical qualification.')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('--prior',type=Path);args=p.parse_args();print(json.dumps(audit(args.archive,args.prior),indent=2))

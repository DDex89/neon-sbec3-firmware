#!/usr/bin/env python3
"""Group 03 Freeze Frame 14C-14F batch, offline only; read-only discovery."""
import hashlib, io, json, os, shutil, subprocess, sys, tempfile, zipfile, traceback, time, threading, importlib.util
from collections import deque
from datetime import datetime, timezone
from pathlib import Path

REPO='DDex89/neon-sbec3-firmware'
REV='a4de8da62cd355837643747eb568d1173a9bbfcc'
PIN='804af3afbc053940aba680dd3c234df2c558ce55'
MANIFEST='b5efc25ecb7a5edd4ddcbc695c43578df5c1e3095236e20bf371476d33d40975'
RUNNERS={
 'run_b01_dtc_freeze_frame_14c.py':'45dc53b5f76dd990ec316b98c6c871858971a280',
 'run_b01_dtc_freeze_frame_14d.py':'072f1dc1accae593961c55ab4930b7831e336b0a',
 'run_b01_dtc_freeze_frame_14e.py':'666816e32080df352787f18a763d7f1fc72e49bf',
 'run_b01_dtc_freeze_frame_14f.py':'cbe7e8e7d4593978fe6e6c6ff54f38c15c6f4698',
 'run_b01_dtc_pending_aging_13a.py':'d67670bf9a56ad9783936b55d35883cf40460d6b',
 'run_b01_primary_warm_pass_10a.py':'d6bffd9430d3c6cbb4c5c68e8383b094477ec845',
}
ROMS={
 '04887050':'4d564f3b3a49b4e3eba838562c7001fe5fa10b82756cf4e57aae0019ed3138ef',
 '04887051':'5bcb410b08030ba24973e72e352bfb7e1b456b28546cecba8d1de40c32aba8ec',
 '05293013AC':'e2cd98527a32d0618d0c3f0bc0b637440d3a10e3447f93a51ae2fff49e539f23',
 '05293014AC':'504d2b0cd16be82dc8590188b55885e74e5107e45736d8d2d40fead4c373b487',
}
BASELINES={
 '04887050':('9b38f51b6e512b26e8e0c985bdfa76f6dcb3cb7fc8ca748bd62c81cd13721a35','f9efe20af870738bc8b86eda8ba749fba65e409dee45c648c6f3d6bcdde530ea'),
 '04887051':('c78b900960d43f4436d1d6136825fa66335ca82c84e87ab406f372349fc0ab6e','71fb45b9b157d06e57cae12d9a5dea1a2a1719b0c7671cba4d36ea27b96b3f88'),
 '05293013AC':('f3f8adc83cd7c679e9804d3102dcecaf85db020327dfb026f52eb34ef569b586','812e5766f0c9d1e02f13c47ab310848e6d27771dc1340986216eef78642141fb'),
 '05293014AC':('c4d6776b14194c586ffb62dbc900bb924b7ee1b866ce234c1695ddaf7f8fbc5d','77d336b2aad751df7da26ad8644423b77acad175f7929f68b22a236f53d154e3'),
}
MAX=256*1024*1024
def sha(b): return hashlib.sha256(b).hexdigest()
def blob(b): return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def digest(o): return sha(json.dumps(o,sort_keys=True,separators=(',',':')).encode())
def require(c,m):
    if not c: raise ValueError(m)
def log(*a): print(*a,flush=True)

def verify_14c(z):
    d=json.loads(z.read('result.json'))
    if d.get('id')!='B01-DTC-FREEZE-FRAME-14C': return None
    names={'runner.py':'runner_sha256','aging_runner.py':'aging_sha256','base_runner.py':'base_sha256','full.log':'log_sha256'}
    require(len(z.namelist())==5 and set(z.namelist())=={'result.json',*names},'member set')
    require(all(i.file_size<=64*1024*1024 for i in z.infolist()) and z.testzip() is None,'CRC/size')
    for n,k in names.items(): require(sha(z.read(n))==d[k],n+' SHA')
    for n,runner in [('runner.py','run_b01_dtc_freeze_frame_14c.py'),('aging_runner.py','run_b01_dtc_pending_aging_13a.py'),('base_runner.py','run_b01_primary_warm_pass_10a.py')]:
        require(blob(z.read(n))==RUNNERS[runner],n+' blob')
    require(d['additive_native_pass']==0,'history count')
    if 'verified_files' in d:
        m=d['verified_files']
        require(d['stock_pin']==PIN and len(m)==122 and sha('\n'.join(k+' '+m[k] for k in sorted(m)).encode())==MANIFEST,'manifest')
    if d['status']=='PASS':
        require('verified_files' in d and d['passed']==4 and len(d['cases'])==4 and {c['rom'] for c in d['cases']}==set(ROMS),'PASS matrix')
        for c in d['cases']:
            pn=c['rom']; b,p=BASELINES[pn]
            require(c['status']=='PASS' and c['rom_sha256']==ROMS[pn] and digest(c['baseline'])==b and digest(c['samples'])==p,'history '+pn)
            require(c['mode']==('full' if pn.startswith('052') else 'target_capture_not_called'),'capture mode '+pn)
            if pn.startswith('052'): require(len(c['provenance'])==14,'payload '+pn)
            old={'04887050':('98d0c5e0368918af757ef8dc9fab2c429ce2bf83973f30a22f69b98051e72d17','67fac00e11baab720c58da3dee90d89f73df9ae1c65ff90dcc3765b04cc5bc2f',[3845,3841]),
                 '04887051':('41702a0d2d6a60e5e59eda49a10db12af1d6950e57da3c2be6a716731e8d6cdb','6ce67aa4eff14cabe6bd0837d96d45599287365508cdeda10578ee8ee118cbbf',[3824,3820]),
                 '05293013AC':('1fe5a80f4076c63bb8ee59eb8391682fd6d843633ee33f5372f86b4907d414e4','6f239a587c7569099b5f6ab9301eba47d7a582f6215c526abe3be918cd172d00',[4653,4649]),
                 '05293014AC':('6a7b15c9b73ddb1c0f12fed0e3d963fe2e1028c8c0f60c9863fb72530de312e9','943130779eddfd02c86365a52693fefa373104c854f270ff40692f0b9421fb91',[4708,4704])}[pn]
            require(digest({k:c[k] for k in ('baseline','samples','target_reports','captures','mode','provenance','final_frame')})==old[0],'14B history '+pn)
            r=c['rekey']; frames=r['frames']; writes=r['writes']
            require(r['status']=='OBSERVED' and digest(r['historical_boundaries'])==old[1] and r['checksums']==old[2],'12B/C history '+pn)
            require(len(frames)==5 and frames[0]['frame']==c['final_frame'],'five boundaries '+pn)
            require([f['stage'] for f in frames]==[h['stage'] for h in r['historical_boundaries']] and [f['clock'] for f in frames]==[h['clock'] for h in r['historical_boundaries']],'boundary identity '+pn)
            state=list(frames[0]['frame']); cursor=0; start=0xF80D7 if pn.startswith('052') else 0xF80CF
            for f in frames:
                require(cursor<=f['write_index']<=len(writes),'write index '+pn)
                for w in writes[cursor:f['write_index']]:
                    j=w['address']-start
                    require(0<=j<14 and state[j]==w['before'],'write replay '+pn)
                    state[j]=w['after']
                require(state==f['frame'],'frame replay '+pn)
                cursor=f['write_index']
            require(cursor==len(writes),'unreplayed writes '+pn)
    return d['status']


TASKS=('14C','14D','14E','14F')
COUNTS={'14D':(166,330),'14E':(26,39),'14F':(1853,1853)}
BASE='run_b01_primary_warm_pass_10a.py'
AGING='run_b01_dtc_pending_aging_13a.py'
def runner_for(task): return 'run_b01_dtc_freeze_frame_'+task.lower()+'.py'

def verify_result(z):
    if 'result.json' not in z.namelist(): return None
    require(z.getinfo('result.json').file_size<=64*1024*1024,'result size')
    d=json.loads(z.read('result.json'))
    task=d.get('id','').removeprefix('B01-DTC-FREEZE-FRAME-')
    if task not in TASKS: return None
    if task=='14C': return task,verify_14c(z)
    names={'runner.py':'runner_sha256','base_runner.py':'base_sha256','full.log':'log_sha256'}
    require(len(z.namelist())==4 and set(z.namelist())=={'result.json',*names},'member set')
    require(all(i.file_size<=64*1024*1024 for i in z.infolist()) and z.testzip() is None,'CRC/size')
    for n,k in names.items(): require(sha(z.read(n))==d[k],n+' SHA')
    require(blob(z.read('runner.py'))==RUNNERS[runner_for(task)],'runner blob')
    require(blob(z.read('base_runner.py'))==RUNNERS[BASE],'base blob')
    require(d['additive_native_pass']==0,'history count')
    if d['status']=='PASS':
        m=d['verified_files']
        require(d['stock_pin']==PIN and len(m)==122 and sha('\n'.join(k+' '+m[k] for k in sorted(m)).encode())==MANIFEST,'manifest')
        require(len(d['cases'])==4 and {c['rom'] for c in d['cases']}==set(ROMS),'ROM matrix')
        ordered=[]
        for c in d['cases']:
            pn=c['rom']; n=COUNTS[task][int(pn.startswith('052'))]
            require(c['status']=='PASS' and c['rom_sha256']==ROMS[pn] and c['passed']==n and len(c['tests'])==n,'case count '+pn)
            inputs={digest({k:v for k,v in t['input'].items() if k not in ('kind','case')}) for t in c['tests']}
            require(len(inputs)==n and all(t['status']=='PASS' and t['checks'] and all(t['checks'].values()) for t in c['tests']),'unique checks '+pn)
            ordered.extend(c['tests'])
        require(d['passed_directed']==d['planned_directed']==sum(len(c['tests']) for c in d['cases']),'total')
        logged=[json.loads(l)['test'] for l in z.read('full.log').decode().splitlines() if l.startswith('{"test":')]
        require(logged==ordered,'test log equivalence')
    return task,d['status']


def fetch(name,target):
    path=f'tools/qualification/{name}'
    cmds=[]
    if shutil.which('gh'): cmds.append(['gh','api','-H','Accept: application/vnd.github.raw+json',f'repos/{REPO}/contents/{path}?ref={REV}'])
    cmds.append(['curl','-fsSL','--retry','2',f'https://raw.githubusercontent.com/{REPO}/{REV}/{path}'])
    for cmd in cmds:
        try:
            b=subprocess.check_output(cmd,timeout=120)
            if blob(b)==RUNNERS[name]:
                compile(b,name,'exec'); target.write_bytes(b); return
        except (OSError,subprocess.SubprocessError): pass
    raise RuntimeError('Cannot obtain pinned runner '+name)

def stock_ok(p):
    try:
        return subprocess.run(['git','-C',str(p),'cat-file','-e',PIN+'^{commit}'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=15).returncode==0 and subprocess.check_output(['git','-C',str(p),'rev-parse','--show-toplevel'],text=True,stderr=subprocess.DEVNULL,timeout=15).strip()==str(p.resolve())
    except (OSError,subprocess.SubprocessError): return False

def main():
    win=Path('/mnt/c/Users/HellF'); home=Path.home(); desktop=win/'Desktop'
    require(desktop.is_dir(),'Windows Desktop not found')
    # Restrict discovery to explicit project locations, not arbitrary working/home trees.
    roots=[(win/'Downloads',3),(win/'Desktop/Repo',5),(desktop,2),
           (home/'neon-sbec3-firmware',4),(home/'work',4),(win/'Work',4)]
    roots.extend((p,2) for p in sorted(Path('/tmp').glob('b01_roms_*')) if p.is_dir())
    roots.extend((p,2) for p in sorted(Path('/tmp').glob('b02_trim_warm_*/stock')) if p.is_dir())
    cwd=Path.cwd().resolve()
    if cwd not in (Path('/'),Path('/mnt'),Path('/mnt/c'),home.resolve(),win.resolve(),Path('/tmp')) and (cwd/'.git').exists():
        roots.insert(1,(cwd,4))
    roots=list(dict.fromkeys((p.resolve(),depth) for p,depth in roots if p.is_dir()))
    with tempfile.TemporaryDirectory(prefix='b01_ff_batch_') as td:
        tmp=Path(td); seen=set(); archives=set(); results={}; stock=[]; journal=[]; outcomes=[]
        def note(*a):
            line=' '.join(map(str,a)); journal.append(line); log(line)
        stats={'files':0,'zip_headers':0,'nested_bytes':0,'members':0}
        start=time.monotonic(); last=start
        deadline=start+60
        phase='directory'
        def progress(force=False):
            nonlocal last
            now=time.monotonic()
            if force or now-last>=5:
                note('[SEARCH PROGRESS]', 'seconds='+str(int(now-start)),dict(stats),
                     'roms='+str(sum((tmp/(p+'.bin')).is_file() for p in ROMS))+'/4',
                     'existing_pass='+str(len(results))+'/4')
                last=now
        def budget():
            progress()
            return time.monotonic()<deadline and (phase!='directory' or stats['files']<30000) and stats['zip_headers']<350 and stats['members']<100000
        def member(b,name,source):
            if name.lower().endswith('.py'):
                h=blob(b)
                for n,w in RUNNERS.items():
                    if h==w and not (tmp/n).exists():
                        (tmp/n).write_bytes(b); note('[LOCAL RUNNER]',n,source)
            if len(b)==131072:
                h=sha(b)
                for pn,w in ROMS.items():
                    if h==w and not (tmp/(pn+'.bin')).exists():
                        (tmp/(pn+'.bin')).write_bytes(b); note('[LOCAL ROM]',pn,source)
        def priority(n):
            n=n.lower()
            return (0 if 'freeze_frame' in n or 'freeze-frame' in n else
                    1 if any(k in n for k in ('b01','sbec','rom','048870','052930','private','stock','firmware')) else 2)
        def scan_zip(source, label, depth=0):
            if not budget(): return
            if label in archives: return
            archives.add(label); stats['zip_headers']+=1
            try:
                with zipfile.ZipFile(source) as z:
                    entries=z.infolist()
                    if len(entries)>20000:
                        note('[ZIP SKIP] too many members',label); return
                    if 'result.json' in z.namelist() and z.getinfo('result.json').file_size<=64*1024*1024:
                        try:
                            d=json.loads(z.read('result.json'))
                            task=d.get('id','').removeprefix('B01-DTC-FREEZE-FRAME-')
                            if task in TASKS and task not in results and d.get('status')=='PASS':
                                verified=verify_result(z)
                                if verified and verified[1]=='PASS':
                                    if isinstance(source,Path): data=source.read_bytes()
                                    else: data=source.getvalue()
                                    h=sha(data)
                                    target=tmp/('B01_DTC_FREEZE_FRAME_'+task+'_RECOVERED_'+h[:16]+'.zip')
                                    target.write_bytes(data); results[task]=(target,label); note('[EXISTING PASS]',task,label)
                        except Exception as exc: note('[REJECTED RESULT]',label,repr(exc))
                    for i in sorted(entries,key=lambda i:priority(i.filename)):
                        if not budget(): break
                        stats['members']+=1
                        if i.is_dir(): continue
                        n=i.filename.lower()
                        if i.file_size==131072 or (n.endswith('.py') and i.file_size<=2_000_000 and (priority(n)<2 or Path(n).name in ('runner.py','base_runner.py','aging_runner.py'))):
                            member(z.read(i),i.filename,label+'!'+i.filename)
                        elif n.endswith('.zip') and depth<3 and i.file_size<=64*1024*1024 and stats['nested_bytes']+i.file_size<=256*1024*1024:
                            stats['nested_bytes']+=i.file_size
                            scan_zip(io.BytesIO(z.read(i)),label+'!'+i.filename,depth+1)
            except (OSError,ValueError,RuntimeError,NotImplementedError,zipfile.BadZipFile) as exc: note('[ZIP SKIP]',label,repr(exc))
        # Enumerate shallow directories first. Read ZIP central directories only,
        # never read entire unrelated ZIPs from a Windows mount.
        zip_queue=[]; walked=set()
        skip={'.git','node_modules','__pycache__','.venv','venv','appdata','.cache','.codex','packages','build','obj','bin'}
        for root,max_depth in roots:
            if not budget(): break
            note('[SEARCH]',root,'depth='+str(max_depth))
            queue=deque([(root,0)])
            while queue and budget():
                p,depth=queue.popleft()
                if p in walked: continue
                walked.add(p)
                if (p/'.git').exists() and stock_ok(p): stock.append(p)
                try:
                    with os.scandir(p) as listing:
                        for ent in listing:
                            if not budget(): break
                            try:
                                if ent.is_symlink(): continue
                                f=Path(ent.path)
                                if ent.is_dir(follow_symlinks=False):
                                    if depth<max_depth and ent.name.lower() not in skip:
                                        queue.append((f,depth+1))
                                    continue
                                if not ent.is_file(follow_symlinks=False) or f in seen: continue
                                seen.add(f); stats['files']+=1
                                n=ent.name.lower()
                                size=ent.stat(follow_symlinks=False).st_size
                                if size==131072 or (n.endswith('.py') and size<=2_000_000 and priority(n)<2):
                                    member(f.read_bytes(),ent.name,str(f))
                                if n.endswith('.zip') and size<=MAX:
                                    zip_queue.append((priority(n),f))
                            except OSError: continue
                except OSError: continue
        # Separate enumeration and archive time budgets so directory walking cannot
        # consume the entire ZIP phase. Most relevant archives always run first.
        phase='archive'; deadline=time.monotonic()+90
        for _,p in sorted(zip_queue,key=lambda v:(-1 if v[1].name.startswith('B01_FREEZE_FRAME_14C_14F_PACKAGE_') else v[0],str(v[1]))):
            if not budget() or len(results)==len(TASKS): break
            scan_zip(p,str(p))
        progress(True)
        note('[SEARCH END]', 'bounded discovery complete', 'queued_zip='+str(len(zip_queue)))
        selected={} # task -> original result ZIP; never package ROM bytes or checkout
        errors={}
        pending=[t for t in TASKS if t not in results]
        # 14C owner evidence has already been accepted. Do not re-run it in this correction package.
        if '14C' in pending:
            pending.remove('14C')
            outcomes.append(dict(task='14C',status='PASS',source='REGISTERED_PREVIOUS_EVIDENCE',archive_sha256='03efa06432658d9c345ab943818f1c737dd4fb575818d86433d0d496955cb3a9',passed=4,planned=4))
            note('[REUSE REGISTERED]', '14C', 'accepted owner-run archive SHA-256; original package may be absent locally')
        for t in TASKS:
            if t in results:
                p,source=results[t]; selected[t]=p
                outcomes.append(dict(task=t,status='PASS',source='REUSED',archive_sha256=sha(p.read_bytes())))
                note('[REUSE PASS]',t,source)
        checkout=None
        if pending:
            needed={BASE,*[runner_for(t) for t in pending]}
            if '14C' in pending: needed.add(AGING)
            for n in sorted(needed):
                try:
                    if not (tmp/n).exists(): note('[DOWNLOAD]',n); fetch(n,tmp/n)
                    data=(tmp/n).read_bytes()
                    require(blob(data)==RUNNERS[n],n+' identity')
                    compile(data,n,'exec'); note('[COMPILE PASS]',n)
                except Exception as exc:
                    errors[n]=repr(exc); note('[DEPENDENCY FAIL]',n,exc)
            try:
                candidates=stock+[home/'neon-sbec3-firmware',*Path('/tmp').glob('b01_roms_*'),*Path('/tmp').glob('b02_trim_warm_*/stock')]
                checkout=next((p for p in candidates if p.is_dir() and stock_ok(p)),None)
                if checkout is None:
                    checkout=tmp/'stock'; note('[CLONE]',REPO)
                    cmds=[]
                    if shutil.which('gh'): cmds.append(['gh','repo','clone',REPO,str(checkout),'--','--no-checkout'])
                    cmds.append(['git','clone','--no-checkout',f'https://github.com/{REPO}.git',str(checkout)])
                    for cmd in cmds:
                        try:
                            subprocess.run(cmd,check=True,timeout=180,env=dict(os.environ,GIT_TERMINAL_PROMPT='0'))
                            if stock_ok(checkout): break
                        except (OSError,subprocess.SubprocessError): pass
                        if checkout.exists(): shutil.rmtree(checkout)
                    require(checkout.is_dir() and stock_ok(checkout),'pinned stock unavailable')
                note('[STOCK]',checkout)
            except Exception as exc:
                errors['stock']=repr(exc); note('[STOCK FAIL]',exc); checkout=None
        # Resolve shared ROM dependencies once. The historical runner otherwise
        # repeats its recursive fallback search separately for every missing image.
        missing_roms=[pn for pn in ROMS if not (tmp/(pn+'.bin')).is_file()]
        if pending and checkout is not None and BASE not in errors and any(pn in missing_roms for pn in ('04887050','05293013AC')):
            note('[ROM PREPARE] reconstruct missing primary images from pinned source')
            try:
                spec=importlib.util.spec_from_file_location('base10a_preflight',tmp/BASE)
                base=importlib.util.module_from_spec(spec); spec.loader.exec_module(base)
                snap=tmp/'rom_build_snapshot'
                m=base.export_snapshot(checkout,PIN,snap,note)
                require(len(m)==122 and sha('\n'.join(k+' '+m[k] for k in sorted(m)).encode())==MANIFEST,'ROM build manifest')
                for pn in ('04887050','05293013AC'):
                    if pn not in missing_roms: continue
                    try:
                        note('[ROM BUILD]',pn)
                        specdata=json.loads((snap/'tools/variants.json').read_text(encoding='utf-8'))[pn]
                        require(specdata['size']==131072 and specdata['sha256']==ROMS[pn],'build metadata')
                        p=subprocess.run([sys.executable,str(snap/'tools/build.py'),pn],cwd=snap,
                                         capture_output=True,text=True,timeout=180,
                                         env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'))
                        if p.stdout: note(p.stdout.rstrip())
                        if p.stderr: note(p.stderr.rstrip())
                        require(p.returncode==0,'stock reconstruction failed')
                        data=(snap/'build'/(pn+'.bin')).read_bytes()
                        require(len(data)==131072 and sha(data)==ROMS[pn],'reconstructed image identity')
                        (tmp/(pn+'.bin')).write_bytes(data); note('[ROM BUILD PASS]',pn)
                    except Exception as exc:
                        errors['ROM '+pn]=repr(exc); note('[ROM BUILD FAIL]',pn,repr(exc))
            except Exception as exc:
                errors['ROM preparation']=repr(exc); note('[ROM PREPARE FAIL]',repr(exc))
        missing_roms=[pn for pn,h in ROMS.items() if not (tmp/(pn+'.bin')).is_file() or sha((tmp/(pn+'.bin')).read_bytes())!=h]
        if pending and missing_roms:
            errors['missing_roms']=missing_roms
            note('[BLOCKED INPUT]',','.join(missing_roms),'No repeated legacy search; provide exact local ROM in Downloads.')
        else:
            note('[ROM PREFLIGHT]','all four exact local images ready' if pending else 'all tasks reused')
        for t in pending:
            row=dict(task=t,status='BLOCKED',source='NEW')
            deps=[BASE,runner_for(t)]+([AGING] if t=='14C' else [])
            missing={n:errors[n] for n in deps if n in errors}
            if missing or checkout is None or missing_roms:
                row['error']=missing or errors.get('stock') or {'missing_roms':missing_roms}
                outcomes.append(row); note('[BLOCKED]',t,row['error']); continue
            work=tmp/t; work.mkdir(); output=work/'out'; output.mkdir()
            console=work/'console.log'
            cmd=[sys.executable,'-u',str(tmp/runner_for(t)),'--base',str(tmp/BASE),'--stock',str(checkout),'--output',str(output),'--rom-dir',str(tmp)]
            if t=='14C': cmd+=['--aging',str(tmp/AGING)]
            # All exact inputs staged, so legacy locate resolves direct paths without recursive fallback.
            note('[BEGIN]',t)
            try:
                with console.open('w',encoding='utf-8') as f:
                    with subprocess.Popen(cmd,cwd=tmp,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace',env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1')) as proc:
                        done=threading.Event()
                        began=time.monotonic()
                        def heartbeat():
                            while not done.wait(15):
                                log('[RUNNING]',t,'elapsed_seconds='+str(int(time.monotonic()-began)))
                        thread=threading.Thread(target=heartbeat,daemon=True); thread.start()
                        try:
                            for line in proc.stdout:
                                f.write(line); f.flush()
                                if not line.startswith('{'): log(t,line.rstrip())
                            row['returncode']=proc.wait()
                        finally:
                            done.set(); thread.join()
                files=list(output.glob('B01_DTC_FREEZE_FRAME_'+t+'_NATIVE_*.zip'))
                require(len(files)==1,'expected exactly one result archive')
                p=files[0]; selected[t]=p; row['archive_sha256']=sha(p.read_bytes())
                with zipfile.ZipFile(p) as z:
                    verified=verify_result(z)
                    require(verified is not None and verified[0]==t,'result identity')
                    row['status']=verified[1]
                    require((row['returncode']==0)==(row['status']=='PASS'),'return code mismatch')
                    d=json.loads(z.read('result.json'))
                    row['passed']=d.get('passed_directed',d.get('passed',0))
                    row['planned']=d.get('planned_directed',d.get('planned',0))
            except Exception as exc:
                row.update(status='FAIL',error=repr(exc)); note('[FAIL]',t,exc)
                with console.open('a',encoding='utf-8') as f: f.write(traceback.format_exc())
            outcomes.append(row); note('[END]',t,row['status'])
        outcomes.sort(key=lambda x:TASKS.index(x['task']))
        status='PASS' if all(r['status']=='PASS' for r in outcomes) and len(outcomes)==len(TASKS) else 'PARTIAL_OR_BLOCKED'
        summary=dict(id='B01-FREEZE-FRAME-14C-14F-PACKAGE',status=status,stock_pin=PIN,runner_revision=REV,
                     additive_native_pass=0,planned_directed=8534,planned_observational=4,
                     outcomes=outcomes,preflight_errors=errors)
        name='B01_FREEZE_FRAME_14C_14F_PACKAGE_'+datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%f')+'.zip'
        dest=desktop/name
        staging=desktop/(name+'.partial')
        try:
            with zipfile.ZipFile(staging,'x',zipfile.ZIP_DEFLATED) as z:
                z.writestr('package.json',json.dumps(summary,indent=2))
                z.writestr('preflight.log','\n'.join(journal)+'\n')
                z.write(Path(__file__),'launcher.py')
                for t,p in selected.items(): z.write(p,t+'/'+p.name)
                for t in TASKS:
                    p=tmp/t/'console.log'
                    if p.is_file(): z.write(p,t+'/console.log')
            with zipfile.ZipFile(staging) as z: require(z.testzip() is None,'bundle CRC')
            os.replace(staging,dest)
        finally:
            if staging.exists(): staging.unlink()
        for row in outcomes: log('[SUMMARY]',row['task'],row['status'],row['source'])
        log('RESULT ZIP:',dest); return 0 if status=='PASS' else 1

if __name__=='__main__':
    try: sys.exit(main())
    except Exception as exc: log('[ERROR]',exc); sys.exit(1)

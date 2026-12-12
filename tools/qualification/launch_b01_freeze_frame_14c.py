#!/usr/bin/env python3
"""One-command WSL launcher for 14C. Read-only discovery; temporary copies only."""
import hashlib, io, json, os, shutil, subprocess, sys, tempfile, zipfile
from pathlib import Path

REPO='DDex89/neon-sbec3-firmware'
REV='5614364ab029be170edfdc7b99fda5e86532ad53'
PIN='804af3afbc053940aba680dd3c234df2c558ce55'
MANIFEST='b5efc25ecb7a5edd4ddcbc695c43578df5c1e3095236e20bf371476d33d40975'
RUNNERS={
 'run_b01_dtc_freeze_frame_14c.py':'45dc53b5f76dd990ec316b98c6c871858971a280',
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

def verify_result(z):
    d=json.loads(z.read('result.json'))
    if d.get('id')!='B01-DTC-FREEZE-FRAME-14C': return None
    names={'runner.py':'runner_sha256','aging_runner.py':'aging_sha256','base_runner.py':'base_sha256','full.log':'log_sha256'}
    require(len(z.namelist())==5 and set(z.namelist())=={'result.json',*names},'member set')
    require(all(i.file_size<=64*1024*1024 for i in z.infolist()) and z.testzip() is None,'CRC/size')
    for n,k in names.items(): require(sha(z.read(n))==d[k],n+' SHA')
    for n,h in zip(names,RUNNERS.values()): require(blob(z.read(n))==h,n+' blob')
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
        return subprocess.run(['git','-C',str(p),'cat-file','-e',PIN+'^{commit}'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0 and subprocess.check_output(['git','-C',str(p),'rev-parse','--show-toplevel'],text=True,stderr=subprocess.DEVNULL).strip()==str(p.resolve())
    except (OSError,subprocess.SubprocessError): return False

def main():
    win=Path('/mnt/c/Users/HellF'); home=Path.home(); desktop=win/'Desktop'
    require(desktop.is_dir(),'Windows Desktop not found')
    roots=[win/'Downloads',Path.cwd(),win/'Desktop/Repo',home/'.codex',win/'.codex',home/'work',win/'Work',desktop]
    roots=list(dict.fromkeys(p.resolve() for p in roots if p.is_dir() and p.resolve() not in (Path('/'),Path('/mnt'),Path('/mnt/c'))))
    with tempfile.TemporaryDirectory(prefix='b01_14c_launch_') as td:
        tmp=Path(td); seen=set(); archives=set(); results=[]; stock=[]
        def member(b,name,source):
            if name.lower().endswith('.py'):
                h=blob(b)
                for n,w in RUNNERS.items():
                    if h==w and not (tmp/n).exists():
                        compile(b,n,'exec'); (tmp/n).write_bytes(b); log('[LOCAL RUNNER]',n,source)
            if len(b)==131072:
                h=sha(b)
                for pn,w in ROMS.items():
                    if h==w and not (tmp/(pn+'.bin')).exists():
                        (tmp/(pn+'.bin')).write_bytes(b); log('[LOCAL ROM]',pn,source)
        def scan_zip(b,source,depth=0):
            h=sha(b)
            if h in archives: return
            archives.add(h)
            try:
                with zipfile.ZipFile(io.BytesIO(b)) as z:
                    if 'result.json' in z.namelist() and z.getinfo('result.json').file_size<=64*1024*1024:
                        try:
                            status=verify_result(z)
                            if status:
                                target=tmp/('B01_DTC_FREEZE_FRAME_14C_RECOVERED_'+h[:16]+'.zip')
                                target.write_bytes(b); results.append((status,target,source)); log('[EXISTING RESULT]',status,source)
                        except (ValueError,KeyError,TypeError,RuntimeError,zipfile.BadZipFile) as exc: log('[REJECTED RESULT]',source,exc)
                    for i in z.infolist():
                        if i.is_dir() or i.file_size>MAX: continue
                        n=i.filename.lower()
                        if n.endswith('.zip') and depth<3: scan_zip(z.read(i),source+'!'+i.filename,depth+1)
                        elif i.file_size==131072 or (n.endswith('.py') and i.file_size<=2_000_000): member(z.read(i),i.filename,source+'!'+i.filename)
            except (OSError,ValueError,RuntimeError,zipfile.BadZipFile) as exc: log('[ZIP SKIP]',source,exc)
        for root in roots:
            log('[SEARCH]',root)
            for directory,dirs,files in os.walk(root,followlinks=False):
                p=Path(directory)
                if '.git' in dirs or '.git' in files:
                    if stock_ok(p): stock.append(p)
                dirs[:]=[d for d in dirs if d not in ('.git','node_modules','__pycache__','.venv','venv')]
                for n in files:
                    f=p/n
                    try:
                        if f.is_symlink(): continue
                        f=f.resolve()
                        if f in seen: continue
                        seen.add(f); size=f.stat().st_size
                        if f.suffix.lower()=='.zip' and size<=MAX: scan_zip(f.read_bytes(),str(f))
                        elif size==131072 or (f.suffix.lower()=='.py' and size<=2_000_000 and ('b01' in n.lower() or n in ('runner.py','aging_runner.py','base_runner.py'))): member(f.read_bytes(),n,str(f))
                    except OSError: continue
            if any(r[0]=='PASS' for r in results): break
        if results and '--rerun' not in sys.argv:
            status,p,source=next((r for r in results if r[0]=='PASS'),results[0])
            dest=desktop/p.name
            if dest.exists(): require(sha(dest.read_bytes())==sha(p.read_bytes()),'destination mismatch')
            else: shutil.copyfile(p,dest)
            log('[REUSE]',status,source); log('RESULT ZIP:',dest)
            return 0 if status=='PASS' else 2
        for n in RUNNERS:
            if not (tmp/n).exists(): log('[DOWNLOAD]',n); fetch(n,tmp/n)
            require(blob((tmp/n).read_bytes())==RUNNERS[n],n+' identity')
        candidates=stock+[home/'neon-sbec3-firmware',*Path('/tmp').glob('b01_roms_*'),*Path('/tmp').glob('b02_trim_warm_*/stock')]
        checkout=next((p for p in candidates if p.is_dir() and stock_ok(p)),None)
        if checkout is None:
            checkout=tmp/'stock'; log('[CLONE]',REPO)
            cmds=[]
            if shutil.which('gh'): cmds.append(['gh','repo','clone',REPO,str(checkout),'--','--no-checkout'])
            cmds.append(['git','clone','--no-checkout',f'https://github.com/{REPO}.git',str(checkout)])
            for cmd in cmds:
                try:
                    subprocess.run(cmd,check=True)
                    if stock_ok(checkout): break
                except (OSError,subprocess.SubprocessError): pass
                if checkout.exists(): shutil.rmtree(checkout)
            require(checkout.is_dir() and stock_ok(checkout),'pinned stock unavailable')
        a,b,c=[tmp/n for n in RUNNERS]
        cmd=[sys.executable,'-u',str(a),'--aging',str(b),'--base',str(c),'--stock',str(checkout),'--output',str(desktop),'--rom-dir',str(tmp)]
        for root in roots: cmd+=['--rom-dir',str(root)]
        log('[RUN]',checkout)
        return subprocess.run(cmd,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1')).returncode

if __name__=='__main__':
    try: sys.exit(main())
    except Exception as exc: log('[ERROR]',exc); sys.exit(1)

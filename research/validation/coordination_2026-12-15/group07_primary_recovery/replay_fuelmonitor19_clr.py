#!/usr/bin/env python3
"""Exact corrected-dependency replay; no forced state, no project ref modifications."""
import hashlib, json, os, runpy, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
RUNNER=HERE/'run_07_fuelmonitor19_clr.py'
AUDITOR=HERE/'audit_fuelmonitor19_clr.py'
SOURCE='https://github.com/DDex89/neon-sbec3-firmware.git'
ROM_REPO='https://github.com/DDex89/recore-sbec3.git'
ROM_REV='93e9658ba48077c5a859d703110e9eca15de09ad'
def get(args):return subprocess.check_output(args,timeout=180)
def must(x,m):
    if not x:raise RuntimeError(m)
def fetch(repo,rev,work):
    subprocess.run(['git','init','-q',str(work)],check=True)
    subprocess.run(['git','-C',str(work),'fetch','--no-tags','--depth=1',repo,rev],check=True,timeout=180)
    must(get(['git','-C',str(work),'rev-parse','FETCH_HEAD']).decode().strip()==rev,'revision')
def main():
    must(len(sys.argv)<=2,'usage: python replay_fuelmonitor19_clr.py [output-dir]')
    if len(sys.argv)==2:out=Path(sys.argv[1]).resolve()
    elif os.name=='nt':out=Path(get(['powershell','-NoProfile','-Command',"[Environment]::GetFolderPath('Desktop')"]).decode().strip())
    else:out=Path.home()/'Desktop'
    out.mkdir(parents=True,exist_ok=True)
    out=Path(tempfile.mkdtemp(prefix='G07_FUELMONITOR19_CLR_',dir=out))
    meta=runpy.run_path(str(RUNNER),run_name='runner_metadata')
    with tempfile.TemporaryDirectory(prefix='g07_pins_') as td:
        t=Path(td); pins=t/'pins';pins.mkdir();source=t/'source';rom=t/'rom'
        fetch(SOURCE,meta['BASE'],source);fetch(ROM_REPO,ROM_REV,rom)
        for name,h in meta['PINS'].items():
            b=get(['git','-C',str(source),'show',meta['BASE']+':'+name])
            must(meta['blob'](b)==h,'blob mismatch '+name)
            p=pins/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
        b=get(['git','-C',str(rom),'show',ROM_REV+':references/05269854/original/flash.bin'])
        must(len(b)==131072 and hashlib.sha256(b).hexdigest()==meta['ROM'],'ROM mismatch')
        (pins/'05269854.bin').write_bytes(b)
        with (out/'replay.log').open('w',encoding='utf-8') as f:
            p=subprocess.Popen([sys.executable,'-u',str(RUNNER),'--pinned-local',str(pins),str(out)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
            for line in p.stdout:
                print(line,end='',flush=True);f.write(line);f.flush()
            rc=p.wait()
        results=list(out.glob('07_FUELMONITOR19_CLR_*.zip'))
        must(len(results)==1,'native archive missing, preserve any prefix/log: '+str(out))
        z=results[0]
        p=subprocess.run([sys.executable,str(AUDITOR),str(z)],capture_output=True,text=True)
        (out/'audit.json').write_text(p.stdout,encoding='utf-8');(out/'audit.stderr.log').write_text(p.stderr,encoding='utf-8')
        receipt=dict(archive=z.name,archive_sha256=hashlib.sha256(z.read_bytes()).hexdigest(),native_exit=rc,audit_exit=p.returncode)
        (out/'receipt.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
        print('Evidence:',out,flush=True)
        must(rc==0 and p.returncode==0,'native/audit did not pass')
if __name__=='__main__':main()

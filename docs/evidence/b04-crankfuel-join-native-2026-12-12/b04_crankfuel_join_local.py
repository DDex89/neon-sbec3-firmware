"""Run B04 CrankFuel continuous join against owner ROMs; retain evidence only on Desktop."""
import argparse
from datetime import datetime, timezone
from pathlib import Path
import subprocess, sys, tempfile, zipfile
from b04_crankfuel_local import find_images, digest, WANTED

FILES=("b04_crankfuel_join_local.py","b04_crankfuel_join.py",
       "b04_crankfuel_local.py","b04_crankfuel_preflight.py",
       "cpu16.py","cpu16sim.py","cpu16_isa.json",
       "b04_crankfuel_join_observer.py","b04_late_join.py",
       "b04_crankfuel_producer_oracle.py","b04_crankfuel_lookup2d_native.py",
       "b04_lookup3d_native.py","b04_crankfuel_tail_native.py")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--windows-home",type=Path,required=True)
    p.add_argument("--desktop",type=Path,required=True)
    p.add_argument("--ref",required=True)
    p.add_argument("--extra-root",action="append",type=Path,default=[])
    a=p.parse_args()
    home=Path.home(); w=a.windows_home; d=a.desktop
    roots=[w/"Downloads",d/"Repo",d/"Work",w/"Work",home/"work",home/"Work",
           home/"Repo",home/"repos",*a.extra_root,d]
    src=Path(__file__).resolve().parent
    out=d/("B04_CRANKFUEL_JOIN_"+datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")+".zip")
    status=2
    with tempfile.TemporaryDirectory(prefix="b04-crankfuel-join-") as tmp:
        tmp=Path(tmp); roms=tmp/"roms"; roms.mkdir()
        log=tmp/"CRANKFUEL_JOIN.log"
        with log.open("w",encoding="utf-8") as f:
            def emit(s):
                print(s,file=f,flush=True)
                if not s.startswith(("PASS ","CF_JOIN ")): print(s,flush=True)
            emit("BASE "+a.ref)
            emit("PYTHON "+sys.version.split()[0])
            try:
                found=find_images(roots,roms,emit)
                if found==set(WANTED.values()):
                    proc=subprocess.Popen([sys.executable,"-u",str(src/"b04_crankfuel_join.py"),str(roms)],
                                          stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors="replace")
                    for line in proc.stdout: emit(line.rstrip("\r\n"))
                    status=proc.wait()
                else: emit("BLOCKED: original ROM set incomplete")
            except Exception as exc:
                emit("LOCAL_ERROR "+type(exc).__name__);status=3
            emit("EXIT="+str(status))
        items={name:(src/name).read_bytes() for name in FILES}
        items[log.name]=log.read_bytes()
        items["SHA256SUMS.txt"]="".join(digest(v)+"  "+k+"\n" for k,v in sorted(items.items())).encode("ascii")
        with zipfile.ZipFile(out,"x",compression=zipfile.ZIP_DEFLATED) as z:
            for k,v in sorted(items.items()):z.writestr(k,v)
        with zipfile.ZipFile(out) as z:
            if z.testzip() is not None:raise RuntimeError("ZIP CRC")
    print("REPORT",out,flush=True)
    print("REPORT_SHA256",digest(out.read_bytes()),flush=True)
    return status

if __name__=="__main__":sys.exit(main())

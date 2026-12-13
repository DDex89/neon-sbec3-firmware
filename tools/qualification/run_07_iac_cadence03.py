#!/usr/bin/env python3
"""07 IAC-CADENCE-03: passive timing of a short offline RESET/MAIN trajectory.
No direct routine calls, no RAM seeds, no ROM edits, no simulated VSS.
"""
import csv, datetime, hashlib, json, os, platform, statistics, subprocess, sys, tempfile, traceback, zipfile
from collections import Counter
from pathlib import Path

BASE = "c1c27611af370f5a1e6a0342215c2caac6e066d6"
ROM_REV = "93e9658ba48077c5a859d703110e9eca15de09ad"
ROM_SHA = "aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38"
PN = "05269854"
PINS = {
    "tools/cpu16.py": "9da4a5068bda97cd35f7b0f7556c166edeee2085",
    "tools/cpu16sim.py": "6d3b53e241085d4f686af59a06cb5a3c05315d37",
    "tools/cpu16frames.py": "2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7",
    "tools/cpu16_isa.json": "7cc7427ae08bd042e4ec007aab8f3458257d5742",
    "tools/crank_cam_fixture.py": "095e72114092887429cb8c0abbbee068cd15514f",
    "src/05269854/bank0.asm": "a29905d26d99f79d36cf41ae991b0f764dea5b11",
    "src/05269854/bank1.asm": "d52ae25c07425b84b3b70d4dba4e6aa60cfc4d26",
    "src/05269854/00_equates.asm": "e510d3e87bda0bd149d810dd883fd147888086f1",
    "third_party/ecu-test-bench/NEON_420A_CANDIDATE_01.json": "47399df4e92b60eaaba2f3d7fe7594f48b8c7c9c",
}
FSYS = 16777216
FIELDS = {
    "divider":0x67b,"pit_counter":0x39c,"target":0x66c,"position":0x0b,
    "step_flags":0x0a,"phase":0x36,"command_code":0x66d,
}
SITES={0x0541a:"PIT_IN",0x05460:"ELIGIBLE",0x054ba:"DRIVER_IN",0x0a200:"MANAGER_IN"}

def check(ok, msg):
    if not ok: raise AssertionError(msg)

def sha(b): return hashlib.sha256(b).hexdigest()
def blob(b): return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()

def execute(t, gitdir, log, result):
    def emit(*x): print(*x,file=log,flush=True)
    def git(*args): return subprocess.check_output(["git","-C",str(gitdir),*args],stderr=log,timeout=180)
    check(git("cat-file","-t",BASE).strip()==b"commit","source commit unavailable")
    root=t/"stock"
    for name,pin in PINS.items():
        b=git("show",BASE+":"+name)
        check(blob(b)==pin,"blob mismatch "+name)
        f=root/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
        emit("PIN",name,pin,"PASS")
    roots=[Path.cwd(),Path.home(),Path.home()/"Downloads",Path("/mnt/c/Users/HellF/Downloads"),Path("/mnt/c/Users/HellF/Desktop/Repo")]
    image=None
    for r in roots:
        for d in (r,r/"roms",r/"build",r/"neon-sbec3-firmware"/"roms",r/"neon-sbec3-firmware"/"build",r/"recore-sbec3"/"references"/PN/"original"):
            for f in (d/(PN+".bin"),d/("P"+PN+".bin"),d/"flash.bin"):
                if f.is_file() and f.stat().st_size==131072:
                    b=f.read_bytes()
                    if sha(b)==ROM_SHA:
                        image=b;emit("local ROM",f);break
            if image is not None: break
        if image is not None: break
    if image is None:
        d=t/"rom-source";d.mkdir()
        subprocess.run(["git","init","-q",str(d)],check=True,stdout=log,stderr=log)
        subprocess.run(["git","-C",str(d),"fetch","--no-tags","--depth=1","https://github.com/DDex89/recore-sbec3.git",ROM_REV],check=True,stdout=log,stderr=log,timeout=180)
        check(subprocess.check_output(["git","-C",str(d),"rev-parse","FETCH_HEAD"]).decode().strip()==ROM_REV,"ROM revision")
        image=subprocess.check_output(["git","-C",str(d),"show",ROM_REV+":references/"+PN+"/original/flash.bin"],stderr=log)
    check(len(image)==131072 and sha(image)==ROM_SHA,"ROM identity")
    check(image[0x321]&0x20,"factory TCC option")
    emit("ROM",ROM_SHA,"PASS")
    sys.path.insert(0,str(root/"tools"))
    from crank_cam_fixture import Bench, Timeline, edges_from_profile, labels, DEFAULT_PROFILE
    from cpu16 import decode
    # Match the existing IAC/TCC ordinary fixture defaults; not --relays profile.
    profile=json.loads(Path(DEFAULT_PROFILE).read_bytes())
    eq=labels(PN)
    check(eq["Map"]==0x32b and eq["ThrottleState"]==0x31f and eq["DriveFlags"]==0x305,"equate mapping")
    for pc in (0x0557c,):
        check(decode(image,pc).mn=="RTS","exit opcode "+hex(pc))
    check(decode(image,0x05460).mn=="DEC","divider site mismatch")
    cycles=16
    timeline=Timeline([(0,800),(cycles*720,800)],FSYS)
    pins,edges=edges_from_profile(profile,1,1,0,timeline,500,cycles)
    rows=[]
    class Trace(Bench):
        active=False
        eligible=0
        latest_due=-1
        accepted_due=-1
        accepted_count=0
        def observe(self,event,pc=-1,due=-1,period=-1,previous_pending=-1):
            rows.append(dict(clock=self.clk,event=event,pc=pc,due=due,period=period,
                previous_pending=previous_pending,eligible=self.eligible,
                accepted_count=self.accepted_count,accepted_due=self.accepted_due,
                **{k:self.ram_byte(a) for k,a in FIELDS.items()}))
        def advance(self,n):
            due=self.pit_next
            old=self.pit_flag
            per=self.pit_period() if due is not None and self.active and self.clk+n>=due else None
            super().advance(n)
            if self.active and per and due is not None and self.clk>=due:
                for t_due in range(due,self.clk+1,per):
                    self.latest_due=t_due
                    self.observe("PIT_DUE",due=t_due,period=per,previous_pending=int(old))
                    old=True
        def pending(self,ip):
            p=super().pending(ip)
            if self.active and p is not None and p[0]==0x38:
                self.accepted_count+=1
                self.accepted_due=self.latest_due
                self.observe("PIT_ACCEPT",due=self.accepted_due)
            return p
        def step(self,pc):
            if self.active and pc in SITES:
                if pc==0x05460:
                    self.eligible+=1
                self.observe(SITES[pc],pc)
            super().step(pc)
            if self.active and pc==0x0557c:
                self.observe("DRIVER_OUT",pc)
    cpu=Trace(image,eq,pins,edges,timeline,500,{"MapRaw":77,"ThrottleRaw":40},FSYS)
    cpu.div_policy="halt"
    try:
        check(cpu.boot(FSYS//2)==0x0d0ae,"unexpected MAIN entry")
        cpu.active=True
        cpu.observe("BOOT")
        result["boot_clock"]=cpu.t0
        check(cpu.run(cpu.t0+round(1.2*FSYS)) is False,"unexpected stop")
        cpu.observe("END")
        result["run_ok"]=True
    finally:
        if rows:
            with (t/"trace.csv").open("w",newline="") as f:
                w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
        result.update(events=dict(Counter(r["event"] for r in rows)),
            cam_errors=cpu.cam_err_events,division_overflows=cpu.div_overflows)
        emit("EVENTS",result["events"])
    check(not cpu.div_overflows and cpu.cam_err_events==0,"fixture execution errors")
    check(bytes(cpu.mem[:len(image)])==image,"FLASH changed")
    driver=[r for r in rows if r["event"]=="DRIVER_IN"]
    manager=[r for r in rows if r["event"]=="MANAGER_IN"]
    due=[r for r in rows if r["event"]=="PIT_DUE"]
    accept=[r for r in rows if r["event"]=="PIT_ACCEPT"]
    check(len(driver)>=100 and len(manager)>=60 and len(due)>=1000,"insufficient timing evidence")
    check(all(r["divider"]==9 for r in driver),"unexpected observed reload")
    intervals=[]
    for x,y in zip(driver,driver[1:]):
        row=dict(start=x["clock"],end=y["clock"],interval=y["clock"]-x["clock"],
            eligible_ticks=y["eligible"]-x["eligible"],
            accepted_ticks=y["accepted_count"]-x["accepted_count"])
        if x["accepted_due"]>=0 and y["accepted_due"]>=0:
            row.update(due_interval=y["accepted_due"]-x["accepted_due"],
                delay_change=(y["clock"]-y["accepted_due"])-(x["clock"]-x["accepted_due"]))
            check(row["interval"]==row["due_interval"]+row["delay_change"],"clock decomposition")
        intervals.append(row)
    (t/"intervals.json").write_text(json.dumps(intervals,indent=2))
    check(all(x["eligible_ticks"]==9 for x in intervals),"eligible cadence mismatch")
    ticks=[r["period"] for r in due]
    check(set(ticks)=={14336},"unexpected PIT period")
    result.update(status="NATIVE_CADENCE_OBSERVATION_PASS",
        driver_intervals=len(intervals),driver_interval_clocks=[min(x["interval"] for x in intervals),statistics.median(x["interval"] for x in intervals),max(x["interval"] for x in intervals)],
        manager_calls=len(manager),pit_due_count=len(due),pit_accept_count=len(accept),
        pending_at_due_count=sum(r["previous_pending"] for r in due),
        due_interval_histogram=dict(Counter(x.get("due_interval") for x in intervals)),
        eligible_histogram=dict(Counter(x["eligible_ticks"] for x in intervals)),
        physical="DEFERRED",additive_global_coverage=0,
        scope="short passive offline timing; due association uses latest fixture deadline, not physical interrupt latency")
    emit("PASS",result)

def main():
    check(__debug__,"do not use -O")
    check(len(sys.argv)==2,"usage: runner.py GIT_SNAPSHOT_DIR")
    gitdir=Path(sys.argv[1]).resolve()
    desk=Path(os.environ.get("TCC_OUTPUT","/mnt/c/Users/HellF/Desktop"))
    check(desk.is_dir(),"desktop not found: "+str(desk))
    with tempfile.TemporaryDirectory(prefix="07_tcc_main_") as td:
        t=Path(td)
        result=dict(status="BLOCKED_OR_FAIL",source_commit=BASE,rom_sha256=ROM_SHA,
                    runner_sha256=sha(Path(__file__).read_bytes()),pins=PINS,
                    scope="short passive IAC timing observation; no hardware or RAM seeds")
        with (t/"full.log").open("w") as log:
            print(platform.platform(),sys.version,"BASE",BASE,file=log,flush=True)
            try: execute(t,gitdir,log,result)
            except Exception: traceback.print_exc(file=log)
            print("SUMMARY",result,file=log,flush=True)
        (t/"summary.json").write_text(json.dumps(result,indent=2))
        archive=desk/("07_IAC_CADENCE03_"+datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")+".zip")
        with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as z:
            for name in ("summary.json","full.log","trace.csv","intervals.json"):
                if (t/name).is_file():z.write(t/name,name)
            z.write(__file__,"runner.py")
        print(result["status"],archive,flush=True)
        return int(result["status"]!="NATIVE_CADENCE_OBSERVATION_PASS")
if __name__=="__main__":sys.exit(main())

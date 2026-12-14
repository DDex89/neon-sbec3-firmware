#!/usr/bin/env python3
"""07 IAC-REGULATION-07: ordinary offline variable RPM input observation.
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
POINTS = [(0,800),(14400,800),(15840,650),(23040,650),
          (24480,1050),(35280,1050),(36720,800),(43920,800)]
FIELDS = {
    "target":0x66c,"position":0x0b,"step_flags":0x0a,"phase":0x36,
    "command_code":0x66d,"map":0x32b,"raw_tps":0x31a,"working_tps":0x32f,
    "relative_tps":0x31b,"baseline":0x09,"throttle_flags":0x31f,
    "drive_flags":0x305,"rpm":0x306,"coolant":0x333,"speed":0x30c,
    "state_0664":0x664,"state_0665":0x665,"state_0666":0x666,
    "state_0667":0x667,"state_0669":0x669,"state_066a":0x66a,
    "map_target_candidate":0x66f,"map_adjusted_candidate":0x676,
}
WORDS={"segment_rpm":0x200,"idle_target_candidate":0x652,"decel_reference_candidate":0x654,
       "rpm_error_candidate":0x65a,"rate_filtered_candidate":0x65c,"rate_candidate":0x65e}
SITES={0x0a200:"MANAGER_IN",0x054ba:"DRIVER_IN",0x0a262:"RPM_ROUTINE_IN",
       0x0b660:"MAP_ROUTINE_IN",0x0b476:"ADJUSTMENT_IN"}
EXITS={0x0a260:"MANAGER_OUT",0x0557c:"DRIVER_OUT"}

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
    for pc in EXITS:
        check(decode(image,pc).mn=="RTS","exit opcode "+hex(pc))
    cycles=64
    timeline=Timeline(POINTS,FSYS)
    schedule=[(timeline.clk(a)/FSYS,r) for a,r in POINTS[:-1]]
    duration=timeline.clk(POINTS[-1][0])/FSYS
    check(timeline.clk(cycles*720)>duration*FSYS,"edge coverage")
    pins,edges=edges_from_profile(profile,1,1,0,timeline,500,cycles)
    rows=[]
    class Trace(Bench):
        active=False
        stage=-1
        def observe_iac_fields(self):
            data={k:self.ram_byte(a) for k,a in FIELDS.items()}
            data.update({k:self.ram_word(a) for k,a in WORDS.items()})
            return data
        def observe(self,event,pc=-1,previous=-1,mnemonic=""):
            rows.append(dict(seq=len(rows),clock=self.clk,active=int(self.active),
                event=event,pc=pc,previous_target=previous,mnemonic=mnemonic,stage=self.stage,
                map_input=self.adc_in["MapRaw"],tps_input=self.adc_in["ThrottleRaw"],
                requested_rpm=timeline.rpm_at(timeline.angle(max(0,self.clk-self.t0))) if self.active else "",
                **self.observe_iac_fields()))
        def step(self,pc):
            if self.active:
                elapsed=(self.clk-self.t0)/FSYS
                stage=max(i for i,(start,_) in enumerate(schedule) if elapsed>=start)
                if stage!=self.stage:
                    self.stage=stage
                    self.observe("INPUT_CHANGE",pc)
                    print("SEGMENT",stage+1,"/7","RPM endpoints",POINTS[stage:stage+2],flush=True)
            before=self.ram_byte(FIELDS["target"])
            if self.active and pc in SITES:
                self.observe(SITES[pc],pc)
            super().step(pc)
            after=self.ram_byte(FIELDS["target"])
            if before!=after:
                self.observe("TARGET_CHANGE",pc,before,self.ins.mn)
            if self.active and pc in EXITS:
                self.observe(EXITS[pc],pc)
    cpu=Trace(image,eq,pins,edges,timeline,500,{"MapRaw":77,"ThrottleRaw":40},FSYS)
    cpu.div_policy="halt"
    try:
        cpu.observe("PREBOOT")
        check(cpu.boot(FSYS//2)==0x0d0ae,"unexpected MAIN entry")
        cpu.active=True
        cpu.observe("BOOT")
        result["boot_clock"]=cpu.t0
        check(cpu.run(cpu.t0+round(duration*FSYS)) is False,"unexpected stop")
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
    changes=[r for r in rows if r["event"]=="TARGET_CHANGE"]
    driver=[r for r in rows if r["event"]=="DRIVER_IN"]
    manager=[r for r in rows if r["event"]=="MANAGER_IN"]
    check(len(driver)>=400 and len(manager)>=300,"insufficient observation")
    check(all(x["clock"]<=y["clock"] for x,y in zip(rows,rows[1:])),"clock order")
    current=rows[0]["target"]
    for row in rows[1:]:
        if row["event"]=="TARGET_CHANGE":
            check(row["previous_target"]==current and row["target"]!=current,"change continuity")
            current=row["target"]
        else:
            check(row["target"]==current,"unobserved change at snapshot")
    publications=[]
    for i,row in enumerate(changes):
        end=changes[i+1]["seq"] if i+1<len(changes) else len(rows)
        consumers=[r["seq"] for r in driver if row["seq"]<r["seq"]<end]
        publications.append(dict(seq=row["seq"],clock=row["clock"],active=row["active"],
            pc=row["pc"],mnemonic=row["mnemonic"],before=row["previous_target"],
            target=row["target"],consumer_entries=consumers))
    (t/"publications.json").write_text(json.dumps(publications,indent=2))
    stages=[]
    for i,(start,requested) in enumerate(schedule):
        m=[r for r in manager if r["stage"]==i]
        d=[r for r in driver if r["stage"]==i]
        check(len(m)>=5 and len(d)>=5,"insufficient segment samples")
        settled=m[-min(20,len(m)): ]
        check(all(r["map_input"]==77 and r["tps_input"]==40 for r in m),"stimulus mismatch")
        stages.append(dict(stage=i,start_seconds=start,rpm_start=requested,rpm_end=POINTS[i+1][1],
            segment_rpm_codes=sorted(set(r["segment_rpm"] for r in m)),
            rpm_code_range=[min(r["rpm"] for r in m),max(r["rpm"] for r in m)],
            manager_samples=len(m),driver_samples=len(d),
            settled_processed_map=sorted(set(r["map"] for r in settled)),
            settled_working_tps=sorted(set(r["working_tps"] for r in settled)),
            settled_error_codes=sorted(set(r["rpm_error_candidate"] for r in settled)),
            settled_target_codes=sorted(set(r["target"] for r in settled)),
            driver_target_codes=sorted(set(r["target"] for r in d)),
            changes=sum(r["stage"]==i for r in changes)))
    result.update(status="NATIVE_VARIABLE_RPM_OBSERVATION_PASS",
        angle_rpm_points=POINTS,schedule=schedule,duration_seconds=duration,stages=stages,
        changes=len(changes),postboot_changes=sum(r["active"] for r in changes),
        writers=dict(Counter(hex(r["pc"]) for r in changes)),
        manager_entries=len(manager),driver_entries=len(driver),
        publications_seen_by_driver=sum(bool(p["consumer_entries"]) for p in publications),
        reference_archive_sha256="b3afc3799df24216f28d5a70437b2890ca358a6f59720b2e8e3aa06cdde94214",
        regulation="OPEN_PENDING_CAUSAL_REVIEW",physical="DEFERRED",additive_global_coverage=0)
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
                    scope="offline RPM input variation with passive observation; no RAM seeds or hardware output; not a closed-loop plant model")
        with (t/"full.log").open("w") as log:
            print(platform.platform(),sys.version,"BASE",BASE,file=log,flush=True)
            try: execute(t,gitdir,log,result)
            except Exception: traceback.print_exc(file=log)
            print("SUMMARY",result,file=log,flush=True)
        (t/"summary.json").write_text(json.dumps(result,indent=2))
        archive=desk/("07_IAC_REGULATION07_"+datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")+".zip")
        with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as z:
            for name in ("summary.json","full.log","trace.csv","publications.json"):
                if (t/name).is_file():z.write(t/name,name)
            z.write(__file__,"runner.py")
        print(result["status"],archive,flush=True)
        return int(result["status"]!="NATIVE_VARIABLE_RPM_OBSERVATION_PASS")
if __name__=="__main__":sys.exit(main())

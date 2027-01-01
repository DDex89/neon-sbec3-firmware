#!/usr/bin/env python3
"""07 TCC-41: passive ordinary TPS routine trace, hot stationary model RESET/MAIN.
No direct routine calls, no RAM seeds, no ROM edits, no simulated VSS.
"""
import csv, datetime, hashlib, json, os, platform, subprocess, sys, tempfile, traceback, zipfile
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
SCHEDULE = [(0,77,40),(1.5,77,45),(3,77,35),(4.5,77,40)]
TPS_ENTRY, TPS_EXIT = 0x119e8, 0x11cb4
OBSERVE_SITES = {0x11b06:"GATE_A",0x11b42:"GATE_B",0x11c4e:"GATE_C",0x11c90:"RELATIVE_IN"}
FIELDS = {
    "phase":0x10c, "speed":0x30c, "rpm":0x306, "map":0x32b,
    "raw_tps":0x31a, "last_tps":0x32d, "working_tps":0x32f, "baseline":0x09,
    "relative_tps":0x31b, "throttle_flags":0x31f, "drive_flags":0x305,
    "coolant":0x333, "vbat":0x317, "ratio":0x33b, "command":0x47e,
    "tcc_flags":0x28c, "delay":0x28d, "map_reference":0x28e,
    "map_previous":0x1f0, "test_timer":0x298,"fail_count":0x299,
    "stable_count":0x29a,
    "switch_state":0x303,"state_0674":0x674,"state_0588":0x588,
    "state_010b":0x10b,"countdown_033d":0x33d,"state_012c":0x12c,
    "state_0813":0x813,"state_0119":0x119,"state_011f":0x11f,
}
WORDS = {"filtered_ratio":0x290,"ratio_peak":0x292,"filtered_tps":0x294,"saved_tps":0x296}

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
    from crank_cam_fixture import Bench, Timeline, edges_from_profile, labels, DEFAULT_PROFILE, apply_image_profile
    from cpu16 import decode
    # Match the existing IAC/TCC ordinary fixture defaults; not --relays profile.
    profile=json.loads(Path(DEFAULT_PROFILE).read_bytes())
    eq=labels(PN)
    check(eq["Map"]==0x32b and eq["ThrottleState"]==0x31f and eq["DriveFlags"]==0x305,"equate mapping")
    check(apply_image_profile(image,eq),"exact-image thermistor profile missing")
    check(eq["CoolantRaw"]==0x314 and eq["IoCtl12"]==0x812,"thermistor mapping")
    result["profile"]={"coolant_input_c":90,"air_input_c":25,"rpm_input":800,"schedule":SCHEDULE}
    for pc in (0x168a6,0x16a3e,TPS_EXIT):
        check(decode(image,pc).mn=="RTS","exit opcode "+hex(pc))
    cycles=48
    timeline=Timeline([(0,800),(cycles*720,800)],FSYS)
    pins,edges=edges_from_profile(profile,1,1,0,timeline,500,cycles)
    rows=[]
    class Trace(Bench):
        active=False
        stage=-1
        call_id=0
        inside=False
        def observe(self,event,pc=-1,before=-1):
            b={k:self.ram_byte(a) for k,a in FIELDS.items()}
            b.update({k:self.ram_word(a) for k,a in WORDS.items()})
            rows.append(dict(clock=self.clk,event=event,stage=self.stage,pc=pc,
                call_id=self.call_id if self.inside else 0,baseline_before=before,
                map_input=self.adc_in["MapRaw"],tps_input=self.adc_in["ThrottleRaw"],
                **b,command_on=int(not (b["command"]&0x20))))
        def step(self,pc):
            if self.active:
                sec=(self.clk-self.t0)/FSYS
                stage=max(i for i,s in enumerate(SCHEDULE) if sec>=s[0])
                if stage!=self.stage:
                    self.stage=stage
                    _,m,v=SCHEDULE[stage]
                    self.adc_in.update(MapRaw=m,ThrottleRaw=v)
                    self.observe("INPUT",pc)
                    print("STIMULUS",stage+1,"/4",flush=True)
                if pc==TPS_ENTRY:
                    check(not self.inside,"overlapping observed TPS calls")
                    self.call_id+=1
                    self.inside=True
                    self.observe("TPS_IN",pc)
                if self.inside and pc in OBSERVE_SITES:
                    self.observe(OBSERVE_SITES[pc],pc)
                if pc in (0x1675c,0x168a8):
                    self.observe("CONTROL_IN" if pc==0x1675c else "MONITOR_IN",pc)
            before=self.ram_byte(FIELDS["baseline"])
            super().step(pc)
            if before!=self.ram_byte(FIELDS["baseline"]):
                self.observe("BASELINE_CHANGE",pc,before)
            if self.active and self.inside and pc==TPS_EXIT:
                self.observe("TPS_OUT",pc)
                self.inside=False
            if self.active and pc in (0x168a6,0x16a3e):
                self.observe("CONTROL_OUT" if pc==0x168a6 else "MONITOR_OUT",pc)
    cpu=Trace(image,eq,pins,edges,timeline,500,{"CoolantC":90,"AirC":25,"MapRaw":77,"ThrottleRaw":40},FSYS)
    cpu.div_policy="halt"
    boot_ok=False;run_ok=False
    try:
        cpu.adc_in.update(MapRaw=77,ThrottleRaw=40)
        cpu.observe("PREBOOT")
        check(cpu.boot(FSYS//2)==0x0d0ae,"RESET did not reach expected MAIN")
        boot_ok=True
        cpu.active=True;cpu.observe("BOOT")
        check(cpu.run(cpu.t0+int(6.0*FSYS)) is False,"unexpected run stop")
        cpu.observe("END")
        run_ok=True
    finally:
        names=["clock","event","stage","pc","call_id","baseline_before","map_input","tps_input",*FIELDS,*WORDS,"command_on"]
        with (t/"trace.csv").open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=names);w.writeheader();w.writerows(rows)
        counts=Counter(r["event"] for r in rows)
        result.update(boot_ok=boot_ok,run_ok=run_ok,events=dict(counts),
                      cam_errors=cpu.cam_err_events,division_overflows=cpu.div_overflows,
                      modeled_clock_end=cpu.clk,modeled_clock_boot=cpu.t0)
        emit("EVENTS",dict(counts),"cam_errors",cpu.cam_err_events,"division_overflows",cpu.div_overflows)
    # Classify observation independently from evidence of learning.
    check(not cpu.div_overflows and cpu.cam_err_events==0,"fixture execution errors")
    check(bytes(cpu.mem[:len(image)])==image,"FLASH changed")
    ctrl=[r for r in rows if r["event"]=="CONTROL_OUT"]
    mon=[r for r in rows if r["event"]=="MONITOR_OUT"]
    check(ctrl and mon,"missing completed observations")
    check(all(r["speed"]==0 for r in ctrl),"stationary scope violated")
    stages=[]
    for i,(_,m,v) in enumerate(SCHEDULE):
        samples=[r for r in ctrl if r["stage"]==i]
        check(len(samples)>=10,"insufficient stage samples "+str(i))
        settled=samples[-10:]
        check(all(r["map_input"]==m and r["tps_input"]==v for r in settled),"stimulus mismatch")
        matched=sum(r["raw_tps"]==v and r["working_tps"]==v for r in settled)
        arithmetic=sum(r["relative_tps"]==max(0,r["working_tps"]-r["baseline"]) for r in settled)
        stages.append(dict(stage=i,requested=v,samples=len(samples),settled_raw_working_matches=matched,
            settled_relative_matches=arithmetic,baseline_values=sorted(set(r["baseline"] for r in samples)),
            consumer_samples=len(settled),last=settled[-1]))
        check(matched==10 and arithmetic==10,"settled observation mismatch stage "+str(i))
        print("STAGE",i+1,"/4","observed TPS",v,"baseline",stages[-1]["baseline_values"],flush=True)
    boot_index=next(i for i,r in enumerate(rows) if r["event"]=="BOOT")
    post=rows[boot_index:]
    calls={}
    for row in post:
        if row["call_id"]:
            calls.setdefault(row["call_id"],[]).append(row)
    completed=[]
    incomplete=[]
    for cid,trace in calls.items():
        kinds=[r["event"] for r in trace]
        check(kinds.count("TPS_IN")==1 and kinds[0]=="TPS_IN","entry pairing")
        if "TPS_OUT" not in kinds:
            incomplete.append(cid);continue
        check(kinds.count("TPS_OUT")==1 and kinds[-1]=="TPS_OUT","return pairing")
        check(kinds.count("RELATIVE_IN")==1,"missing relative publication")
        end=trace[-1]
        check(end["relative_tps"]==max(0,end["working_tps"]-end["baseline"]),"return relative mismatch")
        completed.append(cid)
    check(len(completed)>=100,"insufficient completed TPS observations")
    check(len(incomplete)<=1 and (not incomplete or incomplete==[max(calls)]),"unpaired routine observation")
    check(all(r["coolant"]==219 for r in ctrl[-10:]),"hot profile not established at final window")
    changes=[r for r in post if r["event"]=="BASELINE_CHANGE"]
    result.update(status="NATIVE_OBSERVATION_PASS",stages=stages,
        tps_calls_completed=len(completed),tps_calls_incomplete=incomplete,
        site_counts=dict(Counter(r["event"] for r in post if r["event"] in OBSERVE_SITES.values())),
        postboot_baseline_changes=changes,
        baseline_disposition="POSTBOOT_CHANGE_OBSERVED" if changes else "HOLD_ONLY",
        completed_control_samples=len(ctrl),completed_monitor_samples=len(mon),
        physical="DEFERRED",learning_provenance="OPEN",retention="OPEN",
        tcc_causal_integration="OPEN",additive_global_coverage=0)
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
                    scope="hot stationary offline passive TPS entry/exit and instruction-boundary observations; no VSS stimulus, RAM seeds or direct calls")
        with (t/"full.log").open("w") as log:
            print(platform.platform(),sys.version,"BASE",BASE,file=log,flush=True)
            try: execute(t,gitdir,log,result)
            except Exception: traceback.print_exc(file=log)
            print("SUMMARY",result,file=log,flush=True)
        (t/"summary.json").write_text(json.dumps(result,indent=2))
        archive=desk/("07_TCC41_"+datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")+".zip")
        with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as z:
            for name in ("summary.json","full.log","trace.csv"):
                if (t/name).is_file():z.write(t/name,name)
            z.write(__file__,"runner.py")
        print(result["status"],archive,flush=True)
        return int(result["status"]!="NATIVE_OBSERVATION_PASS")
if __name__=="__main__":sys.exit(main())

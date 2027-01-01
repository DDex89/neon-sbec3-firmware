#!/usr/bin/env python3
"""07 TEMP-HISTORY-05: offline rising coolant reference observation.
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
SCHEDULE=[(0.0,25,25),(0.6,90,25)]
DURATION=8.6
FIELDS={"raw_ect":0x314,"raw_iat":0x312,"working_ect":0x333,
        "working_iat":0x311,"start_ect":0x331,"start_ect2":0x313,
        "start_iat":0x575,"start_ect_fraction":0x332,"start_ect_coefficient":0x334,
        "range_control":0x812}
SITES={0x110b6:"TEMP_PROCESS_IN",0x0a200:"IAC_MANAGER_IN",
       0x1675c:"TCC_CONTROL_IN",0x07e60:"INPUT_FILTER_IN"}
EXITS={0x11210:"TEMP_PROCESS_OUT",0x07f3e:"INPUT_FILTER_OUT"}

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
    check(apply_image_profile(image,eq),"exact-image temperature profile")
    check(eq["CoolantRaw"]==0x314 and eq["AirTempRaw"]==0x312 and eq["IoCtl12"]==0x812,"thermal mapping")
    for pc in EXITS:
        check(decode(image,pc).mn=="RTS","exit opcode "+hex(pc))
    cycles=64
    timeline=Timeline([(0,800),(cycles*720,800)],FSYS)
    pins,edges=edges_from_profile(profile,1,1,0,timeline,500,cycles)
    rows=[]
    class Trace(Bench):
        active=False
        stage=0
        trace_pc=-1
        def thermal_fields(self):
            return tuple(self.ram_byte(a) if k!="range_control" else self.ram_byte(a)&0x18 for k,a in FIELDS.items())
        def observe_temperature(self,event,pc=-1,previous=None,channel=-1,select=-1,name="",value=-1):
            values=self.thermal_fields()
            rows.append(dict(seq=len(rows),clock=self.clk,event=event,active=int(self.active),
                pc=pc,stage=self.stage,requested_ect_c=self.adc_in["CoolantC"],
                requested_iat_c=self.adc_in["AirC"],channel=channel,select=select,adc_name=name,
                adc_result=value,acquisition_id="",acquisition_clock="",
                previous=json.dumps(previous) if previous is not None else "",
                slow_counter=self.ram_byte(0x577),range_counter=self.ram_byte(0x153),
                **dict(zip(FIELDS,values)),range_ect_cold=int(bool(values[-1]&8)),
                range_iat_cold=int(bool(values[-1]&16))))
        def adc_value(self,ch):
            v=super().adc_value(ch)
            sel=getattr(self,"adc_sel",0)
            name=self.adc_mux.get((ch,sel))
            if name in ("CoolantRaw","AirTempRaw"):
                self.observe_temperature("ADC_RESULT_QUERY",self.trace_pc,channel=ch,select=sel,name=name,value=v)
            return v
        def step(self,pc):
            self.trace_pc=pc
            if self.active:
                elapsed=(self.clk-self.t0)/FSYS
                stage=max(i for i,(start,_,_) in enumerate(SCHEDULE) if elapsed>=start)
                if stage!=self.stage:
                    self.stage=stage
                    _,ect,iat=SCHEDULE[stage]
                    self.adc_in.update(CoolantC=ect,AirC=iat)
                    self.observe_temperature("INPUT_CHANGE",pc)
                    print("STAGE",stage+1,"/2",ect,iat,flush=True)
                if pc in SITES:
                    self.observe_temperature(SITES[pc],pc)
            before=self.thermal_fields()
            super().step(pc)
            if before!=self.thermal_fields():
                self.observe_temperature("THERMAL_STATE_CHANGE",pc,before)
            if self.active and pc in EXITS:
                self.observe_temperature(EXITS[pc],pc)
    cpu=Trace(image,eq,pins,edges,timeline,500,{"CoolantC":25,"AirC":25,"MapRaw":77,"ThrottleRaw":40},FSYS)
    cpu.div_policy="halt"
    try:
        check(set(cpu.therm)=={"ThermistorHot","ThermistorCold"},"missing thermal tables")
        check({"CoolantRaw","AirTempRaw"}<=set(cpu.adc_mux.values()),"missing thermal mux mapping")
        cpu.observe_temperature("PREBOOT")
        check(cpu.boot(FSYS//2)==0x0d0ae,"unexpected MAIN entry")
        cpu.active=True
        cpu.observe_temperature("BOOT")
        result["boot_clock"]=cpu.t0
        check(cpu.run(cpu.t0+round(DURATION*FSYS)) is False,"unexpected stop")
        cpu.observe_temperature("END")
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
    check(all(x["clock"]<=y["clock"] for x,y in zip(rows,rows[1:])),"clock order")
    boot=next(r for r in rows if r["event"]=="BOOT")
    post=[r for r in rows if r["active"]]
    check(sum(r["event"]=="INPUT_CHANGE" for r in post)==1,"input schedule")
    current=tuple(rows[0][k] for k in FIELDS)
    for row in rows[1:]:
        observed=tuple(row[k] for k in FIELDS)
        if row["event"]=="THERMAL_STATE_CHANGE":
            check(tuple(json.loads(row["previous"]))==current and observed!=current,"change continuity")
            current=observed
        elif row["event"]!="ADC_RESULT_QUERY":
            check(observed==current,"state changed outside observed instruction")
    stages=[]
    for i,(start,ect,iat) in enumerate(SCHEDULE):
        sub=[r for r in post if r["stage"]==i]
        counts=Counter(r["event"] for r in sub)
        q=Counter(r["adc_name"] for r in sub if r["event"]=="ADC_RESULT_QUERY")
        check(q["CoolantRaw"]>0 and q["AirTempRaw"]>0,"thermal result query missing")
        check(all(counts[k]>0 for k in ("TEMP_PROCESS_IN","TEMP_PROCESS_OUT","TCC_CONTROL_IN","IAC_MANAGER_IN")),"missing observation stage")
        stages.append(dict(stage=i,requested_ect_c=ect,requested_iat_c=iat,
            events=dict(counts),adc_result_queries=dict(q),
            first={k:sub[0][k] for k in FIELDS},last={k:sub[-1][k] for k in FIELDS},
            ect_ranges=sorted(set(r["range_ect_cold"] for r in sub)),
            iat_ranges=sorted(set(r["range_iat_cold"] for r in sub))))
    changes=[r for r in post if r["event"]=="THERMAL_STATE_CHANGE"]
    transitions={}
    for channel in ("ect","iat"):
        key="range_"+channel+"_cold"
        transitions[channel]=[
            dict(seq=y["seq"],clock=y["clock"],stage=y["stage"],before=x[key],after=y[key])
            for x,y in zip(post,post[1:]) if x[key]!=y[key]
        ]
    # ADC query rows may occur inside an instruction; count actual boundary updates separately.
    boundary=[r for r in post if r["event"]!="ADC_RESULT_QUERY"]
    deltas={}
    for channel in ("ect","iat"):
        key="working_"+channel
        deltas[channel]=dict(Counter(str(y[key]-x[key]) for x,y in zip(boundary,boundary[1:]) if y[key]!=x[key]))
    entries=[r for r in post if r["event"]=="INPUT_FILTER_IN"]
    returns=[r for r in post if r["event"]=="INPUT_FILTER_OUT"]
    complete=[(a,b) for a,b in zip(entries,returns) if a["seq"]<b["seq"]]
    check(len(complete)==len(entries)==len(returns),"unpaired input filter")
    check(all(b["seq"]<c["seq"] for (a,b),(c,d) in zip(complete,complete[1:])),"overlapping input filter observations")
    updates=[]
    for a,b in complete:
        old=256*a["start_ect"]+a["start_ect_fraction"]
        new=256*b["start_ect"]+b["start_ect_fraction"]
        if old!=new:
            updates.append(dict(entry_seq=a["seq"],exit_seq=b["seq"],clock=b["clock"],
                old_word=old,new_word=new,working_code=a["working_ect"],
                coefficient=a["start_ect_coefficient"],counter_before=a["slow_counter"],counter_after=b["slow_counter"]))
    result.update(status="NATIVE_RISING_HISTORY_OBSERVATION_PASS",
        range_transitions=transitions,working_code_deltas=deltas,
        input_filter_pairs=len(complete),slow_reference_updates=updates,
        rising_reference_observed=any(u["new_word"]>u["old_word"] for u in updates),
        schedule=SCHEDULE,duration_seconds=DURATION,stages=stages,
        postboot_changes=len(changes),boot={k:boot[k] for k in FIELDS},
        final={k:post[-1][k] for k in FIELDS},
        start_copies_constant=all(all(r[k]==boot[k] for k in ("start_ect","start_ect2","start_iat")) for r in post),
        acquisition_identity="UNKNOWN",actual_acquisition_age="OPEN",
        first_actual_consumer_read="OPEN",rekey="OPEN",physical="DEFERRED",additive_global_coverage=0)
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
                    scope="offline rising coolant history; passive observation; query clocks are not acquisition times; no physical convergence claim")
        with (t/"full.log").open("w") as log:
            print(platform.platform(),sys.version,"BASE",BASE,file=log,flush=True)
            try: execute(t,gitdir,log,result)
            except Exception: traceback.print_exc(file=log)
            print("SUMMARY",result,file=log,flush=True)
        (t/"summary.json").write_text(json.dumps(result,indent=2))
        archive=desk/("07_TEMP_HISTORY05_"+datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")+".zip")
        with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as z:
            for name in ("summary.json","full.log","trace.csv"):
                if (t/name).is_file():z.write(t/name,name)
            z.write(__file__,"runner.py")
        print(result["status"],archive,flush=True)
        return int(result["status"]!="NATIVE_RISING_HISTORY_OBSERVATION_PASS")
if __name__=="__main__":sys.exit(main())

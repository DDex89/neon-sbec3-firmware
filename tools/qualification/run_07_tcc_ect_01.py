#!/usr/bin/env python3
"""07 ECT-01: stock RESET/MAIN and existing exact-image thermistor input profile.
Two independent cold boots at constant 25/90 C model inputs, no RAM seeds,
VSS stimulus, direct target calls, or changes to firmware or shared fixture.
Temperature gate is observed numerically, not a complete Apply assertion.
"""
import csv, datetime, hashlib, json, os, platform, statistics, subprocess, sys, tempfile, traceback, zipfile
from pathlib import Path
from collections import Counter
from run_07_tcc_main_observation_01 import BASE, ROM_REV, ROM_SHA, PN, PINS, FSYS, check, sha, blob

def execute(t, gitdir, log, result):
    def emit(*x): print(*x,file=log,flush=True)
    def git(*args): return subprocess.check_output(["git","-C",str(gitdir),*args],stderr=log,timeout=180)
    check(git("cat-file","-t",BASE).strip()==b"commit","missing stock source")
    root=t/"stock"
    for name,pin in PINS.items():
        b=git("show",BASE+":"+name)
        check(blob(b)==pin,"blob mismatch "+name)
        f=root/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
        emit("PIN",name,pin,"PASS")
    image=None
    roots=[Path.cwd(),Path.home()/"Downloads",Path("/mnt/c/Users/HellF/Downloads"),Path("/mnt/c/Users/HellF/Desktop/Repo")]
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
        check(subprocess.check_output(["git","-C",str(d),"rev-parse","FETCH_HEAD"]).decode().strip()==ROM_REV,"ROM revision mismatch")
        image=subprocess.check_output(["git","-C",str(d),"show",ROM_REV+":references/"+PN+"/original/flash.bin"],stderr=log)
    check(len(image)==131072 and sha(image)==ROM_SHA,"ROM identity")
    check(image[0x31d]==1 and image[0x321]&0x20 and image[0x323]==13,"stock option identity")
    emit("ROM",ROM_SHA,"PASS")
    sys.path.insert(0,str(root/"tools"))
    from crank_cam_fixture import Bench, Timeline, edges_from_profile, labels, DEFAULT_PROFILE, apply_image_profile, thermistor_raw
    profile=json.loads(Path(DEFAULT_PROFILE).read_bytes())
    eq=labels(PN)
    check(apply_image_profile(image,eq),"exact-image thermistor profile missing")
    check(eq["CoolantRaw"]==0x314 and eq["AirTempRaw"]==0x312 and eq["IoCtl12"]==0x812,"thermistor RAM mapping")
    check(image[0x36b]==185,"TCC coolant minimum")
    def lookup(pts,x):
        if x<=pts[0][0]:return pts[0][1]
        if x>=pts[-1][0]:return pts[-1][1]
        for (a,y),(b,z) in zip(pts,pts[1:]):
            if a<=x<=b:
                q=(abs(z-y)*(x-a))//(b-a)
                return y+(q if z>=y else -q)
        raise AssertionError("lookup range")
    rows=[];cases=[]
    try:
        for temp in (25,90):
            cycles=24
            timeline=Timeline([(0,800),(cycles*720,800)],FSYS)
            pins,edges=edges_from_profile(profile,1,1,0,timeline,500,cycles)
            class EctBench(Bench):
                active=False
                def observe(self,event):
                    cold=bool(self.ram_byte(0x812)&8)
                    pts=self.therm["ThermistorCold" if cold else "ThermistorHot"]
                    raw=self.ram_byte(0x314)
                    predicted=thermistor_raw(pts,temp)
                    rows.append(dict(case_temp_c=temp,clock=self.clk,seconds=(self.clk-self.t0)/FSYS,
                        event=event,phase=self.ram_byte(0x10c),range_cold=int(cold),
                        raw_ect=raw,predicted_input=predicted,lookup_target=lookup(pts,raw),
                        processed_ect=self.ram_byte(0x333),ect_fault_bits=self.ram_byte(0x135)&0xc0,
                        coolant_gate=int(self.ram_byte(0x333)>=image[0x36b]),
                        throttle_flags=self.ram_byte(0x31f),drive_flags=self.ram_byte(0x305),
                        speed=self.ram_byte(0x30c),command_on=int(not(self.ram_byte(0x47e)&0x20))))
                def step(self,pc):
                    if self.active and pc in (0x110b6,0x1675c):
                        self.observe("ECT_PROCESS_IN" if pc==0x110b6 else "TCC_CONTROL_IN")
                    super().step(pc)
            cpu=EctBench(image,dict(eq),pins,edges,timeline,500,{"CoolantC":temp,"AirC":25},FSYS)
            cpu.div_policy="halt"
            case=dict(temp_c=temp,boot_ok=False,run_ok=False,checks={})
            cases.append(case)
            try:
                check(cpu.adc_mux.get((1,6))=="CoolantRaw","mux channel 1/select 6 not CoolantRaw: "+str(cpu.adc_mux))
                check(set(cpu.therm)=={"ThermistorHot","ThermistorCold"},"thermistor tables missing")
                check(cpu.boot(FSYS//2)==0x0d0ae,"unexpected MAIN entry")
                case["boot_ok"]=True
                cpu.active=True;cpu.observe("BOOT")
                check(cpu.run(cpu.t0+round(3.2*FSYS)) is False,"unexpected stop")
                case["run_ok"]=True;cpu.observe("END")
                control=[r for r in rows if r["case_temp_c"]==temp and r["event"]=="TCC_CONTROL_IN"]
                samples=[r for r in control if 2.2<=r["seconds"]<3.2]
                process=[r for r in rows if r["case_temp_c"]==temp and r["event"]=="ECT_PROCESS_IN"]
                check(bool(samples),"empty settled window")
                case.update(control_calls=len(control),process_calls=len(process),settled_samples=len(samples),
                    ranges=sorted(set(r["range_cold"] for r in samples)),
                    raw_codes=sorted(set(r["raw_ect"] for r in samples)),
                    predicted_codes=sorted(set(r["predicted_input"] for r in samples)),
                    lookup_targets=sorted(set(r["lookup_target"] for r in samples)),
                    processed_codes=sorted(set(r["processed_ect"] for r in samples)),
                    gate_samples=sum(r["coolant_gate"] for r in samples),
                    ect_fault_bits=sorted(set(r["ect_fault_bits"] for r in samples)),
                    command_on_samples=sum(r["command_on"] for r in samples))
                case["checks"]={
                    "process_called":len(process)>0,
                    "settled_window":len(samples)>=50,
                    "range_selection":all(r["range_cold"]==int(temp==25) for r in samples),
                    "raw_matches_profile":all(r["raw_ect"]==r["predicted_input"] for r in samples),
                    "processed_matches_lookup_deadband":all(0<=r["lookup_target"]-r["processed_ect"]<=2 for r in samples),
                    "coolant_gate_expected":all(r["coolant_gate"]==int(temp==90) for r in samples),
                    "no_ect_fault_bits":all(r["ect_fault_bits"]==0 for r in samples),
                    "no_fixture_errors":not cpu.div_overflows and cpu.cam_err_events==0,
                    "flash_unchanged":bytes(cpu.mem[:len(image)])==image,
                }
                case["status"]="PASS" if all(case["checks"].values()) else "PARTIAL"
            finally:
                case.update(cam_errors=cpu.cam_err_events,division_overflows=cpu.div_overflows)
                emit("CASE",case)
    finally:
        result["cases"]=cases
        if rows:
            with (t/"trace.csv").open("w",newline="") as f:
                w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    result["status"]="NATIVE_ECT_INPUT_PASS" if len(cases)==2 and all(c.get("status")=="PASS" for c in cases) else "PARTIAL"
    result.update(physical="DEFERRED",moving_tcc="OPEN",pn_input="OPEN",additive_global_coverage=0)
    emit("SUMMARY",result)

def main():
    check(__debug__ and len(sys.argv)==2,"usage: runner.py GIT_SNAPSHOT_DIR (without -O)")
    desk=Path(os.environ.get("TCC_OUTPUT","/mnt/c/Users/HellF/Desktop"))
    check(desk.is_dir(),"desktop not found")
    with tempfile.TemporaryDirectory(prefix="07_ect_") as td:
        t=Path(td)
        result=dict(status="BLOCKED_OR_FAIL",source_commit=BASE,rom_sha256_expected=ROM_SHA,pins=PINS,
                    runner_sha256=sha(Path(__file__).read_bytes()),support_sha256=sha(Path(__file__).with_name("run_07_tcc_main_observation_01.py").read_bytes()),
                    scope="stock RESET/MAIN with exact-image thermistor profile; two constant-temperature boots; no physical calibration or TCC Apply claim")
        with (t/"full.log").open("w") as log:
            print(platform.platform(),sys.version,file=log,flush=True)
            try: execute(t,Path(sys.argv[1]).resolve(),log,result)
            except Exception: traceback.print_exc(file=log)
            print("FINAL",result,file=log,flush=True)
        (t/"summary.json").write_text(json.dumps(result,indent=2))
        archive=desk/("07_TCC_ECT_01_"+datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")+".zip")
        with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as z:
            for name in ("summary.json","full.log","trace.csv"):
                if (t/name).is_file(): z.write(t/name,name)
            for f in (Path(__file__),Path(__file__).with_name("run_07_tcc_main_observation_01.py")):z.write(f,f.name)
        print(result["status"],archive,flush=True)
        return int(result["status"]!="NATIVE_ECT_INPUT_PASS")
if __name__=="__main__":sys.exit(main())

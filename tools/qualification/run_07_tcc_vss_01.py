#!/usr/bin/env python3
"""07 VSS-01: stock RESET/MAIN and modeled IC3 input edges.
No RAM seeds, direct routine calls, P/N change or firmware/peripheral register patches.
The test-only adapter models IC3 pin/capture; not a hardware electrical model.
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
    from crank_cam_fixture import Bench, Timeline, edges_from_profile, labels, DEFAULT_PROFILE, R
    profile=json.loads(Path(DEFAULT_PROFILE).read_bytes())
    eq=labels(PN)
    timeline=Timeline([(0,800),(56*720,800)],FSYS)
    pins,edges=edges_from_profile(profile,1,1,0,timeline,500,56)
    pins["vss"]=1
    # Falling edges at 50 Hz for two seconds, then at 100 Hz for two seconds.
    # Start with a quiet pin; stop at high level. Pulse frequencies are not km/h.
    planned=0
    for start,hz in ((0.5,50),(2.5,100)):
        for i in range(2*hz):
            for delta,level in ((0,0),(0.5,1)):
                seconds=start+(i+delta)/hz
                edges.append((round(seconds*FSYS),"vss",level,500+seconds*800*6))
            planned+=1
    edges.sort()
    rows=[]; counters=Counter()
    class VssBench(Bench):
        active=False
        current_pc=None
        def observe(self,event):
            rows.append(dict(clock=self.clk,seconds=(self.clk-self.t0)/FSYS,event=event,
                vss_pin=self.pin["vss"],tctl2=self.mem[R["TCTL2"]],tmsk1=self.mem[R["TMSK1"]],
                tic3=self.tic[3],tflg1=self.tflg1,phase=self.ram_byte(0x10c),
                pulse_count=self.ram_byte(0x466),distance_word=self.ram_word(0x32),
                period_hi=self.ram_word(0x6d0),period_lo=self.ram_word(0x6d2),
                speed_word=self.ram_word(0x30a),speed=self.ram_byte(0x30c),
                speed_secondary=self.ram_byte(0x30d),speed_flags=self.ram_byte(0x30e),
                drive_flags=self.ram_byte(0x305),pn_state=self.ram_byte(0x304),
                coolant=self.ram_byte(0x333),relative_tps=self.ram_byte(0x31b),
                command_on=int(not(self.ram_byte(0x47e)&0x20)),delay=self.ram_byte(0x28d)))
        def rb(self,a):
            v=super().rb(a)
            if (a&0xfffff)==R["PORTGP"]:
                v=(v&~4)|(self.pin["vss"]<<2)
            return v
        def apply_edge(self,t,pin,nl,ang):
            if pin!="vss": return super().apply_edge(t,pin,nl,ang)
            self.pa_account(t)
            old=self.pin[pin];self.pin[pin]=nl
            sel=(self.mem[R["TCTL2"]]>>4)&3
            counters["vss_edges"]+=1
            if old!=nl and (sel==3 or (sel==1 and nl) or (sel==2 and not nl)):
                counters["captures"]+=1
                if self.tflg1&4: counters["capture_overruns"]+=1
                self.tic[3]=self.tcnt_at(t);self.tflg1|=4
                if not self.mem[R["TMSK1"]]&4: counters["captures_masked"]+=1
                if self.active:self.observe("CAPTURE")
            self.events.append(("edge",ang,pin,nl))
        def wb(self,a,v):
            a&=0xfffff
            old=self.mem[a] if a==0xf8466 else None
            super().wb(a,v)
            if self.active and a==0xf8466 and 0x520c<=self.current_pc<0x5410 and self.mem[a]==((old+1)&255):
                counters["ic3_pulse_updates"]+=1
        def step(self,pc):
            self.current_pc=pc
            if self.active and pc==0x520c:
                counters["ic3_entries"]+=1;self.observe("IC3_IN")
            if self.active and pc==0x1675c:
                counters["control_calls"]+=1;self.observe("TCC_CONTROL_IN")
            super().step(pc)
    cpu=VssBench(image,eq,pins,edges,timeline,500,{},FSYS)
    cpu.div_policy="halt"
    boot_ok=False;run_ok=False
    try:
        check(cpu.boot(FSYS//2)==0x0d0ae,"unexpected MAIN entry")
        boot_ok=True;cpu.active=True;cpu.observe("BOOT")
        check(cpu.run(cpu.t0+round(7.5*FSYS)) is False,"unexpected stop")
        run_ok=True;cpu.observe("END")
    finally:
        if rows:
            with (t/"trace.csv").open("w",newline="") as f:
                w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
        result.update(boot_ok=boot_ok,run_ok=run_ok,counters=dict(counters),planned_captures=planned,
                      vector43_returns=sum(v==0x43 for v,_,_ in cpu.isr_log),
                      cam_errors=cpu.cam_err_events,division_overflows=cpu.div_overflows)
        emit("EVENTS",result)
    check(not cpu.div_overflows and cpu.cam_err_events==0,"fixture execution errors")
    check(bytes(cpu.mem[:len(image)])==image,"FLASH changed")
    control=[r for r in rows if r["event"]=="TCC_CONTROL_IN"]
    windows={}
    for name,a,b in (("quiet",0,0.45),("50Hz",1.8,2.45),("100Hz",3.8,4.45),("stopped",6.5,7.5)):
        sample=[r for r in control if a<=r["seconds"]<b]
        check(bool(sample),"empty window "+name)
        speeds=[r["speed"] for r in sample]
        windows[name]=dict(samples=len(sample),min=min(speeds),max=max(speeds),median=statistics.median(speeds),
                          drive_flags=sorted(set(r["drive_flags"] for r in sample)),
                          coolant=sorted(set(r["coolant"] for r in sample)),
                          command_on=sum(r["command_on"] for r in sample))
    result["windows"]=windows
    result["checks"]={
        "all_falling_edges_captured":counters["captures"]==planned and counters["vss_edges"]==2*planned,
        "no_capture_overrun":counters["capture_overruns"]==0,
        "all_ic3_executed":counters["ic3_entries"]==planned==result["vector43_returns"],
        "all_pulse_updates":counters["ic3_pulse_updates"]==planned,
        "quiet_zero":windows["quiet"]["max"]==0,
        "positive_speed":windows["50Hz"]["median"]>0,
        "frequency_response":windows["100Hz"]["median"]>windows["50Hz"]["median"],
        "decay_after_stop":windows["stopped"]["median"]<windows["100Hz"]["median"],
    }
    result["status"]="NATIVE_VSS_CHAIN_PASS" if all(result["checks"].values()) else "PARTIAL"
    result.update(physical="DEFERRED",moving_tcc="OPEN",additive_global_coverage=0)
    emit("SUMMARY",result)

def main():
    check(__debug__ and len(sys.argv)==2,"usage: runner.py GIT_SNAPSHOT_DIR (without -O)")
    desk=Path(os.environ.get("TCC_OUTPUT","/mnt/c/Users/HellF/Desktop"))
    check(desk.is_dir(),"desktop not found")
    with tempfile.TemporaryDirectory(prefix="07_vss_") as td:
        t=Path(td)
        result=dict(status="BLOCKED_OR_FAIL",source_commit=BASE,rom_sha256_expected=ROM_SHA,pins=PINS,
                    runner_sha256=sha(Path(__file__).read_bytes()),support_sha256=sha(Path(__file__).with_name("run_07_tcc_main_observation_01.py").read_bytes()),
                    scope="stock RESET/MAIN with test-only IC3 input extension; no physical scaling or TCC Apply claim")
        with (t/"full.log").open("w") as log:
            print(platform.platform(),sys.version,file=log,flush=True)
            try: execute(t,Path(sys.argv[1]).resolve(),log,result)
            except Exception: traceback.print_exc(file=log)
            print("FINAL",result,file=log,flush=True)
        (t/"summary.json").write_text(json.dumps(result,indent=2))
        archive=desk/("07_TCC_VSS_01_"+datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")+".zip")
        with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as z:
            for name in ("summary.json","full.log","trace.csv"):
                if (t/name).is_file(): z.write(t/name,name)
            for f in (Path(__file__),Path(__file__).with_name("run_07_tcc_main_observation_01.py")):z.write(f,f.name)
        print(result["status"],archive,flush=True)
        return int(result["status"]!="NATIVE_VSS_CHAIN_PASS")
if __name__=="__main__":sys.exit(main())

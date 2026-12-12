#!/usr/bin/env python3
"""07 PN-01: passive stock RESET/MAIN with test-only discrete input read overlay.
Stimulate only F8801 bit 5, leave all other I/O reads and writes to Bench.
No intermediate RAM seeds, direct routine calls, firmware edits or VSS stimulus.
Logical P/N input, not connector polarity or physical transmission operation.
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
    check(image[0x325]&0x20==0,"gear-state option unexpectedly disables path")
    from cpu16 import decode
    for pc in (0x12328,0x119ce,0x168a6):
        check(decode(image,pc).mn=="RTS","unexpected exit "+hex(pc))
    cycles=44
    timeline=Timeline([(0,800),(cycles*720,800)],FSYS)
    pins,edges=edges_from_profile(profile,1,1,0,timeline,500,cycles)
    rows=[];pairs=[];counts=Counter()
    class PnBench(Bench):
        active=False
        input_bit=0
        stage=0
        current_pc=None
        switch=None
        def observe(self,event,**extra):
            row=dict(clock=self.clk,seconds=(self.clk-self.t0)/FSYS,event=event,
                stage=self.stage,input_bit=self.input_bit,phase=self.ram_byte(0x10c),
                switch_word=self.ram_word(0x303),previous_word=self.ram_word(0x341),
                pn_filtered=int(bool(self.ram_byte(0x304)&0x20)),
                drive_flags=self.ram_byte(0x305),in_gear=int(bool(self.ram_byte(0x305)&0x20)),
                gear_reason=self.ram_word(0x6ae),coolant=self.ram_byte(0x333),
                speed=self.ram_byte(0x30c),relative_tps=self.ram_byte(0x31b),
                command_on=int(not(self.ram_byte(0x47e)&0x20)),delay=self.ram_byte(0x28d),
                read_word="",expected_switch="",expected_previous="",switch_match="")
            row.update(extra);rows.append(row)
        def rb(self,a):
            a &= 0xfffff
            v=super().rb(a)
            if a==0xf8801:
                v=(v&~0x20)|(self.input_bit<<5)
                if self.active: counts["input_low_reads"]+=1
            if self.switch is not None and 0x1226c<=self.current_pc<=0x12328 and a in (0xf8800,0xf8801):
                self.switch["read"].setdefault(a,v)
            return v
        def step(self,pc):
            self.current_pc=pc
            if self.active and pc==0x0d0ae:
                dt=self.clk-self.t0
                stage=2 if dt>=4*FSYS else 1 if dt>=int(1.5*FSYS) else 0
                if stage!=self.stage:
                    self.stage=stage;self.input_bit=int(stage==1);self.observe("INPUT_CHANGE")
            if self.active and pc==0x1226c:
                check(self.switch is None,"overlapping switch routines")
                self.switch={"old":self.ram_word(0x303),"prev":self.ram_word(0x341),"read":{}}
                self.observe("SWITCH_IN")
            if self.active and pc in (0x1184e,0x1675c):
                self.observe("GEAR_IN" if pc==0x1184e else "TCC_IN")
            super().step(pc)
            if self.active and pc==0x12328:
                q=self.switch
                check(q is not None and set(q["read"])=={0xf8800,0xf8801},"missing switch input read")
                raw=(q["read"][0xf8800]<<8)|q["read"][0xf8801]
                # Independent reconstruction of stock word/mask/debounce for option 031D=01.
                candidate=(((raw&0x01e0)^0x0080)+(q["old"]&0x001d))&0xffff
                changed=(candidate^q["prev"])&0x01e0
                want=candidate if not changed else (((candidate&q["old"])+(q["prev"]&~candidate))&0xffff)
                ok=self.ram_word(0x303)==want and self.ram_word(0x341)==candidate
                self.observe("SWITCH_OUT",read_word=raw,expected_switch=want,
                             expected_previous=candidate,switch_match=int(ok))
                pairs.append((self.input_bit,raw,ok))
                self.switch=None
            if self.active and pc in (0x119ce,0x168a6):
                self.observe("GEAR_OUT" if pc==0x119ce else "TCC_OUT")
    cpu=PnBench(image,eq,pins,edges,timeline,500,{"CoolantC":90,"AirC":25},FSYS)
    cpu.div_policy="halt"
    try:
        check(cpu.boot(FSYS//2)==0x0d0ae,"unexpected MAIN entry")
        result["boot_ok"]=True
        cpu.active=True;cpu.observe("BOOT")
        check(cpu.run(cpu.t0+round(6.2*FSYS)) is False,"unexpected stop")
        result["run_ok"]=True;cpu.observe("END")
    finally:
        if rows:
            with (t/"trace.csv").open("w",newline="") as f:
                w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
        result.update(events=dict(Counter(r["event"] for r in rows)),counts=dict(counts),
                      switch_pairs=len(pairs),cam_errors=cpu.cam_err_events,division_overflows=cpu.div_overflows)
        emit("EVENTS",result)
    control=[r for r in rows if r["event"]=="TCC_OUT"]
    windows={}
    for name,a,b,want in (("initial",0.8,1.4,0),("asserted",3.0,3.9,1),("returned",5.5,6.1,0)):
        sample=[r for r in control if a<=r["seconds"]<b]
        check(bool(sample),"empty window "+name)
        windows[name]=dict(samples=len(sample),input_bits=sorted(set(r["input_bit"] for r in sample)),
            pn_filtered=sorted(set(r["pn_filtered"] for r in sample)),
            in_gear=sorted(set(r["in_gear"] for r in sample)),
            coolant=sorted(set(r["coolant"] for r in sample)),
            speed=sorted(set(r["speed"] for r in sample)),
            command_on=sum(r["command_on"] for r in sample),
            expected=want)
    result["windows"]=windows
    checks={
        "three_input_stages":{r["stage"] for r in control}=={0,1,2},
        "switch_samples":len(pairs)>=100,
        "input_reads_match":bool(pairs) and all(((raw>>5)&1)==bit for bit,raw,_ in pairs),
        "switch_word_matches":bool(pairs) and all(ok for _,_,ok in pairs),
        "pn_filtered_matches":all(w["pn_filtered"]==[w["expected"]] for w in windows.values()),
        "gear_state_matches":all(w["in_gear"]==[w["expected"]] for w in windows.values()),
        "hot_admission":all(w["coolant"] and min(w["coolant"])>=185 for w in windows.values()),
        "stationary_release":bool(control) and all(r["speed"]==0 and r["command_on"]==0 and r["delay"]==0 for r in control),
        "no_fixture_errors":not cpu.div_overflows and cpu.cam_err_events==0,
        "flash_unchanged":bytes(cpu.mem[:len(image)])==image,
    }
    result["checks"]=checks
    result["status"]="NATIVE_PN_INPUT_PASS" if all(checks.values()) else "PARTIAL"
    result.update(physical="DEFERRED",moving_tcc="OPEN",additive_global_coverage=0)
    emit("SUMMARY",result)

def main():
    check(__debug__ and len(sys.argv)==2,"usage: runner.py GIT_SNAPSHOT_DIR (without -O)")
    desk=Path(os.environ.get("TCC_OUTPUT","/mnt/c/Users/HellF/Desktop"))
    check(desk.is_dir(),"desktop not found")
    with tempfile.TemporaryDirectory(prefix="07_pn_") as td:
        t=Path(td)
        result=dict(status="BLOCKED_OR_FAIL",source_commit=BASE,rom_sha256_expected=ROM_SHA,pins=PINS,
                    runner_sha256=sha(Path(__file__).read_bytes()),support_sha256=sha(Path(__file__).with_name("run_07_tcc_main_observation_01.py").read_bytes()),
                    scope="stock RESET/MAIN, F8801.5 input overlay, hot ECT, stationary; no physical P/N polarity or Apply claim")
        with (t/"full.log").open("w") as log:
            print(platform.platform(),sys.version,file=log,flush=True)
            try: execute(t,Path(sys.argv[1]).resolve(),log,result)
            except Exception: traceback.print_exc(file=log)
            print("FINAL",result,file=log,flush=True)
        (t/"summary.json").write_text(json.dumps(result,indent=2))
        archive=desk/("07_TCC_PN_01_"+datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")+".zip")
        with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as z:
            for name in ("summary.json","full.log","trace.csv"):
                if (t/name).is_file(): z.write(t/name,name)
            for f in (Path(__file__),Path(__file__).with_name("run_07_tcc_main_observation_01.py")):z.write(f,f.name)
        print(result["status"],archive,flush=True)
        return int(result["status"]!="NATIVE_PN_INPUT_PASS")
if __name__=="__main__":sys.exit(main())

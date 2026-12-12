#!/usr/bin/env python3
"""07 MAIN-COMPOSITION-01: autonomous stock RESET/MAIN with combined logical inputs.
Test-only IC3 and F8801.5 input overlays, exact-image thermistor profile.
No direct calls, intermediate RAM seeds, diagnostic suppression or ROM edits.
Observe logical TCC command only; no mechanical transmission or road test.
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
    from crank_cam_fixture import Bench, Timeline, edges_from_profile, labels, DEFAULT_PROFILE, apply_image_profile, thermistor_raw, R
    profile=json.loads(Path(DEFAULT_PROFILE).read_bytes())
    eq=labels(PN)
    check(apply_image_profile(image,eq),"exact-image thermistor profile missing")
    check(eq["CoolantRaw"]==0x314 and eq["AirTempRaw"]==0x312 and eq["IoCtl12"]==0x812,"thermistor RAM mapping")
    check(image[0x36b]==185,"TCC coolant minimum")
    check(image[0x325]&0x20==0,"gear-state option unexpectedly disables path")
    from cpu16 import decode
    for pc in (0x168a6,0x16a3e):
        check(decode(image,pc).mn=="RTS","unexpected exit "+hex(pc))
    def table(a):
        n=image[a]
        check(image[a+1]==0x80,"unexpected table flags")
        return [(image[a+2+2*i],image[a+3+2*i]) for i in range(n)]
    apply_hi=table(0x38d);hold_hi=table(0x375)
    apply_lo=table(0x399);hold_lo=table(0x381)
    check(apply_hi==[(76,6),(80,10),(90,33),(110,77),(200,192)],"apply calibration")
    check(hold_hi==[(70,5),(76,28),(90,56),(110,92),(180,197)],"hold calibration")
    check(apply_lo==[(255,6)] and hold_lo==[(255,4)],"lower calibration")
    check(list(image[0x36b:0x375])==[185,55,55,64,7,200,52,32,32,31],"control calibration")
    def lookup(pts,x):
        if x<=pts[0][0]:return pts[0][1]
        for (a,y),(b,z) in zip(pts,pts[1:]):
            if x<=b:return y+(x-a)*(z-y)//(b-a)
        return pts[-1][1]
    # All times relative to completed RESET. Independent supplied digital stimuli.
    # P/N asserted before VSS; TPS40 initially, TPS85 tests the wider hold window.
    # P/N clears before VSS ceases, so release is not attributed to speed loss.
    stages=[(0,0,40),(1.5,1,40),(5.3,1,85),(7.1,0,85),(8.0,0,40)]
    cycles=64
    timeline=Timeline([(0,800),(cycles*720,800)],FSYS)
    pins,edges=edges_from_profile(profile,1,1,0,timeline,500,cycles)
    pins["vss"]=1
    hz=130
    planned=6*hz
    for i in range(planned):
        for delta,level in ((0,0),(0.5,1)):
            sec=2+(i+delta)/hz
            edges.append((round(sec*FSYS),"vss",level,500+sec*800*6))
    edges.sort()
    rows=[];pairs=[];counts=Counter();transitions=[]
    byte_fields={
        "phase":0x10c,"raw_tps":0x31a,"working_tps":0x32f,"baseline":0x09,
        "relative":0x31b,"map":0x32b,"speed":0x30c,"rpm_high":0x306,
        "throttle_flags":0x31f,"drive_flags":0x305,"pn_filtered":0x304,
        "switch_flags":0x303,"extra_timer":0x28f,"coolant":0x333,"raw_ect":0x314,
        "range":0x812,"vbat":0x317,"ratio":0x33b,
        "command":0x47e,"flags":0x28c,"delay":0x28d,"map_reference":0x28e,
        "scratch_map":0x1f0,"mon_timer":0x298,"mon_fails":0x299,"mon_stable":0x29a,
        "d0135":0x135,"d0138":0x138,"d0142":0x142,"d0144":0x144,"d0143":0x143,"d0133":0x133,
    }
    diag_masks={"d0135":0x0c,"d0138":0xf8,"d0142":0x04,"d0144":0x80,"d0143":1,"d0133":0x10}
    def blockers(b):
        return ",".join(k+":"+format(b[k]&mask,"02x") for k,mask in diag_masks.items() if b[k]&mask)
    def expected(b):
        released=bool(b["command"]&0x20)
        ref=b["map"] if not b["phase"]&7 else b["map_reference"]
        scratch=b["map_reference"];delta=b["map"]-scratch
        latch=b["flags"]&0xc0
        rel=b["relative"]
        def state(release,delay,latch,event):
            return (int(release),delay,latch,ref,scratch),event
        if not b["throttle_flags"]&0x80 or b["coolant"]<185 or not b["drive_flags"]&0x20 or (b["switch_flags"]&1 and b["extra_timer"]<=31):
            return state(True,0,0,"release_pre")
        if b["speed"]<200 and delta>=0:
            if delta>=64:return state(True,0,0,"release_map_rise")
            latch=0
        elif delta>0:latch=0
        else:
            latch=latch or (128 if rel>=52 else 64)
            if delta<=-32:return state(True,0,0,"release_map_fall")
        if b["delay"]>1:return state(released,b["delay"]-1,latch,"count")
        lo=lookup(apply_lo if released else hold_lo,b["speed"])
        hi=lookup(apply_hi if released else hold_hi,b["speed"])
        if not lo<=rel<hi:return state(True,0,0,"release_window")
        if not b["delay"]:return state(released,55,latch,"load")
        if blockers(b):return state(True,0,0,"release_final")
        return state(False,1,latch,"apply" if released else "hold")
    class CombinedBench(Bench):
        active=False
        stage=0
        input_bit=0
        current_pc=None
        ctrl=None
        def observe(self,event,**extra):
            b={k:self.ram_byte(a) for k,a in byte_fields.items()}
            row=dict(clock=self.clk,seconds=(self.clk-self.t0)/FSYS,event=event,
                stage=self.stage,pn_input=self.input_bit,tps_input=self.adc_in["ThrottleRaw"],
                map_input=self.adc_in["MapRaw"],vss_pin=self.pin["vss"],tic3=self.tic[3],
                **b,rpm_word=self.ram_word(0x306),speed_word=self.ram_word(0x30a),
                command_on=int(not(b["command"]&0x20)),in_gear=int(bool(b["drive_flags"]&0x20)),
                apply_lower=lookup(apply_lo,b["speed"]),apply_upper=lookup(apply_hi,b["speed"]),
                hold_lower=lookup(hold_lo,b["speed"]),hold_upper=lookup(hold_hi,b["speed"]),
                final_blockers=blockers(b),expected_event="",expected_match="")
            row.update(extra);rows.append(row);return row
        def rb(self,a):
            a&=0xfffff
            v=super().rb(a)
            if a==0xf8801:v=(v&~0x20)|(self.input_bit<<5)
            elif a==R["PORTGP"]:v=(v&~4)|(self.pin["vss"]<<2)
            return v
        def apply_edge(self,t,pin,nl,ang):
            if pin!="vss":return super().apply_edge(t,pin,nl,ang)
            self.pa_account(t)
            old=self.pin[pin];self.pin[pin]=nl
            sel=(self.mem[R["TCTL2"]]>>4)&3
            counts["vss_edges"]+=1
            if old!=nl and (sel==3 or (sel==1 and nl) or (sel==2 and not nl)):
                counts["captures"]+=1
                if self.tflg1&4:counts["capture_overruns"]+=1
                self.tic[3]=self.tcnt_at(t);self.tflg1|=4
            self.events.append(("edge",ang,pin,nl))
        def step(self,pc):
            self.current_pc=pc
            if self.active:
                if pc==0x0d0ae:
                    dt=self.clk-self.t0
                    stage=max(i for i,(s,_,_) in enumerate(stages) if dt>=round(s*FSYS))
                    if stage!=self.stage:
                        self.stage=stage;_,self.input_bit,tps=stages[stage]
                        self.adc_in["ThrottleRaw"]=tps
                        self.observe("INPUT_CHANGE")
                if pc==0x1675c:
                    check(self.ctrl is None,"overlapping TCC calls")
                    self.ctrl=self.observe("CONTROL_IN")
                elif pc==0x168a8:self.observe("MONITOR_IN")
                elif pc==0x520c:counts["ic3_entries"]+=1
                elif pc==self.rf_addr:self.observe("REPORT_IN",expected_event="descriptor_"+format(self.iy,"04x"))
            super().step(pc)
            if self.active and pc==0x168a6:
                b=self.ctrl
                check(b is not None,"missing control entry")
                want,event=expected(b)
                a=self.observe("CONTROL_OUT",expected_event=event)
                got=(int(not a["command_on"]),a["delay"],a["flags"]&0xc0,a["map_reference"],a["scratch_map"])
                a["expected_match"]=int(got==want)
                pairs.append((b,a))
                if b["command_on"]!=a["command_on"]:
                    transitions.append(dict(clock=a["clock"],seconds=a["seconds"],before=b["command_on"],after=a["command_on"],
                        reason=event,speed=a["speed"],relative=a["relative"],stage=a["stage"],blockers=b["final_blockers"]))
                self.ctrl=None
            elif self.active and pc==0x16a3e:self.observe("MONITOR_OUT")
    cpu=CombinedBench(image,eq,pins,edges,timeline,500,{"CoolantC":90,"AirC":25,"MapRaw":77,"ThrottleRaw":40},FSYS)
    cpu.div_policy="halt"
    try:
        check(cpu.boot(FSYS//2)==0x0d0ae,"unexpected MAIN entry")
        result["boot_ok"]=True;cpu.active=True;cpu.observe("BOOT")
        check(cpu.run(cpu.t0+round(9.0*FSYS)) is False,"unexpected stop")
        result["run_ok"]=True;cpu.observe("END")
    finally:
        if rows:
            with (t/"trace.csv").open("w",newline="") as f:
                w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
        result.update(events=dict(Counter(r["event"] for r in rows)),counts=dict(counts),
            planned_captures=planned,vector43_returns=sum(v==0x43 for v,_,_ in cpu.isr_log),
            cam_errors=cpu.cam_err_events,division_overflows=cpu.div_overflows,
            transitions=transitions,reported_faults={str(k):v for k,v in cpu.faults.items()})
        emit("EVENTS",result)
    control=[a for b,a in pairs]
    event_counts=Counter(a["expected_event"] for a in control)
    mismatch=[{"before":b,"after":a} for b,a in pairs if not a["expected_match"]]
    result.update(control_pairs=len(pairs),oracle_matches=len(pairs)-len(mismatch),
        oracle_mismatches=len(mismatch),first_mismatch=mismatch[0] if mismatch else None,
        control_events=dict(event_counts),blocker_histogram=dict(Counter(b["final_blockers"] or "none" for b,a in pairs if a["expected_event"]=="release_final")))
    windows={}
    for name,a,b in (("initial",0.8,1.4),("apply",4.3,5.2),("hold",6.0,7.0),("release",7.5,7.95)):
        sample=[r for r in control if a<=r["seconds"]<b]
        check(bool(sample),"empty window "+name)
        windows[name]=dict(samples=len(sample),speeds=[min(r["speed"] for r in sample),max(r["speed"] for r in sample)],
            relative_codes=sorted(set(r["relative"] for r in sample)),gear=sorted(set(r["in_gear"] for r in sample)),
            coolant=sorted(set(r["coolant"] for r in sample)),delays=sorted(set(r["delay"] for r in sample)),
            command_on=sum(r["command_on"] for r in sample),
            final_blockers=sorted(set(r["final_blockers"] for r in sample)),
            hold_only=sum(r["apply_upper"]<=r["relative"]<r["hold_upper"] for r in sample))
    result["windows"]=windows
    rising=[i for i,(b,a) in enumerate(pairs) if not b["command_on"] and a["command_on"]]
    falling=[i for i,(b,a) in enumerate(pairs) if b["command_on"] and not a["command_on"]]
    delay_sequence=False
    for i in rising:
        if i>=55:
            seq=[a["delay"] for b,a in pairs[i-55:i]]
            if seq==list(range(55,0,-1)) and all(not a["command_on"] for b,a in pairs[i-55:i]):
                delay_sequence=True
    w=windows
    checks={
        "stock_flash_unchanged":bytes(cpu.mem[:len(image)])==image,
        "no_fixture_errors":not cpu.div_overflows and cpu.cam_err_events==0,
        "all_ic3_captures":counts["captures"]==planned and counts["ic3_entries"]==planned==result["vector43_returns"] and counts["capture_overruns"]==0,
        "control_oracle_match":len(pairs)>=500 and not mismatch,
        "initial_release":w["initial"]["command_on"]==0 and w["initial"]["gear"]==[0],
        "hot_gear_moving_admission":w["apply"]["gear"]==[1] and min(w["apply"]["coolant"])>=185 and min(w["apply"]["speeds"])>=90,
        "full_delay_then_apply":delay_sequence and bool(rising),
        "stable_apply":w["apply"]["command_on"]==w["apply"]["samples"],
        "stable_hold":w["hold"]["command_on"]==w["hold"]["samples"],
        "hold_only_window_observed":w["hold"]["hold_only"]>0,
        "release_by_pn_while_moving":any(pairs[i][1]["stage"]==3 and not pairs[i][0]["in_gear"] and pairs[i][0]["speed"]>=90 for i in falling) and w["release"]["gear"]==[0] and min(w["release"]["speeds"])>=90 and w["release"]["command_on"]==0,
    }
    result["checks"]=checks
    result["status"]="NATIVE_TCC_MAIN_COMPOSITION_PASS" if all(checks.values()) else "PARTIAL"
    result.update(physical="DEFERRED",physical_speed_scale="OPEN",additive_global_coverage=0,
        model_timing="approximate, not physical")
    emit("SUMMARY",result)

def main():
    check(__debug__ and len(sys.argv)==2,"usage: runner.py GIT_SNAPSHOT_DIR (without -O)")
    desk=Path(os.environ.get("TCC_OUTPUT","/mnt/c/Users/HellF/Desktop"))
    check(desk.is_dir(),"desktop not found")
    with tempfile.TemporaryDirectory(prefix="07_tcc_composition_") as td:
        t=Path(td)
        result=dict(status="BLOCKED_OR_FAIL",source_commit=BASE,rom_sha256_expected=ROM_SHA,pins=PINS,
                    runner_sha256=sha(Path(__file__).read_bytes()),support_sha256=sha(Path(__file__).with_name("run_07_tcc_main_observation_01.py").read_bytes()),
                    scope="autonomous RESET/MAIN; test-only IC3 and P/N overlays, MAP/TPS/ECT inputs, logical TCC command; no physical claim")
        with (t/"full.log").open("w") as log:
            print(platform.platform(),sys.version,file=log,flush=True)
            try: execute(t,Path(sys.argv[1]).resolve(),log,result)
            except Exception: traceback.print_exc(file=log)
            print("FINAL",result,file=log,flush=True)
        (t/"summary.json").write_text(json.dumps(result,indent=2))
        archive=desk/("07_TCC_MAIN_COMPOSITION_01_"+datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")+".zip")
        with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as z:
            for name in ("summary.json","full.log","trace.csv"):
                if (t/name).is_file(): z.write(t/name,name)
            for f in (Path(__file__),Path(__file__).with_name("run_07_tcc_main_observation_01.py")):z.write(f,f.name)
        print(result["status"],archive,flush=True)
        return int(result["status"]!="NATIVE_TCC_MAIN_COMPOSITION_PASS")
if __name__=="__main__":sys.exit(main())

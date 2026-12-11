#!/usr/bin/env python3
"""B01-WARM-DTC-PROVENANCE-11B: read-only observation of two qualified early histories."""
import argparse
import hashlib
import importlib.util
import json
import platform
import sys
import tempfile
import traceback
import zipfile
from datetime import datetime, timezone
from pathlib import Path

TASK = "B01-WARM-DTC-PROVENANCE-11B"
BASE_SHA = "cfe2eb88eae9bbd5efdefcf6504c74ea8b115e0c734077338c514daa8a56d743"
SEED = 0x032F
PROFILES = {
    "04887050": dict(sha="4d564f3b3a49b4e3eba838562c7001fe5fa10b82756cf4e57aae0019ed3138ef",
        rf=0x1BD48, pending=(0x1BD80,0x1BD9C), confirmed=0x1BDB2,
        success=0x1BE16, other=0x1BE1C, mem=0x77, bits=0x133,
        ldp=(0x1A2B2,0x1A2F8), qspi=(0x13CC8,0x13E30),
        first={"P1495":3739474,"P0412":3763054}, clocks=160634, attr=0x83),
    "05293013AC": dict(sha="e2cd98527a32d0618d0c3f0bc0b637440d3a10e3447f93a51ae2fff49e539f23",
        rf=0x1E68C, pending=(0x1E6C4,0x1E6E0), confirmed=0x1E6F6,
        success=0x1E75C, other=0x1E762, mem=0x78, bits=0x163,
        ldp=(0x1EE9A,0x1EEE0), qspi=(0x16F1C,0x17052),
        first={"P1495":3755210,"P0412":3777590}, clocks=152696, attr=0xC3),
}
RAM = 0xF8000
FIELDS = ("FaultPending1","FaultPending2","FaultPendingCount1","FaultPendingCount2",
          "MilFaultCount","FreezeFrameFault","DiagStatusFlags","IoStatus3")
WORDS = ("OutputStatusWord","OutputStatusPrev","AsdRelay940","ControlFlags943","IoDriver62")

def sha(b):
    return hashlib.sha256(b).hexdigest()

def load_base(path):
    assert sha(path.read_bytes()) == BASE_SHA, "base runner SHA-256 mismatch"
    spec = importlib.util.spec_from_file_location("base10a", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    # 10A was deliberately limited to the B primary ROM. Extend only the
    # in-memory test allowlist, not the pinned runner file or ROM/calibration.
    assert mod.ROMS == {"05293013AC": ("05293013AC", PROFILES["05293013AC"]["sha"])}
    assert mod.STOCK_OPTIONS0324["04887050"] == 0x72
    assert mod.STOCK_OPTIONS0324["05293013AC"] == 0x32
    assert all(pn in mod.LAYOUT and pn in mod.MAIN_TAIL and pn in mod.FLEX_GATE for pn in PROFILES)
    mod.ROMS = {pn:(pn,p["sha"]) for pn,p in PROFILES.items()}
    return mod

def classify(event):
    before, after = event["before"], event["after"]
    if event["confirmed_path"]:
        return "confirmation_path_observed"
    if after["set_bit"] and before["set_bit"] and event["exit"] == "success":
        return "already_set"
    if event["attr"] & 0x80 == 0:
        return "attribute_gate_reject"
    if any(after["ram"][k] != before["ram"][k] for k in FIELDS[:4]):
        return "pending_state_changed"
    return "no_pending_change_observed"

def observe(base, fixture, image, pn, emit):
    p = PROFILES[pn]
    Original = fixture.Bench
    records = []
    instances = []
    eq = fixture.labels(pn)
    for k in (*FIELDS,*WORDS,"RR0"):
        assert k in eq, (pn,k)
    assert fixture.fault_rows(image,pn)[0] == p["rf"]
    names = fixture.fault_rows(image,pn)[1]
    rows = {name:addr for addr,name in names.items() if name in ("P1495","P0412")}
    assert set(rows) == {"P1495","P0412"}
    assert image[rows["P1495"]+3] == p["attr"]
    assert image[rows["P0412"]+3] == 3
    assert all(image[addr+1] == 0x1B for addr in rows.values())

    class TraceBench(Original):
        def __init__(self,*args,**kw):
            self.trace_ready = False
            self.trace_pc = None
            self.last = None
            self.active_reports = {}
            self.feedback = []
            super().__init__(*args,**kw)
            self.trace_ready = True
            instances.append(self)

        def dtc_snapshot(self, row):
            m = self.mem
            mask, offset = image[row+4], image[row+5]
            mem_byte = m[RAM+p["mem"]+offset]
            set_byte = m[RAM+p["bits"]+offset]
            return {
                "ram":{k:m[RAM+eq[k]] for k in FIELDS},
                "words":{k:(m[RAM+eq[k]]<<8)|m[RAM+eq[k]+1] for k in WORDS},
                "io0801":m[RAM+0x801],
                "mem_byte":mem_byte,"set_byte":set_byte,
                "mem_bit":bool(mem_byte&mask),"set_bit":bool(set_byte&mask),
                "mask":mask,"offset":offset,
            }

        def rb(self,a):
            value = super().rb(a)
            if self.trace_ready:
                a &= 0xFFFFF
                pc = self.trace_pc
                if pc is not None and ((a in (RAM+eq["RR0"],RAM+eq["RR0"]+1)
                         and p["qspi"][0] <= pc < p["qspi"][1])
                         or (a in (RAM+eq["IoStatus3"],RAM+0x801)
                         and p["ldp"][0] <= pc < p["ldp"][1])):
                    self.feedback.append({"pc":pc,"address":a,"value":value,"clock":self.clk})
                    if len(self.feedback)>32:
                        del self.feedback[0]
            return value

        def step(self,pc):
            self.trace_pc = pc
            depth = len(self.isr_stack)
            if pc == p["rf"]:
                name = self.fault_names.get(self.iy)
                if name in rows:
                    assert depth not in self.active_reports, "nested report at same ISR depth"
                    row = self.iy
                    assert row == rows[name]
                    previous = self.last
                    event = {
                        "name":name,"clock":self.clk,"descriptor":row,
                        "descriptor_bytes":image[row:row+10].hex(),
                        "attr":image[row+3],"threshold":image[row+1],
                        "fault_id":image[row],"previous_instruction":previous,
                        "isr_depth":depth,"before":self.dtc_snapshot(row),
                        "feedback_reads_before":list(self.feedback),
                        "pending_path":[],"confirmed_path":False,
                    }
                    records.append(event)
                    self.active_reports[depth] = event
            event = self.active_reports.get(depth)
            if event is not None:
                if pc in p["pending"]:
                    event["pending_path"].append(pc)
                if pc == p["confirmed"]:
                    event["confirmed_path"] = True
                if pc in (p["success"],p["other"]):
                    event["exit"] = "success" if pc == p["success"] else "reject_or_unconfirmed"
                    event["exit_pc"] = pc
                    event["after"] = self.dtc_snapshot(event["descriptor"])
                    event["exit_clock"] = self.clk
                    event["disposition"] = classify(event)
                    del self.active_reports[depth]
            super().step(pc)
            self.last = {"pc":pc,"next_pc":(self.pk<<16)|self.pc,
                         "mn":self.ins.mn,"depth":depth}
            self.trace_pc = None

    assert TraceBench.snapshot is Original.snapshot, "ISR snapshot hook must remain inherited"
    fixture.Bench = TraceBench
    try:
        baseline = base.execute(image,pn,pn,"early",SEED,emit)
    finally:
        fixture.Bench = Original
        # Retain raw observations even if a baseline assertion fails.
        for event in records:
            emit(json.dumps({"report":event},sort_keys=True))
    assert len(instances) == 1
    cpu = instances[0]
    assert not cpu.active_reports, "report not completed at observation boundary"
    assert baseline["faults"] == p["first"], ("first-report baseline mismatch", baseline["faults"])
    assert baseline["foreground_model_clocks"] == p["clocks"], "foreground clock regression"
    for name in rows:
        events = [e for e in records if e["name"] == name]
        assert events, ("missing report",name)
        assert events[0]["clock"] == p["first"][name]
        for e in events:
            previous = e["previous_instruction"]
            assert previous and previous["next_pc"] == p["rf"] and previous["mn"] == "JSR"
            assert previous["depth"] == e["isr_depth"]
            lo,hi = p["ldp"] if name=="P1495" else p["qspi"]
            assert lo <= previous["pc"] < hi, ("unexpected report caller",e)
            assert e["exit_clock"] >= e["clock"]
            if name=="P0412":
                assert e["disposition"] == "attribute_gate_reject"
                assert e["exit"] == "reject_or_unconfirmed" and not e["pending_path"] and not e["confirmed_path"]
                for k in FIELDS[:4]:
                    assert e["before"]["ram"][k] == e["after"]["ram"][k]
                for k in ("mem_byte","set_byte"):
                    assert e["before"][k] == e["after"][k]
            else:
                assert e["pending_path"] or e["confirmed_path"] or e["disposition"]=="already_set", ("admission not demonstrated", e)
    return {"baseline":baseline,"reports":records,
            "final":{name:cpu.dtc_snapshot(row) for name,row in rows.items()},
            "model_boundary":"first full warm foreground pass; raw RAM and actual selected read observations, not physical DTC persistence"}

def main():
    assert __debug__, "do not use Python -O"
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--base",type=Path,required=True)
    ap.add_argument("--stock",type=Path)
    ap.add_argument("--rom-dir",type=Path,action="append",default=[])
    ap.add_argument("--output",type=Path,required=True)
    a=ap.parse_args()
    a.output.mkdir(parents=True,exist_ok=True)
    result={"id":TASK,"status":"BLOCKED","planned":2,"passed":0,"additive_native_pass":0,
            "python":platform.python_version(),"platform":platform.platform(),"cases":[]}
    with tempfile.TemporaryDirectory(prefix="b01_dtc_11b_") as td:
        work=Path(td)
        log=work/"full.log"
        with log.open("w",encoding="utf-8",buffering=1) as f:
            def emit(s):
                print(s,flush=True)
                f.write(str(s)+"\n")
            try:
                base=load_base(a.base)
                rs=base.candidates(a)
                repo,pin=base.find_stock(rs)
                result["stock_pin"]=pin
                copy=work/"stock"
                result["verified_files"]=base.export_snapshot(repo,pin,copy,emit)
                sys.dont_write_bytecode=True
                sys.path.insert(0,str(copy/"tools"))
                import crank_cam_fixture as fixture
                for pn,p in PROFILES.items():
                    row={"rom":pn,"scenario":"early","seed":SEED,"status":"FAIL"}
                    emit("BEGIN "+pn)
                    try:
                        try:
                            image,source=base.locate_or_rebuild(pn,p["sha"],rs,repo,copy,emit)
                        except Exception:
                            row["status"]="BLOCKED"
                            raise
                        assert len(image)==131072 and sha(image)==p["sha"]
                        row.update(source=source,rom_sha256=sha(image))
                        row.update(observe(base,fixture,image,pn,emit))
                        row["status"]="PASS"
                    except Exception as exc:
                        row["error"]=repr(exc)
                        emit(traceback.format_exc())
                    result["cases"].append(row)
                    emit("CASE "+pn+" "+row["status"])
                result["passed"]=sum(c["status"]=="PASS" for c in result["cases"])
                result["status"]="PASS" if result["passed"]==2 else "PARTIAL" if result["passed"] else "BLOCKED_OR_FAIL"
            except Exception as exc:
                result["error"]=repr(exc)
                emit(traceback.format_exc())
            emit("SUMMARY "+result["status"]+" "+str(result["passed"])+"/2; additive_native_pass=0")
        result.update(log_sha256=sha(log.read_bytes()),runner_sha256=sha(Path(__file__).read_bytes()),base_sha256=sha(a.base.read_bytes()) if a.base.is_file() else None)
        out=a.output/("B01_WARM_DTC_PROVENANCE_11B_NATIVE_"+datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")+".zip")
        with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
            z.writestr("result.json",json.dumps(result,indent=2))
            z.write(log,"full.log")
            z.write(Path(__file__),"runner.py")
            if a.base.is_file():
                z.write(a.base,"base_runner.py")
        print("RESULT ZIP:",out,flush=True)
    return int(result["status"]!="PASS")

if __name__=="__main__":
    sys.exit(main())

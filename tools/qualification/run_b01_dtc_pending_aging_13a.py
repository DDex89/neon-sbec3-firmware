#!/usr/bin/env python3
"""13A: offline directed FaultPendingAge routine matrix, separate from natural histories."""
import argparse
import hashlib
import importlib.util
import json
import platform
import sys
import tempfile
import traceback
import zipfile
from pathlib import Path
from datetime import datetime, timezone
from itertools import product

TASK = "B01-DTC-PENDING-AGING-13A"
PIN = "804af3afbc053940aba680dd3c234df2c558ce55"
BASE_SHA = "cfe2eb88eae9bbd5efdefcf6504c74ea8b115e0c734077338c514daa8a56d743"
MANIFEST = "b5efc25ecb7a5edd4ddcbc695c43578df5c1e3095236e20bf371476d33d40975"
ROMS = {
    "04887050": ("04887050","4d564f3b3a49b4e3eba838562c7001fe5fa10b82756cf4e57aae0019ed3138ef"),
    "04887051": ("04887050","5bcb410b08030ba24973e72e352bfb7e1b456b28546cecba8d1de40c32aba8ec"),
    "05293013AC": ("05293013AC","e2cd98527a32d0618d0c3f0bc0b637440d3a10e3447f93a51ae2fff49e539f23"),
    "05293014AC": ("05293013AC","504d2b0cd16be82dc8590188b55885e74e5107e45736d8d2d40fead4c373b487"),
}
LAYOUT = {
    "04887050": (0x1BA1A,0x14D,0x3505),
    "05293013AC": (0x1E336,0x183,0x3530),
}
RAM = 0xF8000
FIELDS = ("FaultPending1","FaultPending2","FaultPendingCount1","FaultPendingCount2","FaultPendingWork1","FaultPendingWork2")
EDGE = (0,1,2,26,27,28,127,128,254,255)

def sha(b):
    return hashlib.sha256(b).hexdigest()

def load_base(path):
    assert sha(path.read_bytes())==BASE_SHA
    spec=importlib.util.spec_from_file_location("base10a",path)
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def expected(state, thresholds):
    a,b,c,d,w,t=state
    if a:
        c=(c-1)&255
        if not c: a=0
    if b:
        d=(d-1)&255
        if not d: b=0
    # The work-pair counter is distinct: increasing age, not decreasing
    # admission count. At FF, INCB wraps in the register but skips STAB.
    if t:
        incremented=(t+1)&255
        if incremented: t=incremented
        if incremented>thresholds[w]:
            w=t=0
    return (a,b,c,d,w,t)

def matrix():
    # Exhaust both byte domains with occupied and empty slot, preserving
    # a distinct other slot. Include deliberately invalid seeded states.
    for slot,occupied,count in product((1,2),(False,True),range(256)):
        if slot==1:
            state=(0xB7 if occupied else 0,0x12,count,28,0,0)
        else:
            state=(0xB7,0x12 if occupied else 0,28,count,0,0)
        yield ("single-slot-%d-%s"%(slot,"occupied" if occupied else "empty"),state)
    # Independent expiry, simultaneous expiry and asymmetric boundaries.
    for c,d in product(EDGE,repeat=2):
        yield ("dual-slot",(0xB7,0x12,c,d,0,0))
    # Exercise actual descriptor-dependent comparison, both zero and FF.
    for row,c in product((0xB7,0x33),range(256)):
        yield ("work-age",(0xB7,0x12,2,1,row,c))
    # Explicit all-empty valid state.
    yield ("empty",(0,0,0,0,0,0))

PLANNED_PER_ROM=1637

def run_case(cpu, entry, offsets, state, thresholds):
    cpu.reset_regs()
    for a,v in zip(offsets,state):
        cpu.ram_byte(a,v)
    # CPU.call supplies only a synthetic call frame and routine entry.
    sp0=(cpu.sk<<16)|cpu.sp
    n=cpu.call(entry,max_steps=128)
    observed=tuple(cpu.ram_byte(a) for a in offsets)
    want=expected(state,thresholds)
    allowed={RAM+a for a in offsets}|{sp0-2,sp0-1,sp0,sp0+1}
    outside=sorted(cpu.writes-allowed)
    assert observed==want, ("state mismatch",state,want,observed)
    assert ((cpu.sk<<16)|cpu.sp)==sp0, "stack imbalance"
    assert not outside, ("unexpected writes",outside)
    assert (cpu.pk<<16|cpu.pc)==0xFFFFE, "return sentinel not reached"
    return {"observed":observed,"expected":want,"steps":n,
            "write_addresses":sorted(cpu.writes),"stack_restored":True}

def qualify(image,parent,fixture,CPU,emit):
    entry,off,table=LAYOUT[parent]
    eq=fixture.labels(parent)
    offsets=tuple(eq[k] for k in FIELDS)
    assert offsets==tuple(range(off,off+6)), offsets
    thresholds={}
    for row in (0xB7,0x33):
        a=table+10*row
        assert image[a]==row and image[a+1]==0x1B
        thresholds[row]=image[a+1]
    cpu=CPU(image)
    tests=[]; seen=set()
    for mode,state in matrix():
        key=(mode,state)
        assert key not in seen, key
        seen.add(key)
        rec={"mode":mode,"input":state,"status":"FAIL"}
        # Directed abnormal seed cases are not reachable-state claims.
        rec["synthetic_edge"]=any((bool(state[i]) and not state[i+2]) or (not state[i] and bool(state[i+2])) for i in (0,1)) or (state[4]!=0 and state[5]==0) or state[5]==255
        try:
            rec.update(run_case(cpu,entry,offsets,state,thresholds))
            rec["status"]="PASS"
        except Exception as exc:
            rec["error"]=repr(exc)
        tests.append(rec)
        emit(json.dumps({"test":rec},sort_keys=True,separators=(",",":")))
    assert len(tests)==PLANNED_PER_ROM
    return {"entry":entry,"offsets":offsets,"descriptor_thresholds":thresholds,"tests":tests,
            "passed":sum(t["status"]=="PASS" for t in tests),
            "instructions":sum(t.get("steps",0) for t in tests)}

def main():
    assert __debug__, "assertions disabled"
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--base",type=Path,required=True)
    ap.add_argument("--stock",type=Path)
    ap.add_argument("--rom-dir",type=Path,action="append",default=[])
    ap.add_argument("--output",type=Path,required=True)
    a=ap.parse_args()
    a.output.mkdir(parents=True,exist_ok=True)
    result={"id":TASK,"status":"BLOCKED","mode":"directed_cpu_routine_synthetic_RAM_no_peripherals",
            "planned_roms":len(ROMS),"planned_directed":len(ROMS)*PLANNED_PER_ROM,
            "passed_directed":0,"additive_native_pass":0,"python":platform.python_version(),
            "platform":platform.platform(),"cases":[]}
    with tempfile.TemporaryDirectory(prefix="b01_dtc_13a_") as td:
        work=Path(td); log=work/"full.log"
        with log.open("w",encoding="utf-8",buffering=1) as f:
            def emit(s):
                f.write(str(s)+"\n")
                # Full per-case data stays in the archive; console summary only.
                if not str(s).startswith('{"test":'): print(s,flush=True)
            try:
                sys.dont_write_bytecode=True
                base=load_base(a.base)
                roots=base.candidates(a)
                repo,pin=base.find_stock(roots)
                assert pin==PIN
                result["stock_pin"]=pin
                copy=work/"stock"
                verified=base.export_snapshot(repo,pin,copy,emit)
                manifest=sha("\n".join(k+" "+verified[k] for k in sorted(verified)).encode())
                assert manifest==MANIFEST, manifest
                result.update(verified_files=verified,manifest_sha256=manifest)
                sys.path.insert(0,str(copy/"tools"))
                import crank_cam_fixture as fixture
                from cpu16sim import CPU
                for pn,(parent,digest) in ROMS.items():
                    emit("BEGIN "+pn)
                    rec={"rom":pn,"parent":parent,"status":"BLOCKED"}
                    try:
                        if pn==parent:
                            image,source=base.locate_or_rebuild(pn,digest,roots,repo,copy,emit)
                        else:
                            image,source=base.locate(pn,digest,[*roots,repo])
                        assert len(image)==131072 and sha(image)==digest
                        rec.update(rom_sha256=digest,source=source,status="FAIL")
                        rec.update(qualify(image,parent,fixture,CPU,emit))
                        rec["status"]="PASS" if rec["passed"]==PLANNED_PER_ROM else "FAIL"
                    except Exception as exc:
                        rec["error"]=repr(exc); emit(traceback.format_exc())
                    result["cases"].append(rec)
                    emit("CASE %s %s %d/%d instructions=%d"%(pn,rec["status"],rec.get("passed",0),PLANNED_PER_ROM,rec.get("instructions",0)))
                result["passed_directed"]=sum(c.get("passed",0) for c in result["cases"])
                result["passed_roms"]=sum(c["status"]=="PASS" for c in result["cases"])
                result["status"]="PASS" if result["passed_roms"]==len(ROMS) else "PARTIAL" if result["passed_directed"] else "BLOCKED_OR_FAIL"
            except Exception as exc:
                result["error"]=repr(exc); emit(traceback.format_exc())
            emit("SUMMARY %s directed=%d/%d additive_native_pass=0"%(result["status"],result["passed_directed"],result["planned_directed"]))
        result.update(log_sha256=sha(log.read_bytes()),runner_sha256=sha(Path(__file__).read_bytes()),base_sha256=sha(a.base.read_bytes()))
        out=a.output/("B01_DTC_PENDING_AGING_13A_NATIVE_"+datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")+".zip")
        with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
            z.writestr("result.json",json.dumps(result,indent=2))
            z.write(log,"full.log"); z.write(Path(__file__),"runner.py"); z.write(a.base,"base_runner.py")
        print("RESULT ZIP:",out,flush=True)
    return int(result["status"]!="PASS")

if __name__=="__main__":
    sys.exit(main())

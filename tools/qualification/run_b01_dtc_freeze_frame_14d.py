#!/usr/bin/env python3
"""14D: offline directed freeze-frame capture gates, exact table knots, descriptor paths and clear."""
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

TASK = "B01-DTC-FREEZE-FRAME-14D"
PIN = "804af3afbc053940aba680dd3c234df2c558ce55"
BASE_SHA = "cfe2eb88eae9bbd5efdefcf6504c74ea8b115e0c734077338c514daa8a56d743"
MANIFEST = "b5efc25ecb7a5edd4ddcbc695c43578df5c1e3095236e20bf371476d33d40975"
ROMS = {
    "04887050": ("04887050","4d564f3b3a49b4e3eba838562c7001fe5fa10b82756cf4e57aae0019ed3138ef"),
    "04887051": ("04887050","5bcb410b08030ba24973e72e352bfb7e1b456b28546cecba8d1de40c32aba8ec"),
    "05293013AC": ("05293013AC","e2cd98527a32d0618d0c3f0bc0b637440d3a10e3447f93a51ae2fff49e539f23"),
    "05293014AC": ("05293013AC","504d2b0cd16be82dc8590188b55885e74e5107e45736d8d2d40fead4c373b487"),
}
LAYOUT={
    "04887050":(0x1F85A,0x1F42E,0xCF,0x0269),
    "05293013AC":(0x1F904,0x1F4A8,0xD7,None),
}
RAM=0xF8000
DIRECT={2:"FuelSystemStatusPid",3:"FuelSystem529",4:"LoadValue",
        6:"ShortTermTrim1",7:"O2AdaptValue1",8:"ShortTermTrim2",
        9:"O2AdaptValue2",11:"ManifoldVacuum",13:"VehicleSpeed"}
TABLES={False:(0x4034,((66,255),(87,241),(197,181),(255,141))),
        True:(0x4024,((0,211),(83,171),(215,120),(230,110),(241,100),(246,94),(255,73)))}
PRI=(0,1,2,3,4,5,255)
MAP_INPUTS=(0,77,234,245,246,255)
PLANNED={"04887050":166,"05293013AC":330}

def sha(b):
    return hashlib.sha256(b).hexdigest()

def load_base(path):
    assert sha(path.read_bytes())==BASE_SHA
    spec=importlib.util.spec_from_file_location("base10a",path)
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def word(image,a):
    return int.from_bytes(image[a:a+2],"big")

def descriptors(image,parent):
    if parent=="04887050":
        return {"direct_A":(0, None, None, None)}
    # Verify actual ROM descriptor pointers, never patch ROM.
    assert word(image,0x1F016)==0xF132
    y=word(image,0x1F0B6)
    assert y==0xF10A,("general descriptor pointer",hex(y))
    rpm_off=word(image,0x10000+y+2)
    map_off=word(image,0x10000+y+4)
    assert (rpm_off,map_off)==(0xC8,0xC9)
    return {"special_B":(0xF006,0xF132,None,None),
            "general_B":(0xF0A6,y,rpm_off,map_off)}

def matrix(modes):
    for mode in modes:
        for old,new,same in product(PRI,PRI,(False,True)):
            yield {"op":"capture","case":"priority","path":mode,"old":old,
                   "new":new,"id":0x33 if same else 0xB7,"cold":False,
                   "coolant":66,"map_raw":99}
        for cold,(_,points) in TABLES.items():
            for raw,(temp,_) in product(MAP_INPUTS,points):
                yield {"op":"capture","case":"full_sources","path":mode,
                       "old":2,"new":4,"id":0xB7,"cold":cold,
                       "coolant":temp,"map_raw":raw}
    for nonzero in (False,True):
        yield {"op":"clear","case":"clear","nonzero":nonzero}

def run_case(cpu,eq,off,entry,clear,raw_off,desc,t):
    cpu.reset_regs()
    start=[(17+23*i)&255 for i in range(14)]
    meta={"FreezeFrameCount":0x56,"FreezeFrameFault":0xB7,"DiagStatusFlags":0x84}
    for n,v in meta.items(): cpu.ram_byte(eq[n],v)
    saved_k=cpu.k()
    sources={}
    if t["op"]=="clear":
        before=start if t["nonzero"] else [0]*14
        want=[0]*14; stores=set(range(14)); call=clear
        category="clear"
    else:
        before=[t["old"],0x33,*start[2:]]
        want=list(before); stores=set()
        x,y,rpm_off,map_off=desc[t["path"]]
        for j,n in DIRECT.items():
            v=(0x38+19*j)&255
            cpu.ram_byte(eq[n],v); sources[str(j)]=v
        cpu.ram_byte(eq["CoolantRaw"],t["coolant"])
        cpu.ram_byte(eq["IoCtl12"],8 if t["cold"] else 0)
        temp=dict(TABLES[t["cold"]][1])[t["coolant"]]
        rpm=(t["map_raw"]^0xA5)&255
        cpu.ram_byte(eq["EngineRpm"],rpm)
        map_raw=t["map_raw"]
        cpu.ram_byte(raw_off,map_raw)
        scaled=min(255,(244*map_raw+0x15DC)//256)
        if rpm_off is not None:
            rpm=(rpm^0xFF)&255; scaled=map_raw
            cpu.ram_byte(rpm_off,rpm); cpu.ram_byte(map_off,scaled)
        sources.update({"5":temp,"10":scaled,"12":rpm})
        a,b=t["new"],t["id"]
        cpu.a,cpu.b,cpu.ix=a,b,x
        call=entry
        if a>=5 or a<=before[0]:
            category="rejected"
        elif b==before[1]:
            category="priority_only"; want[0]=a; stores={0}
        else:
            category="full"; want[0:2]=[a,b]
            for j,v in sources.items(): want[int(j)]=v
            stores=set(range(14))
    for j,v in enumerate(before): cpu.ram_byte(off+j,v)
    lookup_off=eq['LookupResult']; lookup_addr=RAM+lookup_off
    lookup_seed=0xA5
    cpu.ram_byte(lookup_off,lookup_seed)
    sp0=(cpu.sk<<16)|cpu.sp
    saved_x,saved_y=cpu.ix,cpu.iy
    steps=cpu.call(call,max_steps=1024)
    got=[cpu.ram_byte(off+j) for j in range(14)]
    frame_addresses={RAM+off+j for j in range(14)}
    actual_stores={a-RAM-off for a in cpu.writes&frame_addresses}
    allowed=frame_addresses|set(range(sp0-64,sp0+2))
    expected_lookup=sources['5'] if category=='full' else lookup_seed
    expected_lookup_write=category=='full'
    if expected_lookup_write: allowed.add(lookup_addr)
    checks={"frame":got==want,"store_offsets":actual_stores==stores,
            "metadata":all(cpu.ram_byte(eq[n])==v for n,v in meta.items()),
            "stack":(cpu.sk<<16|cpu.sp)==sp0,
            "registers":(cpu.ix,cpu.iy,cpu.k())==(saved_x,saved_y,saved_k),
            "sentinel":(cpu.pk<<16|cpu.pc)==0xFFFFE,
            "lookup_result_value":cpu.ram_byte(lookup_off)==expected_lookup,
            "lookup_result_store":(lookup_addr in cpu.writes)==expected_lookup_write,
            "write_scope":not (cpu.writes-allowed)}
    return {"category":category,"before":before,"expected":want,"observed":got,
            "source_values":sources,"expected_store_offsets":sorted(stores),
            "observed_store_offsets":sorted(actual_stores),"steps":steps,
            "lookup_result":{"address":lookup_addr,"before":lookup_seed,"expected":expected_lookup,
                             "observed":cpu.ram_byte(lookup_off),"expected_write":expected_lookup_write,
                             "observed_write":lookup_addr in cpu.writes},
            "checks":checks,"outside_writes":sorted(cpu.writes-allowed),
            "status":"PASS" if all(checks.values()) else "FAIL"}

def qualify(image,parent,fixture,CPU,emit):
    entry,clear,off,raw_off=LAYOUT[parent]
    eq=fixture.labels(parent)
    assert eq["FreezeFrame00"]==off and eq["FreezeFrame0D"]==off+13
    if raw_off is None: raw_off=eq["MapRaw"]
    for _,(addr,points) in TABLES.items():
        assert image[addr:addr+2]==bytes((len(points),0x80))
        assert image[addr+2:addr+2+2*len(points)]==bytes(v for p in points for v in p)
    desc=descriptors(image,parent)
    cpu=CPU(image)
    tests=[]; seen=set()
    for t in matrix(desc):
        key=json.dumps({k:v for k,v in t.items() if k!="case"},sort_keys=True)
        assert key not in seen,key
        seen.add(key)
        rec={"input":t,"status":"FAIL"}
        try:
            rec.update(run_case(cpu,eq,off,entry,clear,raw_off,desc,t))
        except Exception as exc:
            rec["error"]=repr(exc)
        tests.append(rec)
        emit(json.dumps({"test":rec},sort_keys=True,separators=(",",":")))
    assert len(tests)==PLANNED[parent]
    return {"entry":entry,"clear_entry":clear,"frame_offset":off,"descriptors":desc,
            "tests":tests,"passed":sum(t["status"]=="PASS" for t in tests),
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
            "planned_roms":len(ROMS),"planned_directed":sum(PLANNED[parent] for parent,_ in ROMS.values()),
            "passed_directed":0,"additive_native_pass":0,"python":platform.python_version(),
            "platform":platform.platform(),"cases":[]}
    with tempfile.TemporaryDirectory(prefix="b01_dtc_14d_") as td:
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
                        rec["status"]="PASS" if rec["passed"]==PLANNED[parent] else "FAIL"
                    except Exception as exc:
                        rec["error"]=repr(exc); emit(traceback.format_exc())
                    result["cases"].append(rec)
                    emit("CASE %s %s %d/%d instructions=%d"%(pn,rec["status"],rec.get("passed",0),PLANNED[parent],rec.get("instructions",0)))
                result["passed_directed"]=sum(c.get("passed",0) for c in result["cases"])
                result["passed_roms"]=sum(c["status"]=="PASS" for c in result["cases"])
                result["status"]="PASS" if result["passed_roms"]==len(ROMS) else "PARTIAL" if result["passed_directed"] else "BLOCKED_OR_FAIL"
            except Exception as exc:
                result["error"]=repr(exc); emit(traceback.format_exc())
            emit("SUMMARY %s directed=%d/%d additive_native_pass=0"%(result["status"],result["passed_directed"],result["planned_directed"]))
        result.update(log_sha256=sha(log.read_bytes()),runner_sha256=sha(Path(__file__).read_bytes()),base_sha256=sha(a.base.read_bytes()))
        out=a.output/("B01_DTC_FREEZE_FRAME_14D_NATIVE_"+datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")+".zip")
        with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
            z.writestr("result.json",json.dumps(result,indent=2))
            z.write(log,"full.log"); z.write(Path(__file__),"runner.py"); z.write(a.base,"base_runner.py")
        print("RESULT ZIP:",out,flush=True)
    return int(result["status"]!="PASS")

if __name__=="__main__":
    sys.exit(main())

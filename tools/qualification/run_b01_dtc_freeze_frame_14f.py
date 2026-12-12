#!/usr/bin/env python3
"""14F: offline freeze-frame representation at the internal response boundary."""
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

TASK = "B01-DTC-FREEZE-FRAME-14F"
PIN = "804af3afbc053940aba680dd3c234df2c558ce55"
BASE_SHA = "cfe2eb88eae9bbd5efdefcf6504c74ea8b115e0c734077338c514faa8a56d743"
MANIFEST = "b5efc25ecb7a5edd4ddcbc695c43578df5c1e3095236e20bf371476d33d40975"
ROMS = {
    "04887050": ("04887050","4d564f3b3a49b4e3eba838562c7001fe5fa10b82756cf4e57aae0019ed3138ef"),
    "04887051": ("04887050","5bcb410b08030ba24973e72e352bfb7e1b456b28546cecba8d1de40c32aba8ec"),
    "05293013AC": ("05293013AC","e2cd98527a32d0618d0c3f0bc0b637440d3a10e3447f93a51ae2fff49e539f23"),
    "05293014AC": ("05293013AC","504d2b0cd16be82dc8590188b55885e74e5107e45736d8d2d40fead4c373b487"),
}
# Offline only: stop before common response continuation or rejection.
LAYOUT={
    "04887050":(0x1DECA,0x1E420,0x1E3E8,0xCF,0x0259,0x331,0x3505),
    "05293013AC":(0x17E04,0x18678,0x18640,0xD7,0x0273,0x333,0x3530),
}
RAM=0xF8000
FIELDS={4:4,5:5,6:6,7:7,8:8,9:9,11:10,12:12,13:13}
PLANNED={"04887050":1853,"05293013AC":1853}
FRAME=(3,0xB7,1,0,0xA7,0xDB,0x21,0x22,0x23,0x24,0x5F,0x25,0x40,0x50)
ACTUAL_B=(3,0xB7,1,0,0,0xDB,0,0,0,0,0x5F,0,0,0)
SUPPORT={6:(0,4),7:(0,2),8:(0,1),9:(1,0x80)}

def sha(b): return hashlib.sha256(b).hexdigest()

def load_base(path):
    assert sha(path.read_bytes())==BASE_SHA
    spec=importlib.util.spec_from_file_location("base10a",path)
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def matrix(parent,image):
    special=image[0x3A8A] if parent=="05293013AC" else 0xB7
    def case(pid,frame=FRAME,flag=True,request=7,selector=0,override=False,kind="value"):
        return dict(pid=pid,frame=list(frame),flag=flag,request=request,
                    selector=selector,override=override,kind=kind)
    for pid,j in FIELDS.items():
        for v in ((0,255) if pid in (8,9) else range(256)):
            f=list(FRAME); f[j]=v
            yield case(pid,f)
    # Archived capture, or zero control from the A-family 14B history.
    for pid in range(14):
        yield case(pid,ACTUAL_B if parent=="05293013AC" else (0,)*14,
                   flag=parent=="05293013AC",kind="archived_frame")
    for pid in (2,4):
        for p,flag in product((0,2,3,4,255),(False,True)):
            f=list(FRAME); f[0]=p
            yield case(pid,f,flag,kind="availability")
    for a,b in product((0,1,255),(0,1,255)):
        f=list(FRAME); f[2:4]=[a,b]
        yield case(3,f,kind="fuel_status")
    for pid in (1,10,14,64,255):
        yield case(pid,kind="unsupported")
    for request,selector in ((6,0),(7,1),(6,1)):
        yield case(4,request=request,selector=selector,kind="entry_gate")
    for row in (0,special):
        f=list(FRAME); f[1]=row
        yield case(2,f,override=True,kind="dtc_override")
    for pid in (3,5,11,12,13):
        f=list(FRAME); f[0]=0
        yield case(pid,f,flag=False,kind="absent")

def expected(t,image,parent,support,table):
    p=t["pid"]; f=t["frame"]; b_family=parent=="05293013AC"
    valid=t["request"]==7 and t["selector"]==0
    flag=t["flag"]
    if not valid: return False,False,flag,None,None
    if b_family and p: flag=f[0]>2
    if p in (1,10) or p>13: return True,False,flag,None,None
    if p in SUPPORT:
        k,mask=SUPPORT[p]
        if not support[k]&mask: return True,False,flag,None,None
    if p==0: return True,True,flag,11,list(support)
    if p==2:
        if b_family and not support[0]&0x40: return True,False,flag,None,None
        if not b_family and f[0]<3:
            return True,True,False,9,[0,0]
        if (b_family and f[1]==image[0x3A8A]) or (not b_family and t["override"]):
            w=0x1234
        else:
            assert f[1]<208
            w=int.from_bytes(image[table+10*f[1]+6:table+10*f[1]+8],"big")
        if not b_family:
            flag=bool(w) or t["override"]
        return True,True,flag,9,[w>>8,w&255]
    if p==3:
        if b_family and not support[0]&0x20: return True,False,flag,None,None
        return True,True,flag,9,[f[2],f[3] if support[0]&1 else 0] if flag else [0,0]
    j=FIELDS[p]; v=f[j]
    if p==12:
        w=v*128 if flag else 0
        return True,True,flag,9,[w>>8,w&255]
    if not flag: v=0
    elif p==5: v=max(0,v-88)
    elif p in (6,7,8,9): v=(v+(256 if v&128 else 512))//4
    elif p in (11,13): v=(v*(105 if p==11 else 206)+128)//256
    return True,True,flag,8,[v]

def qualify(image,parent,fixture,CPU,emit):
    entry,accept,reject,off,selector,support_off,table=LAYOUT[parent]
    eq=fixture.labels(parent)
    support=tuple(image[support_off:support_off+4])
    assert support==(0x7E,0x38,0,0),("support profile differs",support)
    assert eq["FreezeFrame00"]==off and eq["FreezeFrame0D"]==off+13
    assert eq["ObdResponse"]==eq["ObdRespByte2"]-1
    assert eq["ObdA2C"]==eq["ObdRespByte2"]+2
    cpu=CPU(image)
    tests=[]; seen=set(); duplicate_inputs=0
    for t in matrix(parent,image):
        key=json.dumps({k:v for k,v in t.items() if k!="kind"},sort_keys=True)
        if key in seen: duplicate_inputs+=1; continue
        seen.add(key); rec={"input":t,"status":"FAIL"}
        try:
            cpu.reset_regs()
            for j,v in enumerate(t["frame"]): cpu.ram_byte(off+j,v)
            meta={"FreezeFrameCount":0x56,"FreezeFrameFault":0xB7,"DiagStatusFlags":0x84}
            for n,v in meta.items(): cpu.ram_byte(eq[n],v)
            cpu.ram_byte(eq["ObdRequestId"],t["request"])
            cpu.ram_byte(selector,t["selector"])
            cpu.ram_byte(0x026A,1 if t["override"] else 0) if parent=="04887050" else None
            cpu.ram_word(0x0102 if parent=="04887050" else 0x0132,0x1234)
            flags=0x85|(0x20 if t["flag"] else 0)
            cpu.ram_byte(eq["DiagBusFlags"],flags)
            cpu.ram_word(eq["SciObdState"],0xA55A)
            cpu.ram_byte(eq["ObdResponse"],0xA6)
            for j in range(4): cpu.ram_byte(eq["ObdRespByte2"]+j,0xC0+j)
            cpu.b=t["pid"]; cpu.reads=set(); cpu.writes=set(); cpu.jump(entry)
            entered,ok,flag,length,payload=expected(t,image,parent,support,table)
            steps=0
            while (cpu.pk<<16|cpu.pc) not in (accept,reject):
                assert steps<128,("bounded stop",hex(cpu.pk<<16|cpu.pc))
                cpu.step(cpu.pk<<16|cpu.pc); steps+=1
            stop=cpu.pk<<16|cpu.pc
            want=[0xC0+j for j in range(4)]
            if payload is not None: want[:len(payload)]=payload
            got=[cpu.ram_byte(eq["ObdRespByte2"]+j) for j in range(4)]
            allowed=set()
            if entered:
                allowed.update(RAM+eq[n] for n in ("ObdResponse","SciObdState","DiagBusFlags"))
                allowed.add(RAM+eq["SciObdState"]+1)
            if payload is not None:
                allowed.update(RAM+eq["ObdRespByte2"]+j for j in range(len(payload)))
            checks={
                "stop":stop==(accept if ok else reject),
                "frame_unchanged":[cpu.ram_byte(off+j) for j in range(14)]==t["frame"],
                "metadata":all(cpu.ram_byte(eq[n])==v for n,v in meta.items()),
                "payload":got==want,
                "flags":cpu.ram_byte(eq["DiagBusFlags"])==(0x85|(0x20 if flag else 0)),
                "header":cpu.ram_word(eq["SciObdState"])==(0x4200|t["pid"] if entered else 0xA55A),
                "response":cpu.ram_byte(eq["ObdResponse"])==(0 if entered else 0xA6),
                "length_code":not ok or cpu.a==length,
                "write_scope":not(cpu.writes-allowed),
            }
            rec.update(expected_payload=want,observed_payload=got,expected_stop=accept if ok else reject,
                       observed_stop=stop,expected_length=length,observed_a=cpu.a,steps=steps,
                       checks=checks,outside_writes=sorted(cpu.writes-allowed),
                       status="PASS" if all(checks.values()) else "FAIL")
        except Exception as exc: rec["error"]=repr(exc)
        tests.append(rec); emit(json.dumps({"test":rec},sort_keys=True,separators=(",",":")))
    assert len(seen)==PLANNED[parent] and duplicate_inputs==1, (len(seen),duplicate_inputs)
    # Report actual unique tuples and the intentional duplicate removal, not inflated counts.
    return {"entry":entry,"accept_boundary":accept,"reject_boundary":reject,
            "support":list(support),"tests":tests,"planned_unique":len(seen),
            "duplicate_inputs":duplicate_inputs,"passed":sum(t["status"]=="PASS" for t in tests),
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
    with tempfile.TemporaryDirectory(prefix="b01_dtc_14f_") as td:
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
                        rec["status"]="PASS" if rec["passed"]==rec["planned_unique"] and rec["planned_unique"]>0 else "FAIL"
                    except Exception as exc:
                        rec["error"]=repr(exc); emit(traceback.format_exc())
                    result["cases"].append(rec)
                    emit("CASE %s %s %d/%d instructions=%d"%(pn,rec["status"],rec.get("passed",0),rec.get("planned_unique",PLANNED[parent]),rec.get("instructions",0)))
                result["planned_directed"]=sum(c.get("planned_unique",PLANNED[c["parent"]]) for c in result["cases"])
                result["passed_directed"]=sum(c.get("passed",0) for c in result["cases"])
                result["passed_roms"]=sum(c["status"]=="PASS" for c in result["cases"])
                result["status"]="PASS" if result["passed_roms"]==len(ROMS) else "PARTIAL" if result["passed_directed"] else "BLOCKED_OR_FAIL"
            except Exception as exc:
                result["error"]=repr(exc); emit(traceback.format_exc())
            emit("SUMMARY %s directed=%d/%d additive_native_pass=0"%(result["status"],result["passed_directed"],result["planned_directed"]))
        result.update(log_sha256=sha(log.read_bytes()),runner_sha256=sha(Path(__file__).read_bytes()),base_sha256=sha(a.base.read_bytes()))
        out=a.output/("B01_DTC_FREEZE_FRAME_14F_NATIVE_"+datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")+".zip")
        with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
            z.writestr("result.json",json.dumps(result,indent=2))
            z.write(log,"full.log"); z.write(Path(__file__),"runner.py"); z.write(a.base,"base_runner.py")
        print("RESULT ZIP:",out,flush=True)
    return int(result["status"]!="PASS")

if __name__=="__main__":
    sys.exit(main())

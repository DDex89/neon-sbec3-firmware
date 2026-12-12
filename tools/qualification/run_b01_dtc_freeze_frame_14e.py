#!/usr/bin/env python3
"""14E: offline directed FreezeFrameSelect descriptor ownership and clear contract."""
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

TASK = "B01-DTC-FREEZE-FRAME-14E"
PIN = "804af3afbc053940aba680dd3c234df2c558ce55"
BASE_SHA = "cfe2eb88eae9bbd5efdefcf6504c74ea8b115e0c734077338c514eaa8a56d743"
MANIFEST = "b5efc25ecb7a5edd4ddcbc695c43578df5c1e3095236e20bf371476d33d40975"
ROMS = {
    "04887050": ("04887050","4d564f3b3a49b4e3eba838562c7001fe5fa10b82756cf4e57aae0019ed3138ef"),
    "04887051": ("04887050","5bcb410b08030ba24973e72e352bfb7e1b456b28546cecba8d1de40c32aba8ec"),
    "05293013AC": ("05293013AC","e2cd98527a32d0618d0c3f0bc0b637440d3a10e3447f93a51ae2fff49e539f23"),
    "05293014AC": ("05293013AC","504d2b0cd16be82dc8590188b55885e74e5107e45736d8d2d40fead4c373b487"),
}
# Source-derived descriptors; tuple = X, Y pointer, ordered reference words.
LAYOUT={
    "04887050":(0x1F240,0x1F42E,0xCF),
    "05293013AC":(0x1F25E,0x1F4A8,0xD7),
}
ROWS={
 "04887050":(
 (0xF000,0x3965,(0x3965,)),(0xF014,0x3C0D,(0x3C0D,)),
 (0xF028,0x3901,(0x3901,)),(0xF03C,0x39C9,(0x39C9,)),
 (0xF050,0xF14C,(0xF14C,)),(0xF064,0x36D1,(0x36D1,)),
 (0xF078,0xF150,(0xF150,)),(0xF08C,0xF134,(0x390B,)),
 (0xF0A0,0x39AB,(0x39AB,)),(0xF0B4,0x39BF,(0x39BF,)),
 (0xF0C8,0x39A1,(0x39A1,)),(0xF0DC,0x39B5,(0x39B5,)),
 (0xF0F0,0xF13C,(0x3929,))),
 "05293013AC":(
 (0xF006,0xF164,(0xF164,)),(0xF01A,0xF164,(0xF164,)),
 (0xF02E,0x392C,(0x392C,)),(0xF042,0x39F4,(0x39F4,)),
 (0xF056,0xF156,(0x399A,0x3C7E)),(0xF06A,0x36FC,(0x36FC,)),
 (0xF07E,0xF15C,(0x3B70,0x3B7A,0x3C60)),
 (0xF092,0xF13A,(0x3936,0x3A08,0x394A,0x3A12)),
 (0xF0A6,0x39D6,(0x39D6,)),(0xF0BA,0x39EA,(0x39EA,)),
 (0xF0CE,0x39CC,(0x39CC,)),(0xF0E2,0x39E0,(0x39E0,)),
 (0xF0F6,0xF144,(0x3954,0x395E,0x3968,0x3972,0x397C,0x3BFC,0x3C06,0x3C74))),
}
INDIRECT={"04887050":{0xF08C,0xF0F0},"05293013AC":{0xF056,0xF07E,0xF092,0xF0F6}}
PLANNED={"04887050":26,"05293013AC":39}
RAM=0xF8000

def sha(b):
    return hashlib.sha256(b).hexdigest()

def load_base(path):
    assert sha(path.read_bytes())==BASE_SHA
    spec=importlib.util.spec_from_file_location("base10a",path)
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def word(image,a):
    assert 0<=a<=len(image)-2
    return int.from_bytes(image[a:a+2],"big")

def matrix(image,parent):
    for x,y,refs in ROWS[parent]:
        assert word(image,0x10000+x+6)==y,("descriptor",hex(x))
        indirect=x in INDIRECT[parent]
        if indirect:
            assert tuple(word(image,0x10000+y+2*i) for i in range(len(refs)))==refs
            if parent=="05293013AC":
                assert word(image,0x10000+y+2*len(refs))==0,("list terminator",hex(x))
        ids=tuple(image[r] for r in refs)
        assert len(ids)==len(set(ids)),("duplicate row identifiers",hex(x),ids)
        miss=next(v for v in range(1,256) if v not in ids)
        for k,stored in enumerate((*ids,miss)):
            hit=k<len(ids)
            # A tests equality of the first referenced byte. B direct is unconditional;
            # B indirect scans the zero-terminated list for a matching identifier.
            clear=(parent=="05293013AC" and not indirect) or hit
            visited=refs[:k+1] if hit else refs
            reads=[0x10000+x+6,0x10000+x+7]
            for i,r in enumerate(visited):
                if indirect: reads.extend((0x10000+y+2*i,0x10000+y+2*i+1))
                reads.append(r)
            if indirect and parent=="05293013AC" and not hit:
                reads.extend((0x10000+y+2*len(refs),0x10000+y+2*len(refs)+1))
            yield {"descriptor":x,"pointer":y,"references":list(refs),
                   "ids":list(ids),"indirect":indirect,"stored_id":stored,
                   "match":hit,"match_index":k if hit else None,
                   "clear":clear,"expected_rom_reads":reads}

def qualify(image,parent,fixture,CPU,emit):
    entry,clear,off=LAYOUT[parent]
    eq=fixture.labels(parent)
    assert eq["FreezeFrame00"]==off and eq["FreezeFrame01"]==off+1 and eq["FreezeFrame0D"]==off+13
    class Observer(CPU):
        def __init__(self,img):
            self.events=[]; self.trace=False
            super().__init__(img)
        def rb(self,a):
            v=super().rb(a)
            if self.trace and (a&0xFFFFF)<len(image):
                self.events.append(a&0xFFFFF)
            return v
        def step(self,pc):
            if pc==clear: self.clear_entries+=1
            return super().step(pc)
    cpu=Observer(image)
    tests=[]
    for t in matrix(image,parent):
        rec={"input":t,"status":"FAIL"}
        try:
            cpu.reset_regs(); cpu.trace=False; cpu.events=[]; cpu.clear_entries=0
            meta={"FreezeFrameCount":0x56,"FreezeFrameFault":0xB7,"DiagStatusFlags":0x84}
            before=[3,t["stored_id"]]+[(17+23*i)&255 for i in range(2,14)]
            for j,v in enumerate(before): cpu.ram_byte(off+j,v)
            for n,v in meta.items(): cpu.ram_byte(eq[n],v)
            cpu.d=0xA55A; cpu.ix=t["descriptor"]; cpu.iy=0x1234; cpu.e=0x4567
            cpu.xk=1; cpu.yk=0
            regs=(cpu.d,cpu.ix,cpu.iy,cpu.e,cpu.k(),cpu.sk,cpu.sp)
            sp0=(cpu.sk<<16)|cpu.sp
            cpu.trace=True
            try: steps=cpu.call(entry,max_steps=1024)
            finally: cpu.trace=False
            got=[cpu.ram_byte(off+j) for j in range(14)]
            want=[0]*14 if t["clear"] else before
            frame_addresses=set(range(RAM+off,RAM+off+14))
            expected_stores=frame_addresses if t["clear"] else set()
            actual_stores=cpu.writes&frame_addresses
            outside=cpu.writes-(frame_addresses|set(range(sp0-64,sp0+2)))
            checks={"frame":got==want,"clear_calls":cpu.clear_entries==int(t["clear"]),
                    "rom_data_read_sequence":cpu.events==t["expected_rom_reads"],
                    "store_offsets":actual_stores==expected_stores,
                    "metadata":all(cpu.ram_byte(eq[n])==v for n,v in meta.items()),
                    "registers_stack":(cpu.d,cpu.ix,cpu.iy,cpu.e,cpu.k(),cpu.sk,cpu.sp)==regs,
                    "sentinel":(cpu.pk<<16|cpu.pc)==0xFFFFE,"write_scope":not outside}
            rec.update(before=before,expected=want,observed=got,steps=steps,
                       observed_rom_reads=list(cpu.events),clear_calls=cpu.clear_entries,
                       observed_store_offsets=sorted(a-RAM-off for a in actual_stores),
                       outside_writes=sorted(outside),checks=checks,
                       status="PASS" if all(checks.values()) else "FAIL")
        except Exception as exc: rec["error"]=repr(exc)
        tests.append(rec)
        emit(json.dumps({"test":rec},sort_keys=True,separators=(",",":")))
    assert len(tests)==PLANNED[parent]
    return {"entry":entry,"clear_entry":clear,"frame_offset":off,"tests":tests,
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
            "planned_roms":len(ROMS),"planned_directed":sum(PLANNED[parent] for parent,_ in ROMS.values()),
            "passed_directed":0,"additive_native_pass":0,"python":platform.python_version(),
            "platform":platform.platform(),"cases":[]}
    with tempfile.TemporaryDirectory(prefix="b01_dtc_14e_") as td:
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
        out=a.output/("B01_DTC_FREEZE_FRAME_14E_NATIVE_"+datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")+".zip")
        with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
            z.writestr("result.json",json.dumps(result,indent=2))
            z.write(log,"full.log"); z.write(Path(__file__),"runner.py"); z.write(a.base,"base_runner.py")
        print("RESULT ZIP:",out,flush=True)
    return int(result["status"]!="PASS")

if __name__=="__main__":
    sys.exit(main())

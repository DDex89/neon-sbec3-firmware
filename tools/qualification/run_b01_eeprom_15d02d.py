#!/usr/bin/env python3
"""B01 15D02D: offline model-only partial-word persistence across early/held key cycles."""
import argparse
import inspect
import time
import subprocess
from collections import Counter
import json
from pathlib import Path
import sys
import tempfile
import traceback
import zipfile
from datetime import datetime, timezone
import run_b01_eeprom_15d01 as base

TASK = "B01-EEPROM-15D02D"
FSYS = 16777216
STAGES = ("early_high", "early_low", "held_high", "held_low")
# Reset, Main, tail, shutdown entry, qualified, hold, ADC poll, key wait,
# rekey, checksum limit, EEPROM read-init.
LAYOUT = {
    "04887050": (0x0C760,0x0D0AE,0x0D312,0x0D328,0x0D358,0x0E722,
                 0x0D40C,0x0D508,0x0D518,0x010A,0x140EA),
    "05293013AC": (0x0C860,0x0D1EE,0x0D456,0x0D46C,0x0D49C,0x0E822,
                  0x0D55A,0x0D656,0x0D666,0x013A,0x17380),
}
STOCK_PINS = {
    "tools/crank_cam_fixture.py":"d7a0543a9dc427ccf768d5a93d2e177f3edce901",
    "tools/stock_05269854_sri_audit.py":"22fbdbfbc1c2857397b1f04ba2fc3f948e03a6e7",
    "tools/stock_05269854_shutdown_audit.py":"c84dd67f8c62a0b49096c6689bd377d2f385e2b8",
    **{p:h for p,h in base.PINS.items() if p.startswith("tools/")},
}
OPTIONS = {"04887050":0x72,"04887051":0x32,"05293013AC":0x32,"05293014AC":0x72}
ADDR, OLD, NEW = base.ADDR, base.OLD, base.NEW
class Blocked(Exception):
    pass

# Retry only source acquisition on transient network failures, never a CPU test.
_original_run = base.run
def retry_fetch(args, cwd=None, timeout=90):
    for attempt in range(1,4):
        try:
            return _original_run(args,cwd=cwd,timeout=timeout)
        except (RuntimeError,subprocess.TimeoutExpired) as exc:
            transient = isinstance(exc,subprocess.TimeoutExpired) or any(x in str(exc).lower() for x in (
                "could not resolve host","temporary failure in name resolution","connection timed out",
                "connection reset","failed to connect","network is unreachable"))
            if "fetch" not in args or not transient or attempt==3:
                raise
            print(f"NETWORK RETRY {attempt+1}/3 (source acquisition only)",flush=True)
            time.sleep(3*attempt)
base.run = retry_fetch

def initial_device():
    raw = bytearray(512)
    raw[:8] = bytes.fromhex("032e032f032c032d")
    raw[ADDR:ADDR+2] = OLD.to_bytes(2,"big")
    return raw

def partial_word(stage):
    assert stage in STAGES
    return ((NEW & 0xff00) | (OLD & 0xff)) if stage.endswith("_high") else ((OLD & 0xff00) | (NEW & 0xff))


def partial_device(before, payload, stage):
    assert len(payload)==2 and stage in STAGES
    result=bytearray(before)
    index=0 if stage.endswith("_high") else 1
    result[ADDR+index]=payload[index]
    return result


def qualify(image,pn,family,stage,row):
    from crank_cam_fixture import Bench,Timeline,labels
    from stock_05269854_sri_audit import MileageBench,SPCR1,SPCR2,SPSR
    import stock_vss_eeprom_audit as f
    reset,main,tail,entry,qualified,hold,adc,keywait,rekey,nv_end,readinit = LAYOUT[family]
    m = f.LAYOUTS[family]
    cursor,dest = f.readback_entry(image,m,ADDR)
    c2,d2 = f.readback_entry(image,m,ADDR+1)
    assert (c2,d2)==(cursor+2,dest+1)
    assert image[0x0324]==OPTIONS[pn] and not image[0x0324]&1
    eq = labels(family)
    initial = initial_device()
    expected = partial_word(stage)
    row["expected_persistent_word"] = expected
    row["mirror_offset"] = dest
    row["cursor"] = cursor
    row["initial_device_sha256"] = base.sha(initial)
    row["snapshots"] = snaps = {}
    row["events"] = events = []
    class Observer(Bench):
        transfer_address = MileageBench.transfer_address
        def __init__(self):
            super().__init__(image,eq,{"crank":0,"cam":0},[],
                             Timeline([(0,800),(720,800)],FSYS),0,{},FSYS)
            self.div_policy = "halt"
            self.layout = m
            self.eeprom = bytearray(initial)
            self.write_enabled = False
            self.pending_qspi = None
            self.transfers = []
            self.programs = []
            self.partial_attempts = []
            self.target_readbacks = []
            self.other_commands = Counter()
            self.counts = Counter()
            self.off = False
            self.armed = False
            self.triggered = False
            self.current_pc = None
            self.first_checksum = None
            self.program_count_at_reset = None
        def state(self):
            return {"pc":self.pk<<16|self.pc,"clock":self.clk,
                    "device":int.from_bytes(self.eeprom[ADDR:ADDR+2],"big"),
                    "mirror":self.ram_word(dest),"flags":self.ram_byte(m.flags),
                    "cursor":self.ram_byte(m.flags+1),"address":self.ram_word(m.address),
                    "program_count":len(self.programs),"marker":self.ram_word(6),
                    "device_sha256":base.sha(self.eeprom)}
        def trigger(self):
            assert not self.triggered
            self.triggered = True
            self.off = True
            snaps["keyoff_request"] = self.state()
            events.append({"event":"keyoff_request","stage":stage,"clock":self.clk})
        def rb(self,a):
            if a == SPSR:
                if self.pending_qspi is not None:
                    command = self.pending_qspi
                    self.pending_qspi = None
                    n = len(self.programs)
                    before = bytes(self.eeprom)
                    MileageBench.complete_qspi(self,command)
                    if len(self.programs)>n:
                        address,payload = self.programs[-1]
                        if address<=ADDR+1 and address+len(payload)>ADDR:
                            assert self.armed and address==ADDR and payload==NEW.to_bytes(2,"big")
                            # Device fixture supplies one persisted byte. No physical write timing claim.
                            self.eeprom[:] = partial_device(before,payload,stage)
                            self.partial_attempts.append(n)
                            assert int.from_bytes(self.eeprom[ADDR:ADDR+2],"big")==expected
                            events.append({"event":"supplied_partial_persistence","index":n,
                                           "word":expected,"clock":self.clk,
                                           "device_sha256":base.sha(self.eeprom)})
                    if (self.armed and self.partial_attempts and not self.counts["qualified"]
                            and command==f.VERIFY and self.transfers[-1]==(f.VERIFY,ADDR)):
                        self.target_readbacks.append(self.rw(0xFFD12))
                    if command not in (f.STATUS,f.ENABLE,f.PROGRAM_BYTE,f.PROGRAM,f.VERIFY,f.REFRESH):
                        self.other_commands[command] += 1
                    self.mem[SPCR1] &= 0x7F
                    self.mem[SPSR] |= 0x80
                    if len(self.programs)>n:
                        address,payload=self.programs[-1]
                        events.append({"event":"program","address":address,"data":payload.hex(),
                                       "clock":self.clk})
                return self.mem[SPSR]
            v=super().rb(a)
            if a==0xF8800:
                return (v&~8)|(8 if self.off else 0)
            if self.armed and self.current_pc==adc+6 and a==0xFF711:
                return 0xFF
            return v
        def wb(self,a,v):
            super().wb(a,v)
            if a==SPCR1 and v&0x80:
                self.pending_qspi=self.rw(SPCR2)
                self.mem[SPSR] &= 0x7F
        def checksum(self):
            actual=self.ram_word(6)
            expected=sum(self.mem[0xF8008:0xF8000+nv_end])&0xFFFF
            assert actual==expected,("checksum",actual,expected)
            return actual
        def step(self,pc):
            self.current_pc=pc
            if pc==readinit:
                events.append({"event":"read_init","clock":self.clk,
                               "state":self.state()})
            if self.armed:
                if self.triggered:
                    for key,site in (("entry",entry),("qualified",qualified),("hold",hold),
                                     ("adc",adc),("keywait",keywait),("rekey",rekey)):
                        if pc==site:
                            self.counts[key]+=1
                    if pc==qualified:
                        snaps["shutdown_admitted"]=self.state()
                    if pc==hold and stage.startswith("early_") and self.counts["hold"]==3:
                        self.off=False
                        events.append({"event":"modeled_key_release","clock":self.clk})
                    if pc==keywait and self.counts["keywait"]==1:
                        self.first_checksum=self.checksum()
                        assert all(self.rw(0xF8000+eq[f"IoInjector{i}"])==0 for i in range(6))
                    if pc==keywait and stage.startswith("held_") and self.counts["keywait"]==4:
                        self.off=False
                        events.append({"event":"modeled_key_release","clock":self.clk})
            super().step(pc)
    cpu=Observer()
    try:
        cpu.ram_word(6,1)
        if cpu.boot(FSYS//2)!=main:
            raise Blocked("cold MainLoop unavailable")
        snaps["cold_main"]=cpu.state()
        assert cpu.ram_word(6)==0x4AB6
        if cpu.ram_word(dest)!=OLD or cpu.eeprom[ADDR:ADDR+2]!=OLD.to_bytes(2,"big"):
            raise Blocked("cold mirror/device baseline not established")
        if cpu.ram_byte(m.flags)!=0:
            raise Blocked("initial EEPROM queue is not idle")
        if any(a<=ADDR+1 and a+len(b)>ADDR for a,b in cpu.programs):
            raise Blocked("target modified before directed admission")
        # One directed test request; no subsequent seeded cursor, flags or PC.
        f.seed_non_ring(cpu,ADDR,NEW)
        assert (cpu.ram_word(m.address),cpu.ram_word(m.data),cpu.ram_byte(m.flags)) == (ADDR,NEW,0xC0)
        cpu.armed=True
        snaps["directed_request"]=cpu.state()
        cpu.trigger()
        reached=cpu.run(cpu.clk+10*FSYS,stop_pc=reset)
        if not cpu.triggered:
            raise Blocked("requested key-off trigger not naturally reached")
        assert reached,("shutdown did not reach Reset",cpu.counts)
        snaps["reset_entry"]=cpu.state()
        second=cpu.checksum()
        assert cpu.first_checksum is not None
        row["checksums"]=[cpu.first_checksum,second]
        assert cpu.counts["qualified"]==1 and cpu.counts["rekey"]==64 and not cpu.off
        if stage.startswith("early_"):
            assert cpu.counts["hold"]==3 and cpu.counts["adc"]==0
            assert cpu.counts["keywait"]==1
        else:
            assert cpu.counts["hold"]>3 and cpu.counts["adc"]>0 and cpu.counts["keywait"]>=4
        assert sum(e["event"]=="modeled_key_release" for e in events)==1
        assert cpu.rb(0xFFA41)&0x10
        before=bytes(cpu.eeprom)
        n=len(cpu.programs)
        cpu.armed=False
        assert cpu.run(cpu.clk+FSYS,stop_pc=main),"warm Main not reached"
        snaps["warm_main"]=cpu.state()
        assert cpu.ram_word(6)==0x4AB5 and not cpu.isr_stack
        assert bytes(cpu.eeprom)==before and len(cpu.programs)==n
        assert cpu.run(cpu.clk+FSYS,stop_pc=tail),"foreground tail not reached"
        snaps["warm_tail"]=cpu.state()
        assert cpu.run(cpu.clk+FSYS,stop_pc=main),"second Main not reached"
        snaps["second_main"]=cpu.state()
        assert not cpu.div_overflows and not cpu.isr_stack and not cpu.off
        assert bytes(cpu.eeprom[ADDR:ADDR+2])==before[ADDR:ADDR+2]
        # Strict device provenance over the entire modeled device.
        reconstructed=bytearray(initial)
        for i,(a,b) in enumerate(cpu.programs):
            assert 0<=a and a+len(b)<=len(reconstructed)
            if i in cpu.partial_attempts:
                assert a==ADDR and b==NEW.to_bytes(2,"big")
                # Independent oracle for entire persistent device.
                reconstructed[ADDR:ADDR+2]=expected.to_bytes(2,"big")
            else:
                reconstructed[a:a+len(b)]=b
        assert reconstructed==cpu.eeprom
        target=[(a,b) for a,b in cpu.programs if a<=ADDR+1 and a+len(b)>ADDR]
        assert target and all(t==(ADDR,NEW.to_bytes(2,"big")) for t in target),target
        assert len(target)==len(cpu.partial_attempts)
        assert cpu.target_readbacks and all(v==expected for v in cpu.target_readbacks),cpu.target_readbacks
        assert not any(a<=ADDR+1 and a+len(b)>ADDR for a,b in cpu.programs[n:])
        for name in ("shutdown_admitted","reset_entry","warm_main","warm_tail","second_main"):
            assert snaps[name]["device"]==expected, (name,snaps[name])
        partial_events=[e for e in events if e["event"]=="supplied_partial_persistence"]
        assert len(partial_events)==len(target)
        assert all(e["word"]==expected for e in partial_events)
        assert "P1696" in cpu.faults and partial_events[0]["clock"]<=cpu.faults["P1696"]<snaps["shutdown_admitted"]["clock"]
        row["target_partial_programs"]=len(target)
        # Reuse the observed stock read-init; do not force readback cursor.
        assert sum(e["event"]=="read_init" for e in events)>=2
        assert snaps["warm_main"]["mirror"]==snaps["warm_main"]["device"],"warm mirror mismatch"
        assert snaps["second_main"]["mirror"]==snaps["second_main"]["device"],"final mirror mismatch"
        row["target_programs"]=len(target)
        row["target_committed_programs"]=0
    finally:
        row["counts"]=dict(cpu.counts)
        row["programs"]=[(a,b.hex()) for a,b in cpu.programs]
        row["partial_attempt_indices"]=cpu.partial_attempts
        row["target_verify_words"]=cpu.target_readbacks
        row["neutral_qspi_commands"]=dict(cpu.other_commands)
        row["transfers"]=cpu.transfers
        row["report_calls"]=dict(cpu.faults)
        row["last_state"]=cpu.state()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--windows-home",type=Path,default=Path("/mnt/c/Users/HellF"))
    p.add_argument("--output",type=Path)
    p.add_argument("--rom-dir",type=Path,action="append",default=[])
    p.add_argument("--self-test",action="store_true")
    a=p.parse_args()
    assert __debug__
    keys={(pn,stage) for pn in base.ROMS for stage in STAGES}
    assert len(keys)==16 and initial_device()[ADDR:ADDR+2]==OLD.to_bytes(2,"big")
    for stage in STAGES:
        original=initial_device()
        sample=partial_device(original,NEW.to_bytes(2,"big"),stage)
        assert original[ADDR:ADDR+2]==OLD.to_bytes(2,"big")
        assert sample[:ADDR]==original[:ADDR] and sample[ADDR+2:]==original[ADDR+2:]
        assert sum(a!=b for a,b in zip(sample,original))==1
        assert int.from_bytes(sample[ADDR:ADDR+2],"big")==partial_word(stage)
        assert partial_device(sample,NEW.to_bytes(2,"big"),stage)==sample
    assert partial_word("early_high")==partial_word("held_high")==0x7b6c
    assert partial_word("early_low")==partial_word("held_low")==0x3ad4
    assert base.blob(Path(base.__file__).read_bytes())=="0399924636788fdbb84354defa0fe71b5317e1c9"
    if a.self_test:
        print("SELFTEST 16-case matrix, partial byte oracle, device scope, dependency blob PASS; zero CPU executions")
        return 0
    out=a.output or a.windows_home/"Desktop"
    out.mkdir(parents=True,exist_ok=True)
    roots=[x.resolve() for x in (a.windows_home/"Desktop/repo",a.windows_home/"Desktop/Repo",*a.rom_dir,a.windows_home/"Downloads",a.windows_home/"Desktop") if x.is_dir()]
    rows,logs,maps,images=[],[],{},{}
    def emit(s):
        logs.append(str(s))
        print(s,flush=True)
    with tempfile.TemporaryDirectory(prefix="b01_15d02d_") as t:
        work=Path(t)
        try:
            recore,maps["recore"]=base.snapshot("recore-sbec3",base.RECORE,roots,work,emit)
            stock,maps["stock"]=base.snapshot("neon-sbec3-firmware",base.STOCK,roots,work,emit)
            for path,h in base.PINS.items():
                assert maps["recore"].get(path)==h,path
            for path,h in STOCK_PINS.items():
                assert maps["stock"].get(path)==h,path
            sys.path[:0]=[str(stock/"tools"),str(recore/"patches/spark/v2")]
            import crank_cam_fixture
            import stock_05269854_sri_audit
            import stock_vss_eeprom_audit as f
            inspect.signature(f.seed_non_ring).bind(None,ADDR,NEW)
            for pn,(family,digest) in base.ROMS.items():
                try:
                    image,origin=base.find_rom(pn,digest,roots,recore,stock,emit)
                    assert len(image)==131072 and base.sha(image)==digest
                    images[pn]={"sha256":digest,"origin":origin}
                except Exception as exc:
                    emit(f"BLOCKED {pn}: {exc}")
                    continue
                for stage in STAGES:
                    row={"rom":pn,"stage":stage,"status":"FAIL"}
                    try:
                        qualify(image,pn,family,stage,row)
                        row["status"]="PASS"
                    except Blocked as exc:
                        row.update(status="BLOCKED",reason=str(exc))
                    except Exception as exc:
                        row["error"]=str(exc)
                        emit(traceback.format_exc())
                    rows.append(row)
                    emit(json.dumps(row,sort_keys=True))
        except Exception:
            emit(traceback.format_exc())
        present={(r["rom"],r["stage"]) for r in rows}
        for pn,stage in sorted(keys-present):
            rows.append({"rom":pn,"stage":stage,"status":"BLOCKED","reason":"source or ROM unavailable"})
        counts={s:sum(r["status"]==s for r in rows) for s in ("PASS","FAIL","BLOCKED")}
        emit("SUMMARY "+json.dumps(counts,sort_keys=True)+" / 16")
        result={"task":TASK,"stock_pin":base.STOCK,"recore_pin":base.RECORE,
                "images":images,"python":sys.version,"counts":counts,"cases":rows,
                "scope":"directed initial request, supplied high-only/low-only persistence, continuous early/held modeled key cycle; no physical interruption or natural producer proof",
                "new_independent_history_credit":0}
        files={"result.json":json.dumps(result,indent=2)+"\n",
               "source_manifest.json":json.dumps(maps,indent=2)+"\n",
               "full.log":"\n".join(logs)+"\n","runner.py":Path(__file__).read_bytes(),
               "base_runner.py":Path(base.__file__).read_bytes()}
        manifest={k:base.sha(v.encode() if isinstance(v,str) else v) for k,v in files.items()}
        dest=out/("B01_EEPROM_15D02D_"+datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")+".zip")
        with zipfile.ZipFile(dest,"x",zipfile.ZIP_DEFLATED) as z:
            for k,v in files.items():
                z.writestr(k,v)
            z.writestr("manifest.json",json.dumps(manifest,indent=2)+"\n")
        print("RESULT ZIP:",dest,flush=True)
    return 0 if counts["PASS"]==16 else 2

if __name__=="__main__":
    sys.exit(main())

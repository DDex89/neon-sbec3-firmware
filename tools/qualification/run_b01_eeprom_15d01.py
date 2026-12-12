#!/usr/bin/env python3
"""15D01: offline stock non-ring interruption/restore slices, not full boot or HIL."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import time
import traceback
import zipfile
from datetime import datetime, timezone

TASK = "B01-EEPROM-15D01"
STOCK = "804af3afbc053940aba680dd3c234df2c558ce55"
RECORE = "4a426d6b0c7ed3193f4f6c0f95e2f3a85dce7e2b"
ROMS = {
    "04887050": ("04887050", "4d564f3b3a49b4e3eba838562c7001fe5fa10b82756cf4e57aae0019ed3138ef"),
    "04887051": ("04887050", "5bcb410b08030ba24973e72e352bfb7e1b456b28546cecba8d1de40c32aba8ec"),
    "05293013AC": ("05293013AC", "e2cd98527a32d0618d0c3f0bc0b637440d3a10e3447f93a51ae2fff49e539f23"),
    "05293014AC": ("05293013AC", "504d2b0cd16be82dc8590188b55885e74e5107e45736d8d2d40fead4c373b487"),
}
PINS = {
    "patches/spark/v2/stock_vss_eeprom_audit.py": "ae373c92f19b8847088bc536e84304818f7b747c",
    "tools/cpu16.py": "9da4a5068bda97cd35f7b0f7556c166edeee2085",
    "tools/cpu16frames.py": "2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7",
    "tools/cpu16sim.py": "6d3b53e241085d4f686af59a06cb5a3c05315d37",
    "tools/cpu16_isa.json": "7cc7427ae08bd042e4ec007aab8f3458257d5742",
}
CUTS = (
    "requested", "enable_pending", "program_pending", "supplied_high",
    "supplied_low", "program_complete", "verified", "first_mirror", "fully_mirrored",
)
OLD, NEW = 0x3A6C, 0x7BD4
ADDR = 0x1E0

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()

def run(args, cwd=None, timeout=90):
    p = subprocess.run(args, cwd=cwd, capture_output=True, timeout=timeout,
                       env={**os.environ, "GIT_TERMINAL_PROMPT": "0", "GH_PROMPT_DISABLED": "1"})
    if p.returncode:
        raise RuntimeError(f"command failed {args[0]} exit={p.returncode}: " +
                           p.stderr.decode(errors="replace")[-3000:])
    return p.stdout

def snapshot(name, pin, roots, work, emit):
    possible = []
    for r in roots:
        possible += [r / name, r / "Repo" / name, r / "repo" / name]
    possible += [Path.home() / name, Path.cwd() / name]
    if Path.cwd().name == name:
        possible.insert(0, Path.cwd())
    src = None
    for p in dict.fromkeys(possible):
        if not p.is_dir():
            continue
        try:
            if run(["git", "-C", str(p), "rev-parse", pin + "^{commit}"], timeout=8).decode().strip() == pin:
                src = p
                emit("LOCAL SOURCE " + str(p))
                break
        except (RuntimeError, OSError, subprocess.TimeoutExpired):
            pass
    if src is None:
        src = work / (name + "-git")
        src.mkdir()
        run(["git", "init", "-q", str(src)])
        url = "https://github.com/DDex89/" + name + ".git"
        cmd = ["git", "-C", str(src), "fetch", "--depth=1", "--no-tags", url, pin]
        try:
            run(cmd, timeout=100)
        except (RuntimeError, subprocess.TimeoutExpired):
            emit("Public fetch unavailable; trying configured GitHub CLI credential helper")
            run(["git", "-c", "credential.helper=", "-c",
                 "credential.helper=!gh auth git-credential", *cmd[1:]], timeout=100)
        emit("DOWNLOADED SOURCE " + name)
    assert run(["git", "-C", str(src), "rev-parse", pin + "^{commit}"]).decode().strip() == pin
    dest = work / name
    dest.mkdir()
    tar = work / (name + ".tar")
    with tar.open("wb") as out:
        p = subprocess.run(["git", "-C", str(src), "archive", pin], stdout=out,
                           stderr=subprocess.PIPE, timeout=90)
    if p.returncode:
        raise RuntimeError("git archive failed: " + p.stderr.decode(errors="replace"))
    with tarfile.open(tar) as t:
        t.extractall(dest, filter="data")
    tar.unlink()
    tree = run(["git", "-C", str(src), "ls-tree", "-r", "-z", pin])
    verified = {}
    for entry in tree.split(b"\0"):
        if not entry:
            continue
        meta, path = entry.split(b"\t", 1)
        mode, kind, oid = meta.decode().split()
        path = path.decode("utf-8")
        if kind != "blob" or not path.endswith((".py", ".json", ".asm")):
            continue
        f = dest / path
        if not f.is_file() or blob(f.read_bytes()) != oid:
            raise RuntimeError("source identity mismatch: " + path)
        verified[path] = oid
    emit(f"SNAPSHOT {name} {pin}: {len(verified)} source blobs")
    return dest, verified

def matches(p, expected):
    try:
        if p.is_file() and p.stat().st_size == 131072:
            raw = p.read_bytes()
            if sha(raw) == expected:
                return raw
    except OSError:
        pass
    return None

def find_rom(pn, expected, roots, recore, stock, emit):
    for root in (recore, stock, *roots):
        for p in (root / "roms" / (pn + ".bin"), root / "references" / pn,
                  root / "references" / (pn + ".bin"), root / "build" / (pn + ".bin"),
                  root / (pn + ".bin"), root / pn):
            raw = matches(p, expected)
            if raw is not None:
                return raw, str(p)
    # Bounded exact-name discovery; no unrelated payloads read.
    deadline = time.monotonic() + 25
    directories = 0
    for root in roots:
        for base, dirs, files in os.walk(root, followlinks=False):
            directories += 1
            dirs[:] = [d for d in dirs if not d.startswith(".") and d not in
                       ("node_modules", "AppData", "__pycache__")]
            if directories > 12000 or time.monotonic() > deadline:
                break
            for name in files:
                if pn.lower() not in name.lower() and pn.lstrip("0").lower() not in name.lower():
                    continue
                p = Path(base) / name
                raw = matches(p, expected)
                if raw is not None:
                    return raw, str(p)
                if p.suffix.lower() == ".zip":
                    try:
                        with zipfile.ZipFile(p) as z:
                            for i in z.infolist():
                                if i.file_size == 131072:
                                    raw = z.read(i)
                                    if sha(raw) == expected:
                                        return raw, str(p) + "!" + i.filename
                    except (OSError, RuntimeError, zipfile.BadZipFile):
                        pass
    # Rebuild only if exact stock build metadata supports this part.
    spec = json.loads((stock / "tools/variants.json").read_text())
    if pn in spec and spec[pn]["size"] == 131072 and spec[pn]["sha256"] == expected:
        output = run([sys.executable, str(stock / "tools/build.py"), pn], cwd=stock, timeout=180)
        emit(output.decode(errors="replace").strip())
        raw = matches(stock / "build" / (pn + ".bin"), expected)
        if raw is not None:
            return raw, "exact stock reconstruction"
    raise FileNotFoundError("Exact ROM unavailable: " + pn + " " + expected)

def expected_at(cut):
    stored = OLD
    mirror = OLD
    if cut == "supplied_high":
        stored = (NEW & 0xFF00) | (OLD & 0xFF)
    elif cut == "supplied_low":
        stored = (OLD & 0xFF00) | (NEW & 0xFF)
    elif cut in ("program_complete", "verified", "first_mirror", "fully_mirrored"):
        stored = NEW
    if cut == "first_mirror":
        mirror = (NEW & 0xFF00) | (OLD & 0xFF)
    elif cut == "fully_mirrored":
        mirror = NEW
    return stored, mirror

def cut_prefix(f, image, layout, cut):
    first, dest = f.readback_entry(image, layout, ADDR)
    second, dest2 = f.readback_entry(image, layout, ADDR + 1)
    assert second == first + 2 and dest2 == dest + 1
    cpu = f.prepare(image, layout, 0x032F, 1)
    cpu.eeprom[ADDR:ADDR+2] = OLD.to_bytes(2, "big")
    cpu.ram_word(dest, OLD)
    initial = bytes(cpu.eeprom)
    f.seed_non_ring(cpu, ADDR, NEW)
    if cut == "enable_pending":
        f.run_until(cpu, layout.write_service, lambda pc: cpu.pending == f.ENABLE)
    elif cut in ("program_pending", "supplied_high", "supplied_low"):
        f.run_until(cpu, layout.write_service, lambda pc: cpu.pending == f.PROGRAM)
    elif cut in ("program_complete", "verified", "first_mirror", "fully_mirrored"):
        f.checked_call(cpu, layout.write_service)
        assert cpu.programs == [(ADDR, NEW)]
        if cut != "program_complete":
            f.checked_call(cpu, layout.write_service)
            assert cpu.ram_byte(layout.flags) == 2
        if cut in ("first_mirror", "fully_mirrored"):
            f.checked_call(cpu, layout.write_queue)
        if cut == "fully_mirrored":
            f.checked_call(cpu, layout.write_queue)
    raw = bytearray(cpu.eeprom)
    if cut == "supplied_high":
        raw[ADDR] = NEW >> 8
    elif cut == "supplied_low":
        raw[ADDR+1] = NEW & 255
    stored, mirror = expected_at(cut)
    assert raw == initial[:ADDR] + stored.to_bytes(2, "big") + initial[ADDR+2:]
    assert cpu.ram_word(dest) == mirror and not cpu.reports
    return bytes(raw), mirror, {"stored": stored, "mirror": mirror,
        "programs": cpu.programs, "transfers": cpu.transfers, "flags": cpu.ram_byte(layout.flags),
        "cursor": cpu.ram_byte(layout.flags+1), "pending": cpu.pending,
        "device_sha256": sha(raw), "supplied_partial": cut.startswith("supplied_")}

def recover(f, image, layout, family, raw, mirror, mode):
    first, dest = f.readback_entry(image, layout, ADDR)
    # New modeled CPU, explicitly supplied persistent bytes. This is not a
    # full reset nor a natural foreground schedule. The actual reset branch
    # slice and queue routine execute, and the cursor admission is supplied.
    cpu = f.prepare(image, layout, 0x032F, 1)
    cpu.eeprom[:] = raw
    initial_mirror = mirror if mode == "retained" else 0
    cpu.ram_word(dest, initial_mirror)
    cpu.transfers.clear()
    _, compare, cold = f.RESTART_SITES[family]
    if mode == "retained":
        cpu.iy = 0x4AB5
        target = f.decode(image, compare+4).target()
        f.run_until(cpu, compare, lambda pc: pc == target)
        assert not cpu.transfers
    else:
        f.run_until(cpu, cold, lambda pc: pc == cold+10)
        assert cpu.transfers == [f.REFRESH]
    assert cpu.ram_word(dest) == initial_mirror
    after_branch = cpu.ram_word(dest)
    cpu.ram_byte(layout.flags, 2)
    cpu.ram_byte(layout.flags+1, (first-2) & 255)
    f.checked_call(cpu, layout.write_queue)
    first_mirror = cpu.ram_word(dest)
    assert first_mirror == ((raw[ADDR] << 8) | (initial_mirror & 255))
    f.checked_call(cpu, layout.write_queue)
    final = cpu.ram_word(dest)
    assert final == int.from_bytes(raw[ADDR:ADDR+2], "big")
    assert bytes(cpu.eeprom) == raw and not cpu.programs and not cpu.reports
    assert cpu.ram_byte(layout.flags) == 0
    assert cpu.ram_byte(layout.flags+1) == first+2
    return {"initial_mirror": initial_mirror, "after_branch": after_branch,
            "first_mirror": first_mirror, "final_mirror": final,
            "device_sha256": sha(cpu.eeprom), "transfers": cpu.transfers,
            "new_programs": len(cpu.programs), "report_calls": len(cpu.reports)}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--windows-home", type=Path, default=Path("/mnt/c/Users/HellF"))
    p.add_argument("--output", type=Path)
    p.add_argument("--rom-dir", type=Path, action="append", default=[])
    p.add_argument("--self-test", action="store_true")
    a = p.parse_args()
    assert __debug__, "assertions disabled"
    keys = {(pn,cut,m) for pn in ROMS for cut in CUTS for m in ("cleared","retained")}
    assert len(keys) == 72
    assert expected_at("supplied_high") == (0x7B6C, OLD)
    assert expected_at("supplied_low") == (0x3AD4, OLD)
    assert expected_at("first_mirror") == (NEW, 0x7B6C)
    if a.self_test:
        print("SELFTEST matrix/oracle PASS; no CPU execution")
        return 0
    out = a.output or a.windows_home / "Desktop"
    out.mkdir(parents=True, exist_ok=True)
    roots = [x.resolve() for x in (a.windows_home/"Downloads", a.windows_home/"Desktop",
                                   *a.rom_dir) if x.is_dir()]
    results, prefixes, logs, source_maps, images = [], [], [], {}, {}
    def emit(s):
        logs.append(str(s))
        print(s, flush=True)
    with tempfile.TemporaryDirectory(prefix="b01_15d01_") as t:
        work = Path(t)
        try:
            recore, source_maps["recore"] = snapshot("recore-sbec3", RECORE, roots, work, emit)
            stock, source_maps["stock"] = snapshot("neon-sbec3-firmware", STOCK, roots, work, emit)
            for name, oid in PINS.items():
                assert source_maps["recore"].get(name) == oid, name
            sys.path[:0] = [str(recore/"patches/spark/v2"), str(recore/"tools")]
            import stock_vss_eeprom_audit as f
            for pn, (family, digest) in ROMS.items():
                try:
                    image, origin = find_rom(pn, digest, roots, recore, stock, emit)
                    assert len(image) == 131072 and sha(image) == digest
                    images[pn] = {"sha256": digest, "origin": origin}
                except Exception as exc:
                    emit(f"BLOCKED {pn}: {exc}")
                    continue
                for cut in CUTS:
                    try:
                        raw, mirror, prefix = cut_prefix(f, image, f.LAYOUTS[family], cut)
                        prefixes.append({"rom":pn,"cut":cut,"status":"PASS",**prefix})
                    except Exception as exc:
                        prefixes.append({"rom":pn,"cut":cut,"status":"FAIL","error":str(exc)})
                        emit(traceback.format_exc())
                        continue
                    for mode in ("cleared","retained"):
                        row = {"rom":pn,"cut":cut,"mode":mode,"status":"FAIL"}
                        try:
                            row.update(recover(f,image,f.LAYOUTS[family],family,raw,mirror,mode))
                            row["status"] = "PASS"
                        except Exception as exc:
                            row["error"] = str(exc)
                            emit(traceback.format_exc())
                        results.append(row)
                        emit(json.dumps(row,sort_keys=True))
        except Exception:
            emit(traceback.format_exc())
        present = {(r["rom"],r["cut"],r["mode"]) for r in results}
        for pn,cut,mode in sorted(keys-present):
            results.append({"rom":pn,"cut":cut,"mode":mode,"status":"BLOCKED",
                            "reason":"source, ROM or prefix unavailable"})
        counts = {s:sum(r["status"]==s for r in results) for s in ("PASS","FAIL","BLOCKED")}
        emit("SUMMARY "+json.dumps(counts,sort_keys=True)+" / 72; zero independent full-history credit")
        summary = {"task":TASK,"stock_pin":STOCK,"recore_pin":RECORE,"images":images,
                   "python":sys.version,"planned_prefixes":36,"planned_suffixes":72,
                   "counts":counts,"prefixes":prefixes,"cases":results,
                   "scope":"directed offline selected reset branch and readback; not full reset/rekey",
                   "new_independent_history_credit":0,"physical_qualification":False}
        payload = {"result.json":json.dumps(summary,indent=2)+"\n",
                   "source_manifest.json":json.dumps(source_maps,indent=2)+"\n",
                   "full.log":"\n".join(logs)+"\n",
                   "runner.py":Path(__file__).read_bytes()}
        manifest = {k:sha(v.encode() if isinstance(v,str) else v) for k,v in payload.items()}
        dest = out/("B01_EEPROM_15D01_"+datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")+".zip")
        with zipfile.ZipFile(dest,"x",zipfile.ZIP_DEFLATED) as z:
            for k,v in payload.items():
                z.writestr(k,v)
            z.writestr("manifest.json",json.dumps(manifest,indent=2)+"\n")
        print("RESULT ZIP:", dest, flush=True)
    return 0 if counts["PASS"]==72 else 2

if __name__ == "__main__":
    sys.exit(main())

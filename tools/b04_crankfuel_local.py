"""Local WSL evidence collection for the CrankFuel structural preflight.

Reads original images only by their exact SHA-256. Never extracts arbitrary ZIP paths
and never includes original images in the returned evidence package.
"""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile

from b04_crankfuel_preflight import ROMS

SIZE = 262144
WANTED = {v[1]: v[0] for v in ROMS.values()}
FILES = ("b04_crankfuel_local.py", "b04_crankfuel_preflight.py",
         "cpu16.py", "cpu16_isa.json")
SKIP = {".git", "node_modules", "__pycache__", ".venv", "venv", "AppData"}
MAX_NESTED = 64 * 1024 * 1024

def digest(data):
    return sha256(data).hexdigest()

def find_images(roots, dest, emit):
    found = set()
    seen_roots = set()
    seen_files = set()
    stats = dict(files=0, archives=0, candidates=0, errors=0)

    def admit(raw, origin):
        stats["candidates"] += 1
        name = WANTED.get(digest(raw))
        if name and name not in found:
            (dest / (name + ".bin")).write_bytes(raw)
            found.add(name)
            emit("FOUND " + name + " SHA256=" + digest(raw) + " SOURCE=" + origin)

    def inspect_zip(z, depth=0):
        stats["archives"] += 1
        members = z.infolist()
        for m in members:
            if found == set(WANTED.values()):
                return
            if m.is_dir() or m.flag_bits & 1:
                continue
            if m.file_size == SIZE:
                with z.open(m) as f:
                    raw = f.read(SIZE+1)
                admit(raw, "ZIP")
            if depth < 2 and m.filename.lower().endswith(".zip") and m.file_size <= MAX_NESTED:
                try:
                    with z.open(m) as f:
                        raw = f.read(MAX_NESTED+1)
                    if len(raw) <= MAX_NESTED:
                        with zipfile.ZipFile(BytesIO(raw)) as inner:
                            inspect_zip(inner, depth+1)
                except (OSError, RuntimeError, zipfile.BadZipFile, NotImplementedError):
                    stats["errors"] += 1

    for root in roots:
        root = Path(root).expanduser()
        if not root.is_dir():
            continue
        key = str(root.resolve())
        if key in seen_roots:
            continue
        seen_roots.add(key)
        emit("SEARCH_ROOT " + str(root.name))
        def walk_error(e):
            stats["errors"] += 1
        for base, dirs, files in os.walk(root, followlinks=False, onerror=walk_error):
            dirs[:] = sorted(d for d in dirs if d not in SKIP and not d.startswith("."))
            for name in sorted(files):
                if found == set(WANTED.values()):
                    break
                p = Path(base) / name
                try:
                    if p.is_symlink():
                        continue
                    key = str(p.resolve())
                    if key in seen_files:
                        continue
                    seen_files.add(key)
                    stats["files"] += 1
                    if p.stat().st_size == SIZE:
                        admit(p.read_bytes(), "FILE")
                    if p.suffix.lower() == ".zip":
                        with zipfile.ZipFile(p) as z:
                            inspect_zip(z)
                except (OSError, RuntimeError, zipfile.BadZipFile, NotImplementedError):
                    stats["errors"] += 1
            if found == set(WANTED.values()):
                break
        if found == set(WANTED.values()):
            break
    emit("SEARCH_STATS " + repr(stats))
    emit("MISSING " + ",".join(sorted(set(WANTED.values())-found)))
    return found

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--windows-home", type=Path, required=True)
    ap.add_argument("--desktop", type=Path, required=True)
    ap.add_argument("--ref", required=True)
    ap.add_argument("--extra-root", action="append", type=Path, default=[])
    a = ap.parse_args()
    if not a.desktop.is_dir():
        raise SystemExit("Windows Desktop not found")
    src = Path(__file__).resolve().parent
    win = a.windows_home
    home = Path.home()
    roots = [win/"Downloads", a.desktop/"Repo", a.desktop/"Work", win/"Work",
             home/"work", home/"Work", home/"Repo", home/"repos",
             *a.extra_root, a.desktop]
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
    output = a.desktop / ("B04_CRANKFUEL_PREFLIGHT_" + stamp + ".zip")
    status = 1
    with tempfile.TemporaryDirectory(prefix="b04-crankfuel-") as td:
        tmp = Path(td)
        roms = tmp / "roms"; roms.mkdir()
        evidence = tmp / "evidence"; evidence.mkdir()
        for name in FILES:
            shutil.copyfile(src/name, evidence/name)
        with (evidence/"PREFLIGHT.log").open("w", encoding="utf-8") as log:
            def emit(line):
                print(line, flush=True)
                print(line, file=log, flush=True)
            emit("BASE " + a.ref)
            emit("PYTHON " + sys.version.split()[0])
            try:
                found = find_images(roots, roms, emit)
                if found == set(WANTED.values()):
                    proc = subprocess.Popen(
                        [sys.executable, "-u", str(src/"b04_crankfuel_preflight.py"), str(roms)],
                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                        errors="replace")
                    for line in proc.stdout:
                        emit(line.rstrip("\r\n"))
                    status = proc.wait()
                else:
                    emit("BLOCKED: original ROM set incomplete")
                    status = 2
            except Exception as exc:
                emit("LOCAL_ERROR " + type(exc).__name__)
                status = 3
            emit("EXIT=" + str(status))
        members = sorted(evidence.iterdir())
        (evidence/"SHA256SUMS.txt").write_text(
            "".join(digest(p.read_bytes()) + "  " + p.name + "\n" for p in members),
            encoding="ascii")
        with zipfile.ZipFile(output, "x", compression=zipfile.ZIP_DEFLATED) as z:
            for p in sorted(evidence.iterdir()):
                z.write(p, p.name)
        with zipfile.ZipFile(output) as z:
            if z.testzip() is not None:
                raise RuntimeError("output ZIP CRC verification failed")
    print("REPORT " + str(output), flush=True)
    print("REPORT_SHA256 " + digest(output.read_bytes()), flush=True)
    return status

if __name__ == "__main__":
    sys.exit(main())

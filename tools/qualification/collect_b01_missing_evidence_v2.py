#!/usr/bin/env python3
"""Read-only collection of seven historical B01 result archives; no ROM execution."""
import argparse, hashlib, io, json, os, sys, time, zipfile
from collections import deque
from datetime import datetime, timezone
from pathlib import Path

TARGETS = {
 '09B': ('31633f4f56064b355b1223041f5e1685f0953b1d67c508850cf2a431b7465357', '09b'),
 '10A': ('d11d92b660082d0b44f2db83a2d6517822fa2c9142762e6dad2c5aa1931d214d', '10a'),
 '11B': ('512a8a533469da64ad7b74d5f12d18c47d0bedadd4680b4fd2ecd7b5fc09d6de', '11b'),
 '11C': ('b1960ff8b37f4d50b206330ba558062d4027fb538d7c327f8f1900ddab1fce19', '11c'),
 '12A': ('ddc174c5906868543875e5a839741883e25661290c1a6543737f684c03031163', '12a'),
 '12B': ('17ebd010349b1b08ba4168e50bed3a7c02861f2d1328dd9b1434bbf1aac868c1', '12b'),
 '12C': ('1827f0d719b50e2457816d58d6c0dac0008ce34e08c56b733bf9607d38265952', '12c'),
}
MAX_TARGET = 2 * 1024 * 1024
MAX_NESTED = 32 * 1024 * 1024
MAX_READ = 128 * 1024 * 1024

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def direct(name):
    n = name.lower()
    return "b01" in n and any(tag in n for _, tag in TARGETS.values())

def relevant(name):
    n = name.lower()
    return any(tag in n for tag in ("b01", "neon", "sbec", "evidence"))

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--windows-home", type=Path, default=Path("/mnt/c/Users/HellF"))
    p.add_argument("--root", action="append", type=Path, default=[])
    p.add_argument("--output", type=Path)
    a = p.parse_args()
    out = a.output or a.windows_home / "Desktop"
    if not out.is_dir():
        p.error("Output directory missing")
    roots = list(dict.fromkeys(r.resolve() for r in
        [a.windows_home / "Downloads", a.windows_home / "Desktop", *a.root] if r.is_dir()))
    by_hash = {v[0]: k for k, v in TARGETS.items()}
    found, payloads, rejected, unsupported, messages, limits = {}, {}, [], [], [], []
    metrics = {"directories": 0, "zip_paths": 0, "zip_headers_opened": 0,
               "nested_reads": 0, "payload_bytes": 0}
    candidates, containers = [], []
    # Each root gets its own independent breadth-first directory budget.
    # Do not enumerate, count, or read unrelated file contents.
    for root in roots:
        deadline = time.monotonic() + 60
        q = deque([root])
        count = 0
        while q and count < 12000 and time.monotonic() < deadline:
            folder = q.popleft()
            count += 1
            metrics["directories"] += 1
            try:
                with os.scandir(folder) as entries:
                    children = []
                    for e in entries:
                        try:
                            if e.is_dir(follow_symlinks=False):
                                if not e.name.startswith(".") and e.name.lower() not in {
                                    "node_modules", "__pycache__", "appdata", ".git", "venv", "windows"}:
                                    children.append(Path(e.path))
                            elif e.is_file(follow_symlinks=False):
                                f = Path(e.path)
                                suffix = f.suffix.lower()
                                if suffix == ".zip":
                                    metrics["zip_paths"] += 1
                                    if direct(f.name):
                                        candidates.append(f)
                                    else:
                                        containers.append(f)
                                elif suffix in {".rar", ".7z"} and relevant(f.name):
                                    unsupported.append(str(f))
                        except OSError:
                            continue
                    q.extend(sorted(children, key=lambda f: (not relevant(f.name), f.name.lower())))
            except OSError:
                continue
        if q:
            limits.append("directory/time limit: " + str(root))
    def admit(raw, origin):
        key = by_hash.get(sha(raw))
        if key is None:
            return False
        if key in found:
            return True
        try:
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                if sum(i.file_size for i in z.infolist()) > MAX_NESTED:
                    raise ValueError("target uncompressed size limit")
                if z.testzip() is not None:
                    raise ValueError("CRC failure")
        except (OSError, RuntimeError, ValueError, zipfile.BadZipFile) as exc:
            rejected.append({"source": origin, "reason": str(exc)})
            return False
        filename = "B01_" + key + "_" + sha(raw)[:16] + ".zip"
        payloads[key] = raw
        found[key] = {"source": origin, "filename": filename, "bytes": len(raw),
                      "sha256": sha(raw), "crc": "PASS"}
        messages.append("FOUND " + key + " " + origin)
        return True
    def reserve(size):
        if size < 0 or metrics["payload_bytes"] + size > MAX_READ:
            if "payload limit" not in limits:
                limits.append("payload limit")
            return False
        metrics["payload_bytes"] += size
        return True
    seen = set()
    def inspect(z, origin, depth):
        metrics["zip_headers_opened"] += 1
        if depth >= 3:
            return
        members = [i for i in z.infolist() if not i.is_dir() and
                   i.filename.lower().endswith(".zip")]
        members.sort(key=lambda i: (not direct(i.filename), not relevant(i.filename), i.file_size))
        for i in members:
            if len(found) == len(TARGETS):
                return
            if not (direct(i.filename) or relevant(i.filename)):
                continue
            if i.file_size > MAX_NESTED or not reserve(i.file_size):
                continue
            try:
                raw = z.read(i)
                metrics["nested_reads"] += 1
                src = origin + "!" + i.filename
                if admit(raw, src):
                    continue
                digest = sha(raw)
                if digest in seen:
                    continue
                seen.add(digest)
                with zipfile.ZipFile(io.BytesIO(raw)) as child:
                    inspect(child, src, depth + 1)
            except (OSError, RuntimeError, ValueError, zipfile.BadZipFile):
                continue
    # Check named originals before any archive-container traversal.
    for f in candidates:
        if len(found) == len(TARGETS):
            break
        try:
            size = f.stat().st_size
            if size <= MAX_TARGET and reserve(size):
                raw = f.read_bytes()
                if not admit(raw, str(f)):
                    rejected.append({"source": str(f), "sha256": sha(raw), "reason": "not expected archive"})
        except OSError:
            continue
    # Relevant archives first, but open only the central directories of other ZIPs.
    # Never read a whole unrelated archive solely to look for nested ZIPs.
    deadline = time.monotonic() + 120
    for f in sorted(set(candidates + containers), key=lambda f:
                    (not relevant(str(f)), not direct(f.name), len(f.parts), str(f).lower())):
        if len(found) == len(TARGETS):
            break
        if metrics["zip_headers_opened"] >= 3000 or time.monotonic() >= deadline:
            limits.append("container/time limit")
            break
        try:
            if relevant(f.name) and f.stat().st_size <= MAX_TARGET and reserve(f.stat().st_size):
                if admit(f.read_bytes(), str(f)):
                    continue
            with zipfile.ZipFile(f) as z:
                inspect(z, str(f), 0)
        except (OSError, RuntimeError, ValueError, zipfile.BadZipFile):
            continue
    missing = [k for k in TARGETS if k not in found]
    manifest = {"purpose": "historical recovery only; no native execution",
                "collector": "v2-targeted", "expected": {k:v[0] for k,v in TARGETS.items()},
                "found": found, "missing": missing, "rejected_candidates": rejected,
                "unsupported_containers": unsupported, "roots": [str(r) for r in roots],
                "metrics": metrics, "limits_reached": limits}
    messages.append("SUMMARY " + str(len(found)) + "/" + str(len(TARGETS)) + " exact originals")
    if limits:
        messages.append("LIMITS: " + "; ".join(limits))
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
    dest = out / ("B01_EVIDENCE_RECOVERY_V2_" + stamp + ".zip")
    with zipfile.ZipFile(dest, "x", zipfile.ZIP_DEFLATED) as z:
        for key, raw in payloads.items():
            z.writestr("originals/" + found[key]["filename"], raw)
        z.writestr("manifest.json", json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
        z.writestr("full.log", "\n".join(messages) + "\n")
    print("\n".join(messages))
    print("RESULT ZIP:", dest)
    return 0 if not missing else 2

if __name__ == "__main__":
    sys.exit(main())

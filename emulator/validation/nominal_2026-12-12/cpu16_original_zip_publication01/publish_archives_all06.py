#!/usr/bin/env python3
"""Archive exact existing CPU16 evidence; no test or firmware execution."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import zipfile

URL = "https://github.com/DDex89/ECU-Test-Bench.git"
BRANCH = "ecu/05-cpu16-emulator"
REF = "refs/heads/" + BRANCH
PREFIX = "validation/nominal_2026-12-12/"
PINS = [
    ("05_CPU16_IARB_UNIFIED_CPU01_20261212_161624_060633.zip", "dd2a0aa7d95d4f1d5d7de6d7ff1b2c6f0f4c35dceee4472e386478844d9b7255", "5c26c010beffb8fcf94c9a0178dad259d93ec99a", "cpu16_iarb_unified_cpu01/owner_161624/original_archive", True),
    ("05_CPU16_IARB_SUPPLEMENT01_20261212_162632_121460954.zip", "cef45fa081a4dc70e660b7bbd3f12f5222a7a45b7bcf23f5e4e5e9b80b34b5b4", "7ae16e8dc7097933a035de79e40cbb476d325467", "cpu16_iarb_supplement01/owner_162632/original_archive", True),
    ("05_CPU16_RESET_CPU_INTEGRATION01_20261212_164724_552582677.zip", "a416865b70427a223eda89bd8e06a20cf11730b18f3697d2a1d37814556dac00", "f34545cccf92d485c39602374293265b33a6c2b4", "cpu16_reset_cpu_integration01/owner_164724/original_archive", True),
    ("05_CPU16_RESET_EPOCHS_20261212_225957_352194987.zip", "4d07a450f6b28fb8311190246dbcba77257adc72407da27e58575dde9274b72a", "0b5ef71175af3afe5343bd9d551ed351c993bc91", "cpu16_reset_epochs01", True),
    ("05_CPU16_TDP_LPSTOP_SEAM01_20261212.zip", "f6fa3c66fafb6d181020c506347857d683765bd40c2af3e0a96f66f93fe76301", "7e71233291af38cb5e1fd7b421d624f7d41978bd", "cpu16_tdp_lpstop_seam01/original_archive", True),
    ("05_CPU16_DOUBLE_BUS_FAULT_CONTRACT01_20261212.zip", "20c79e68c61dae3958593af492890ebc8df29e66bc5c8166dba40232c3c502f4", "6b09a23f08e593666f4ba3f78031d1b4d1fad1ec", "cpu16_double_bus_fault_contract01/original_archive", True),
]
def check(ok, message):
    if not ok:
        raise RuntimeError(message)
def sha(b):
    return hashlib.sha256(b).hexdigest()
def blob(b):
    return hashlib.sha1(f"blob {len(b)}\0".encode() + b).hexdigest()
def validate(p, digest, oid):
    data = p.read_bytes()
    check(sha(data) == digest and blob(data) == oid, f"wrong original bytes: {p}")
    with zipfile.ZipFile(p) as z:
        check(sum(i.file_size for i in z.infolist()) <= 100_000_000, "archive size bound")
        check(z.testzip() is None, "CRC failure")
        names = {}
        for i in z.infolist():
            if i.is_dir():
                continue
            n = i.filename.removeprefix("./")
            check(n not in names, "duplicate archive member")
            names[n] = i
        seen = set()
        for line in z.read(names["SHA256SUMS.txt"]).decode().splitlines():
            h, n = line.split(maxsplit=1)
            n = n.lstrip("*").removeprefix("./")
            check(n not in seen and n in names and sha(z.read(names[n])) == h, "manifest mismatch: " + n)
            seen.add(n)
        check(seen == set(names) - {"SHA256SUMS.txt"}, "incomplete manifest")
    return data, len(seen)
def main():
    temp, desktop, windows = map(Path, sys.argv[1:4])
    report = temp / "report"
    report.mkdir(exist_ok=True)
    staging = temp / "archives"
    staging.mkdir()
    roots = [desktop / "repo", desktop / "Repo", windows / "Downloads", desktop]
    found = {}
    scanned = 0
    for root in roots:
        if not root.is_dir():
            continue
        for directory, dirs, files in os.walk(root, followlinks=False):
            scanned += len(files) + len(dirs)
            check(scanned <= 200000, "search limit")
            dirs[:] = [d for d in dirs if d not in (".git", "node_modules", ".venv") and not (Path(directory)/d).is_symlink()]
            for filename in files:
                for name, digest, oid, dest, required in PINS:
                    if name in found or not re.fullmatch(re.escape(name[:-4]) + r"(?:\s*\(\d+\))?\.zip", filename, re.I):
                        continue
                    p = Path(directory) / filename
                    if p.is_symlink() or p.stat().st_size > 2_000_000 or sha(p.read_bytes()) != digest:
                        print("SKIP non-matching bytes:", p, flush=True)
                        continue
                    b, count = validate(p, digest, oid)
                    target = staging / name
                    target.write_bytes(b)
                    found[name] = {"source": str(p), "bytes": len(b), "sha256": digest, "blob": oid,
                                   "path": PREFIX + dest + "/" + name, "manifest": count}
                    print("ORIGINAL PASS:", name, "manifest", count, "source", p, flush=True)
            if len(found) == len(PINS):
                break
        if len(found) == len(PINS):
            break
    missing = [p[0] for p in PINS if p[0] not in found and p[4]]
    optional = [p[0] for p in PINS if p[0] not in found and not p[4]]
    summary = {"branch": BRANCH, "archives": found, "missingRequired": missing, "missingOptional": optional, "status": "PENDING"}
    def save():
        (report / "publication.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n")
    save()
    check(not missing, "missing exact originals: " + ", ".join(missing))
    local = temp / "git"
    local.mkdir()
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GCM_INTERACTIVE="Never")
    for role in ("AUTHOR", "COMMITTER"):
        for key, default in (("NAME", "ECU evidence publisher"), ("EMAIL", "ecu-evidence-publisher@example.invalid")):
            var = f"GIT_{role}_{key}"
            if not env.get(var, "").strip():
                env[var] = default
    def git(*args, binary=False, limit=180):
        result = subprocess.run(["git", "-C", str(local), *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, timeout=limit)
        if result.stderr:
            print(result.stderr.decode(errors="replace"), end="", flush=True)
        if result.returncode:
            raise RuntimeError(f"git {args[0]} exit {result.returncode}")
        return result.stdout if binary else result.stdout.decode().strip()
    git("init", "-q")
    git("config", "--local", "user.name", env["GIT_AUTHOR_NAME"])
    git("config", "--local", "user.email", env["GIT_AUTHOR_EMAIL"])
    print("LOCAL COMMIT IDENTITY READY", flush=True)
    git("remote", "add", "origin", URL)
    def fetch():
        for attempt in range(5):
            try:
                git("fetch", "--depth=1", "--no-tags", "origin", REF)
                return git("rev-parse", "FETCH_HEAD")
            except (RuntimeError, subprocess.TimeoutExpired) as exc:
                print(f"FETCH attempt {attempt+1}/5: {exc}", flush=True)
                if attempt == 4:
                    raise
                time.sleep(3 * (attempt+1))
    def existing(base, path):
        line = git("ls-tree", base, "--", path)
        return line.split()[2] if line else None
    for attempt in range(3):
        base = fetch()
        print("BASE", base, flush=True)
        git("read-tree", base)
        for name, info in found.items():
            oid = git("hash-object", "-w", str(staging / name))
            check(oid == info["blob"], "local Git identity mismatch")
            old = existing(base, info["path"])
            check(old is None or old == oid, "existing archive differs; refusing overwrite: " + info["path"])
            if old is None:
                git("update-index", "--add", "--cacheinfo", f"100644,{oid},{info['path']}")
            else:
                print("ALREADY PUBLISHED:", info["path"], flush=True)
        tree = git("write-tree")
        if tree == git("rev-parse", base + "^{tree}"):
            commit = base
            break
        commit = git("commit-tree", tree, "-p", base, "-m", "Preserve exact CPU16 original evidence archives [skip ci]")
        try:
            git("push", "origin", commit + ":" + REF)
            break
        except (RuntimeError, subprocess.TimeoutExpired):
            observed = fetch()
            if all(existing(observed, i["path"]) == i["blob"] for i in found.values()):
                commit = observed
                break
            if attempt == 2:
                raise
            print("Push interrupted or branch advanced; rebuilding from current HEAD", flush=True)
            time.sleep(3 * (attempt+1))
    remote = fetch()
    summary.update(commit=commit, remoteHead=remote)
    for name, info in found.items():
        check(existing(remote, info["path"]) == info["blob"], "remote blob mismatch")
        b = git("show", remote + ":" + info["path"], binary=True)
        check(sha(b) == info["sha256"] and blob(b) == info["blob"], "remote byte mismatch")
        info["remoteVerified"] = True
        save()
        print("REMOTE ZIP PASS:", name, flush=True)
    summary["status"] = "PASS"
    save()
    print("VERIFIED", len(found), "ZIPs; optional missing:", optional, flush=True)
if __name__ == "__main__":
    main()

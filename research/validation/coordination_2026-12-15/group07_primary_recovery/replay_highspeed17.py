#!/usr/bin/env python3
"""Replay the exact G07 HIGHSPEED17 test and independently audit its new archive.
Requires Python 3 and Git; authorized repositories only; no changes to ROM or refs.
Usage: python replay_highspeed17.py [output-directory]
"""
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

FIRMWARE = "https://github.com/DDex89/neon-sbec3-firmware.git"
BENCH = "https://github.com/DDex89/ECU-Test-Bench.git"
RUNNER_REV = "f0d447ba66abdbae5683b6759d86defa0dad37d8"
AUDITOR_REV = "9159862a0b50f08830fe57e90c6cebaf9b11f3a0"
RUNNER_PATH = "tools/qualification/run_07_tcc_highspeed17.py"
AUDITOR_PATH = "validation/coordination_2026-12-15/group07_primary_recovery/audit_tcc_highspeed17.py"
RUNNER_SHA = "8d5357c08c0bc2e11efda8ca11904fdf46deb6ed34416d87709218e240cfffce"
AUDITOR_SHA = "8fcfabd3d5768362ba9f09fceb60cb8591e700e20fbcb95c3bf6ee44c4a61b72"

def sha(data):
    return hashlib.sha256(data).hexdigest()

def require(ok, message):
    if not ok:
        raise RuntimeError(message)

def fetch_file(work, repo, rev, path, expected, dest):
    work.mkdir()
    subprocess.run(["git", "init", "-q", str(work)], check=True)
    def git(*args):
        return subprocess.check_output(["git", "-C", str(work), *args], timeout=180)
    git("fetch", "--no-tags", "--depth=1", repo, rev)
    require(git("rev-parse", "FETCH_HEAD").decode().strip() == rev, "wrong revision")
    data = git("show", rev + ":" + path)
    require(sha(data) == expected, "wrong SHA-256: " + path)
    dest.write_bytes(data)

def main():
    require(len(sys.argv) <= 2, "usage: replay_highspeed17.py [output-directory]")
    require(__debug__, "do not use Python -O")
    if len(sys.argv) == 2:
        output = Path(sys.argv[1]).expanduser().resolve()
    else:
        # On Windows use the registered Desktop, including OneDrive redirection.
        if sys.platform == "win32":
            desktop = subprocess.check_output(["powershell", "-NoProfile", "-Command",
                "[Environment]::GetFolderPath('Desktop')"], text=True).strip()
            output = Path(desktop or Path.home() / "Desktop")
        else:
            output = Path.home() / "Desktop"
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="g07_replay17_") as td:
        t = Path(td)
        runner, auditor = t / "runner.py", t / "audit.py"
        fetch_file(t / "firmware", FIRMWARE, RUNNER_REV, RUNNER_PATH, RUNNER_SHA, runner)
        fetch_file(t / "bench", BENCH, AUDITOR_REV, AUDITOR_PATH, AUDITOR_SHA, auditor)
        subprocess.run([sys.executable, str(runner), "--self-test"], check=True)
        # Use the run's dedicated output directory: never select an old archive.
        directory = Path(tempfile.mkdtemp(prefix="G07_HIGHSPEED17_", dir=output))
        log = directory / "replay.log"
        # The original runner's normal mode resolves Desktop and source/ROM itself;
        # prepare exact pinned-local files instead to select the output explicitly.
        pins = t / "pins"
        pins.mkdir()
        import runpy
        ns = runpy.run_path(str(runner), run_name="g07_runner_metadata")
        base, rom_rev = ns["BASE"], ns["ROM_REV"]
        for repo, rev, work in ((FIRMWARE, base, t / "base"), ( "https://github.com/DDex89/recore-sbec3.git", rom_rev, t / "rom")):
            work.mkdir()
            subprocess.run(["git", "init", "-q", str(work)], check=True)
            subprocess.run(["git", "-C", str(work), "fetch", "--no-tags", "--depth=1", repo, rev], check=True, timeout=180)
            require(subprocess.check_output(["git", "-C", str(work), "rev-parse", "FETCH_HEAD"]).decode().strip() == rev, "wrong pinned revision")
        for name, blob in ns["PINS"].items():
            data = subprocess.check_output(["git", "-C", str(t / "base"), "show", base + ":" + name])
            require(ns["blob"](data) == blob, "wrong blob " + name)
            target = pins / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        rom = subprocess.check_output(["git", "-C", str(t / "rom"), "show", rom_rev + ":references/05269854/original/flash.bin"])
        require(len(rom) == 131072 and sha(rom) == ns["ROM_SHA"], "wrong ROM")
        (pins / "05269854.bin").write_bytes(rom)
        with log.open("w", encoding="utf-8") as f:
            native = subprocess.run([sys.executable, "-u", str(runner), "--pinned-local", str(pins), str(directory)], stdout=f, stderr=subprocess.STDOUT)
        archives = list(directory.glob("07_TCC_HIGHSPEED17_*.zip"))
        require(len(archives) == 1, "expected one new archive; see " + str(log))
        archive = archives[0]
        check = subprocess.run([sys.executable, str(auditor), str(archive)], capture_output=True, text=True)
        (directory / "audit.json").write_text(check.stdout, encoding="utf-8")
        (directory / "audit.stderr.log").write_text(check.stderr, encoding="utf-8")
        receipt = dict(archive=archive.name, archive_sha256=sha(archive.read_bytes()), native_exit=native.returncode, audit_exit=check.returncode, runner_sha256=RUNNER_SHA, auditor_sha256=AUDITOR_SHA, scope="offline model, no physical qualification", additive_global_coverage=0)
        (directory / "receipt.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
        print(json.dumps(receipt, indent=2))
        print("Evidence directory:", directory)
        require(native.returncode == 0 and check.returncode == 0, "native or audit failed; evidence preserved")
        require(json.loads(check.stdout)["status"] == "INDEPENDENT_TCC_HIGHSPEED17_PASS", "audit did not pass")
if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Group 03: isolated, synthetic EEPROM completion qualification; no hardware I/O."""
import ast, datetime, hashlib, io, json, os, platform, subprocess, sys, tarfile, traceback, zipfile
from pathlib import Path

TASK = "B01_EEPROM_15C04"
STOCK = "cb6ff4fba7cd0ef164af4123a1836a3b8c8afb11"
PIN = "4a426d6b0c7ed3193f4f6c0f95e2f3a85dce7e2b"
OLD = "B01_EEPROM_15C03_PRODUCER_DEFERRAL_20261212_231826_747443.zip"
OLD_SHA = "1b62f4862227afd819b28c406331da3008df01942be10b4627e50465b7a53932"
PREFIX_SHA = "c94bf2932915906978d130236cf32fedf768da6ee30815c8d3f7c48fafcaf3ea"
OLD_PATH = "docs/evidence/b01-eeprom-producer-intersection-2026-12-12/originals/" + OLD
ROM = {
    "04887050": "4d564f3b3a49b4e3eba838562c7001fe5fa10b82756cf4e57aae0019ed3138ef",
    "04887051": "5bcb410b08030ba24973e72e352bfb7e1b456b28546cecba8d1de40c32aba8ec",
    "05293013AC": "e2cd98527a32d0618d0c3f0bc0b637440d3a10e3447f93a51ae2fff49e539f23",
    "05293014AC": "504d2b0cd16be82dc8590188b55885e74e5107e45736d8d2d40fead4c373b487",
}
FIX = "patches/spark/v2/stock_vss_eeprom_audit.py"
BLOBS = {
    FIX: "ae373c92f19b8847088bc536e84304818f7b747c",
    "tools/cpu16.py": "9da4a5068bda97cd35f7b0f7556c166edeee2085",
    "tools/cpu16frames.py": "2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7",
    "tools/cpu16sim.py": "6d3b53e241085d4f686af59a06cb5a3c05315d37",
}
WIN = Path(os.environ["WIN"])
DESKTOP = Path(os.environ["DESKTOP"])
WORK = Path(os.environ["WORK"])
ROOT = WORK / "snapshot"
ROOTS = list(dict.fromkeys([DESKTOP / "Repo", DESKTOP, WIN / "Downloads"]))
LOG = []
IMAGES = {}
ROWS = [{"rom": pn, "rom_sha256": h, "scenario": mode, "status": "BLOCKED",
         "prefix_status": "NOT_RUN", "prefix_trace": [], "suffix_trace": []}
        for pn, h in ROM.items() for mode in ("before_program", "before_verify")]

def note(s):
    s = str(s)
    LOG.append(s)
    print(s, flush=True)

def sha(b):
    return hashlib.sha256(b).hexdigest()

def blob(b):
    return hashlib.sha1(b"blob " + str(len(b)).encode() + b"\0" + b).hexdigest()

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def git(p, *args, timeout=240):
    r = subprocess.run(["git", "-C", str(p), *args], stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, timeout=timeout)
    if r.returncode:
        raise RuntimeError("git " + args[0] + " exit " + str(r.returncode)
                           + ": " + r.stderr.decode(errors="replace")[-1200:])
    return r.stdout

def repo(name, pin):
    for root in ROOTS:
        for p in (root / name, root):
            if not p.is_dir():
                continue
            try:
                git(p, "cat-file", "-e", pin + "^{commit}", timeout=20)
                note("Local pinned repository: " + name)
                return p
            except Exception:
                pass
    p = WORK / (name + "-git")
    p.mkdir()
    git(p, "init", "-q")
    git(p, "remote", "add", "origin", "https://github.com/DDex89/" + name + ".git")
    for i in range(2):
        try:
            note("Fetching pinned " + name + " attempt " + str(i+1))
            git(p, "fetch", "--no-tags", "--depth=1", "origin", pin)
            git(p, "cat-file", "-e", pin + "^{commit}")
            return p
        except Exception as e:
            note(e)
    raise RuntimeError("Pinned source unavailable: " + name)

def file_candidates():
    seen = set()
    count = 0
    for root in ROOTS:
        if not root.is_dir():
            continue
        for base, dirs, files in os.walk(root, followlinks=False):
            dirs[:] = [d for d in dirs if d not in {".git", ".venv", "node_modules", "__pycache__"}]
            for name in files:
                p = Path(base) / name
                if p in seen:
                    continue
                seen.add(p)
                count += 1
                if count > 30000:
                    return
                if p.suffix.lower() in (".bin", ".rom", ".zip"):
                    yield p

def old_archive():
    for root in ROOTS:
        if root.is_dir():
            for p in root.glob(OLD[:-4] + "*.zip"):
                if sha(p.read_bytes()) == OLD_SHA:
                    return p.read_bytes()
    r = repo("neon-sbec3-firmware", STOCK)
    data = git(r, "show", STOCK + ":" + OLD_PATH)
    need(sha(data) == OLD_SHA, "15C03 archive SHA mismatch")
    return data

def accept_rom(data, label):
    if len(data) != 131072:
        return
    h = sha(data)
    for pn, expected in ROM.items():
        if h == expected and pn not in IMAGES:
            IMAGES[pn] = data
            note("ROM " + pn + " SHA256 PASS: " + label)

def inspect_zip(z, label, depth=0):
    for member in z.infolist()[:5000]:
        if len(IMAGES) == 4:
            return
        if member.file_size == 131072:
            accept_rom(z.read(member), label + "!" + Path(member.filename).name)
        elif depth < 2 and member.filename.lower().endswith(".zip") and member.file_size < 100_000_000:
            try:
                with zipfile.ZipFile(io.BytesIO(z.read(member))) as nz:
                    inspect_zip(nz, label + "!" + Path(member.filename).name, depth+1)
            except (OSError, RuntimeError, zipfile.BadZipFile):
                pass

def inspect(p):
    try:
        if p.stat().st_size == 131072:
            accept_rom(p.read_bytes(), p.name)
        elif p.suffix.lower() == ".zip":
            with zipfile.ZipFile(p) as z:
                inspect_zip(z, p.name)
    except (OSError, RuntimeError, zipfile.BadZipFile):
        pass

def acquire_model():
    p = repo("recore-sbec3", PIN)
    ROOT.mkdir()
    with tarfile.open(fileobj=io.BytesIO(git(p, "archive", PIN)), mode="r:") as t:
        t.extractall(ROOT, filter="data")
    for path, expected in BLOBS.items():
        need(blob((ROOT/path).read_bytes()) == expected, "Model blob mismatch: " + path)
    manifest = []
    for path in sorted(ROOT.rglob("*")):
        if path.is_file() and not path.is_symlink():
            manifest.append(sha(path.read_bytes()) + "  " + path.relative_to(ROOT).as_posix())
    (WORK/"source_manifest.txt").write_text("\n".join(manifest)+"\n", encoding="utf-8")
    note("Pinned model and selected source blobs PASS")

def prefix_functions(data, fixture):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        need(z.testzip() is None, "15C03 archive CRC")
        src = z.read("runner.py")
    need(sha(src) == PREFIX_SHA, "15C03 runner SHA mismatch")
    tree = ast.parse(src)
    funcs = {}
    for name in ("capture", "run_case"):
        hits = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name]
        need(len(hits) == 1, "Ambiguous historical function: " + name)
        funcs[name] = hits[0]
    # Preserve the prior prefix assertions and return its in-memory model.
    # No archived top-level acquisition or execution code is run.
    funcs["run_case"].body.append(ast.Return(value=ast.Name(id="cpu", ctx=ast.Load())))
    mod = ast.fix_missing_locations(ast.Module(body=[funcs["capture"], funcs["run_case"]], type_ignores=[]))
    env = {"f": fixture, "sha": sha, "need": need}
    exec(compile(mod, "verified_15c03_prefix", "exec"), env)
    return env["run_case"]

def observe(cpu, f, stage):
    return {"stage": stage, "device_sha256": sha(bytes(cpu.eeprom)),
            "ring_mirror_sha256": sha(f.read_ring(cpu)),
            "program_count": len(cpu.programs), "report_count": len(cpu.reports),
            "flags": cpu.ram_byte(cpu.layout.flags)}

def complete_offline(cpu, f, trace):
    # Use only the existing nominal offline fixture. No vehicle transport,
    # programming interface, file-backed EEPROM, or firmware modification.
    before = bytes(cpu.eeprom)
    ring = f.read_ring(cpu)
    programs = list(cpu.programs)
    reports = list(cpu.reports)
    need(ring == before[:len(ring)], "Prefix ring coherence")
    trace.append(observe(cpu, f, "admitted"))
    f.checked_call(cpu, cpu.layout.write_service)
    trace.append(observe(cpu, f, "program"))
    need(len(cpu.programs) == len(programs)+1 and cpu.programs[:-1] == programs,
         "Exactly one new modeled program")
    need(f.read_ring(cpu) == ring, "Premature ring publication")
    programmed = bytes(cpu.eeprom)
    need(programmed != before, "No modeled persistence delta")
    need(programmed[len(ring):] == before[len(ring):], "Unrelated modeled device bytes changed")
    f.checked_call(cpu, cpu.layout.write_service)
    trace.append(observe(cpu, f, "verify"))
    need(bytes(cpu.eeprom) == programmed and f.read_ring(cpu) == ring,
         "Verification changed device or published early")
    f.checked_finish(cpu, 0x02)
    trace.append(observe(cpu, f, "mirror_complete"))
    need(f.read_ring(cpu) == programmed[:len(ring)], "Ring mirror mismatch")
    need(bytes(cpu.eeprom) == programmed and len(cpu.programs) == len(programs)+1,
         "Unexpected persistence during publication")
    need(cpu.reports == reports, "Unexpected report")
    # This is a consistency oracle, not an independently derived producer payload oracle.

error = None
try:
    need(not sys.flags.optimize, "Assertions disabled")
    note(TASK + " — offline directed delta only")
    data = old_archive()
    acquire_model()
    sys.path.insert(0, str(ROOT / "patches/spark/v2"))
    import stock_vss_eeprom_audit as f
    run_prefix = prefix_functions(data, f)
    for root in ROOTS:
        for pn in ROM:
            inspect(root/(pn+".bin"))
    for p in file_candidates():
        if len(IMAGES) == 4:
            break
        inspect(p)
    for row in ROWS:
        pn = row["rom"]
        note("START " + pn + " " + row["scenario"])
        if pn not in IMAGES:
            row["error"] = "Exact local ROM not found"
            note("BLOCKED: exact ROM not found")
            continue
        try:
            layout = f.LAYOUTS[f.SIBLINGS.get(pn, pn)]
            cpu = run_prefix(IMAGES[pn], layout, row["scenario"], row["prefix_trace"])
            row["prefix_status"] = "PASS_RECREATED_NO_CREDIT"
        except Exception:
            row["prefix_status"] = "BLOCKED"
            row["error"] = traceback.format_exc()
            note(row["error"])
            continue
        try:
            complete_offline(cpu, f, row["suffix_trace"])
            row["status"] = "CONSISTENCY_PASS"
        except Exception:
            row["status"] = "FAIL"
            row["error"] = traceback.format_exc()
            note(row["error"])
        note(pn + " " + row["scenario"] + " " + row["status"])
except Exception:
    error = traceback.format_exc()
    note(error)
finally:
    summary = {"task": TASK, "stock_pin": STOCK, "model_pin": PIN, "historical_archive_sha256": OLD_SHA,
               "historical_runner_sha256": PREFIX_SHA, "runner_sha256": sha(Path(__file__).read_bytes()),
               "python": sys.version, "platform": platform.platform(), "expected_cases": 8,
               "roms_verified": {pn: sha(data) for pn, data in IMAGES.items()},
               "fixture": "directed synthetic nominal offline model",
               "consistency_pass": sum(r["status"] == "CONSISTENCY_PASS" for r in ROWS),
               "fail": sum(r["status"] == "FAIL" for r in ROWS),
               "blocked": sum(r["status"] == "BLOCKED" for r in ROWS),
               "prefix_recreated": sum(r["prefix_status"] == "PASS_RECREATED_NO_CREDIT" for r in ROWS),
               "new_independent_histories": 0, "accepted_coverage_increment": 0,
               "natural_status": "OPEN", "hil_status": "OPEN", "producer_payload_oracle": "OPEN",
               "error": error}
    summary["status"] = "CONSISTENCY_PASS_PENDING_REVIEW" if summary["consistency_pass"] == 8 else "PARTIAL_OR_BLOCKED"
    note(json.dumps(summary, indent=2))
    (WORK/"summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    (WORK/"cases.json").write_text(json.dumps(ROWS, indent=2), encoding="utf-8")
    (WORK/"full.log").write_text("\n".join(LOG)+"\n", encoding="utf-8")
    files = [Path(__file__)] + [WORK/n for n in ("summary.json","cases.json","full.log","source_manifest.txt") if (WORK/n).is_file()]
    out = DESKTOP/(TASK+"_"+datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")+".zip")
    with zipfile.ZipFile(out, "x", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            z.write(p, p.name)
        z.writestr("SHA256SUMS.txt", "".join(sha(p.read_bytes())+"  "+p.name+"\n" for p in files))
    with zipfile.ZipFile(out) as z:
        need(z.testzip() is None, "Output CRC")
    print("ARCHIVE:", out, flush=True)
    print("SHA256:", sha(out.read_bytes()), flush=True)
sys.exit(0 if summary["consistency_pass"] == 8 else 1)

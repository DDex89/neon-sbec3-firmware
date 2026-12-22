
import sys, json, hashlib
from pathlib import Path
from collections import Counter

root = Path(__file__).resolve().parent
core = root / "core"
sys.path.insert(0, str(core))

def need(ok, message):
    if not ok:
        raise RuntimeError(message)

def fingerprint(p):
    b = p.read_bytes()
    return {
        "bytes": len(b),
        "sha256": hashlib.sha256(b).hexdigest(),
        "gitBlob": hashlib.sha1(
            b"blob %d\0" % len(b) + b
        ).hexdigest()
    }

need(__debug__, "Assertions disabled")

selection = json.loads(
    (root / "selection.json").read_bytes()
)
rows = {r["formId"]: r for r in selection["forms"]}
prior = set(selection["baseline"])

need(len(rows) == 6 and len(prior) == 754, "Domain")
need(not prior.intersection(rows), "Overlap")

from cpu16sim import CPU
from cpu16frames import RawFrameCPU
import cpu16_ccr_transfer_regression as fixture

need(
    fixture.TARGET == {
        k: r["mnemonic"] for k, r in rows.items()
    },
    "Fixture domain"
)

need(RawFrameCPU.step is CPU.step, "Observer assumption")

for module in (
    "cpu16sim", "cpu16frames",
    "cpu16_ccr_transfer_regression"
):
    need(
        Path(sys.modules[module].__file__).resolve().parent == core,
        "Unexpected import location"
    )

counts = Counter()
original = CPU.step

def observe(c, pc):
    result = original(c, pc)
    k = c.ins.key.upper()
    need(k in rows, "Unexpected form")
    counts[k, type(c).__name__] += 1
    return result

CPU.step = observe
try:
    fixture.run(core)
finally:
    CPU.step = original

expected = {
    (k, cls): r["expected"] // 2
    for k, r in rows.items()
    for cls in ("CPU", "RawFrameCPU")
}

need(dict(counts) == expected, "Histogram mismatch")

steps = sum(counts.values())
clt = sum(
    n * rows[k]["clt"]
    for (k, cls), n in counts.items()
)

need((steps, clt) == (74560, 167168), "Totals")

report = {
    "id": "CPU16-NOMINAL-CCRTRANSFER6-NATIVE-20261213",
    "status": "PASS",
    "python": sys.version,
    "firmwareRevision":
        "afa7bdb4043e2b3341a329a5c1bcca48dba3304e",
    "forms": 6,
    "instructionSteps": steps,
    "nominalClt": clt,
    "priorForms": 754,
    "overlap": 0,
    "prospectiveCumulativeForms": 760,
    "observedClt": None,
    "physicalClt": None,
    "newUniqueSemanticCoverage": 0,
    "inputs": {
        str(p.relative_to(root)): fingerprint(p)
        for p in sorted(core.iterdir()) if p.is_file()
    },
    "runner": fingerprint(Path(__file__)),
    "selection": fingerprint(root / "selection.json"),
    "completedByForm": [
        {
            "formId": k,
            "CPU": counts[k, "CPU"],
            "RawFrameCPU": counts[k, "RawFrameCPU"],
            "completed": rows[k]["expected"],
            "nominalClt": rows[k]["expected"] * rows[k]["clt"]
        }
        for k in sorted(rows)
    ],
    "scope": "Synthetic CCR operations; no interrupt recognition or physical timing."
}

(root / "report").mkdir(exist_ok=True)
(root / "report/ccrtransfer6.json").write_text(
    json.dumps(report, indent=2) + "\n"
)

print("CCRTRANSFER6 PASS", steps, clt, flush=True)

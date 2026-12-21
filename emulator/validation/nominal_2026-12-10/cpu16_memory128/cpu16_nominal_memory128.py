"""Replay the 128 outstanding ordinary synthetic load/store forms."""
import argparse
from collections import Counter
import hashlib
import importlib
import json
from pathlib import Path
import platform
import sys


PINS = {
    "cpu16sim.py": "f5c4cfb51094d65720a95ce361888025dac3b65c",
    "cpu16frames.py": "eb61ab99665496de6c06d94efd42b32c1cb49e58",
    "cpu16.py": "9da4a5068bda97cd35f7b0f7556c166edeee2085",
    "cpu16_isa.json": "63f0b9ba88564ec65ea8768e58d8545180a14047",
    "cpu16_memory_regression.py": "dcb7be8b64589e401dcf19a9725eb3d89d525b84",
}
EXTRA = {
    "reference": "5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14",
    "history": "2c4fd09038e22f70fd58418e37c90f563c1611a7",
    "selection": "4a0d94bb777924200eb7eb2664bc6568909e8c0d",
}


def fingerprint(path):
    data = path.read_bytes()
    return {
        "bytes": len(data),
        "gitBlob": hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest(),
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "reference", "history", "selection", "report"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    require(__debug__, "Historical assertions must be enabled")
    inputs = {name: args.source / name for name in PINS}
    inputs.update({name: getattr(args, name) for name in EXTRA})
    identities = {name: fingerprint(path) for name, path in inputs.items()}
    require({name: data["gitBlob"] for name, data in identities.items()}
            == {**PINS, **EXTRA}, "Pinned inputs do not match")
    selected = json.loads(args.selection.read_bytes())
    rows = {row["formId"]: row for row in selected["forms"]}
    prior = set(selected["baseline"])
    require(len(rows) == len(selected["forms"]) == 128, "Selection size")
    require(len(prior) == 454 and not prior.intersection(rows), "Overlap")
    ref = json.loads(args.reference.read_bytes())["forms"]
    isa = json.loads(inputs["cpu16_isa.json"].read_bytes())
    for key, row in rows.items():
        spec, timing = isa[key], ref[key]
        require((row["mnemonic"], row["mode"], row["bytes"]) ==
                (spec["mn"], spec["mode"], spec["size"]), key)
        require(timing["kind"] == "fixed" and timing["fixed_clt"] == row["clt"]
                and (timing["mnemonic"], timing["mode"], timing["bytes"]) ==
                (spec["mn"], spec["mode"], spec["size"]), key)
    history = json.loads(args.history.read_bytes())
    old = next(s for s in history["suites"] if s["suite"] == "cpu16_memory_regression")
    require(old["exit_code"] == 0 and not old["raised_steps"], "Historical outcome")
    expected = {key: old["completed_steps"][key] for key in rows}

    sys.path.insert(0, str(args.source.resolve()))
    fixture = importlib.import_module("cpu16_memory_regression")
    cpu_type = fixture.CPU
    original_step = cpu_type.step
    completed = Counter()

    def observe(cpu, pc):
        result = original_step(cpu, pc)
        opcode = cpu.ins.key
        require(opcode in rows, "Unselected instruction executed")
        completed[opcode] += 1
        return result

    original_isa = fixture.ISA
    fixture.ISA = {key: spec for key, spec in original_isa.items() if key in rows}
    cpu_type.step = observe
    try:
        fixture.main()
    finally:
        cpu_type.step = original_step
        fixture.ISA = original_isa
    require(dict(completed) == expected, "Native/historical histogram mismatch")
    nominal = sum(n * rows[key]["clt"] for key, n in completed.items())
    require(sum(completed.values()) == 53488 and nominal == 301624, "Batch totals")

    report = {
        "id": "CPU16-NOMINAL-MEMORY-128-NATIVE-20261210",
        "status": "PASS",
        "runtime": {"python": platform.python_version(), "platform": platform.platform()},
        "candidate": "aa1984f1721dd60c5e3ed302baf710b3c7124658",
        "inputs": identities,
        "runner": fingerprint(Path(__file__)),
        "forms": 128,
        "instructionSteps": sum(completed.values()),
        "nominalClt": nominal,
        "historicalHistogramMatches": len(rows),
        "priorForms": len(prior),
        "overlap": 0,
        "prospectiveCumulativeForms": len(prior) + len(rows),
        "completedByForm": [
            {"formId": key, "completed": completed[key], "nominalClt": completed[key] * rows[key]["clt"]}
            for key in sorted(rows)
        ],
        "observedClt": None,
        "physicalClt": None,
        "newUniqueSemanticCoverage": 0,
    }
    args.report.mkdir(parents=True, exist_ok=False)
    (args.report / "memory.json").write_bytes((json.dumps(report, indent=2) + "\n").encode())
    print("MEMORY PASS", len(rows), sum(completed.values()), nominal)


if __name__ == "__main__":
    main()

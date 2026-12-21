"""Nominal CLT ledger for bounded synthetic straight-line arithmetic; not cycle measurement."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

PINS = {
    "cpu16sim.py": "f5c4cfb51094d65720a95ce361888025dac3b65c",
    "cpu16frames.py": "eb61ab99665496de6c06d94efd42b32c1cb49e58",
    "cpu16.py": "9da4a5068bda97cd35f7b0f7556c166edeee2085",
    "cpu16_isa.json": "63f0b9ba88564ec65ea8768e58d8545180a14047",
}
REFERENCE = "5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14"

def blob(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()

def require(ok, detail):
    if not ok:
        raise AssertionError(detail)

# Each tuple: synthetic bytes, expected D, independently specified nominal CLT.
PROGRAMS = (
    ("word", (("75 12", 0x1200, 2), ("F5 34", 0x1234, 2),
              ("37 B1 01 02", 0x1336, 4), ("37 B0 00 06", 0x1330, 4),
              ("27 4C", 0x1330, 2)), 14),
    ("byte", (("75 F0", 0xF000, 2), ("76 3C", 0x3000, 2),
              ("74 0F", 0x3F00, 2), ("71 01", 0x4000, 2),
              ("F5 10", 0x4010, 2), ("F1 20", 0x4030, 2),
              ("27 4C", 0x4030, 2)), 14),
)

def main(root, reference):
    for name, expected in PINS.items():
        raw = (root / name).read_bytes()
        actual = blob(raw)
        require(actual == expected, ("input", name, actual))
        print("INPUT", name, actual)
    raw = reference.read_bytes()
    require(blob(raw) == REFERENCE, "reference blob mismatch")
    print("REFERENCE", REFERENCE)
    print("RUNNER", blob(Path(__file__).read_bytes()))
    forms = json.loads(raw)["forms"]
    sys.path.insert(0, str(root.resolve()))
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU

    summaries = []
    seen = set()
    for cls in (CPU, RawFrameCPU):
        for label, program, expected_total in PROGRAMS:
            image = b"".join(bytes.fromhex(code) for code, _, _ in program)
            cpu = cls(image)
            address = 0
            nominal = 0
            expected_prefix = 0
            for index, (code, expected_d, expected_clt) in enumerate(program, 1):
                raw = bytes.fromhex(code)
                cpu.step(address)
                ins = cpu.ins
                row = forms[ins.key]
                ctx = (cls.__name__, label, index)
                require(ins.raw == raw and ins.size == len(raw), (ctx, "instruction"))
                require(ins.mn == row["mnemonic"] and ins.mode == row["mode"]
                        and ins.size == row["bytes"], (ctx, "identity"))
                require(row["kind"] == "fixed" and row["fixed_clt"] == expected_clt,
                        (ctx, "nominal reference"))
                nominal += row["fixed_clt"]
                expected_prefix += expected_clt
                address += len(raw)
                require(nominal == expected_prefix, (ctx, "nominal prefix"))
                require(cpu.d == expected_d and cpu.steps == index
                        and cpu.pc == address and cpu.pk == 0, (ctx, "ordinary state"))
                seen.add(ins.key)
            require(nominal == expected_total, (label, "nominal total"))
            summaries.append({"mode": cls.__name__, "program": label,
                              "instructions": len(program), "nominalClt": nominal,
                              "observedClt": None})
    print(json.dumps({"status": "PASS", "programRuns": len(summaries),
                      "instructionSteps": sum(x["instructions"] for x in summaries),
                      "forms": len(seen), "results": summaries,
                      "scope": "nominal reference ledger over ordinary synthetic arithmetic; no measured cycles"},
                     sort_keys=True))

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", required=True, type=Path)
    p.add_argument("--reference", required=True, type=Path)
    a = p.parse_args()
    main(a.source, a.reference)

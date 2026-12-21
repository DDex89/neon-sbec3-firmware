"""Fixed ordinary register-only nominal trace regression. Not a clock measurement."""
import argparse
import hashlib
import json
import sys
from pathlib import Path
import cpu16_nominal_completion as completion

PINS = {
    "cpu16sim.py": "f5c4cfb51094d65720a95ce361888025dac3b65c",
    "cpu16frames.py": "eb61ab99665496de6c06d94efd42b32c1cb49e58",
    "cpu16.py": "9da4a5068bda97cd35f7b0f7556c166edeee2085",
    "cpu16_isa.json": "63f0b9ba88564ec65ea8768e58d8545180a14047",
}
REFERENCE = "5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14"
CASES = (
    ("3700", "COMA"),
    ("3702", "NEGA"),
    ("3704", "ASLA"),
    ("3705", "CLRA"),
    ("3706", "TSTA"),
    ("370C", "ROLA"),
    ("370D", "ASRA"),
    ("370E", "RORA"),
    ("370F", "LSRA"),
    ("3710", "COMB"),
    ("3712", "NEGB"),
    ("3714", "ASLB"),
    ("3715", "CLRB"),
    ("3716", "TSTB"),
    ("371C", "ROLB"),
    ("371D", "ASRB"),
    ("371E", "RORB"),
    ("371F", "LSRB"),
    ("27F0", "COMD"),
    ("27F2", "NEGD"),
    ("27F4", "ASLD"),
    ("27F5", "CLRD"),
    ("27F6", "TSTD"),
    ("27FC", "ROLD"),
    ("27FD", "ASRD"),
    ("27FE", "RORD"),
    ("27FF", "LSRD"),
    ("2770", "COME"),
    ("2772", "NEGE"),
    ("2774", "ASLE"),
    ("2775", "CLRE"),
    ("2776", "TSTE"),
    ("277C", "ROLE"),
    ("277D", "ASRE"),
    ("277E", "RORE"),
    ("277F", "LSRE"),
    ("3701", "DECA"),
    ("3703", "INCA"),
    ("3711", "DECB"),
    ("3713", "INCB"),
    ("3717", "TAB"),
    ("3707", "TBA"),
    ("277B", "TDE"),
    ("27FB", "TED"),
    ("371A", "XGAB"),
    ("277A", "XGDE"),
    ("370A", "SBA"),
    ("370B", "ABA"),
    ("371B", "CBA"),
)
SEEDS = ((0x1234, 0x2345, 0), (0x9234, 0xA345, 1),
         (0, 0, 0), (0xFFFF, 0x8000, 1))

def blob(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()

def expected(mn, d, e, c):
    a, b = d >> 8, d & 255
    if mn == "TAB":
        return (a * 257, e)
    if mn == "TBA":
        return (b * 257, e)
    if mn == "TDE":
        return (d, d)
    if mn == "TED":
        return (e, e)
    if mn == "XGAB":
        return ((b << 8) | a, e)
    if mn == "XGDE":
        return (e, d)
    if mn in ("SBA", "ABA", "CBA"):
        v = a if mn == "CBA" else (a - b if mn == "SBA" else a + b) & 255
        return ((v << 8) | b, e)
    reg, op = mn[-1], mn[:-1]
    bits = 8 if reg in "AB" else 16
    mask = (1 << bits) - 1
    x = {"A": a, "B": b, "D": d, "E": e}[reg]
    values = {"COM": mask ^ x, "NEG": -x, "ASL": x * 2,
              "CLR": 0, "TST": x, "ROL": x * 2 + c,
              "ASR": (x >> 1) | (x & (1 << (bits - 1))),
              "ROR": (x >> 1) | (c << (bits - 1)), "LSR": x >> 1,
              "DEC": x - 1, "INC": x + 1}
    v = values[op] & mask
    return {"A": ((v << 8) | b, e), "B": ((a << 8) | v, e),
            "D": (v, e), "E": (d, v)}[reg]

def main(root, reference):
    for name, pin in PINS.items():
        if blob((root / name).read_bytes()) != pin:
            raise AssertionError(("source identity", name))
    raw = reference.read_bytes()
    if blob(raw) != REFERENCE:
        raise AssertionError("reference identity")
    forms = json.loads(raw)["forms"]
    collector_blob = blob(Path(completion.__file__).read_bytes())
    if collector_blob != "6026464906b99af6c99742e3bafe23f0bf87aa55":
        raise AssertionError("collector identity")
    collector = completion.CompletionCollector(forms)
    sys.path.insert(0, str(root.resolve()))
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    checks = 0
    def eq(a, b, context):
        nonlocal checks
        if a != b:
            raise AssertionError((context, a, b))
        checks += 1
    eq(len(CASES), 49, "forms")
    eq(len({k for k, _ in CASES}), 49, "unique")
    results = []
    for cls in (CPU, RawFrameCPU):
        subtotal = steps = 0
        for key, mn in CASES:
            code = bytes.fromhex(key)
            row = forms[key]
            for d, e, c in SEEDS:
                ctx = (cls.__name__, mn, d, e, c)
                cpu = cls(code)
                cpu.d, cpu.e, cpu.c = d, e, c
                cpu.step(0)
                ins = cpu.ins
                eq(ins.key, key, ctx)
                eq(ins.raw, code, ctx)
                eq((ins.mn, ins.mode, ins.size), (mn, "INH", 2), ctx)
                eq((row["mnemonic"], row["mode"], row["bytes"]), (mn, "INH", 2), ctx)
                eq((row["kind"], row["fixed_clt"]), ("fixed", 2), ctx)
                eq((cpu.d, cpu.e), expected(mn, d, e, c), ctx)
                eq((cpu.steps, cpu.pc, cpu.pk), (1, 2, 0), ctx)
                eq(len(cpu.writes), 0, ctx)
                collector.record(key, row["fixed_clt"])
                subtotal += row["fixed_clt"]
                steps += 1
        eq(steps, 196, cls.__name__)
        eq(subtotal, 392, cls.__name__)
        results.append({"mode": cls.__name__, "instructionSteps": steps,
                        "nominalClt": subtotal, "observedClt": None})
    completed_by_form = collector.finish(
        sum(x["instructionSteps"] for x in results),
        sum(x["nominalClt"] for x in results))
    print(json.dumps({"status": "PASS", "runnerBlob": blob(Path(__file__).read_bytes()),
                      "collectorBlob": collector_blob, "completedByForm": completed_by_form,
                      "referenceBlob": REFERENCE, "assertions": checks, "forms": 49,
                      "instructionSteps": 392, "nominalClt": 784,
                      "observedClt": None, "physicalClt": None, "newUniqueSemanticCoverage": 0,
                      "results": results}, sort_keys=True))

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", required=True, type=Path)
    p.add_argument("--reference", required=True, type=Path)
    args = p.parse_args()
    main(args.source, args.reference)

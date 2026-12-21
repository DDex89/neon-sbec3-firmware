"""Ordinary immediate nominal CLT integration, not a cycle measurement."""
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
# Independent register expectations: D=1234, E=2345, C=0,
# immediate 03 (byte encoding) or 0103 (word encoding).
CASES = (
    ("3730", "SUBE", 0x1234, 0x2242),
    ("3731", "ADDE", 0x1234, 0x2448),
    ("3732", "SBCE", 0x1234, 0x2242),
    ("3733", "ADCE", 0x1234, 0x2448),
    ("3734", "EORE", 0x1234, 0x2246),
    ("3735", "LDE", 0x1234, 0x0103),
    ("3736", "ANDE", 0x1234, 0x0101),
    ("3737", "ORE", 0x1234, 0x2347),
    ("3738", "CPE", 0x1234, 0x2345),
    ("37B2", "SBCD", 0x1131, 0x2345),
    ("37B3", "ADCD", 0x1337, 0x2345),
    ("37B4", "EORD", 0x1337, 0x2345),
    ("37B5", "LDD", 0x0103, 0x2345),
    ("37B6", "ANDD", 0x0000, 0x2345),
    ("37B7", "ORD", 0x1337, 0x2345),
    ("37B8", "CPD", 0x1234, 0x2345),
    ("70", "SUBA", 0x0F34, 0x2345),
    ("72", "SBCA", 0x0F34, 0x2345),
    ("73", "ADCA", 0x1534, 0x2345),
    ("77", "ORAA", 0x1334, 0x2345),
    ("78", "CMPA", 0x1234, 0x2345),
    ("79", "BITA", 0x1234, 0x2345),
    ("7C", "ADDE", 0x1234, 0x2348),
    ("F0", "SUBB", 0x1231, 0x2345),
    ("F2", "SBCB", 0x1231, 0x2345),
    ("F3", "ADCB", 0x1237, 0x2345),
    ("F4", "EORB", 0x1237, 0x2345),
    ("F6", "ANDB", 0x1200, 0x2345),
    ("F7", "ORAB", 0x1237, 0x2345),
    ("F8", "CMPB", 0x1234, 0x2345),
    ("F9", "BITB", 0x1234, 0x2345),
    ("FC", "ADDD", 0x1237, 0x2345),
)

def blob(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()

def main(root, reference):
    for name, expected in PINS.items():
        actual = blob((root / name).read_bytes())
        if actual != expected:
            raise AssertionError((name, actual, expected))
    raw = reference.read_bytes()
    if blob(raw) != REFERENCE:
        raise AssertionError("reference blob mismatch")
    forms = json.loads(raw)["forms"]
    sys.path.insert(0, str(root.resolve()))
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    checks = 0
    def eq(a, b, context):
        nonlocal checks
        if a != b:
            raise AssertionError((context, a, b))
        checks += 1
    eq(len(CASES), 32, "fixture count")
    eq(len({k for k, *_ in CASES}), 32, "fixture uniqueness")
    results = []
    for cls in (CPU, RawFrameCPU):
        subtotal = 0
        for key, mnemonic, expected_d, expected_e in CASES:
            wide = len(key) == 4
            code = bytes.fromhex(key + ("0103" if wide else "03"))
            nominal = 4 if wide else 2
            cpu = cls(code)
            cpu.d, cpu.e, cpu.c = 0x1234, 0x2345, 0
            cpu.step(0)
            ins = cpu.ins
            row = forms[key]
            ctx = (cls.__name__, key)
            eq(ins.key, key, (ctx, "key"))
            eq(ins.raw, code, (ctx, "raw"))
            eq(ins.mn, mnemonic, (ctx, "mnemonic"))
            eq(ins.mode, "IMM16" if wide else "IMM8", (ctx, "mode"))
            eq(ins.size, len(code), (ctx, "size"))
            eq((row["mnemonic"], row["mode"], row["bytes"]),
               (ins.mn, ins.mode, ins.size), (ctx, "reference identity"))
            eq((row["kind"], row["fixed_clt"]), ("fixed", nominal), (ctx, "reference nominal"))
            eq((cpu.d, cpu.e), (expected_d, expected_e), (ctx, "registers"))
            eq((cpu.steps, cpu.pc, cpu.pk), (1, len(code), 0), (ctx, "step"))
            eq(len(cpu.writes), 0, (ctx, "no writes"))
            subtotal += row["fixed_clt"]
        eq(subtotal, 96, (cls.__name__, "subtotal"))
        results.append({"mode": cls.__name__, "instructionSteps": len(CASES),
                        "nominalClt": subtotal, "observedClt": None})
    print(json.dumps({"status": "PASS", "runnerBlob": blob(Path(__file__).read_bytes()),
                      "referenceBlob": REFERENCE, "assertions": checks, "forms": 32,
                      "instructionSteps": 64, "nominalClt": 192, "observedClt": None,
                      "newUniqueSemanticCoverage": 0, "results": results}, sort_keys=True))

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", required=True, type=Path)
    p.add_argument("--reference", required=True, type=Path)
    args = p.parse_args()
    main(args.source, args.reference)

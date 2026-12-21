"""Selected modeled CCR checks for three ordinary synthetic subroutine calls."""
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

def blob(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()

def require(ok, detail):
    if not ok:
        raise AssertionError(detail)

def run(root):
    for name, expected in PINS.items():
        data = (root / name).read_bytes()
        raw = blob(data)
        lf = blob(data.replace(b"\r\n", b"\n"))
        require(raw == expected or lf == expected, ("input mismatch", name, raw))
        print("INPUT", name, expected, "RAW", raw)
    data = Path(__file__).read_bytes()
    print("RUNNER RAW", blob(data), "LF", blob(data.replace(b"\r\n", b"\n")))
    sys.path.insert(0, str(root.resolve()))
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU

    # Fixed, bounded synthetic program; ordinary call followed by ordinary return.
    entry = 0x2000
    stack = 0x64040
    cases = {
        "BSR": (bytes.fromhex("36 10"), 0x2016),
        "LBSR": (bytes.fromhex("27 F9 00 10"), 0x2016),
        "JSR_EXT20": (bytes.fromhex("FA 00 20 40"), 0x2040),
    }
    registers = ("d", "e", "ix", "iy", "iz", "ek", "xk", "yk", "zk")
    counts = {}
    returns = 0
    for name, (code, target) in cases.items():
        count = 0
        for cls in (CPU, RawFrameCPU):
            cpu = cls(b"")
            cpu.mem[entry:entry + len(code)] = code
            cpu.mem[target:target + 2] = bytes.fromhex("27 F7")
            for upper in range(4096):
                cpu.reset_regs()
                cpu.d, cpu.e = 0xA55A, 0x5AA5
                cpu.ix, cpu.iy, cpu.iz = 0x1111, 0x2222, 0x3333
                cpu.ek, cpu.xk, cpu.yk, cpu.zk = 1, 2, 3, 4
                cpu.sk, cpu.sp = stack >> 16, stack & 0xffff
                flags = upper << 4
                cpu.set_ccr(flags)
                cpu.pc = entry
                before = tuple(getattr(cpu, reg) for reg in registers)
                cpu.reads.clear()
                cpu.writes.clear()
                ctx = (name, cls.__name__, upper)
                require(cpu.ccr() == flags, (ctx, "initial CCR"))
                cpu.step(entry)
                require((cpu.pk << 16 | cpu.pc) == target, (ctx, "call PC"))
                require(cpu.ccr() == flags, (ctx, "call CCR"))
                require(tuple(getattr(cpu, reg) for reg in registers) == before,
                        (ctx, "call registers"))
                require((cpu.sk << 16 | cpu.sp) == stack - 4, (ctx, "call SP"))
                cpu.step(target)
                require((cpu.pk << 16 | cpu.pc) == entry + len(code), (ctx, "return PC"))
                require(cpu.ccr() == flags, (ctx, "return CCR"))
                require((cpu.sk << 16 | cpu.sp) == stack, (ctx, "return SP"))
                require(tuple(getattr(cpu, reg) for reg in registers) == before,
                        (ctx, "return registers"))
                count += 1
                returns += 1
        counts[name] = count
        print(name, count, "PASS")
    require(sum(counts.values()) == 24576 and returns == 24576, "incomplete run")
    print(json.dumps({"status": "PASS", "forms": 3,
                      "primary_steps": sum(counts.values()),
                      "supporting_rts_steps": returns, "per_form": counts,
                      "scope": "ordinary in-bank synthetic call and return; shared interpreter"},
                     sort_keys=True))

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, default=Path.cwd())
    run(p.parse_args().source)

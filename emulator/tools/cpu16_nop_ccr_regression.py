"""Ordinary synthetic CPU16 NOP preservation; no ROM, devices or timing."""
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
REGS = ("a", "b", "e", "am", "hr", "ir", "xmsk", "ymsk", "sl",
        "ix", "iy", "iz", "sp", "xk", "yk", "zk", "ek", "sk")

def blob(path):
    data = path.read_bytes()
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()

def require(condition, detail):
    if not condition:
        raise AssertionError(detail)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path.cwd())
    source = parser.parse_args().source.resolve()
    for name, expected in PINS.items():
        actual = blob(source / name)
        print(f"INPUT {name} {actual}")
        require(actual == expected, f"input mismatch: {name}")
    print(f"INPUT {Path(__file__).name} {blob(Path(__file__))}")
    sys.path.insert(0, str(source))
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU

    counts = {}
    code = bytes.fromhex("274C")
    for cls in (CPU, RawFrameCPU):
        cpu = cls(b"")
        count = 0
        for upper in range(4096):
            bank = upper % 16
            entry = bank * 65536 + 0x2400
            cpu.reset_regs()
            cpu.a, cpu.b, cpu.e = 0xA5, 0x5A, 0x8123
            cpu.am, cpu.hr, cpu.ir = 0x123456789, 0x1357, 0x2468
            cpu.xmsk, cpu.ymsk, cpu.sl = 0x33, 0x44, 1
            cpu.ix, cpu.iy, cpu.iz = 0x1234, 0x2345, 0x3456
            cpu.xk, cpu.yk, cpu.zk, cpu.ek, cpu.sk = 3, 5, 7, 9, 11
            cpu.sp = 0x8000
            cpu.mem[entry:entry + 2] = code
            flags = (upper << 4) | bank
            cpu.set_ccr(flags)
            cpu.pc = entry & 0xFFFF
            cpu.reads.clear()
            cpu.writes.clear()
            before = tuple(getattr(cpu, name) for name in REGS)
            require(cpu.ccr() == flags, ("setup", cls.__name__, upper))
            cpu.step(entry)
            require(cpu.ccr() == flags, ("CCR", cls.__name__, upper))
            require(tuple(getattr(cpu, name) for name in REGS) == before,
                    ("registers", cls.__name__, upper))
            require((cpu.pk << 16 | cpu.pc) == entry + 2,
                    ("PC", cls.__name__, upper))
            require(not cpu.reads and not cpu.writes,
                    ("data accesses", cls.__name__, upper))
            require(bytes(cpu.mem[entry:entry + 2]) == code,
                    ("instruction bytes", cls.__name__, upper))
            count += 1
        counts[cls.__name__] = count
        print(f"{cls.__name__} NOP {count} PASS")
    require(sum(counts.values()) == 8192, "incomplete run")
    print(json.dumps({"status": "PASS", "forms": 1, "steps": 8192,
                      "per_mode": counts, "scope": "ordinary NOP, selected modeled CCR; shared interpreter"}, sort_keys=True))

if __name__ == "__main__":
    main()

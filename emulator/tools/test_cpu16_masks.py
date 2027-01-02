"""CPU16RM mask regressions. Run from the repository root."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from cpu16 import decode, opcode_entries
from cpu16sim import CPU
from cpu16frames import RawFrameCPU
from cpu16_timing import Timing


def check(cls):
    timing = Timing()
    for op in (8, 9):
        for mask in (0, 1, 0x8000, 0x55aa, 0xffff):
            code = bytes([0x27, op, 0, 0x20]) + mask.to_bytes(2, "big")
            assert decode(code[:-1], 0) is None
            cpu = cls(code)
            cpu.ix, cpu.xk = 0x8000, 15
            cpu.mem[0xf8020:0xf8022] = b"\xaa\x55"
            cpu.step(0)
            expected = 0xaa55 & ~mask if op == 8 else 0xaa55 | mask
            assert cpu.pc == 6 and cpu.rw(0xf8020) == expected
            assert cpu.writes == {0xf8020, 0xf8021}
            assert timing.base(cpu.ins) == 10
    for op in (0x34, 0x35):
        for mask in range(256):
            cpu = cls(bytes([op, mask]))
            cpu.sp = 0x8600
            cpu.step(0)
            delta = 2 * (mask & 127).bit_count()
            assert cpu.sp == 0x8600 + (delta if op == 0x35 else -delta)
            assert timing.base(cpu.ins) == (6 if op == 0x35 else 4) + delta
    # Writable synthetic memory. Only tests dispatch, not instruction semantics.
    missing = []
    for key, entry in opcode_entries().items():
        cpu = cls(b"")
        cpu.mem[:entry["size"]] = bytes.fromhex(key).ljust(entry["size"], b"\0")
        cpu.ix = 2
        assert decode(cpu.mem, 0).key == key
        try:
            cpu.step(0)
        except NotImplementedError:
            missing.append(key)
    print(cls.__name__, "unsupported:", *missing)
    assert len(missing) <= (31 if cls is CPU else 30)


if __name__ == "__main__":
    for model in (CPU, RawFrameCPU):
        check(model)

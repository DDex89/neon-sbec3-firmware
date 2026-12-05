#!/usr/bin/env python3
"""Synthetic CPU16 transfer/exchange checks against AN1283 Table 9, pp. 50-51."""
from itertools import product
from cpu16 import decode
from cpu16sim import CPU
from cpu16frames import RawFrameCPU

# Explicit encodings transcribed from the manufacturer's instruction table.
FORMS = (
    ('TAB', '3717', 'a', 'b', 8, False),
    ('TBA', '3707', 'b', 'a', 8, False),
    ('TDE', '277b', 'd', 'e', 16, False),
    ('TED', '27fb', 'e', 'd', 16, False),
    ('XGAB', '371a', 'a', 'b', 8, True),
    ('XGDE', '277a', 'd', 'e', 16, True),
    ('XGDX', '37cc', 'd', 'ix', 16, True),
    ('XGDY', '37dc', 'd', 'iy', 16, True),
    ('XGDZ', '37ec', 'd', 'iz', 16, True),
    ('XGEX', '374c', 'e', 'ix', 16, True),
    ('XGEY', '375c', 'e', 'iy', 16, True),
    ('XGEZ', '376c', 'e', 'iz', 16, True),
)
VALUES = {
    8: (0, 1, 2, 15, 16, 31, 63, 64, 126, 127, 128, 129, 192, 240, 254, 255),
    16: (0, 1, 2, 15, 16, 127, 255, 256, 32766, 32767, 32768, 32769, 49152, 65280, 65534, 65535),
}


def main():
    total = 0
    for name, hexcode, src, dst, bits, exchange in FORMS:
        code = bytes.fromhex(hexcode)
        ins = decode(code, 0)
        assert (ins.mn, ins.size, ins.mode) == (name, 2, 'INH')
        regs = ('a', 'b', 'e', 'ix', 'iy', 'iz') if bits == 8 else ('d', 'e', 'ix', 'iy', 'iz')
        count = 0
        for cls in (CPU, RawFrameCPU):
            cpu = cls(code)
            for a, b, flags in product(VALUES[bits], VALUES[bits], range(32)):
                cpu.reset_regs()
                cpu.d, cpu.e = 0x1357, 0x2468
                cpu.ix, cpu.iy, cpu.iz = 0x1234, 0x4321, 0x8000
                cpu.ek, cpu.xk, cpu.yk, cpu.zk = 1, 2, 3, 15
                setattr(cpu, src, a)
                setattr(cpu, dst, b)
                cpu.h, cpu.n, cpu.z, cpu.v, cpu.c = ((flags >> i) & 1 for i in (4, 3, 2, 1, 0))
                before = {r: getattr(cpu, r) for r in regs}
                want = dict(before)
                want[dst] = a
                if exchange:
                    want[src] = b
                ccr = cpu.ccr()
                if not exchange:
                    ccr = (ccr & ~0xe00) | ((a >> (bits - 1)) << 11) | (int(a == 0) << 10)
                k, sp, sk = cpu.k(), cpu.sp, cpu.sk
                cpu.reads.clear(); cpu.writes.clear()
                cpu.step(0)
                assert {r: getattr(cpu, r) for r in regs} == want, (name, a, b, flags)
                assert cpu.ccr() == ccr, (name, a, b, flags, cpu.ccr(), ccr)
                assert (cpu.k(), cpu.sp, cpu.sk, cpu.pk, cpu.pc) == (k, sp, sk, 0, 2)
                assert not cpu.reads and not cpu.writes
                count += 1
        print(name, count, 'PASS', flush=True)
        total += count
    print('TOTAL', total, 'executions', len(FORMS), 'forms PASS')


if __name__ == '__main__':
    main()

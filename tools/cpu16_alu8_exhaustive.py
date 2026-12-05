#!/usr/bin/env python3
"""Exhaustive synthetic byte ALU regression; no ROM, hardware or peripherals."""
from cpu16_alu_regression import ISA, CPU, RawFrameCPU, expected


def main():
    counts = {}
    for reg in ('a', 'b'):
        for op in ('ADD', 'ADC', 'SUB', 'SBC', 'CMP', 'AND', 'OR', 'EOR', 'BIT'):
            # Existing ALU regression exhausts ADDA and SUBA already.
            if reg == 'a' and op in ('ADD', 'SUB'):
                continue
            mn = 'ORA' + reg.upper() if op == 'OR' else op + reg.upper()
            codes = [k for k, s in ISA.items() if s['mn'] == mn and s['mode'] == 'IMM8']
            assert len(codes) == 1, mn
            code = bytes.fromhex(codes[0])
            other = 'b' if reg == 'a' else 'a'
            count = 0
            for cls in (CPU, RawFrameCPU):
                cpu = cls(code + b'\x00')
                for y in range(256):
                    cpu.mem[len(code)] = y
                    for x in range(256):
                        for c in (0, 1):
                            setattr(cpu, reg, x)
                            setattr(cpu, other, 0xA5)
                            cpu.c = c
                            cpu.n = cpu.z = cpu.v = 1
                            cpu.step(0)
                            got = (getattr(cpu, reg), cpu.n, cpu.z, cpu.v, cpu.c)
                            assert got == expected(op, x, y, 8, c), (cls.__name__, mn, x, y, c, got)
                            assert getattr(cpu, other) == 0xA5
                            assert cpu.pc == len(code) + 1 and not cpu.reads and not cpu.writes
                            count += 1
            counts[mn] = count
            print(mn, count, 'PASS', flush=True)
    print('TOTAL', sum(counts.values()), 'executions', len(counts), 'mnemonics PASS')


if __name__ == '__main__':
    main()

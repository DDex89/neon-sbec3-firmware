#!/usr/bin/env python3
"""Observe nominal signed-output interpolation on valid synthetic tables only.
The annotated signed format is a hypothesis; mismatch is reported, not patched.
No production calibration data or ECU I/O.
"""
import argparse
from bisect import bisect_right
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from stock_05269854_lookup_nominal import (
    CPU, RawFrameCPU, ENTRY, END, TABLE, EXCERPT_SHA, fixtures, expected,
)


def signed(v):
    return v if v < 128 else v - 256


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('excerpt', type=Path)
    args = parser.parse_args()
    fragment = args.excerpt.read_bytes()
    assert len(fragment) == END - ENTRY
    assert sha256(fragment).hexdigest() == EXCERPT_SHA
    results = {}
    for cls in (CPU, RawFrameCPU):
        counts = Counter()
        for xs, unsigned_values in fixtures():
            ys = [y - 128 for y in unsigned_values]
            table = bytes([len(xs), 0x20] + [v for x, y in zip(xs, ys) for v in (x, y & 255)])
            image = bytearray(END)
            image[ENTRY:END] = fragment
            image[TABLE:TABLE + len(table)] = table
            cpu = cls(image, 0x800)
            for x in range(256):
                cpu.reset_regs()
                cpu.a, cpu.ix, cpu.e, cpu.iy = x, TABLE, 0x1357, 0x2468
                before = (cpu.e, cpu.iy, cpu.iz, cpu.k(), cpu.sp, cpu.sk)
                steps = cpu.call(ENTRY, max_steps=500)
                want = expected(x, xs, ys)
                actual = signed(cpu.a)
                category = 'knots' if x in xs else 'interior' if xs[0] < x < xs[-1] else 'clamped'
                counts['calls'] += 1
                counts['instructions'] += steps
                counts[category] += 1
                counts[category + '_mismatch'] += int(actual != want)
                counts['signed_mismatch'] += int(actual != want)
                counts['unsigned_reference_match'] += int(cpu.a == expected(x, xs, [y & 255 for y in ys]))
                counts['max_abs_delta'] = max(counts['max_abs_delta'], abs(actual - want))
                counts['register_mismatch'] += int((cpu.e, cpu.iy, cpu.iz, cpu.k(), cpu.sp, cpu.sk) != before)
                counts['fixture_change'] += int(bytes(cpu.mem[TABLE:TABLE + len(table)]) != table or bytes(cpu.mem[ENTRY:END]) != fragment)
                if category == 'interior':
                    j = bisect_right(xs, x) - 1
                    pair = 'cross_sign' if (ys[j] < 0) != (ys[j+1] < 0) else 'same_sign'
                    counts[pair] += 1
                    counts[pair + '_mismatch'] += int(actual != want)
        results[cls.__name__] = dict(counts)
    print(json.dumps({'fragment_sha256': EXCERPT_SHA, 'results': results,
                      'qualification': 'OPEN' if any(r['signed_mismatch'] or r['register_mismatch'] or r['fixture_change'] for r in results.values()) else 'PASS'}, indent=2))
    return int(any(r['signed_mismatch'] or r['register_mismatch'] or r['fixture_change'] for r in results.values()))


if __name__ == '__main__':
    raise SystemExit(main())

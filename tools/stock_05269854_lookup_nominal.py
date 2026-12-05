#!/usr/bin/env python3
"""Isolated nominal unsigned interpolation on synthetic, strictly ordered tables.
No production calibration data, no ECU I/O, no malformed tables.
Input is a locally supplied original image or verified routine excerpt.
"""
import argparse
from bisect import bisect_right
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import random
from cpu16sim import CPU
from cpu16frames import RawFrameCPU

ENTRY = 0xe400
END = 0xe510
ROM_SHA = 'aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38'
EXCERPT_SHA = 'ffed57c7c833dcc2f7460d89ed9614486e42effbcc93b0710f1cab2a5273c0c0'
TABLE = 0x4000


def fixtures():
    rng = random.Random(562026)
    for n in (1, 2, 3, 4, 5, 8, 16, 32):
        xs = sorted(rng.sample(range(256), n))
        for ys in ([127] * n, sorted(rng.randrange(256) for _ in range(n)),
                   sorted((rng.randrange(256) for _ in range(n)), reverse=True),
                   [255 * (i % 2) for i in range(n)]):
            yield xs, ys


def expected(x, xs, ys):
    j = bisect_right(xs, x) - 1
    if j < 0:
        return ys[0]
    if j >= len(xs) - 1:
        return ys[-1]
    span = xs[j + 1] - xs[j]
    delta = ys[j + 1] - ys[j]
    q = (x - xs[j]) * abs(delta) // span
    return ys[j] + (q if delta >= 0 else -q)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('input', type=Path)
    args = p.parse_args()
    data = args.input.read_bytes()
    if len(data) == 131072:
        assert sha256(data).hexdigest() == ROM_SHA
        fragment = data[ENTRY:END]
    else:
        fragment = data
    assert len(fragment) == END - ENTRY
    assert sha256(fragment).hexdigest() == EXCERPT_SHA
    results = {}
    for cls in (CPU, RawFrameCPU):
        counts = Counter()
        for flags in (0, 0x80):
            for xs, ys in fixtures():
                table = bytes([len(xs), flags] + [v for pair in zip(xs, ys) for v in pair])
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
                    assert cpu.a == want, (cls.__name__, len(xs), flags, x, cpu.a, want)
                    assert (cpu.e, cpu.iy, cpu.iz, cpu.k(), cpu.sp, cpu.sk) == before
                    assert bytes(cpu.mem[TABLE:TABLE + len(table)]) == table
                    assert bytes(cpu.mem[ENTRY:END]) == fragment
                    counts['calls'] += 1
                    counts['instructions'] += steps
                    if x in xs:
                        counts['knots'] += 1
                    elif xs[0] < x < xs[-1]:
                        counts['interior'] += 1
                    else:
                        counts['clamped'] += 1
        results[cls.__name__] = dict(counts)
    print(json.dumps({'fragment_sha256': EXCERPT_SHA, 'results': results}, indent=2))


if __name__ == '__main__':
    main()

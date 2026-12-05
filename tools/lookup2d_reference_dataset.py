#!/usr/bin/env python3
"""Standalone synthetic interpolation oracle. No ECU or emulator dependencies."""
from bisect import bisect_right
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import argparse
import json
import random


def fixtures():
    rng = random.Random(562026)
    for n in (1, 2, 3, 4, 5, 8, 16, 32):
        xs = sorted(rng.sample(range(256), n))
        for pattern, vals in enumerate((
            [127] * n,
            sorted(rng.randrange(256) for _ in range(n)),
            sorted((rng.randrange(256) for _ in range(n)), reverse=True),
            [255 * (i % 2) for i in range(n)],
        )):
            yield f"{n}:{pattern}", xs, [v - 128 for v in vals]


def reference(x, xs, ys):
    j = bisect_right(xs, x) - 1
    if j < 0:
        return ys[0], Fraction(ys[0])
    if j >= len(xs) - 1:
        return ys[-1], Fraction(ys[-1])
    span, progress = xs[j + 1] - xs[j], x - xs[j]
    a, b = ys[j], ys[j + 1]
    q = Fraction(a * (span - progress) + b * progress, span)
    delta = b - a
    magnitude = progress * abs(delta) // span
    y = a + (magnitude if delta >= 0 else -magnitude)
    assert y == a + int(q - a)
    return y, q


def dataset():
    for fixture, xs, ys in fixtures():
        assert len(xs) == len(ys) and all(a < b for a, b in zip(xs, xs[1:]))
        for x in range(256):
            y, q = reference(x, xs, ys)
            category = 'knot' if x in xs else 'interior' if xs[0] < x < xs[-1] else 'clamp'
            assert -128 <= y <= 127 and abs(y - q) < 1
            if category == 'knot':
                assert y == ys[xs.index(x)]
            yield dict(fixture=fixture, x=x, category=category, signed_expected=y,
                       rational_numerator=q.numerator, rational_denominator=q.denominator)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rows', action='store_true', help='Emit canonical JSONL reference rows')
    args = parser.parse_args()
    counts = Counter()
    digest = sha256()
    for row in dataset():
        line = json.dumps(row, sort_keys=True, separators=(',', ':'))
        digest.update((line + chr(10)).encode('ascii'))
        counts['rows'] += 1
        counts[row['category']] += 1
        counts['integral'] += row['rational_denominator'] == 1
        if args.rows:
            print(line)
    assert counts == dict(rows=8192, knot=284, interior=4616, clamp=3292, integral=5016)
    if not args.rows:
        print(json.dumps(dict(counts=counts, canonical_jsonl_sha256=digest.hexdigest()), sort_keys=True))


if __name__ == '__main__':
    main()

"""Nominal synthetic lookup output-contract observation, no ECU I/O."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import sys
from cpu16 import decode
from stock_05269854_lookup_nominal import (
    CPU, RawFrameCPU, ENTRY, END, TABLE, EXCERPT_SHA, fixtures, expected,
)


def run(path):
    fragment = Path(path).read_bytes()
    assert len(fragment) == END - ENTRY
    assert sha256(fragment).hexdigest() == EXCERPT_SHA
    # Resolve the transfer instruction from the decoded nominal routine.
    decoded = []
    p = ENTRY
    while p < END:
        ins = decode(fragment, p, base=ENTRY)
        assert ins is not None
        decoded.append(ins)
        p += ins.size
    assert p == END
    targets = {ins.addr for ins in decoded}
    assert all(ins.target() in targets for ins in decoded if ins.target() is not None)
    tabs = {ins.addr for ins in decoded if ins.mn == 'TAB'}
    assert len(tabs) == 1
    result = {}
    for cls in (CPU, RawFrameCPU):
        class Observed(cls):
            def step(self, pc):
                if pc in tabs:
                    self.tab_count += 1
                super().step(pc)
        counts = Counter()
        for flags in (0, 0x80):
            for xs, ys in fixtures():
                table = bytes([len(xs), flags] + [v for pair in zip(xs, ys) for v in pair])
                image = bytearray(END)
                image[ENTRY:END] = fragment
                image[TABLE:TABLE + len(table)] = table
                cpu = Observed(image, 0x800)
                for x in range(256):
                    cpu.reset_regs()
                    cpu.tab_count = 0
                    cpu.a, cpu.ix, cpu.e, cpu.iy = x, TABLE, 0x1357, 0x2468
                    before = (cpu.e, cpu.iy, cpu.iz, cpu.k(), cpu.sp, cpu.sk)
                    steps = cpu.call(ENTRY, max_steps=500)
                    assert cpu.a == expected(x, xs, ys)
                    assert (cpu.e, cpu.iy, cpu.iz, cpu.k(), cpu.sp, cpu.sk) == before
                    assert bytes(cpu.mem[TABLE:TABLE + len(table)]) == table
                    assert bytes(cpu.mem[ENTRY:END]) == fragment
                    counts['calls'] += 1
                    counts['instructions'] += steps
                    counts['tab_executed' if cpu.tab_count else 'tab_not_executed'] += 1
                    counts['B_equals_A' if cpu.b == cpu.a else 'B_differs_A'] += 1
                    if cpu.tab_count:
                        assert cpu.b == cpu.a
        result[cls.__name__] = dict(counts)
    print(json.dumps({'fragment_sha256': EXCERPT_SHA,
                      'decoded_instructions': len(decoded),
                      'branch_targets': sum(ins.target() is not None for ins in decoded),
                      'results': result}, indent=2))


if __name__ == '__main__':
    run(sys.argv[1])

#!/usr/bin/env python3
"""Isolated ordinary short delay arithmetic on the pinned candidate and original ROM."""
import hashlib, json, sys
from pathlib import Path
from cpu16sim import CPU
from cpu16frames import RawFrameCPU

if not __debug__ or len(sys.argv) != 2:
    raise SystemExit('usage: python stock_main70_delay_short_nominal.py ORIGINAL_05269854.bin (no -O)')
pins = {
    'cpu16.py': '9da4a5068bda97cd35f7b0f7556c166edeee2085',
    'cpu16sim.py': 'f5c4cfb51094d65720a95ce361888025dac3b65c',
    'cpu16frames.py': 'eb61ab99665496de6c06d94efd42b32c1cb49e58',
    'cpu16_isa.json': '63f0b9ba88564ec65ea8768e58d8545180a14047',
}
for name, expected in pins.items():
    data = Path(__file__).with_name(name).read_bytes()
    assert hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest() == expected, name
im = Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(im).hexdigest() == 'aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38'
assert hashlib.sha256(im[0xe75e:0xe75e+42]).hexdigest() == '3dcd89bfb924ff088bb3bb433f44a3c4c14720bc6fde1f4fa5529297d434ad1a'
results = {}
mask = (1 << 36) - 1
for cls in (CPU, RawFrameCPU):
    cpu = cls(im, 0x800)
    calls = steps = 0
    for e in range(5):
        for d in (0, 1, 0x1234, 0x8000, 0xffff):
            for am in (0, 1, -1):
                cpu.reset_regs()
                cpu.e, cpu.d, cpu.am = e, d, am & mask
                cpu.ix, cpu.iy = 0x1234, 0x4321
                before = (cpu.d, cpu.ix, cpu.iy, cpu.iz, cpu.k(), cpu.sp, cpu.sk)
                count = cpu.call(0xe75e, max_steps=16)
                assert count == 7
                assert cpu.e == (e - 4) & 0xffff
                assert cpu.am == (2 * am) & mask
                assert (cpu.d, cpu.ix, cpu.iy, cpu.iz, cpu.k(), cpu.sp, cpu.sk) == before
                calls += 1
                steps += count
    results[cls.__name__] = dict(calls=calls, instructions=steps)
print(json.dumps(results, sort_keys=True))

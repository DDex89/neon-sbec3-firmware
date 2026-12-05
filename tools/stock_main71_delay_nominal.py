#!/usr/bin/env python3
"""Isolated ordinary delay values above the prior representative test range."""
import hashlib, json, sys
from pathlib import Path
from zipfile import ZipFile

if not __debug__ or len(sys.argv) != 3:
    raise SystemExit('usage: python stock_main71_delay_nominal.py CANDIDATE_TOOLS ORIGINAL_ROM_ARCHIVE (no -O)')
root = Path(sys.argv[1])
pins = {
    'cpu16.py': '9da4a5068bda97cd35f7b0f7556c166edeee2085',
    'cpu16sim.py': 'f5c4cfb51094d65720a95ce361888025dac3b65c',
    'cpu16frames.py': 'eb61ab99665496de6c06d94efd42b32c1cb49e58',
    'cpu16_isa.json': '63f0b9ba88564ec65ea8768e58d8545180a14047',
}
for name, pin in pins.items():
    data = (root/name).read_bytes()
    assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest() == pin, name
sys.path.insert(0, str(root.resolve()))
from cpu16sim import CPU
from cpu16frames import RawFrameCPU
with ZipFile(sys.argv[2]) as z:
    im = z.read('FLASH_original/05269833AH.bin')
assert hashlib.sha256(im).hexdigest() == '91cb7e264c3cc657153ccab9c8137ef2ae12d96ce5dae670ed29a4a3ed6af9da'
assert hashlib.sha256(im[0xc4a4:0xc4a4+68]).hexdigest() == '24e5af32f7455792eb759803306454620fb7ddfa2591f099867475ffffca43c5'
results = {}
for cls in (CPU, RawFrameCPU):
    cpu = cls(im, 0x1000)
    cases = []
    for e in (3000, 10000, 15000):
        expected = 13 + 9*((e-4)//2)
        total = 0
        for d in (0, 1, 0x1234, 0x8000, 0xffff):
            cpu.reset_regs()
            cpu.e, cpu.d = e, d
            cpu.ix, cpu.iy = 0x1234, 0x4321
            before = (cpu.d, cpu.ix, cpu.iy, cpu.iz, cpu.k(), cpu.sp, cpu.sk)
            count = cpu.call(0xc4a4, max_steps=expected+10)
            assert count == expected, (cls.__name__, e, count, expected)
            assert cpu.e == 0
            assert (cpu.d, cpu.ix, cpu.iy, cpu.iz, cpu.k(), cpu.sp, cpu.sk) == before
            total += count
        cases.append(dict(e=e, calls=5, instructions_per_call=expected, instructions=total))
    results[cls.__name__] = cases
print(json.dumps(results, sort_keys=True))

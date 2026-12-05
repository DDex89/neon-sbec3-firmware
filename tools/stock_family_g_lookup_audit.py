#!/usr/bin/env python3
"""Read-only interpolation regression on named Family G tables, no ECU I/O.
Run from a checkout with the matching image annotations:
  python tools/stock_family_g_lookup_audit.py /private/05032017AA.bin
A separate checkout with a different interpreter runs the identical fixture.
"""
import argparse
import hashlib
import importlib
from pathlib import Path
import gen_source as g
from simtest import table3d, model3d

ROM_SHA256 = '0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4'
TABLES = ('PartThrottleFuel', 'WotFuel', 'EgrSpark', 'AfterStartSparkMapRpm',
          'TipInRetard', 'TipInRetardKnock', 'SurgeRetardBase', 'SurgeDecay',
          'SurgeJerkGain', 'SurgeJerkLimit', 'FlexSparkMapRpm')
POINTS = (0, 1, 15, 31, 63, 95, 127, 128, 159, 191, 223, 254, 255)
REQUIRED = ('PartThrottleSpark', 'WotSpark', 'PartThrottleMapScale',
            'WotMapScale', 'PartThrottleFuel', 'WotFuel')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('rom', type=Path)
    parser.add_argument('--core-module', default='cpu16sim',
                        help='Local interpreter module (default: cpu16sim)')
    args = parser.parse_args()
    cpu_type = importlib.import_module(args.core_module).CPU
    data = args.rom.read_bytes()
    assert hashlib.sha256(data).hexdigest() == ROM_SHA256
    own, ref = g.annotation_set(data, '05032017AA')
    assert getattr(own, 'sha256', None) == ROM_SHA256
    analysis = g.Analysis(data).run()
    names = g.Names(analysis, data, own, ref)
    cal = g.Calibration(data, analysis, names, own)
    labels = {v: a for a, v in names.labels.items()}
    tables = {v: a for a, v in cal.labels.items()}
    print('Missing original simtest labels:', ', '.join(n for n in REQUIRED if n not in tables))
    total = failures = 0
    results = hashlib.sha256()
    for name in TABLES:
        addr = tables[name]
        table = table3d(data, addr)
        worst = 0.0
        errors = 0
        for row in POINTS:
            for col in POINTS:
                cpu = cpu_type(data, 0x1000)
                cpu.ix, cpu.xk, cpu.a, cpu.b = addr & 65535, addr >> 16, row, col
                cpu.call(labels['Lookup3D'])
                actual = cpu.a - 256 if table[2] & 128 and cpu.a > 127 else cpu.a
                delta = abs(actual - model3d(table, row, col))
                worst = max(worst, delta)
                errors += delta > 1
                results.update(bytes((cpu.a,)))
        total += len(POINTS)**2
        failures += errors
        print(name, 'inputs', len(POINTS)**2, 'max_error', f'{worst:.9f}', 'failures', errors)
    print('TOTAL', total, 'failures', failures, 'result_sha256', results.hexdigest())
    return int(bool(failures))


if __name__ == '__main__':
    raise SystemExit(main())

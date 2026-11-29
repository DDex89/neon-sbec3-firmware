#!/usr/bin/env python3
"""R&D: compare MIX-SOHC-MP-EGR MT and ATX with 05293148AA and 05007037-edited B in the CPU16
simulator (stock CalcFuelPulse, Lookup2D/Lookup3D spark, WOT time enrichment), and list the
calibration the automatic changes.

    python3 simulate_mix.py <folder with 05293148AA.bin 05007038.bin 05007037-edited-B.bin
                              MIX-SOHC-MP-EGR-MT.bin MIX-SOHC-MP-EGR-ATX.bin>
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '05007037-edited'))
import simulate as S

if __name__ == '__main__':
    src = sys.argv[1]
    img = {k: open(os.path.join(src, f), 'rb').read() for k, f in (
        ('148AA', '05293148AA.bin'), ('B', '05007037-edited-B.bin'),
        ('MT', 'MIX-SOHC-MP-EGR-MT.bin'), ('ATX', 'MIX-SOHC-MP-EGR-ATX.bin'))}
    ref = open(os.path.join(src, '05007038.bin'), 'rb').read()
    S.CALCFUEL, S.LOOKUP2D, S.LOOKUP3D = S.find_calcfuel(ref)
    S.MAP, S.FMF, S.RPM, S.FUEL = S.zram_of(ref, S.CALCFUEL)
    grid = {0: [(m, r) for m in range(32, 241, 8) for r in range(16, 225, 8)],
            1: [(m, r) for m in range(128, 256, 8) for r in range(16, 225, 8)]}
    res = {(w, m, r): {k: (S.fuel(d, m, r, w), S.spark(d, m, r, w)) for k, d in img.items()}
           for w in (0, 1) for m, r in grid[w]}
    out = {}
    for a, b in (('MT', 'B'), ('MT', '148AA'), ('ATX', 'MT')):
        for w in (0, 1):
            for what, k in (('fuel', 0), ('spark', 1)):
                e = []
                for (ww, m, r), v in res.items():
                    if ww != w: continue
                    if what == 'fuel':
                        if v[b][0] > 50: e.append((v[a][0] / v[b][0] - 1) * 100)
                    else: e.append(v[a][1] - v[b][1])
                s = dict(mean=sum(e) / len(e), mean_abs=sum(map(abs, e)) / len(e), min=min(e), max=max(e), n=len(e))
                key = '%s vs %s %s %s' % (a, b, 'WOT' if w else 'PT', what); out[key] = s
                print('%-24s mean %+6.2f %s  mean|d| %5.2f  min %+6.1f  max %+6.1f  (%d points)' % (
                    key, s['mean'], '%' if what == 'fuel' else 'deg', s['mean_abs'], s['min'], s['max'], s['n']))
    for k in ('MT', 'ATX'):
        on, top = S.wot_time_enrichment(img[k], 218)
        print('WOT time enrichment %-3s at 6976 rpm: %s' % (k, 'never on' if on is None else 'on after %.0f s' % on))
    d = img['ATX']; m = img['MT']
    print('options MT/ATX: 0324 %02X/%02X  032E %02X/%02X  032F %02X/%02X;  EGR points %d/%d;  rev in gear %d/%d, P/N %d/%d rpm' % (
        m[0x324], d[0x324], m[0x32E], d[0x32E], m[0x32F], d[0x32F], m[0x550], d[0x550],
        d[0x161F] * 32, d[0x161E] * 32, d[0x1621] * 32, d[0x1620] * 32))
    json.dump(out, open(os.path.join(src, 'simulation_mix.json'), 'w'), indent=1)

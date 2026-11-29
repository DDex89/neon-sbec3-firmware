#!/usr/bin/env python3
"""R&D: run the stock family C code on 05007038, 05293148AA and the two 05007037-edited variants
in the CPU16 simulator and compare base fuel pulse and base spark.

    python3 simulate.py <folder with 05007038.bin 05293148AA.bin 05007037-edited-A.bin 05007037-edited-B.bin>

Fuel: the stock CalcFuelPulse ($09640 in both images) with MAP, EngineRpm and the WOT flag set,
WOT time enrichment and baro adder zero; FuelPulse is read back. Spark: the stock Lookup2D on
the MAP scale and Lookup3D on PartThrottleSpark / WotSpark, as CalcBaseSpark calls them.
Only steady-state warm values: no transient, temperature, knock or closed-loop corrections.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
from cpu16sim import CPU

LOOKUP2D, LOOKUP3D, CALCFUEL = 0x0C08E, 0x0C214, None
MAP, RPM, FMF, FUEL = None, None, None, None
PTS, WTS, PTSCALE, WOTSCALE = 0x1772, 0x1B27, 0x059B, 0x05A7


def find_calcfuel(d):
    # family C: CalcFuelPulse starts LDAA Map,Z / STAA Temp4F0,Z / LDAA PartThrottleFuelMapOffset
    import gen_source as g
    an = g.Analysis(d).run(); names = g.Names(an, d, *g.annotation_set(d, '05007038'))
    lab = {v: a for a, v in names.labels.items()}
    return lab['CalcFuelPulse'], lab['Lookup2D'], lab['Lookup3D']


def zram_of(d, cfp):
    from cpu16 import decode
    ins, a = [], cfp
    while True:
        i = decode(d, a); ins.append(i); a += i.size
        if i.mn == 'RTS': break
    zr = [(i.mn, dict(i.vals).get('ff', dict(i.vals).get('gggg'))) for i in ins if i.mode.endswith(', Z')]
    first = lambda mn: [o for m, o in zr if m == mn][0]
    return first('LDAA'), first('BRCLR'), first('LDAB'), [o for m, o in zr if m == 'STE'][-2]


def fuel(d, mp, rpm, wot):
    c = CPU(d, 0x800)
    c.ram_byte(MAP, mp); c.ram_byte(RPM, rpm); c.ram_byte(FMF, 0x21 if wot else 0)
    c.call(CALCFUEL)
    return c.ram_word(FUEL)


def spark(d, mp, rpm, wot):
    c = CPU(d, 0x800); c.ix, c.a = (WOTSCALE if wot else PTSCALE), mp; c.call(LOOKUP2D); pos = c.a
    a = WTS if wot else PTS
    c = CPU(d, 0x800); c.ix, c.xk, c.a, c.b = a & 0xFFFF, a >> 16, pos, rpm; c.call(LOOKUP3D)
    v = c.a - 256 if d[a + 2] & 0x80 and c.a > 127 else c.a
    return v / 2


if __name__ == '__main__':
    src = sys.argv[1]
    img = {k: open(os.path.join(src, f), 'rb').read() for k, f in (
        ('038', '05007038.bin'), ('148AA', '05293148AA.bin'),
        ('A', '05007037-edited-A.bin'), ('B', '05007037-edited-B.bin'))}
    CALCFUEL, LOOKUP2D, LOOKUP3D = find_calcfuel(img['038'])
    MAP, FMF, RPM, FUEL = zram_of(img['038'], CALCFUEL)
    for k, d in img.items():                       # same code in all four
        assert d[CALCFUEL:CALCFUEL + 0xF0] == img['038'][CALCFUEL:CALCFUEL + 0xF0], k
    grid = {0: [(m, r) for m in range(32, 241, 8) for r in range(16, 225, 8)],
            1: [(m, r) for m in range(128, 256, 8) for r in range(16, 225, 8)]}
    res = {}
    for wot in (0, 1):
        for m, r in grid[wot]:
            res[(wot, m, r)] = {k: (fuel(d, m, r, wot), spark(d, m, r, wot)) for k, d in img.items()}

    def cmp(a, b, wot, what):
        e = []
        for (w, m, r), v in res.items():
            if w != wot: continue
            if what == 'fuel':
                if v[b][0] > 50: e.append((v[a][0] / v[b][0] - 1) * 100)
            else:
                e.append(v[a][1] - v[b][1])
        return dict(n=len(e), mean=sum(e) / len(e), mean_abs=sum(map(abs, e)) / len(e), min=min(e), max=max(e))
    out = {}
    for a, b in (('A', '038'), ('B', '148AA'), ('A', '148AA'), ('B', '038'), ('A', 'B')):
        for wot in (0, 1):
            for what in ('fuel', 'spark'):
                out['%s vs %s %s %s' % (a, b, 'WOT' if wot else 'PT', what)] = cmp(a, b, wot, what)
    for k, s in out.items():
        u = '%' if k.endswith('fuel') else 'deg'
        print('%-26s mean %+6.2f %s  mean|d| %5.2f  min %+6.1f  max %+6.1f  (%d points)' % (k, s['mean'], u, s['mean_abs'], s['min'], s['max'], s['n']))
    json.dump(out, open(os.path.join(src, 'simulation.json'), 'w'), indent=1)

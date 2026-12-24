#!/usr/bin/env python3
"""R&D: run the stock family C code on 05007038, 05293148AA and the two 05007037-edited variants
in the CPU16 simulator and compare base fuel pulse and base spark.

    python3 simulate.py <folder with 05007038.bin 05293148AA.bin 05007037-edited-A.bin 05007037-edited-B.bin>

Fuel: the stock CalcFuelPulse ($09640 in both images) with MAP, EngineRpm and the WOT flag set,
WOT time enrichment and baro adder zero; FuelPulse is read back. Spark: the stock Lookup2D on
the MAP scale and Lookup3D on PartThrottleSpark / WotSpark, as CalcBaseSpark calls them.
Only steady-state warm values: no transient, temperature, knock or closed-loop corrections.

WOT time enrichment is checked separately, because CalcFuelPulse only adds the RAM byte
WotTimeEnrich: the main-loop WotEnrichControl ($0817E) switches it on after a delay at sustained
WOT and raises it towards WotTimeEnrichMax, consuming the WotEnrich counter that EventCounters
(IC1) increments once per crank event. The check calls WotEnrichControl pass after pass with the
crank events added between passes, on all four images and on a control copy of B with the two
entry thresholds ($0C15 coolant, $0C16 rpm) opened.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
from cpu16sim import CPU

LOOKUP2D, LOOKUP3D, CALCFUEL = 0x0C08E, 0x0C214, None
MAP, RPM, FMF, FUEL = None, None, None, None
PTS, WTS, PTSCALE, WOTSCALE = 0x1772, 0x1B27, 0x059B, 0x05A7
# WOT time enrichment, family C (05007038 / 05293148AA): routine and RAM offsets from Z
WEC, WEC_END = 0x0817E, 0x08270
# One main-loop pass: 14 PIT ticks of 7 x 4 cycles of the 31.25 kHz reference (16.000 MHz system
# clock, docs/en/fcc-crosscheck.md); until 2026-12-24 this script used 3.1 s per 256 passes.
PASS_S = 14 * 7 * 4 / 31250
WR = dict(SensorFaultFlags=0x23, ThrottleState=0x25, CoolantTemp=0x0C, EngineRpm=0x12,
          MainLoopPhaseMask=0x1B, FuelModeFlags=0x427, WotEnrich=0x4B6, WotTimeEnrich=0x452)


def wot_time_enrichment(d, rpm32, coolant=0xE0, passes=256 * 14):
    """Sustained WOT; MainLoopPhaseMask bit 7 once per 256 passes (about 3.2 s); crank events
    per pass from rpm (4 cylinders, 2 events per revolution). Returns (seconds until the
    enrichment flag first sets or None, largest WotTimeEnrich)."""
    ev = max(1, round(rpm32 * 32 / 60 * 2 * PASS_S))
    c = CPU(d, 0x800); first, top = None, 0
    for p in range(passes):
        c.ram_byte(WR['ThrottleState'], 0xC0); c.ram_byte(WR['SensorFaultFlags'], 0)
        c.ram_byte(WR['CoolantTemp'], coolant); c.ram_byte(WR['EngineRpm'], rpm32)
        c.ram_byte(WR['MainLoopPhaseMask'], 0x80 if p % 256 == 0 else 0x01)
        if c.ram_byte(WR['FuelModeFlags']) & 1:
            c.ram_byte(WR['WotEnrich'], min(255, c.ram_byte(WR['WotEnrich']) + ev))
        c.call(WEC)
        if c.ram_byte(WR['FuelModeFlags']) & 1 and first is None: first = p * PASS_S
        top = max(top, c.ram_byte(WR['WotTimeEnrich']))
    return first, top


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
    for k, d in img.items():
        assert d[WEC:WEC_END] == img['038'][WEC:WEC_END], k
    ctl = bytearray(img['B']); ctl[0x0C15] = ctl[0x0C16] = 0
    wte = {}
    for k, d in list(img.items()) + [('B, thresholds opened (control)', bytes(ctl))]:
        for rpm32 in (150, 180, 218):
            on, top = wot_time_enrichment(d, rpm32)
            wte['%s %d rpm' % (k, rpm32 * 32)] = dict(on_after_s=on, wot_time_enrich_max=top, fuel_pct=top / 256 * 100)
            print('WOT time enrichment %-32s %4d rpm: %s, WotTimeEnrich max %3d (+%.1f %% fuel)' % (
                k, rpm32 * 32, 'on after %.0f s' % on if on is not None else 'never on', top, top / 256 * 100))
    out['wot_time_enrichment'] = wte
    json.dump(out, open(os.path.join(src, 'simulation.json'), 'w'), indent=1)

#!/usr/bin/env python3
"""R&D: MIX-SOHC-MP-EGR — stock Neon SOHC 05293148AA with the Mopar recipe and EGR on, as a manual
(MT) and an automatic (ATX) calibration. No code changes.

  MT   05293148AA + the Mopar recipe of 05007037-edited variant B (WOT spark from 5007033 vs
       4874157, rev limit cut 7200 / restore 7168 rpm, Mopar WOT/tip-in/knock items of 05007038),
       EGR left on as in the stock image.
  ATX  MT configured as the 3-speed automatic 31TH with the torque converter lock-up run by the
       PCM (TccEnableUpdate / TccLockupControl):
         - Options0324 bit 1 (automatic with a transmission module on the bus) and bit 3 (manual)
           clear; Options032C bit 5 set (PCM lock-up control on); Options032E bit 4 clear (surge
           spark control off); Options032F as stock.
         - lock-up calibration $0426-$045F and the in-gear idle tables kept from 05293148AA
           (the lock-up tables equal the PTU tables of the FCC 31TH SOHC automatic 4874156).
         - automatic-minus-manual difference of the FCC SOHC images 4874156 - 4874154, by the
           steady-state evaluator, on part-throttle fuel and spark and on WOT fuel and spark; at
           WOT only the safe side is taken (retard, richer), the other cells stay as in MT.
         - rev limit in gear cut 7008, restore 6880 rpm (MT keeps the Mopar 7200/7168); park/neutral
           as 4874156: cut 6720, restore 6048 rpm.
         - fault descriptors P0740 (lock-up) and P1899 (P/N switch) enabled (attributes $C3).
         - FCC automatic targets where 05293148AA still has the FCC manual value (fcc_targets.py):
           the decel cut-off MAP pair $158E / $1595.
         - idle target in P/N 1200 / 1120 / 952 / 904 / 840 rpm (stock 1200 / 1120 / 1040 / 936 / 840);
           in gear (IdleTargetRpmDrive) stock.

    FCC_BINS=<folder with 5007033 5007034 5269718 4874157 4874164 4874154 4874156 .bin> \
        python3 build_mix.py <ROM folder: 05293148AA 05007038> <output folder>

Writes MIX-SOHC-MP-EGR-MT.bin, MIX-SOHC-MP-EGR-ATX.bin (checksum corrected), patch-MT.json,
patch-ATX.json and atx_log.json (every ATX change with its source). Research images only: not
for a vehicle.
"""
import hashlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '05007037-edited'))
import build_variants as bv, fcc_eval
sys.path.insert(0, HERE)
import fcc_targets

SHA = {'05293148AA': '1c39aaef1f4702d2c4aeb1c35612083495a25a243705c62e99df11ba4ecb3951',
       '05007038': '82581758ea9cfbe3f45e01e27b425a1569caa99b6170c1f88fd6cdab9694f651'}
FCC_SHA = dict(bv.FCC_SHA, **{'4874154': '8dfb0f1f657c988a', '4874156': '4b0d70d3287f767d'})
fcc_eval.FILES.update(man=fcc_eval.F + '/4874154.bin', aut=fcc_eval.F + '/4874156.bin')
fcc_eval.BASE.update(man='B559', aut='B559')

OPTIONS = [  # (address, bit, value, meaning)
    (0x0324, 1, 0, 'automatic with a transmission module on the bus (EquipmentFlags bit 5) off'),
    (0x0324, 3, 0, 'manual transmission off: gear state, P/N switch, starter cut and in-gear idle paths run'),
    (0x032C, 5, 1, 'PCM torque converter lock-up control on (TccEnableUpdate sets EquipmentFlags bit 4)'),
    (0x032E, 4, 0, 'surge spark control off (driveline surge of a manual)'),
]
FAULTS = {'P0740': 0xC3, 'P1899': 0xC3}       # attribute byte (+3) as for enabled rows
FAULT_TABLE, FAULT_ROWS = 0x385F, 208
PN_REV = (210, 189)                           # 4874156 REVLMT6 / REVLMT5: cut 6720, restore 6048 rpm
IDLE_PN = 0x2128                              # IdleTargetRpm: 5 points against coolant, rpm/8
IDLE_PN_RPM8 = (150, 140, 119, 113, 105)      # 1200 / 1120 / 952 / 904 / 840 rpm
GEAR_REV = (219, 215)                         # automatic in gear: cut 7008, restore 6880 rpm


def stats(base, new, a):
    r, c, fl, ax = bv.table(base, a)
    vals = [(bv.cell(new, a, j, i) - bv.cell(base, a, j, i)) for j in range(r) for i in range(c)]
    return dict(cells=r * c, changed=sum(1 for v in vals if v), min=min(vals), max=max(vals))


def atx(mt, log):
    d = bytearray(mt)
    for a, b, v, txt in OPTIONS:
        old = d[a] >> b & 1; d[a] = (d[a] & ~(1 << b)) | (v << b)
        log.append(dict(kind='option', at='$%04X.%d' % (a, b), old=old, new=v, name=txt))
    lg = {'clamped': {}}
    for key, a, fn, name in (('pt', bv.PTF, bv.move_fuel, 'PartThrottleFuel'), ('wot', bv.WTF, bv.move_fuel, 'WotFuel'),
                             ('pt', bv.PTS, bv.move_spark, 'PartThrottleSpark'), ('wot', bv.WTS, bv.move_spark, 'WotSpark')):
        before = bytes(d)
        fn(d, a, key, 'aut', 'man', lg, name)
        kept = 0
        if key == 'wot':        # WOT: safe side only, no spark advance and no leaner fuel than MT
            r, c, fl, ax = bv.table(d, a)
            for j in range(r):
                for i in range(c):
                    new, old = bv.cell(d, a, j, i), bv.cell(before, a, j, i)
                    if (new > old) if 'Spark' in name else (new < old):
                        d[a + 3 + c + j * c + i] = before[a + 3 + c + j * c + i]; kept += 1
        s = stats(before, d, a)
        log.append(dict(kind='map', at='$%04X' % a, name=name, rule='add 4874156 - 4874154 (evaluator, same rpm and MAP)' +
                        ('; WOT: only retard / only richer, other cells kept from MT' if key == 'wot' else ''),
                        unit='raw fuel cell (1/256 of base)' if 'Fuel' in name else 'raw spark cell (0.5 deg)',
                        clamped=lg['clamped'].get(name, 0), kept_safe_side=kept, **s))
    old_gear = '%d / %d rpm' % (mt[0x161E] * 32, mt[0x161F] * 32)
    d[0x161F], d[0x161E] = GEAR_REV
    log.append(dict(kind='const', at='$161E/$161F', name='RevLimit (restore) / RevLimitActive (cut), in gear',
                    old=old_gear, new='%d / %d rpm' % (d[0x161E] * 32, d[0x161F] * 32),
                    rule='automatic only: between Mopar 7200 and the 4874156 limit'))
    rows, apply = fcc_targets.compute(mt, fcc_targets.fcc(fcc_eval.FILES['man']), fcc_targets.fcc(fcc_eval.FILES['aut']))
    for at, v in sorted(apply.items()):
        a = int(at[1:], 16)
        log.append(dict(kind='const', at=at, name='FuelCutControl %s (decel cut-off)' % at, old='$%02X' % d[a], new='$%02X' % v,
                        rule='fcc_targets.md: 148AA equal to the FCC manual, FCC automatic value taken'))
        d[a] = v
    a = IDLE_PN
    assert d[a] == 5 and [d[a + 2 + 2 * i] for i in range(5)] == [0x69, 0x7A, 0x90, 0xB0, 0xCD]
    old_y = [d[a + 3 + 2 * i] for i in range(5)]
    for i, y in enumerate(IDLE_PN_RPM8): d[a + 3 + 2 * i] = y
    log.append(dict(kind='table', at='$%04X' % a, name='IdleTargetRpm (P/N on the automatic)',
                    old=' / '.join('%d' % (y * 8) for y in old_y), new=' / '.join('%d' % (y * 8) for y in IDLE_PN_RPM8),
                    rule='coolant $69 / $7A / $90 / $B0 / $CD; decided 2026-11-30: cold points stock, warm-up lowered'))
    d[0x1621], d[0x1620] = PN_REV
    log.append(dict(kind='const', at='$1620/$1621', name='RevLimitAlt (restore) / RevLimitActiveAlt (cut), park/neutral',
                    old='%d / %d rpm' % (mt[0x1620] * 32, mt[0x1621] * 32), new='%d / %d rpm' % (d[0x1620] * 32, d[0x1621] * 32),
                    rule='4874156 REVLMT5 / REVLMT6'))
    for i in range(FAULT_ROWS):
        row = FAULT_TABLE + 10 * i
        code = 'P%02X%02X' % (d[row + 6], d[row + 7])
        if code in FAULTS:
            log.append(dict(kind='fault', at='$%04X' % (row + 3), name=code, old='%02X' % d[row + 3], new='%02X' % FAULTS[code]))
            d[row + 3] = FAULTS[code]
    assert sorted(e['name'] for e in log if e['kind'] == 'fault') == sorted(FAULTS)
    return d


if __name__ == '__main__':
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    img = {}
    for pn, h in SHA.items():
        img[pn] = open(os.path.join(src, pn + '.bin'), 'rb').read()[:0x20000]
        assert hashlib.sha256(img[pn]).hexdigest() == h, pn
    for pn, h in FCC_SHA.items():
        assert hashlib.sha256(open(os.path.join(fcc_eval.F, pn + '.bin'), 'rb').read()).hexdigest().startswith(h), pn
    bv.F = fcc_eval.load()
    base, c038 = img['05293148AA'], img['05007038']
    MT = bytearray(base); lg = {'clamped': {}}
    bv.move_spark(MT, bv.WTS, 'wot', 'mop_sohc', 'stk_sohc', lg, 'WotSpark')
    bv.set_rev(MT, 7200, 7168)
    for name, lo, hi in bv.MOPAR_ITEMS:
        MT[lo:hi] = c038[lo:hi]
    assert MT[bv.EGR_MAP_MIN_RPM] == 2          # EGR stays on, as in the stock SOHC image
    log = []
    ATX = atx(MT, log)
    bv.fix_sum(MT); bv.fix_sum(ATX)
    for tag, d in (('MT', MT), ('ATX', ATX)):
        open(os.path.join(out, 'MIX-SOHC-MP-EGR-%s.bin' % tag), 'wb').write(d)
        p = bv.patch(base, d)
        json.dump({'base': '05293148AA', 'bytes_changed': len(p), 'sha256': hashlib.sha256(d).hexdigest(), 'changes': p},
                  open(os.path.join(out, 'patch-%s.json' % tag), 'w'), indent=0)
        print('%s: %d bytes changed from 05293148AA, sha256 %s' % (tag, len(p), hashlib.sha256(d).hexdigest()[:16]))
    json.dump(log, open(os.path.join(out, 'atx_log.json'), 'w'), indent=1)
    for e in log:
        print('  %-6s %-12s %s' % (e['kind'], e['at'], {k: v for k, v in e.items() if k not in ('kind', 'at')}))

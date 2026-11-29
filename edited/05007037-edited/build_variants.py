#!/usr/bin/env python3
"""R&D: build approximations of Mopar Performance P5007037 (1997-99 Neon 2.0 SOHC, manual).

The real P5007037 image is not available. Two candidates are built from the two family C images
we have and from the four 1995 FCC calibrations (stock and Mopar, SOHC and DOHC):

  A  05007038 (Mopar DOHC) with its part-throttle fuel and spark moved by Mopar's own
     SOHC/DOHC difference in FCC (5007033 vs 5007034); WOT maps unchanged; rev limit 7200 rpm.
  B  05293148AA (stock SOHC) with the Mopar recipe: WOT spark raised by Mopar's SOHC change in
     FCC (5007033 vs 4874157), rev limit 7200 rpm, EGR off (as in 05007038 and 5007033), and
     the Mopar-type items of 05007038: time-based WOT enrichment, tip-in fuel, knock enrichment,
     knock retard limits and threshold, tip-in spark retard.

    FCC_BINS=<folder with 5007033 5007034 5269718 4874157 4874164 .bin> \\
        python3 build_variants.py <folder with 05007038.bin and 05293148AA.bin> <output folder>

Writes 05007037-edited-A.bin, 05007037-edited-B.bin (checksum corrected) and patch-A.json,
patch-B.json (address -> [stock byte, new byte]). Not for a vehicle: research images only.
"""
import hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fcc_eval

SHA = {'05007038': '82581758ea9cfbe3f45e01e27b425a1569caa99b6170c1f88fd6cdab9694f651',
       '05293148AA': '1c39aaef1f4702d2c4aeb1c35612083495a25a243705c62e99df11ba4ecb3951'}
FCC_SHA = {'5007033': '12182bc24d611152', '5007034': '20b7fc13625dfb68', '5269718': 'db0b88190e14bdb8',
           '4874157': '661456a354c78692', '4874164': '762ebc5d1b8e6f1c'}
PTF, WTF, PTS, WTS = 0x08B4, 0x0C29, 0x1772, 0x1B27          # family C, same in both images
SCALE = {'pt': 0x059B, 'wot': 0x05A7}
EGR_MAP_MIN_RPM = 0x0550                                        # header: 2 points = EGR on, 1 = off
# Mopar-type bytes taken from 05007038 into B (address ranges, end excluded)
MOPAR_ITEMS = [
    ('WotEnrichControl constants', 0x0C15, 0x0C1F), ('WotTimeEnrichMax', 0x0C1F, 0x0C1F + 10),
    ('TipInFuelTimeMin / TipInFuelDecay', 0x116D, 0x116F),
    ('KnockEnrichment constants', 0x139F, 0x13A3),
    ('KnockRetardMaxThrottle', 0x1F9F, 0x1FA0), ('KnockRetardMaxLow', 0x1FA1, 0x1FA2),
    ('KnockThreshold', 0x1FA5, 0x1FA5 + 12), ('KnockRetardLimit', 0x1FD9, 0x1FD9 + 3 + 9 + 81),
    ('TipInSparkControl constants', 0x1C71, 0x1C86), ('TipInRetardDuration', 0x1C86, 0x1C8A),
    ('TipInSparkControl knock constants', 0x1C8E, 0x1CA3), ('TipInRetardDurationKnock', 0x1CA3, 0x1CA7)]


def table(d, a):
    r, c, fl = d[a], d[a + 1], d[a + 2]
    return r, c, fl, list(d[a + 3:a + 3 + c])


def rows_map(d, key, r):
    a = SCALE[key]; n = d[a]; pts = [(d[a + 2 + 2 * i], d[a + 3 + 2 * i]) for i in range(n)]
    out = []
    for j in range(r):
        pos = min(255, j * 256 / (r - 1))
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if y0 <= pos <= y1:
                out.append(x0 + (x1 - x0) * (pos - y0) / (y1 - y0)); break
        else:
            out.append(pts[-1][0])
    return out


def cell(d, a, j, i):
    r, c, fl, ax = table(d, a); v = d[a + 3 + c + j * c + i]
    return v - 256 if fl & 0x80 and v > 127 else v


def put(d, a, j, i, v, log, name):
    r, c, fl, ax = table(d, a)
    lo, hi = (-128, 127) if fl & 0x80 else (0, 255)
    nv = max(lo, min(hi, int(round(v))))
    if nv != round(v): log['clamped'][name] = log['clamped'].get(name, 0) + 1
    d[a + 3 + c + j * c + i] = nv & 0xFF


def move_fuel(d, a, key, num, den, log, name):
    r, c, fl, ax = table(d, a); rows = rows_map(d, key, r); wot = key == 'wot'
    for j in range(r):
        for i in range(c):
            R = F[num].fuel(ax[i], rows[j], wot) / max(1e-9, F[den].fuel(ax[i], rows[j], wot))
            put(d, a, j, i, (256 + cell(d, a, j, i)) * R - 256, log, name)


def move_spark(d, a, key, num, den, log, name):
    r, c, fl, ax = table(d, a); rows = rows_map(d, key, r); wot = key == 'wot'
    for j in range(r):
        for i in range(c):
            delta = F[num].spark(ax[i], rows[j], wot) - F[den].spark(ax[i], rows[j], wot)
            put(d, a, j, i, cell(d, a, j, i) + 2 * delta, log, name)


def set_rev(d, cut, restore):
    # FuelCutControl: fuel is cut above $161F (in gear) / $1621 (park/neutral) and restored below
    # RevLimit $161E / RevLimitAlt $1620; both pairs get the 5007033 values (cut 7200, restore 7168)
    d[0x161F] = d[0x1621] = round(cut / 32)
    d[0x161E] = d[0x1620] = round(restore / 32)


def fix_sum(d):
    hdr = (d[0x202] << 8) | d[0x203]; target = d[hdr + 3]
    d[hdr + 13] = (d[hdr + 13] + target - sum(d)) & 0xFF
    assert sum(d) & 0xFF == target


def patch(base, new):
    return {'%05X' % i: [base[i], new[i]] for i in range(len(base)) if base[i] != new[i]}


if __name__ == '__main__':
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    img = {}
    for pn, h in SHA.items():
        img[pn] = open(os.path.join(src, pn + '.bin'), 'rb').read()[:0x20000]
        assert hashlib.sha256(img[pn]).hexdigest() == h, pn
    for pn, h in FCC_SHA.items():
        assert hashlib.sha256(open(os.path.join(fcc_eval.F, pn + '.bin'), 'rb').read()).hexdigest().startswith(h), pn
    F = fcc_eval.load()

    logA = {'clamped': {}}
    A = bytearray(img['05007038'])
    move_fuel(A, PTF, 'pt', 'mop_sohc', 'mop_dohc', logA, 'PartThrottleFuel')
    move_spark(A, PTS, 'pt', 'mop_sohc', 'mop_dohc', logA, 'PartThrottleSpark')
    set_rev(A, 7200, 7168)
    fix_sum(A)

    logB = {'clamped': {}}
    B = bytearray(img['05293148AA'])
    move_spark(B, WTS, 'wot', 'mop_sohc', 'stk_sohc', logB, 'WotSpark')
    set_rev(B, 7200, 7168)
    B[EGR_MAP_MIN_RPM] = 1
    for name, lo, hi in MOPAR_ITEMS:
        B[lo:hi] = img['05007038'][lo:hi]
    fix_sum(B)

    for tag, d, base, log in (('A', A, img['05007038'], logA), ('B', B, img['05293148AA'], logB)):
        open(os.path.join(out, '05007037-edited-%s.bin' % tag), 'wb').write(d)
        p = patch(base, d)
        json.dump({'base': '05007038' if tag == 'A' else '05293148AA', 'bytes_changed': len(p),
                   'clamped_cells': log['clamped'], 'sha256': hashlib.sha256(d).hexdigest(), 'changes': p},
                  open(os.path.join(out, 'patch-%s.json' % tag), 'w'), indent=0)
        print('%s: %d bytes changed from %s, clamped %s, sha256 %s' % (
            tag, len(p), 'base', log['clamped'] or 'none', hashlib.sha256(d).hexdigest()[:16]))

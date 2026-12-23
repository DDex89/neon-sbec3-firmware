#!/usr/bin/env python3
"""Check an edited calibration before flashing.

    python3 tools/calcheck.py edited.bin [--pn 05293013AC]

The edited image is compared with the stock image of the same part number (roms/<pn>.bin; the part
number comes from the image header, or --pn when the header fits more than one image):

- errors (exit code 1): wrong checksum (fix it with tools/fixsum.py); a changed value outside the entry
  limits of annotations/xdf_limits.json (the same limits the XDF gives TunerPro, see
  docs/en/xdf-limits.md), locked items included; a changed axis that is no longer monotonic in the
  direction of the stock axis;
- warnings: an axis with two equal neighbours that the stock image does not have; a stock value outside
  a limit left as it is (it already works as the limit, e.g. a value above a cut); bytes changed outside
  the known calibration items (tables and named constants); spark map cells above what the stock
  scheduler delivers at that speed (docs/en/spark-events.md: the spark is late or doubled above the
  first limit, the dwell is cut above the second; model figures, and the map cell is only the base of
  the final angle).

Read only; nothing is written.
"""
import argparse, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from analyse import Analysis
from gen_source import Calibration, Names, annotation_set, load
from crank_cam_fixture import rom_identities

# Stock scheduler limits (annotations/spark_scheduler_limits.json, written by tools/spark_event_check.py
# --sweep): rpm -> (largest advance in degrees tested with the spark on time and once, largest tested with
# the full dwell).
SCHEDULER = json.load(open(os.path.join(ROOT, "annotations", "spark_scheduler_limits.json")))
SPARK_MAPS = ("PartThrottleSpark", "WotSpark")


def part_number(img, claimed):
    hdr = (img[0x202] << 8) | img[0x203]
    head = "".join("%02X" % b for b in img[hdr:hdr + 4])
    ids = {pn: v for pn, v in rom_identities().items() if v[0] == len(img)}
    if claimed:
        if claimed not in ids:
            raise SystemExit("--pn %s: no stock image of %d bytes with that part number in roms/README.md" % (claimed, len(img)))
        return claimed, hdr
    cands = sorted(pn for pn in ids if pn.startswith(head))
    if len(cands) != 1:
        raise SystemExit("header part number %s fits %s: give --pn" % (head, ", ".join(cands) or "no stock image"))
    return cands[0], hdr


def cells(img, a, t):
    """(signed flag of the storage, [values], [axis values]) of a 2D/3D table."""
    k = t["kind"]
    if k in ("2D", "2Dr"):
        n = img[a]
        xs, ys = (a + 2, a + 3) if k == "2D" else (a + 3, a + 2)
        return (k == "2D" and img[a + 1] == 0x20), [img[ys + 2 * i] for i in range(n)], [img[xs + 2 * i] for i in range(n)]
    ny, nx, sg = img[a], img[a + 1], img[a + 2]
    if k == "3D":
        return sg != 0, list(img[a + 3 + nx:a + 3 + nx + nx * ny]), list(img[a + 3:a + 3 + nx])
    return sg != 0, list(img[a + 3:a + 3 + nx * ny]), []


def scheduler_limits(rpm):
    """Limits at a speed: the lower of the two tested speeds around it (the first or last one outside)."""
    pts = sorted((int(r), v) for r, v in SCHEDULER["limits"].items())
    below = [v for r, v in pts if r <= rpm] or [pts[0][1]]
    above = [v for r, v in pts if r >= rpm] or [pts[-1][1]]
    return min(below[-1][0], above[0][0]), min(below[-1][1], above[0][1])


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("image")
    ap.add_argument("--pn")
    a = ap.parse_args()
    img = open(a.image, "rb").read()
    pn, hdr = part_number(img, a.pn)
    stock = open(os.path.join(ROOT, "roms", pn + ".bin"), "rb").read()
    an = Analysis(stock).run()
    own, ref = annotation_set(stock, pn)
    names = Names(an, stock, own, ref)
    cal = Calibration(stock, an, names, own)
    lim = load("xdf_limits.json")
    limits = dict(lim.get("auto", {}).get(pn, {}))
    for n, h in lim.get("hand", {}).items():
        if h.get("images", "*") == "*" or pn in h["images"]:
            limits[n] = h
    errors, warnings = [], []
    total = sum(img) & 0xFF
    if total != img[hdr + 3]:
        errors.append("checksum: sum $%02X, must be $%02X (run tools/fixsum.py --fix)" % (total, img[hdr + 3]))
    known = set()
    by_name = {}
    for ad, t in cal.items.items():
        known |= set(range(ad, ad + t.get("size", 1)))
        by_name[t["name"]] = ("table", ad, t)
    for ad, v in cal.scalars.items():
        known |= set(range(ad, ad + v.get("size", 1)))
        by_name[v["name"]] = ("constant", ad, v)
    known |= set(range(hdr, hdr + 16))
    changed = [i for i in range(len(img)) if img[i] != stock[i]]
    outside = [i for i in changed if i not in known]
    if outside:
        warnings.append("%d changed bytes outside the known calibration items: %s%s" % (
            len(outside), ", ".join("$%05X" % i for i in outside[:12]), " ..." if len(outside) > 12 else ""))
    for name, L in sorted(limits.items()):
        if name not in by_name:
            continue
        kind, ad, t = by_name[name]
        if kind == "constant":
            sg, vals = L.get("signed", False), [img[ad]]
        else:
            sg0, vals, _ = cells(img, ad, t)
            sg = L.get("signed", sg0)
        vals0 = [stock[ad]] if kind == "constant" else cells(stock, ad, t)[1]
        sx = lambda x: x - 256 if sg and x >= 128 else x
        bad = [sx(x) for x, x0 in zip(vals, vals0) if not L["low"] <= sx(x) <= L["high"] and x != x0]
        kept = [sx(x) for x, x0 in zip(vals, vals0) if not L["low"] <= sx(x) <= L["high"] and x == x0]
        if bad:
            errors.append("%s $%04X: %d changed value(s) outside %d..%d (raw%s), e.g. %d: %s" % (
                name, ad, len(bad), L["low"], L["high"], ", signed" if sg else "", bad[0], L["why"]))
        if L.get("same_sign") and vals != vals0:
            sv = [sx(x) for x in vals]
            if min(sv) < 0 <= max(sv):
                errors.append("%s $%04X: cells on both sides of 0 (%d..%d): the table is interpolated unsigned and read "
                              "signed, so all cells must be 0 or more, or all below 0" % (name, ad, min(sv), max(sv)))
        if kept and any(x != x0 for x, x0 in zip(vals, vals0)):
            warnings.append("%s $%04X: %d stock value(s) outside %d..%d kept (e.g. %d): %s" % (
                name, ad, len(kept), L["low"], L["high"], kept[0], L["why"]))
    for ad, t in sorted(cal.items.items()):
        if t["kind"] not in ("2D", "2Dr", "3D"):
            continue
        _, _, xs = cells(img, ad, t)
        _, _, xs0 = cells(stock, ad, t)
        if xs == xs0 or len(xs0) < 2:
            continue
        up = all(xs0[i] >= xs0[i - 1] for i in range(1, len(xs0)))
        down = all(xs0[i] <= xs0[i - 1] for i in range(1, len(xs0)))
        if not (up or down):
            warnings.append("%s $%04X: axis changed; the stock axis is not monotonic, so it is not checked" % (t["name"], ad))
            continue
        for i in range(1, len(xs)):
            if (xs[i] < xs[i - 1]) if up else (xs[i] > xs[i - 1]):
                errors.append("%s $%04X: axis turns at point %d (%d after %d; the stock axis %s)" % (
                    t["name"], ad, i, xs[i], xs[i - 1], "rises" if up else "falls"))
            elif xs[i] == xs[i - 1] and xs0[i] != xs0[i - 1]:
                warnings.append("%s $%04X: axis points %d and %d are equal (%d)" % (t["name"], ad, i - 1, i, xs[i]))
    for name in SPARK_MAPS:
        if name not in by_name:
            continue
        _, ad, t = by_name[name]
        sg, vals, xs = cells(img, ad, t)
        nx = len(xs)
        if pn not in SCHEDULER["images"]:
            continue
        over = {}
        for i, v in enumerate(vals):
            v = v - 256 if sg and v >= 128 else v
            rpm = xs[i % nx] * 32
            on_time, full_dwell = scheduler_limits(rpm)
            deg = v / 2
            if deg > on_time:
                over.setdefault("late", []).append((rpm, deg, on_time))
            elif deg > full_dwell:
                over.setdefault("dwell", []).append((rpm, deg, full_dwell))
        for k, lst in over.items():
            rpm, deg, lim_ = max(lst, key=lambda z: z[1] - z[2])
            warnings.append("%s: %d cell(s) above the stock scheduler %s limit, worst %.1f deg at %d rpm (limit %.1f): %s" % (
                name, len(lst), "on-time" if k == "late" else "full-dwell", deg, rpm, lim_,
                "the spark comes late or twice" if k == "late" else "the dwell is cut"))
    print("%s (%s): %d changed bytes; %d errors, %d warnings" % (a.image, pn, len(changed), len(errors), len(warnings)))
    for e in errors:
        print("ERROR   " + e)
    for w in warnings:
        print("WARNING " + w)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()

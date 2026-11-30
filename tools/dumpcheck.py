#!/usr/bin/env python3
"""Identify an ECU flash dump against the stock images and say what fits it.

    python3 tools/dumpcheck.py my_ecu.bin                 # report as text
    python3 tools/dumpcheck.py my_ecu.bin --json out.json # the same as JSON as well
    python3 tools/dumpcheck.py my_ecu.bin --roms <folder> # stock images (default roms/)

For every stock image of the same size the dump is compared byte by byte, split by what the
stock image holds at each address (from the disassembly and calibration analysis of that image):
code (decoded instructions), calibration (tables and constants), vectors ($0000-$01FF) and the
rest. The image with the most equal code bytes is the match. The report gives:

- part number, revision letters and checksum of the dump (fixsum rule);
- the best match, its family (docs/en/porting.md), and whether its code is identical;
- the calibration items whose bytes differ from the match, by name;
- what that means for the R&D calibrations (edited/) and the ReCore family C patches, which need
  code identical to 05293148AA.

When no stock image has identical code (or with --deep) a shift-tolerant comparison follows
(tools/dumpmatch.py): every routine of every stock image of the same size is looked for anywhere in
the dump, also with other addresses and another RAM layout. It gives a score per image (routine
code found whole, partly changed routines by their matched fraction), where the key routines
(CalcFuelPulse, Lookup2D/3D, CalcBaseSpark) are in the dump, the code regions that moved, and the
calibration items located through the code that reads them, with their dump addresses and whether
their values differ. Checked on the stock images with the image and its family left out (A, B, C
and D dumps): every key routine it found was at its annotated address (CalcBaseSpark of family C is
not found against A or B), and 95-100 % of the located items were at their annotated addresses.

Read only: the dump is never changed. A dump that is not exactly 128 KiB or 256 KiB is reported
and not compared.
"""
import argparse, collections, glob, hashlib, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import gen_source as g
import dumpmatch

FAMILY = {"04887050": "A", "04887051": "A", "05293013AC": "B", "05293014AC": "B", "05007038": "C",
          "05293148AA": "C", "05269833AH": "D", "05269833AI": "E", "05269834AJ": "E", "05293190AC": "F",
          "05032017AA": "G"}
NOTE = {"04887050": "1996 FJ 2.0 DOHC automatic", "04887051": "1996 FJ 2.0 DOHC",
        "05293013AC": "1997 Eagle Talon, manual", "05293014AC": "1997 Eclipse, automatic",
        "05007038": "Mopar Performance P5007038 match (Neon 2.0 DOHC)", "05293148AA": "1998-99 Neon 2.0 SOHC, manual",
        "05269833AH": "1998 FJ 2.0 manual", "05269833AI": "1998 FJ 2.0 manual", "05269834AJ": "1998 FJ",
        "05293190AC": "1999 Eclipse, manual (reference)", "05032017AA": "copyright 1998"}
KIND = ("other", "code", "calibration", "calibration", "vectors")


def header(d):
    hdr = (d[0x202] << 8) | d[0x203]
    if hdr + 14 > len(d):
        return dict(header=None)
    pn = "".join("%02X" % b for b in d[hdr:hdr + 4])
    rev = "".join(chr(b) for b in d[hdr + 4:hdr + 6] if 0x41 <= b <= 0x5A)
    total = sum(d) & 0xFF
    return dict(header="$%05X" % hdr, part=pn + rev, checksum_ok=total == d[hdr + 3],
                checksum="sum $%02X, must be $%02X" % (total, d[hdr + 3]))


_cache = {}
_deep = {}


def classify(path):
    """Byte classes and calibration names of a stock image (cached)."""
    if path in _cache:
        return _cache[path]
    d = open(path, "rb").read()
    pn = os.path.splitext(os.path.basename(path))[0]
    own, ref = g.annotation_set(d, pn)
    extra = [(int(x, 16), "unreached") for x in own("analysis.json").get("unreached_code", [])]
    an = g.Analysis(d).run(extra=extra)
    names = g.Names(an, d, own, ref)
    cal = g.Calibration(d, an, names, own)
    cls = bytearray(len(d))
    item = {}
    for a, i in an.insn.items():
        cls[a:a + i.size] = bytes([1]) * i.size
    for a, it in cal.items.items():
        n = min(it["size"], len(d) - a)
        cls[a:a + n] = bytes([2]) * n
        for k in range(n):
            item[a + k] = it.get("name") or "$%05X" % a
    for a, v in cal.scalars.items():
        cls[a] = 3
        item[a] = v.get("name") or "$%05X" % a
    cls[0:0x200] = bytes([4]) * 0x200
    starts = {a: (it.get("name") or "$%05X" % a, it["size"]) for a, it in cal.items.items()}
    starts.update({a: (v.get("name") or "$%05X" % a, 1) for a, v in cal.scalars.items()})
    _cache[path] = (d, pn, cls, item)
    _deep[path] = (an, names, starts)
    return _cache[path]


def compare(dump, path):
    d, pn, cls, item = classify(path)
    tot, diff = collections.Counter(), collections.Counter()
    items = collections.OrderedDict()
    hdr = (d[0x202] << 8) | d[0x203]
    head = set(range(hdr, hdr + 16))
    for a in range(len(d)):
        k = KIND[cls[a]]
        tot[k] += 1
        if dump[a] != d[a]:
            diff[k] += 1
            if k == "calibration":
                items.setdefault(item[a], []).append(a)
            elif a in head:
                items.setdefault("(header: part number / checksum correction)", []).append(a)
            else:
                items.setdefault("(%s, unnamed: $%05X-$%05X)" % (k, a & ~0xF, (a & ~0xF) + 15), []).append(a)
    return dict(image=pn, family=FAMILY.get(pn, "?"), note=NOTE.get(pn, ""),
                code_equal=tot["code"] - diff["code"], code_total=tot["code"],
                differs={k: diff[k] for k in ("code", "calibration", "vectors", "other")},
                items=[dict(name=n, bytes=len(v), first="$%05X" % v[0]) for n, v in items.items()])


def verdict(best, dump):
    out = []
    same = best["differs"]["code"] == 0 and best["differs"]["vectors"] == 0
    if best["family"] == "C" and same:
        out.append("Same program as %s (family C). The R&D calibrations of edited/ (05007037-edited, "
                   "MIX-SOHC-MP-EGR) and the ReCore family C patches (targets/05293148AA) are built for "
                   "this program." % best["image"])
        if dump[0x0331] & 0x10:
            out.append("Options0331 bit 4 (development port) is SET: the ReCore family C patch must not be used.")
        else:
            out.append("Options0331 bit 4 (development port) is clear, as the ReCore family C patch requires.")
        if best["differs"]["calibration"]:
            out.append("Its calibration differs from %s in %d bytes (list below): it is another calibration of the "
                       "same program, for example another transmission or emissions variant. Compare it before "
                       "using a calibration built on %s." % (best["image"], best["differs"]["calibration"], best["image"]))
    elif same:
        out.append("Same program as %s (family %s). The family C calibrations and patches do not apply; "
                   "family %s tools and annotations do." % (best["image"], best["family"], best["family"]))
    else:
        out.append("No stock image with identical code: closest is %s (family %s), %d of %d code bytes equal. "
                   "Possibly another program revision; nothing built for the stock images applies without a "
                   "new comparison." % (best["image"], best["family"], best["code_equal"], best["code_total"]))
    return out


def deep(dump, refs):
    """Shift-tolerant comparison with every stock image of the same size (tools/dumpmatch.py)."""
    idx = dumpmatch.DumpIndex(dump)
    rows = []
    for p in refs:
        d, pn, _, _ = classify(p)
        an, names, starts = _deep[p]
        m = dumpmatch.match(an, names, idx, {a: v[0] for a, v in starts.items()})
        loc = []
        for a, (name, b) in sorted(m["located"].items()):
            n = starts[a][1]
            loc.append(dict(name=name, stock="$%05X" % a, dump="$%05X" % b, size=n,
                            equal=dump[b:b + n] == d[a:a + n]))
        pct = {k: round(100.0 * m["by_class"].get(k, 0) / m["total"], 1) if m["total"] else 0.0
               for k in ("same", "moved", "relocated", "remapped", "partial", "missing")}
        rows.append(dict(image=pn, family=FAMILY.get(pn, "?"), note=NOTE.get(pn, ""),
                         score=round(100.0 * m["score"], 1), percent=pct, routine_bytes=m["total"],
                         key_routines=dumpmatch.key_routines(m),
                         regions=[dict(stock="$%05X-$%05X" % (a, b), shift=sh) for a, b, sh in m["regions"]],
                         located=loc))
    rows.sort(key=lambda r: -r["score"])
    return rows


def deep_verdict(best):
    s = best["score"]
    if s >= 90:
        return ("Most of the program of %s (family %s) is in the dump, score %.1f%% (routine code found whole, "
                "partly changed routines by their matched fraction). Probably another revision of that program: anything built "
                "for %s must be ported with the address map below, not used as it is."
                % (best["image"], best["family"], s, best["image"]))
    if s >= 55:
        return ("Related to %s (family %s), score %.1f%%: a program with substantial "
                "changes. Porting needs a review of every changed routine." % (best["image"], best["family"], s))
    return ("Not close to any stock image (best %s, %.1f%%): an unknown program." % (best["image"], s))


def print_deep(rows):
    print("\nShift-tolerant comparison (percent of each image's routine code):")
    print("%-11s %-6s %6s  %6s %6s %9s %8s %7s %7s" % ("image", "family", "score", "same", "moved",
                                                       "relocated", "remapped", "partial", "missing"))
    for r in rows:
        p = r["percent"]
        print("%-11s %-6s %5.1f%%  %6.1f %6.1f %9.1f %8.1f %7.1f %7.1f" % (
            r["image"], r["family"], r["score"], p["same"], p["moved"], p["relocated"], p["remapped"],
            p["partial"], p["missing"]))
    best = rows[0]
    print("\n- " + deep_verdict(best))
    print("\nKey routines of %s in the dump:" % best["image"])
    for k in best["key_routines"]:
        print("  %-14s %s -> %s (%s)" % (k["name"], k["stock"], k["dump"] or "not found", k["cls"]))
    big = [g for g in best["regions"] if g["shift"]]
    print("\nCode regions that moved (stock range: shift), %d of %d regions:" % (len(big), len(best["regions"])))
    for g in big[:24]:
        print("  %s  %+d ($%X)" % (g["stock"], g["shift"], g["shift"] & 0xFFFFF))
    if len(big) > 24:
        print("  ... (%d more in the JSON)" % (len(big) - 24))
    loc = best["located"]
    moved = [x for x in loc if x["stock"] != x["dump"]]
    diff = [x for x in loc if not x["equal"]]
    print("\nCalibration items located through the code: %d (%d at another address, %d with other values)"
          % (len(loc), len(moved), len(diff)))
    for x in diff[:30]:
        print("  %-36s %s -> %s  %d bytes, values differ" % (x["name"], x["stock"], x["dump"], x["size"]))
    if len(diff) > 30:
        print("  ... (%d more in the JSON)" % (len(diff) - 30))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dump")
    ap.add_argument("--roms", default=os.path.join(ROOT, "roms"))
    ap.add_argument("--json")
    ap.add_argument("--deep", action="store_true",
                    help="run the shift-tolerant comparison even when an image has identical code")
    a = ap.parse_args()
    dump = open(a.dump, "rb").read()
    res = dict(file=os.path.basename(a.dump), size=len(dump), sha256=hashlib.sha256(dump).hexdigest())
    print("%s: %d bytes, sha256 %s" % (res["file"], len(dump), res["sha256"][:16]))
    if len(dump) not in (0x20000, 0x40000):
        print("Not a 128 KiB or 256 KiB image: not compared (check the read length and offset).")
        res["verdict"] = ["size"]
    else:
        res.update(header(dump))
        if res.get("header"):
            print("Part number %s (header %s), checksum %s: %s" % (
                res["part"], res["header"], res["checksum"], "OK" if res["checksum_ok"] else "WRONG"))
        else:
            print("No valid header pointer at $00202.")
        refs = [p for p in sorted(glob.glob(os.path.join(a.roms, "*.bin"))) if os.path.getsize(p) == len(dump)]
        rows = [compare(dump, p) for p in refs]
        rows.sort(key=lambda r: (-r["code_equal"], r["differs"]["calibration"]))
        res["matches"] = rows
        print("\n%-11s %-6s %-22s %s" % ("image", "family", "code bytes equal", "differing: calibration / vectors / other"))
        for r in rows:
            print("%-11s %-6s %8d of %-11d %d / %d / %d" % (r["image"], r["family"], r["code_equal"], r["code_total"],
                                                            r["differs"]["calibration"], r["differs"]["vectors"],
                                                            r["differs"]["other"]))
        if rows:
            best = rows[0]
            res["verdict"] = verdict(best, dump)
            print("\nBest match: %s, family %s (%s)" % (best["image"], best["family"], best["note"]))
            for line in res["verdict"]:
                print("- " + line)
            if best["items"]:
                items = best["items"]
                if best["differs"]["code"]:   # another program: the address-for-address list is noise
                    print("\nThe address-for-address item list is in the JSON only: the code differs, so "
                          "the shift-tolerant comparison below is the one to read.")
                    items = []
                else:
                    print("\nItems that differ from %s:" % best["image"])
                for it in items:
                    print("  %-40s %4d bytes from %s" % (it["name"], it["bytes"], it["first"]))
            if a.deep or best["differs"]["code"] or best["differs"]["vectors"]:
                res["deep"] = deep(dump, refs)
                print_deep(res["deep"])
    if a.json:
        json.dump(res, open(a.json, "w"), indent=1)


if __name__ == "__main__":
    main()

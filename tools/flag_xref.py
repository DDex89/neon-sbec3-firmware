#!/usr/bin/env python3
"""Check that annotation texts cite the right bits of a RAM flag byte for each image.

    python3 tools/flag_xref.py                      # EquipmentFlags, every image with sources
    python3 tools/flag_xref.py 04887050 --flag DriveFlags
    python3 tools/flag_xref.py 04887051 --src /tmp/gen/04887051   # sources generated elsewhere

Descriptions and bit texts are carried from the reference image (05293190AC) by tools/port.py,
and the bit layout of a flag byte can differ between families (EquipmentFlags does: the
speed control, A/C and power steering bits are 5, 6 and 7 in family A, 6, 7 and 2 elsewhere).
For one image this reads its sources and its annotations (annotations/ports/<PN>/, the reference
files for 05293190AC) and reports:

- a table or constant whose description cites "<FLAG> bit N" while no routine that reads the item
  tests or sets bit N of the flag byte;
- a bit of the flag byte whose text names it as used while no instruction sets, clears or tests
  it (the text should say it is not used);
- a bit that is used in the code but has no text.

The flag accesses are the bit instructions (BSET, BCLR, BRSET, BRCLR) on the byte by name and
any other instruction naming it (counted as touching every bit). Exit status 1 when anything is
reported. Executable code and calibration values are not read beyond the sources.
"""
import argparse
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = "05293190AC"


def routines(src):
    out = {}
    for f in sorted(os.listdir(src)):
        if not re.match(r"bank\d\.asm$", f):
            continue
        rout = "?"
        for line in open(os.path.join(src, f), encoding="utf-8"):
            h = re.match(r"; (\w+) \(\$([0-9A-F]{5})\)", line)
            if h:
                rout = h.group(1)
                out.setdefault(rout, [])
                continue
            if line.startswith(";") or not line.strip():
                continue
            out.setdefault(rout, []).append(line.split(";")[0])
    return out


def flag_bits(lines, flag):
    """Bits of `flag` touched in these code lines."""
    bits = set()
    for code in lines:
        if not re.search(r"\b%s\b" % flag, code):
            continue
        m = re.search(r"\b(BRSET|BRCLR|BSET|BCLR)\s+[<>]?%s,Z,#\$([0-9A-F]+)" % flag, code)
        if m:
            v = int(m.group(2), 16)
            bits |= {b for b in range(8) if v >> b & 1}
        else:
            bits |= set(range(8))
    return bits


def check(pn, src, flag):
    ann = os.path.join(ROOT, "annotations") if pn == REF else os.path.join(ROOT, "annotations", "ports", pn)
    tables = json.load(open(os.path.join(ann, "tables.json"), encoding="utf-8"))
    bitsj = json.load(open(os.path.join(ann, "bits.json"), encoding="utf-8"))
    R = routines(src)
    used = flag_bits([l for ls in R.values() for l in ls], flag)
    problems = []
    for part in ("tables", "scalars", "special"):
        for k, v in tables.get(part, {}).items():
            cited = {int(n) for n in re.findall(r"\b%s bits? (\d)" % flag, v.get("desc", ""))}
            if not cited:
                continue
            name = v["name"]
            users = [r for r, ls in R.items() if any(re.search(r"\b%s\b" % name, l) for l in ls)]
            tested = set()
            for r in users:
                tested |= flag_bits(R[r], flag)
            for n in sorted(cited - tested):
                problems.append("%s: %s cites %s bit %d; read in %s, which test bits %s"
                                % (pn, name, flag, n, ", ".join(u for u in users if u != "?") or "no routine",
                                   sorted(tested) or "none"))
    # as in gen_source.py: a port's text for the byte replaces the reference text as a whole
    texts = bitsj.get(flag) or json.load(open(os.path.join(ROOT, "annotations", "bits.json"),
                                               encoding="utf-8")).get(flag, {})
    for b in range(8):
        t = texts.get(str(b))
        if b not in used and t and "not used" not in t:
            problems.append("%s: %s bit %d text says '%s' but no instruction touches the bit" % (pn, flag, b, t[:80]))
        if b in used and not t:
            problems.append("%s: %s bit %d is used but has no text" % (pn, flag, b))
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("images", nargs="*")
    ap.add_argument("--flag", default="EquipmentFlags")
    ap.add_argument("--src", help="source directory (default src/<PN>); only with one image")
    a = ap.parse_args()
    images = a.images or sorted(d for d in os.listdir(os.path.join(ROOT, "src"))
                                if os.path.isdir(os.path.join(ROOT, "src", d)))
    problems = []
    for pn in images:
        src = a.src if a.src else os.path.join(ROOT, "src", pn)
        p = check(pn, src, a.flag)
        problems += p
        print("%s: %s" % (pn, "%d problem(s)" % len(p) if p else "ok"))
    for p in problems:
        print("  " + p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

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
  it (the text should say it is not used; a bit reached only through a pointer to a RAM block, as
  the per-bank O2 blocks are, says "through the block pointer");
- a bit that is used in the code but has no text;
- a bit whose text is the reference text while the reference routines that use that bit use
  another bit of the byte here, and none of them uses this bit (the bit layout of the byte moved;
  checked when the reference sources are present, src/05293190AC). A family text written for the
  image (a bit text that differs from the reference one) is not checked this way.

--all checks every RAM byte that a bit instruction uses, except the fault bitmaps (FaultSetNN,
FaultMemNN, whose bit texts come from the fault table), the MonRecord bytes, the shared work bytes
(ScratchN, TempNNN: each routine gives their bits its own meaning, described at the use) and the
MCU registers (upper-case names, whose bit texts are the hardware definitions); there a bit
without text is reported only when a bit instruction uses it (a whole-byte load or store does not
count, since most such bytes are counters or values, and neither does a bit instruction with the
mask #$FF, which tests or writes the whole byte: BRCLR #$FF is a zero test of a counter or a value).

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


def bit_users(R, flag, whole=True):
    """bit -> routines using it in a bit instruction (BSET, BCLR, BRSET, BRCLR); with whole=False
    an instruction with the mask #$FF (a test or write of the whole byte) does not count."""
    out = {}
    for r, ls in R.items():
        for code in ls:
            m = re.search(r"\b(BRSET|BRCLR|BSET|BCLR)\s+[<>]?%s,Z,#\$([0-9A-F]+)" % flag, code)
            if m:
                v = int(m.group(2), 16)
                if v == 0xFF and not whole:
                    continue
                for b in range(8):
                    if v >> b & 1:
                        out.setdefault(b, set()).add(r)
    return out


def layout(pn, R, flag, texts, ref_R, ref_texts):
    """Bits whose reference text stayed while the reference routines moved to another bit."""
    if ref_R is None:
        return []
    here, there = bit_users(R, flag), bit_users(ref_R, flag)
    problems = []
    for b in range(8):
        t = texts.get(str(b))
        if not t or t != ref_texts.get(str(b)) or not there.get(b) or here.get(b, set()) & there[b]:
            continue
        moved = sorted((len(here.get(m, set()) & there[b]), m) for m in range(8) if m != b)[-1]
        if moved[0]:
            m = moved[1]
            problems.append("%s: %s bit %d has the reference text '%s', but its reference routines (%s) use bit %d here"
                            % (pn, flag, b, t[:60], ", ".join(sorted(here[m] & there[b])), m))
    return problems


def only(R, name):
    """The routines reduced to the code lines that name `name` (speeds up the per-flag checks)."""
    out = {}
    for r, ls in R.items():
        k = [l for l in ls if name in l]
        if k:
            out[r] = k
    return out


def check(pn, src, flag, ref_R=None, R=None, bit_only=False):
    ann = os.path.join(ROOT, "annotations") if pn == REF else os.path.join(ROOT, "annotations", "ports", pn)
    tables = json.load(open(os.path.join(ann, "tables.json"), encoding="utf-8"))
    bitsj = json.load(open(os.path.join(ann, "bits.json"), encoding="utf-8"))
    R = routines(src) if R is None else R
    full = R
    R = only(R, flag)
    if ref_R is not None:
        ref_R = only(ref_R, flag)
    used = flag_bits([l for ls in R.values() for l in ls], flag)
    problems = []
    for part in ("tables", "scalars", "special"):
        for k, v in tables.get(part, {}).items():
            cited = {int(n) for n in re.findall(r"\b%s bits? (\d)" % flag, v.get("desc", ""))}
            if not cited:
                continue
            name = v["name"]
            users = [r for r, ls in full.items() if any(re.search(r"\b%s\b" % name, l) for l in ls)]
            tested = set()
            for r in users:
                tested |= flag_bits(R.get(r, []), flag)
            for n in sorted(cited - tested):
                problems.append("%s: %s cites %s bit %d; read in %s, which test bits %s"
                                % (pn, name, flag, n, ", ".join(u for u in users if u != "?") or "no routine",
                                   sorted(tested) or "none"))
    # as in gen_source.py: a port's text for the byte replaces the reference text as a whole
    texts = bitsj.get(flag) or json.load(open(os.path.join(ROOT, "annotations", "bits.json"),
                                               encoding="utf-8")).get(flag, {})
    bitwise = set(bit_users(R, flag, whole=False))
    for b in range(8):
        t = texts.get(str(b))
        if b not in used and t and "not used" not in t and "through the block pointer" not in t:
            problems.append("%s: %s bit %d text says '%s' but no instruction touches the bit" % (pn, flag, b, t[:80]))
        if b in (bitwise if bit_only else used) and not t:
            problems.append("%s: %s bit %d is used but has no text" % (pn, flag, b))
    if pn != REF:
        ref_texts = json.load(open(os.path.join(ROOT, "annotations", "bits.json"), encoding="utf-8")).get(flag, {})
        problems += layout(pn, R, flag, texts, ref_R, ref_texts)
    return problems


def all_flags(src):
    """RAM bytes used by bit instructions, without the fault bitmaps and MonRecord bytes."""
    names = set()
    for ls in routines(src).values():
        for code in ls:
            m = re.search(r"\b(?:BRSET|BRCLR|BSET|BCLR)\s+[<>]?([A-Za-z_]\w*),Z,#", code)
            if m:
                names.add(m.group(1))
    # upper-case names are the MCU registers, whose bit texts are the hardware definitions
    return sorted(n for n in names
                  if not re.match(r"(FaultSet|FaultMem)[0-9A-F]{2}$|MonRecord|Scratch[0-9A-F]$|Temp[0-9A-F]{3}$|[A-Z0-9_]+$", n))


def selftest():
    """Synthetic cases for the bit-layout check (no sources needed); python3 tools/flag_xref.py --selftest"""
    ref = {"BusTxStart": [" BSET >Flags,Z,#$02"], "Irq4": [" BCLR >Flags,Z,#$02"], "Rx": [" BSET >Flags,Z,#$20"]}
    texts = {"1": "message sent (BusTxStart, Irq4)", "5": "request taken (Rx)"}
    assert bit_users(ref, "Flags") == {1: {"BusTxStart", "Irq4"}, 5: {"Rx"}}
    moved = {"BusTxStart": [" BSET >Flags,Z,#$10"], "Irq4": [" BCLR >Flags,Z,#$10"], "Rx": [" BSET >Flags,Z,#$20"]}
    p = layout("X", moved, "Flags", texts, ref, texts)
    assert len(p) == 1 and "bit 1" in p[0] and "use bit 4 here" in p[0], p
    assert layout("X", ref, "Flags", texts, ref, texts) == []
    assert layout("X", moved, "Flags", dict(texts, **{"1": "family text"}), ref, texts) == []
    assert layout("X", ref, "Flags", texts, None, texts) == []
    zero = {"Count": [" BRCLR >Flags,Z,#$FF,L1", " BSET >Flags,Z,#$01"]}
    assert bit_users(zero, "Flags") == {b: {"Count"} for b in range(8)}
    assert bit_users(zero, "Flags", whole=False) == {0: {"Count"}}
    print("selftest ok")
    return 0


def main():
    if "--selftest" in sys.argv[1:]:
        return selftest()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("images", nargs="*")
    ap.add_argument("--flag", default="EquipmentFlags")
    ap.add_argument("--all", action="store_true", help="every flag byte (see above) instead of --flag")
    ap.add_argument("--src", help="source directory (default src/<PN>); only with one image")
    a = ap.parse_args()
    images = a.images or sorted(d for d in os.listdir(os.path.join(ROOT, "src"))
                                if os.path.isdir(os.path.join(ROOT, "src", d)))
    ref_src = os.path.join(ROOT, "src", REF)
    ref_R = routines(ref_src) if os.path.isdir(ref_src) else None
    problems = []
    for pn in images:
        src = a.src if a.src else os.path.join(ROOT, "src", pn)
        p = []
        R = routines(src)
        for flag in (all_flags(src) if a.all else [a.flag]):
            p += check(pn, src, flag, ref_R, R, bit_only=a.all)
        problems += p
        print("%s: %s" % (pn, "%d problem(s)" % len(p) if p else "ok"))
    for p in problems:
        print("  " + p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

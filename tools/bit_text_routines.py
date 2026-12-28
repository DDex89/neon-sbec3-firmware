#!/usr/bin/env python3
"""Check the routines that bit texts cite against the code of each image.

    python3 tools/bit_text_routines.py                 # every image with sources
    python3 tools/bit_text_routines.py 05269854 -v     # also list the confirmed citations

Bit texts ("bit 5: WOT mode: set by DetectWot ...; selects ... (CalcFuelPulse)") are written once
and carried to every image by tools/port.py and the family overlays. For each image this reads
the bit texts as they stand in its src/<PN>/00_equates.asm and, for every routine name a text
cites (outside a clause about another image, "(05293190AC: ...)", and not in a text that starts
"not used"; names with an underscore, such as Isr_GPT_IC1, are not checked), checks that the routine, in this image, touches that bit of that byte: a bit instruction
(BSET, BCLR, BRSET, BRCLR) whose mask has the bit, or any other instruction that names the byte
(counted as touching every bit). Routines it calls are followed two levels deep (a text may name
the routine that owns the work). Reported:

- not here: the cited routine has no label in this image;
- does not touch: the routine exists, but neither it nor its callees (two levels) use the bit,
  and none of them writes or tests memory through X or Y either.

A citation whose routine (or a callee) reaches memory through X or Y is counted apart as "indexed,
not checked": the bit may be reached through a computed address (ObdMonitorMain and the monitor
status bytes, for example). Each report is a place to read the code, not a verdict. Exit status 1
when anything is reported.
"""
import argparse
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGES = ("04887050", "05293013AC", "05269854", "05007038", "05293148AA", "05293190AC", "05269833AH",
          "05269833AI", "05032017AA")
BITOP = re.compile(r"\b(BRSET|BRCLR|BSET|BCLR)\s+[<>]?(\w+),Z,#\$([0-9A-F]+)")
CALL = re.compile(r"\b(JSR|BSR|LBSR|JMP|BRA|LBRA)\s+[<>]?(\w+)")


def routines(src):
    """{routine: [code lines]} by routine header."""
    out, rout = {}, None
    for f in sorted(os.listdir(src)):
        if not re.match(r"bank\d\.asm$", f):
            continue
        for line in open(os.path.join(src, f), encoding="utf-8"):
            h = re.match(r"; (\w+) \(\$([0-9A-F]{5})\)\s*$", line)   # code routines; data headers carry more text
            if h:
                rout = h.group(1)
                out.setdefault(rout, [])
                continue
            if re.match(r"; \w+ \(\$[0-9A-F]{5}\)", line):
                rout = None                                            # a table or data block
            if rout is None or line.startswith(";") or not line.strip():
                continue
            out[rout].append(line.split(";")[0])
    return out


def bit_texts(src):
    """[(byte name, bit, text)] from 00_equates.asm."""
    out, byte = [], None
    for line in open(os.path.join(src, "00_equates.asm"), encoding="utf-8"):
        m = re.match(r"^(\w+)\s+equ\s+\$", line)
        if m:
            byte = m.group(1)
            continue
        m = re.match(r"^;\s+bit (\d): (.*)$", line)
        if m and byte:
            out.append((byte, int(m.group(1)), m.group(2)))
    return out


def touches(lines, byte):
    bits = set()
    for code in lines:
        if not re.search(r"\b%s\b" % byte, code):
            continue
        m = BITOP.search(code)
        if m and m.group(2) == byte:
            v = int(m.group(3), 16)
            bits |= {b for b in range(8) if v >> b & 1}
        else:
            bits |= set(range(8))
    return bits


INDEXED = re.compile(r"\b(BSET|BCLR|BRSET|BRCLR|BSETW|BCLRW|STAA|STAB|STD|STE|STW|CLR|CLRW|INC|DEC|COM|LDAA|LDAB|LDD|TST|TSTW)\s+[^;]*,[XY]\b")


def callees(R, r, depth):
    seen, front = {r}, [r]
    for _ in range(depth):
        nxt = []
        for x in front:
            for code in R.get(x, []):
                m = CALL.search(code)
                if m and m.group(2) in R and m.group(2) not in seen:
                    seen.add(m.group(2))
                    nxt.append(m.group(2))
        front = nxt
    return seen


def own_part(text):
    """The text without its clauses about another image ("(05293190AC: ...)", "(in 05293190AC ...)")."""
    out, depth, skip = [], 0, None
    i = 0
    while i < len(text):
        if skip is None and re.match(r"\((?:in )?0[45]\d{6}", text[i:]):
            skip = depth
        c = text[i]
        if c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if skip is not None and depth == skip:
                skip = None
                i += 1
                continue
        if skip is None:
            out.append(c)
        i += 1
    return "".join(out)


def check(pn, verbose=False):
    src = os.path.join(ROOT, "src", pn)
    R = routines(src)
    names = set(R)
    problems, confirmed, indexed = [], 0, []
    for byte, bit, text in bit_texts(src):
        if text.startswith("not used"):
            continue
        cited = [w for w in dict.fromkeys(re.findall(r"\b([A-Z][a-z]+(?:[A-Z0-9][a-z0-9]*)+)\b", own_part(text)))
                 if w != byte]
        for r in cited:
            if r not in names:
                # a word that is a routine in some image but not here
                if r in ALL_ROUTINES:
                    problems.append("%s: %s bit %d cites %s, which is not a routine here: %s" % (pn, byte, bit, r, text[:90]))
                continue
            reach = callees(R, r, 2)
            if any(bit in touches(R[x], byte) for x in reach):
                confirmed += 1
                if verbose:
                    print("%s: %s bit %d: %s ok" % (pn, byte, bit, r))
            elif any(INDEXED.search(code) for x in reach for code in R[x]):
                indexed.append("%s: %s bit %d cites %s (indexed, not checked)" % (pn, byte, bit, r))
            else:
                problems.append("%s: %s bit %d cites %s, which does not touch the bit (nor its callees): %s"
                                % (pn, byte, bit, r, text[:90]))
    return problems, confirmed, indexed


ALL_ROUTINES = set()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("images", nargs="*")
    ap.add_argument("-v", "--verbose", action="store_true")
    a = ap.parse_args()
    images = [pn for pn in (a.images or IMAGES) if os.path.exists(os.path.join(ROOT, "src", pn, "00_equates.asm"))]
    for pn in IMAGES:
        if os.path.exists(os.path.join(ROOT, "src", pn)):
            ALL_ROUTINES.update(routines(os.path.join(ROOT, "src", pn)))
    bad = 0
    for pn in images:
        problems, confirmed, indexed = check(pn, a.verbose)
        print("%s: %d cited routines confirmed, %d indexed (not checked), %d reported" % (pn, confirmed, len(indexed), len(problems)))
        if a.verbose:
            for p in indexed:
                print("  " + p)
        for p in problems:
            print("  " + p)
        bad += len(problems)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

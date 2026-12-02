#!/usr/bin/env python3
"""List the FaultTable rows of an image: P-code, blink code, attribute bits, reporting routines.

Each FaultTable row is ten bytes (row, trigger count, blink code, attributes, mask, byte offset,
P-code BCD, two unused bytes). Attribute bit 7 is the report gate checked by ReportFault (a row
with it clear is never reported), bit 6 counts the fault for the MIL and captures a freeze frame,
bit 5 sets the charge-lamp flag. Routines are the ones whose code loads the row address as an
immediate (LDY #row before ReportFault/ReportPass, or an argument for a reporting helper); rows
without one are reported through a table of row addresses.

    python3 tools/fault_rows.py 05293013AC [--all] [--markdown]
"""
import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def rows(pn):
    image = (ROOT / "roms" / (pn + ".bin")).read_bytes()
    src = {b: (ROOT / "src" / pn / (b + ".asm")).read_text() for b in ("bank0", "bank1")}
    m = re.search(r"; FaultTable \(\$([0-9A-F]+)\): (\d+) rows", src["bank0"])
    table, count = int(m.group(1), 16), int(m.group(2))
    refs = {}
    for text in src.values():
        routine = "?"
        for line in text.split("\n"):
            h = re.match(r"; (\w+) \(\$([0-9A-F]{5})\)", line)
            if h:
                routine = h.group(1)
                continue
            if line.startswith(";"):
                continue
            for v in re.findall(r"#\$([0-9A-F]{4})\b", line):
                a = int(v, 16)
                if table <= a < table + 10 * count and (a - table) % 10 == 0:
                    refs.setdefault(a, set()).add(routine)
    out = []
    for i in range(count):
        a = table + 10 * i
        r = image[a:a + 10]
        code = (r[6] << 8) | r[7]
        out.append(dict(addr=a, row=r[0], blink=r[2], attr=r[3], code=code,
                        routines=sorted(refs.get(a, ()))))
    return table, out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image")
    ap.add_argument("--all", action="store_true", help="also rows without P-code and report gate")
    ap.add_argument("--markdown", action="store_true")
    a = ap.parse_args()
    table, out = rows(a.image)
    sel = [r for r in out if a.all or r["code"] or r["attr"] & 0x80]
    if a.markdown:
        print("| Code | Blink | Row | Attr | Reported | Routines |")
        print("|---|---|---|---|---|---|")
    for r in sel:
        code = "P%04X" % r["code"] if r["code"] else "-"
        flags = ("R" if r["attr"] & 0x80 else ".") + ("M" if r["attr"] & 0x40 else ".") + ("C" if r["attr"] & 0x20 else ".")
        who = ", ".join(r["routines"]) or "(row table)"
        if a.markdown:
            print("| %s | %02X | $%04X | $%02X %s | %s | %s |" % (
                code, r["blink"], r["addr"], r["attr"], flags, "yes" if r["attr"] & 0x80 else "no", who))
        else:
            print("%-6s blink %02X  $%04X  attr $%02X %s  %s" % (code, r["blink"], r["addr"], r["attr"], flags, who))
    if not a.markdown:
        print("%s: FaultTable $%04X, %d rows listed, %d with the report gate" % (
            a.image, table, len(sel), sum(1 for r in sel if r["attr"] & 0x80)))


if __name__ == "__main__":
    main()

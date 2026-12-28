#!/usr/bin/env python3
"""Who reaches the OBD condition lists, and who writes what each list entry tests (per image).

    python3 tools/obd_condition_writers.py                 # every image with sources and a build
    python3 tools/obd_condition_writers.py 05269854 --all  # also list entries with direct writers
    python3 tools/obd_condition_writers.py --json out.json

Reads build/<PN>.bin (python3 tools/build.py first; no ROM file is needed) and the condition lists
that gen_source.py lays out in src/<PN>/bank*.asm. Two questions:

1. Paths into ConditionTable: every call, and where the list pointer in Y comes from. An immediate
   LDY #list is a direct path; LDY n,X inside ObdMonitorMain takes the pointer from the monitor
   table row (+8, +A, +C: lists 1, 2, 3). Anything else is reported as unresolved.
2. Writers of each tested byte: the direct Z-relative writes of the bits the entry tests (bit
   instructions with an overlapping mask, or any byte or word store). A byte without such a writer
   is assigned to a known indexed writer when it is a monitor status byte (ObdMonitorMain writes
   the row's status byte through the address in the table) or a fault byte (FaultSet/FaultMem,
   written by the fault reporting code through computed addresses). What is left is reported as
   having no writer found; those entries need a manual look. A bit test whose bits the direct code
   only sets or only clears is reported too (with no indexed writer such an entry is constant), and
   so is an entry with mask 0, which always holds.

Also checks that every entry's test code is one of the four that ConditionTable's jump table
handles (0, 2, 4, 6). Static analysis of the decoded code only: it does not prove that a computed
store elsewhere never reaches a byte.
"""
import argparse
import collections
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from xref import Xref  # noqa: E402

IMAGES = ("04887050", "05293013AC", "05269854", "05007038", "05293148AA", "05293190AC", "05269833AH",
          "05269833AI", "05032017AA")
OPS = {0: "clear", 2: "all set", 4: "above", 6: "below"}


def source(pn):
    lines = []
    for f in sorted(glob.glob(os.path.join(ROOT, "src", pn, "bank*.asm"))):
        lines += open(f, encoding="utf-8").read().split("\n")
    return lines


def equates(pn):
    """RAM names: the annotation set of the image, then the names its source uses."""
    names = {}
    ann = os.path.join(ROOT, "annotations", "ram.json" if pn == "05293190AC" else os.path.join("ports", pn, "ram.json"))
    if os.path.exists(ann):
        for k, v in json.load(open(ann, encoding="utf-8")).items():
            if not k.startswith("_") and isinstance(v, str):
                names[int(k, 16)] = v
    for line in open(os.path.join(ROOT, "src", pn, "00_equates.asm"), encoding="utf-8"):
        m = re.match(r"^(\w+)\s+equ\s+\$([0-9A-F]+)", line)
        if m:
            names[int(m.group(2), 16)] = m.group(1)
    return names


def lists(lines):
    """{list address: (name, [users], [(offset, op, value)])} from the generated source."""
    out = {}
    for i, line in enumerate(lines):
        m = re.match(r"^; (\w+) \(\$([0-9A-F]+)\): condition list, (\d+) entries", line)
        if not m:
            continue
        users = []
        j = i + 1
        while lines[j].startswith("; Used by"):
            users.append(lines[j][len("; Used by "):])
            j += 1
        while not lines[j].strip().startswith("dc.b"):
            j += 1
        count = int(lines[j].split()[1].split(",")[0][1:], 16)
        assert count == int(m.group(3))
        entries = []
        for k in range(count):
            b = [int(x[1:], 16) for x in lines[j + 1 + k].split(";")[0].split(None, 1)[1].split(",")]
            assert len(b) == 4
            entries.append(((b[0] << 8) | b[1], b[2], b[3]))
        out[int(m.group(2), 16)] = (m.group(1), users, entries)
    return out


def labels(lines):
    """{label: address} for code labels with an address in their header or name."""
    out = {}
    for line in lines:
        m = re.match(r"^; (\w+) \(\$([0-9A-F]+)\)", line)
        if m:
            out[m.group(1)] = int(m.group(2), 16)
    return out


def touched(ins, off):
    """Bit mask of RAM byte off that the write instruction ins changes."""
    v = dict(ins.vals)
    base = v.get("ff", v.get("gggg"))
    if ins.mn in ("BSET", "BCLR"):
        return v["mm"]
    if ins.mn in ("BSETW", "BCLRW"):
        m = v.get("mmmm", v.get("mm"))
        return (m >> 8) & 0xFF if off == base else m & 0xFF
    return 0xFF


def scan(pn):
    data = open(os.path.join(ROOT, "build", pn + ".bin"), "rb").read()
    lines = source(pn)
    names = equates(pn)
    lab = labels(lines)
    xr = Xref(data)
    an = xr.an
    rev = {a: n for n, a in lab.items()}
    cond = lab.get("ConditionTable")
    report = dict(image=pn, paths=[], entries=[], bad_ops=[])
    if cond is None:
        report["note"] = "no ConditionTable label"
        return report
    obd_main = lab.get("ObdMonitorMain")
    order = sorted(an.insn)
    index = {a: n for n, a in enumerate(order)}
    # 1. paths into ConditionTable
    for a in order:
        ins = an.insn[a]
        if ins.mn not in ("JSR", "BSR", "LBSR") or ins.target() != cond:
            continue
        src = None
        for b in reversed(order[max(0, index[a] - 12):index[a]]):
            p = an.insn[b]
            if p.mn == "LDY":
                v = dict(p.vals)
                if "jjkk" in v:
                    src = "immediate %s" % rev.get(v["jjkk"], "$%04X" % v["jjkk"])
                elif p.mode.startswith("IND") and p.mode.endswith("X"):
                    src = "monitor row +%X" % v.get("ff", v.get("gggg", 0))
                else:
                    src = "LDY %s" % p.mode
                break
        owner = xr.owner(a)
        report["paths"].append(dict(site="$%05X" % a, routine=rev.get(owner, "$%05X" % (owner or 0)),
                                    pointer=src or "unresolved",
                                    table_driven=bool(src and src.startswith("monitor row") and owner == obd_main)))
    # 2. writers of each tested byte
    for la, (lname, users, entries) in sorted(lists(lines).items()):
        for off, op, val in entries:
            if op not in OPS:
                report["bad_ops"].append(dict(list=lname, offset="$%04X" % off, op=op))
            mask = val if op in (0, 2) else 0xFF
            direct = collections.defaultdict(set)
            sets = clears = False
            for a, ins, kind in xr.ram.get(off, []):
                if "w" in kind and touched(ins, off) & mask:
                    owner = xr.owner(a)
                    direct[rev.get(owner, "$%05X" % (owner or 0))].add("$%05X %s" % (a, ins.mn))
                    sets |= not ins.mn.startswith("BCLR")
                    clears |= not ins.mn.startswith("BSET")
            name = names.get(off, "$%04X" % off)
            if op in (0, 2) and not mask:
                how = "tests no bit (always holds)"
            elif direct and op in (0, 2) and not (sets and clears):
                # a bit test whose bits the direct code only sets or only clears
                how = "direct, %s only" % ("set" if sets else "clear")
            elif direct:
                how = "direct"
            elif name.startswith("MonStatus"):
                how = "ObdMonitorMain row status (indexed)"
            elif name.startswith(("FaultSet", "FaultMem")):
                how = "fault reporting (indexed)"
            else:
                how = "no writer found"
            report["entries"].append(dict(list=lname, users=users, offset="$%04X" % off, name=name,
                                          test=OPS.get(op, "op %d" % op), value="$%02X" % val, writers=how,
                                          direct={k: sorted(v) for k, v in sorted(direct.items())}))
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("images", nargs="*")
    ap.add_argument("--all", action="store_true", help="also print entries with direct writers")
    ap.add_argument("--json")
    a = ap.parse_args()
    out = []
    for pn in a.images or IMAGES:
        if not os.path.exists(os.path.join(ROOT, "build", pn + ".bin")):
            print("%s: no build/%s.bin, skipped" % (pn, pn))
            continue
        r = scan(pn)
        out.append(r)
        kinds = collections.Counter(e["writers"] for e in r["entries"])
        print("%s: %d paths into ConditionTable (%d table-driven, %d unresolved); %d entries: %s; "
              "%d unknown test codes" % (
                  pn, len(r["paths"]), sum(p["table_driven"] for p in r["paths"]),
                  sum(p["pointer"] == "unresolved" for p in r["paths"]), len(r["entries"]),
                  ", ".join("%s %d" % kv for kv in sorted(kinds.items())), len(r["bad_ops"])))
        for p in r["paths"]:
            print("  path %s in %s: %s" % (p["site"], p["routine"], p["pointer"]))
        seen = set()
        for e in r["entries"]:
            if e["writers"] != "direct" or a.all:
                key = (e["name"], e["test"], e["value"], e["writers"])
                if key in seen:
                    continue
                seen.add(key)
                print("  %-26s %-8s %s: %s%s" % (e["name"], e["test"], e["value"], e["writers"],
                                                 " " + "; ".join("%s %s" % (k, ", ".join(v)) for k, v in
                                                                e["direct"].items()) if a.all and e["direct"] else ""))
    if a.json:
        json.dump(out, open(a.json, "w"), indent=1)


if __name__ == "__main__":
    main()

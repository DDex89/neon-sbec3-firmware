#!/usr/bin/env python3
"""Entry limits for the XDF from the code that reads each calibration item.

    python3 tools/xdf_limits.py roms/04887050.bin [roms/05293013AC.bin ...] [--write] [--report docs]

For every table (its Lookup call sites) and every constant (its EXT readers) of an image the value is
followed forward through the reading code: the registers that hold it (A/B after a lookup, which
returns the result in both), transfers (TAB, TBA, SXT, TDE, XGDX ...), stores to RAM and, one step on,
the readers of that RAM byte, and returns to the callers of the reading routine (two levels). Along
the way the walk records how the firmware uses the value:

The RAM step is taken only for a byte that nothing else writes (all its writers are stores of this
item's value), so a shared scratch byte does not carry the uses of other values over.

- signed: SXT of it, a signed overflow test (BVC/BVS) right after adding it, or a signed branch (BGT/BGE/BLT/BLE/BMI/BPL/BVS/BVC) after a compare or test of it;
- unsigned: zero extension (CLRA with it in B), MUL/EMUL, an unsigned branch (BHI/BLS/BCC/BCS) after a
  compare of it;
- clamp: CMP #k of it, a conditional branch, then LD #k into the same register (the value is cut at k);
- divisor: it ends in X before IDIV/EDIV/EDIVS/FDIV (no limit when a BEQ/BNE on the way may skip the
  division for 0, as PurgeFuelBase's reader does).

Only uses of the value itself count ("direct"); after arithmetic on it the walk goes on but marks
later findings as derived, and they are reported, not applied. Limits written (raw, per image, to
annotations/xdf_limits.json "auto"; hand entries there win):

- a constant read signed (or unsigned) against its storage: shown that way, full byte range;
- a table interpolated unsigned but read signed (PartThrottleSpark, sign-extended in CalcSpark): shown
  signed and kept on the side of zero the stock cells are on ($00-$7F, or -128..-1 when every stock cell
  is negative; free when they are all 0, then tools/calcheck.py checks that all cells keep one sign);
  a table interpolated signed but read unsigned: $00-$7F, the only values both readings agree on;
- a direct clamp: the range cut at k (only when every read clamps the same way);
- a direct divisor: lowest raw value 1.

Unit check (--units, and a section of the report): every item that is compared with a RAM variable
(CMP of it against the variable, or of the variable against it) or stored to one is grouped by that
variable (scratch bytes Scratch*/Temp*/Lookup* left out); where at least two items with a unit agree and
they are the majority, an item with another unit is a mismatch and an item left raw is a suggestion.

The walk is linear (fall-through at conditional branches, BRA followed) and short (16 instructions per
path); items it cannot follow keep their storage range. The report lists every finding with its
address so that each limit can be checked against the code.
"""
import argparse, collections, json, os, re, sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from analyse import Analysis
from gen_source import Calibration, Names, annotation_set, load
from xref import Xref

SIGNED_BR = {"BGT", "BGE", "BLT", "BLE", "BMI", "BPL", "BVS", "BVC",
             "LBGT", "LBGE", "LBLT", "LBLE", "LBMI", "LBPL", "LBVS", "LBVC"}
UNSIGNED_BR = {"BHI", "BLS", "BCC", "BCS", "LBHI", "LBLS", "LBCC", "LBCS"}
COND_BR = SIGNED_BR | UNSIGNED_BR | {"BEQ", "BNE", "LBEQ", "LBNE"}
STOP = {"RTI", "JMP", "SWI", "BGND", "WAI", "LPSTOP"}
REG8 = {"A", "B"}
LOAD_REG = {"LDAA": "A", "LDAB": "B", "LDD": "D", "LDE": "E", "LDX": "X", "LDY": "Y"}
CMP_REG = {"CMPA": "A", "CMPB": "B", "CPD": "D", "CPE": "E", "CPX": "X", "TSTA": "A", "TSTB": "B",
           "TSTD": "D", "TSTE": "E"}
ARITH_A = {"ADDA", "SUBA", "ADCA", "SBCA", "ANDA", "ORAA", "EORA", "ASLA", "ASRA", "LSRA", "ROLA", "RORA",
           "NEGA", "COMA", "INCA", "DECA", "ABA", "SBA"}
ARITH_B = {"ADDB", "SUBB", "ADCB", "SBCB", "ANDB", "ORAB", "EORB", "ASLB", "ASRB", "LSRB", "ROLB", "RORB",
           "NEGB", "COMB", "INCB", "DECB"}
ARITH_D = {"ADDD", "SUBD", "ADCD", "SBCD", "ANDD", "ORD", "EORD", "ASLD", "ASRD", "LSRD", "ROLD", "RORD",
           "NEGD", "COMD", "INCD", "DECD", "ADE", "SDE"}
ARITH_E = {"ADDE", "SUBE", "ADCE", "SBCE", "ANDE", "ORE", "EORE", "ASLE", "ASRE", "LSRE", "ROLE", "RORE",
           "NEGE", "COME", "INCE", "DECE", "ADE"}
WINDOW = 16


class Walker:
    def __init__(self, data, an, x):
        self.d, self.an, self.x = data, an, x
        self.order = sorted(an.insn)
        self.index = {a: k for k, a in enumerate(self.order)}
        self.prev_cache = {}
        self.callers = collections.defaultdict(list)
        for a, i in an.insn.items():
            if i.mn in ("JSR", "BSR", "LBSR") and i.target() is not None:
                self.callers[i.target()].append(a)

    def source_var(self, a, reg, back=6):
        """The Z-relative RAM byte loaded into reg (A/B) shortly before address a on the fall-through path,
        or None when the register changes in between or no load is found."""
        prev = self.prev_cache.get(a)
        if prev is None:
            prev = self.prev_cache[a] = [p for p in self.order[max(0, self.index[a] - back):self.index[a]]]
        for p in reversed(prev):
            i = self.an.insn[p]
            if i.mn in ("LDAA", "LDAB") and LOAD_REG[i.mn] == reg:
                off = dict(i.vals).get("ff", dict(i.vals).get("gggg"))
                return off if i.mode.endswith(", Z") else None
            if i.mn in COND_BR or i.mn in ("BRA", "LBRA", "JSR", "BSR", "RTS", "JMP") or \
                    (reg == "A" and (i.mn in ARITH_A or i.mn in ("TBA", "CLRA", "LDD", "PULM", "XGDX", "XGDY", "XGDE", "TED"))) or \
                    (reg == "B" and (i.mn in ARITH_B or i.mn in ("TAB", "CLRB", "LDD", "PULM", "XGDX", "XGDY", "XGDE", "TED"))):
                return None
        return None

    def next_n(self, a, n):
        out = []
        for _ in range(n):
            i = self.an.insn.get(a)
            if i is None:
                break
            out.append(a)
            a += i.size
        return out

    def walk(self, start, holders, depth=0, via=None, seen=None):
        """Events [(kind, detail, address, derived, via)] and RAM stores [(offset, address)]."""
        events, stores = [], []
        seen = seen if seen is not None else set()
        pc, H, derived, pend = start, set(holders), False, None
        for _ in range(WINDOW):
            if not H or (pc, frozenset(H)) in seen:
                break
            seen.add((pc, frozenset(H)))
            i = self.an.insn.get(pc)
            if i is None:
                break
            mn, v = i.mn, dict(i.vals)
            nxt = pc + i.size
            ev = lambda k, det="": events.append((k, det, pc, derived, via))
            if mn in STOP:
                break
            if mn == "RTS":
                if depth < 2:
                    own = self.x.owner(pc)
                    for c in self.callers.get(own, []):
                        ci = self.an.insn.get(c)
                        e2, s2 = self.walk(c + ci.size, H, depth + 1, via, seen)
                        events += e2
                        stores += s2
                break
            if mn in ("JSR", "BSR", "LBSR"):
                break                                   # passed on as an argument: not followed
            if mn in ("BRA", "LBRA"):
                pc = i.target()
                continue
            if mn in COND_BR:
                if mn in ("BEQ", "BNE", "LBEQ", "LBNE"):
                    ev("zero-test", mn)
                if pend is not None:
                    reg, k, cpc = pend
                    kind = "signed" if mn in SIGNED_BR else "unsigned" if mn in UNSIGNED_BR else None
                    if kind:
                        events.append((kind, "%s after compare/test" % mn, cpc, derived, via))
                    nx = self.an.insn.get(nxt)
                    if k is not None and nx is not None and LOAD_REG.get(nx.mn) == reg and nx.mode.startswith("IMM") \
                            and dict(nx.vals).get("ii", dict(nx.vals).get("jjkk")) == k and mn not in ("BEQ", "BNE"):
                        side = "high" if mn in {"BLS", "BCS", "BLE", "BLT", "LBLS", "LBCS", "LBLE", "LBLT"} else "low"
                        events.append(("clamp", "%s %s %d" % (side, "signed" if mn in SIGNED_BR else "unsigned", k), cpc,
                                       derived, via))
                pend = None
                pc = nxt
                continue
            pend = None
            if mn in CMP_REG:
                reg = CMP_REG[mn]
                if reg in H:
                    k = v.get("ii", v.get("jjkk")) if i.mode.startswith("IMM") else None
                    pend = (reg, k, pc)
                    off = v.get("ff", v.get("gggg"))
                    if i.mode.endswith(", Z") and off is not None and mn[:2] in ("CM", "CP"):
                        ev("var", "compared with $%04X" % off)
                pc = nxt
                continue
            if mn == "SXT":
                if "B" in H:
                    ev("signed", "SXT")
                    H |= {"A", "D"}
                else:
                    H -= {"A", "D"}
            elif mn == "CLRA":
                if "B" in H and "A" not in H:
                    nx = [self.an.insn.get(q) for q in self.next_n(nxt, 3)]
                    m = [z.mn if z else None for z in nx]
                    if m[:1] == ["TSTB"] and m[1:2] and m[1] in ("BPL", "BMI") and m[2:3] and m[2] in ("DECA", "COMA"):
                        ev("signed", "CLRA, TSTB, %s, %s (sign extension by hand)" % (m[1], m[2]))
                    elif "JSR" not in m[:2]:
                        ev("unsigned", "CLRA (zero extension)")
                    H.add("D")
                H -= {"A"}
                if "B" not in H:
                    H -= {"D"}
            elif mn in ("CLRB", "CLRD", "CLRE", "CLRW"):
                H -= {"CLRB": {"B", "D"}, "CLRD": {"A", "B", "D"}, "CLRE": {"E"}, "CLRW": set()}[mn]
            elif mn == "TAB":
                H = (H | {"B"}) if "A" in H else (H - {"B", "D"})
            elif mn == "TBA":
                H = (H | {"A"}) if "B" in H else (H - {"A", "D"})
            elif mn == "TDE":
                H = (H | {"E"}) if "D" in H else (H - {"E"})
            elif mn == "TED":
                H = (H | {"D", "A", "B"}) if "E" in H else (H - {"D", "A", "B"})
            elif mn in ("XGDX", "XGDE", "XGDY", "XGEX", "XGEY"):
                a1, a2 = {"XGDX": ("D", "X"), "XGDE": ("D", "E"), "XGDY": ("D", "Y"), "XGEX": ("E", "X"),
                          "XGEY": ("E", "Y")}[mn]
                h1, h2 = a1 in H, a2 in H
                H -= {a1, a2}
                if a1 == "D":
                    H -= {"A", "B"}
                if h1:
                    H.add(a2)
                if h2:
                    H |= {a1} | ({"A", "B"} if a1 == "D" else set())
            elif mn in ("MUL", "EMUL", "EMULS", "FMULS"):
                if H & ({"A", "B"} if mn == "MUL" else {"D", "E"}):
                    ev("signed" if mn in ("EMULS", "FMULS") else "unsigned", mn)
                    derived = True
                    H = {"D"} | ({"E"} if mn != "MUL" else set())
                else:
                    H -= {"A", "B", "D", "E"}
            elif mn in ("IDIV", "EDIV", "EDIVS", "FDIV"):
                if "X" in H:
                    ev("divisor", mn)
                if H & {"D", "E", "X"}:
                    derived = True
                    H = {"X", "D"} if H & {"D", "E"} else set()
            elif mn in LOAD_REG:
                r = LOAD_REG[mn]
                H -= {r} | ({"D"} if r in REG8 else {"A", "B"} if r == "D" else set())
            elif mn in ARITH_A or mn in ARITH_B or mn in ARITH_D or mn in ARITH_E:
                r = "A" if mn in ARITH_A else "B" if mn in ARITH_B else "D" if mn in ARITH_D else "E"
                if r in H or (mn in ("ABA", "SBA") and "B" in H) or (mn in ("ADE", "SDE") and H & {"D", "E"}):
                    nb = self.an.insn.get(nxt)
                    if nb is not None and nb.mn in ("BVC", "BVS", "LBVC", "LBVS") and \
                            mn[:3] in ("ADD", "SUB", "ADC", "SBC", "ABA", "SBA", "ADE", "SDE"):
                        ev("signed", "%s, then %s (signed overflow test)" % (mn, nb.mn))
                    derived = True
                    if mn in ("ABA", "SBA"):
                        H.add("A")
            elif mn in ("STAA", "STAB", "STD", "STE"):
                r = {"STAA": "A", "STAB": "B", "STD": "D", "STE": "E"}[mn]
                off = v.get("ff", v.get("gggg"))
                if r in H and i.mode.endswith(", Z") and off is not None and r in REG8 and not derived:
                    stores.append((off, pc))
                    ev("var", "stored to $%04X" % off)
            elif mn in ("PSHM", "PULM", "AIS", "AIX", "AIY", "AIZ", "TSX", "TSY", "TXS", "TBXK", "TBYK", "TBZK",
                        "TBEK", "TBSK", "TPD", "TDP", "TPA", "TAP", "ORP", "ANDP", "NOP", "BSET", "BCLR", "BSETW",
                        "BCLRW", "INC", "DEC", "INCW", "DECW", "TST", "TSTW", "CLR"):
                if mn == "PULM":
                    H -= {"D", "E", "X", "Y", "A", "B"}
                if mn in ("TPD", "TPA", "TSX", "TSY"):
                    H -= {"D", "A", "B"} if mn in ("TPD", "TPA") else {"X"} if mn == "TSX" else {"Y"}
            else:
                pass
            pc = nxt
        return events, stores

    def follow(self, starts):
        """Walk from (address, holders) starts and one RAM hop further."""
        events, stores = [], []
        for a, h in starts:
            e, s = self.walk(a, h)
            events += e
            stores += s
        mine = {spc for off, spc in stores}
        for off, spc in sorted(set(stores)):
            writers = {a for a, ins, kind in self.x.ram.get(off, []) if "w" in kind}
            if not writers <= mine:
                continue                                # other values go there too: its readers prove nothing here
            for a, ins, kind in self.x.ram.get(off, []):
                if "r" not in kind or a == spc:
                    continue
                r = {"LDAA": "A", "LDAB": "B"}.get(ins.mn)
                via = "$%04X" % off
                if r:
                    e, _ = self.walk(a + ins.size, {r}, via=via)
                    events += e
                elif ins.mn in ("CMPA", "CMPB", "TST") or ins.mn in ARITH_A or ins.mn in ARITH_B:
                    pass                                # the byte is the operand, not the register value
        return events, sorted(set(stores))


def stock_values(d, cal, a, kind):
    """Raw stored values of a constant or of the cells of a 2D/3D table."""
    if kind == "constant":
        return [d[a]]
    t = cal.items[a]
    if t["kind"] == "2D":
        return [d[a + 3 + 2 * k] for k in range(d[a])]
    if t["kind"] == "3D":
        ny, nx = d[a], d[a + 1]
        return list(d[a + 3 + nx:a + 3 + nx + nx * ny])
    ny, nx = d[a], d[a + 1]
    return list(d[a + 3:a + 3 + nx * ny])


def analyse(path):
    d = open(path, "rb").read()
    pn = os.path.splitext(os.path.basename(path))[0]
    an = Analysis(d).run()
    own, ref = annotation_set(d, pn)
    names = Names(an, d, own, ref)
    cal = Calibration(d, an, names, own)
    x = Xref(d, an)
    w = Walker(d, an, x)
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    from xdf import SIGNED_UNITS
    out = {}
    items = []
    units = {}
    for a, t in sorted(cal.items.items()):
        if t["kind"] not in ("2D", "3D", "3Dn") or not t.get("calls"):
            continue
        signed = (d[a + 1] == 0x20) if t["kind"] == "2D" else (d[a + 2] != 0) if t["kind"] == "3D" else False
        starts = [(c + an.insn[c].size, {"A", "B"}) for c in t["calls"] if c in an.insn]
        c = t.get("cur", {})
        units[t["name"]] = (c.get("y") if t["kind"] == "2D" else c.get("z")) or "raw"
        items.append((t["name"], a, "table", signed, starts))
    for a, v in sorted(cal.scalars.items()):
        if v.get("bits") or v.get("size", 1) != 1:
            continue
        starts, ops = [], []
        for ra, ins, kind in x.cal.get(a, []):
            if ins.mn in ("LDAA", "LDAB") and ins.mode == "EXT":
                starts.append((ra + ins.size, {"A" if ins.mn == "LDAA" else "B"}))
            elif ins.mn in ("CMPA", "CMPB") and ins.mode == "EXT":
                ops.append((ra, ins))
        units[v["name"]] = v.get("unit", "raw")
        items.append((v["name"], a, "constant", v.get("unit", "raw") in SIGNED_UNITS, starts, ops))
    for it in items:
        name, a, kind, signed, starts = it[:5]
        ev, stores = w.follow(starts)
        # a constant as the operand of CMPA/CMPB: the branch after it says how it is compared
        for ra, ins in (it[5] if len(it) > 5 else []):
            src = w.source_var(ra, "A" if ins.mn == "CMPA" else "B")
            if src is not None:
                ev.append(("var", "compared with $%04X" % src, ra, False, None))
            nx = w.an.insn.get(ra + ins.size)
            if nx is not None and nx.mn in SIGNED_BR:
                ev.append(("signed", "operand of %s, then %s" % (ins.mn, nx.mn), ra, False, None))
            elif nx is not None and nx.mn in UNSIGNED_BR:
                ev.append(("unsigned", "operand of %s, then %s" % (ins.mn, nx.mn), ra, False, None))
        rec = dict(name=name, addr=a, kind=kind, unit=units.get(name, "raw"),
                   storage="signed" if signed else "unsigned", reads=len(starts) +
                   len(it[5] if len(it) > 5 else []), events=[(k, det, "$%05X" % pc, dv, via) for k, det, pc, dv, via in ev],
                   stores=["$%04X" % o for o, _ in stores])
        direct = [e for e in ev if not e[3]]
        kinds = {e[0] for e in direct}
        vals = stock_values(d, cal, a, kind)
        sv = [x - 256 if signed and x >= 128 else x for x in vals]
        rec["stock"] = [min(sv), max(sv)] if sv else None
        S, U = "signed" in kinds, "unsigned" in kinds
        ex = lambda k: next(e for e in direct if e[0] == k)
        cite = lambda e: "%s at $%05X%s" % (e[1], e[2], (" via " + e[4]) if e[4] else "")
        lim = None
        if kind == "constant":
            if S and not U and not signed:
                lim = dict(signed=True, low=-0x80, high=0x7F, why="read as a signed byte (%s)" % cite(ex("signed")))
            elif U and not S and signed:
                lim = dict(signed=False, low=0, high=0xFF, why="read as an unsigned byte (%s)" % cite(ex("unsigned")))
            elif S and U and vals and max(vals) <= 0x7F:
                lim = dict(low=0, high=0x7F, why="read both signed (%s) and unsigned (%s): only $00-$7F mean the same"
                           % (cite(ex("signed")), cite(ex("unsigned"))))
        elif S != U or (S and U):
            want = "signed" if S and not U else "unsigned" if U and not S else None
            interp = "signed" if signed else "unsigned"
            if want and want != interp and vals:
                if want == "signed" and not signed and not any(vals):
                    lim = dict(signed=True, low=-0x80, high=0x7F, same_sign=True,
                               why="interpolated unsigned but read signed (%s); stock all 0: keep every cell 0 or more, or "
                                   "every cell below 0, since a sign change between cells breaks the unsigned interpolation"
                               % cite(ex(want)))
                elif max(vals) <= 0x7F:
                    lim = dict(low=0, high=0x7F, why="interpolated %s but read %s (%s): only $00-$7F mean the same"
                               % (interp, want, cite(ex(want))))
                    if want == "signed":
                        lim.update(signed=True, same_sign=True)
                elif min(vals) >= 0x80 and not signed:
                    lim = dict(signed=True, low=-0x80, high=-1, same_sign=True,
                               why="interpolated unsigned but read signed (%s); every stock cell is negative and a cell of "
                                   "0 or more next to a negative one breaks the unsigned interpolation" % cite(ex(want)))
            elif S and U and vals and max(vals) <= 0x7F and min(vals) >= 0:
                lim = dict(low=0, high=0x7F, why="read both signed (%s) and unsigned (%s): only $00-$7F mean the same"
                           % (cite(ex("signed")), cite(ex("unsigned"))))
        cl = [e for e in direct if e[0] == "clamp"]
        if cl and lim is None and len({e[1] for e in cl}) == 1 and len(cl) >= rec["reads"]:
            side, sg, k = cl[0][1].split()
            k = int(k)
            if sg == "signed" and k >= 0x80:
                k -= 0x100
            lo, hi = (-0x80, 0x7F) if signed else (0, 0xFF)
            lim = dict(low=lo if side == "high" else k, high=k if side == "high" else hi,
                       why="every read cuts it at %d (%s clamp at $%05X)%s" % (
                           k, side, cl[0][2], "; stock %d..%d" % tuple(rec["stock"]) if rec["stock"] else ""))
        dv = [e for e in direct if e[0] == "divisor"]
        if dv and lim is None and not signed and "zero-test" not in kinds:
            lim = dict(low=1, high=0xFF, why="divisor (%s at $%05X)" % (dv[0][1], dv[0][2]))
        rec["limit"] = lim
        rec["vars"] = sorted({int(e[1][-4:], 16) for e in direct if e[0] == "var"})
        out[name] = rec
    out["__ram__"] = {o: names.ram.get(o, "$%04X" % o) for r in out.values() if isinstance(r, dict) and "vars" in r
                      for o in r["vars"]}
    return pn, out


RU = [(r"every read cuts it at (-?\d+) \(high clamp at", r"каждое чтение обрезает её сверху на \1 (ограничение на"),
      (r"every read cuts it at (-?\d+) \(low clamp at", r"каждое чтение обрезает её снизу на \1 (ограничение на"),
      (r"; stock ", "; в стоке "),
      (r"read as a signed byte", "читается как байт со знаком"),
      (r"read as an unsigned byte", "читается как байт без знака"),
      (r"interpolated (un)?signed but read (un)?signed", lambda m: "интерполируется %s, а читается %s" % (
          "без знака" if m.group(1) else "со знаком", "без знака" if m.group(2) else "со знаком")),
      (r"read both signed \(", "читается и со знаком ("), (r"\) and unsigned \(", ") и без знака ("),
      (r": only \$00-\$7F mean the same", ": одинаково понимаются только $00-$7F"),
      (r"; every stock cell is negative and a cell of 0 or more next to a negative one breaks the unsigned "
       r"interpolation", "; все стоковые ячейки отрицательные, а ячейка 0 и выше рядом с отрицательной ломает "
       "беззнаковую интерполяцию"),
      (r"divisor \(", "делитель ("), (r" after compare/test", " после сравнения/проверки"),
      (r"operand of (\w+), then", r"операнд \1, затем"), (r"\(zero extension\)", "(расширение нулём)"),
      (r"\(sign extension by hand\)", "(ручное расширение знака)"),
      (r"\(signed overflow test\)", "(проверка знакового переполнения)"),
      (r"\(derived\)", "(после арифметики)"), (r"\(e\.g\. ", "(напр. "),
      (r"\bsigned\b", "со знаком"), (r"\bunsigned\b", "без знака"), (r"\bclamp\b", "ограничение"),
      (r"\bdivisor\b", "делитель"), (r" at \$", " на $"), (r" via ", " через "),
      (r"\| table \|", "| таблица |"), (r"\| constant \|", "| константа |")]


def ru(text):
    for a, b in RU:
        text = re.sub(a, b, text)
    return text


SAME_UNIT = {"sparks": "spark"}


def recs(res):
    return [(n, r) for n, r in res.items() if n != "__ram__"]


def unit_check(res):
    """Items whose unit disagrees with the other items compared with or stored to the same RAM variable.
    Returns (mismatches, suggestions): [(item, its unit, variable, majority unit, n agreeing)]."""
    ram = res["__ram__"]
    by_var = collections.defaultdict(list)
    for name, r in recs(res):
        for o in r["vars"]:
            if re.match(r"^(Scratch|Temp|LookupResult|Lookup)", ram.get(o, "")):
                continue                                # scratch bytes carry many unrelated values
            by_var[o].append((name, SAME_UNIT.get(r["unit"], r["unit"])))
    mism, sugg = [], []
    for o, lst in by_var.items():
        c = collections.Counter(u for n, u in lst if u != "raw")
        if not c:
            continue
        u, n = c.most_common(1)[0]
        if n < 2 or n * 2 <= sum(c.values()):
            continue
        for name, iu in lst:
            if iu != "raw" and iu != u:
                mism.append((name, iu, ram.get(o, "$%04X" % o), u, n))
            elif iu == "raw":
                sugg.append((name, iu, ram.get(o, "$%04X" % o), u, n))
    return sorted(set(mism)), sorted(set(sugg))


# Images whose XDF is not written by tools/xdf.py (hand-made, pinned by the research checks).
HAND_XDF = {"05269854"}


def write_report(results, path_en, path_ru):
    lim = json.load(open(os.path.join(ROOT, "annotations", "xdf_limits.json")))
    hand, reviewed = lim.get("hand", {}), lim.get("reviewed", {})
    for lang, path in (("en", path_en), ("ru", path_ru)):
        en = lang == "en"
        T = ["# XDF entry limits from the code that reads each item" if en else
             "# Ограничения ввода XDF по коду, который читает каждую величину", ""]
        T += [("Generated by `tools/xdf_limits.py` (see its header for the rules). Applied limits go to "
               "`annotations/xdf_limits.json` (\"auto\"), hand-reviewed ones (\"hand\") win; `tools/xdf.py` writes them "
               "into the XDF and adds the reason to the description. \"Derived\" findings come after arithmetic on the "
               "value and are listed, not applied; each was read by hand and the decision column gives the hand limit or the reason for none.") if en else
              ("Сгенерировано `tools/xdf_limits.py` (правила — в его заголовке). Применённые ограничения пишутся в "
               "`annotations/xdf_limits.json` («auto»), проверенные вручную («hand») важнее; `tools/xdf.py` записывает их "
               "в XDF и добавляет причину в описание. Находки «после арифметики» идут после действий над значением и "
               "только перечислены, не применены; каждая прочитана вручную, столбец «Решение» даёт ручной предел или причину его отсутствия."), ""]
        for pn, res in results:
            n_t = sum(r["kind"] == "table" for _, r in recs(res))
            n_c = sum(r["kind"] == "constant" for _, r in recs(res))
            n_l = sum(1 for _, r in recs(res) if r["limit"])
            T += ["## %s" % pn, "",
                  ("%d tables and %d byte constants with readers followed; %d limited." if en else
                   "Прослежено таблиц: %d, байтовых констант: %d; ограничено: %d.") % (n_t, n_c, n_l), ""]
            if pn in HAND_XDF:
                xp = os.path.join(ROOT, "xdf", pn + ".xdf")
                root = ET.parse(xp).getroot() if os.path.exists(xp) else None
                addrs = {int(e.get("mmedaddress"), 0) for e in root.iter("EMBEDDEDDATA")} if root is not None else set()
                titles = {t.text for t in root.iter("title")} if root is not None else set()
                lim_names = {n for n, r in recs(res) if r["limit"]} | {
                    n for n, h in hand.items() if n in res and (h.get("images", "*") == "*" or pn in h["images"])}
                inxdf = sorted(n for n in lim_names if res[n]["addr"] in addrs or n in titles)
                T += [("The XDF of this image (`xdf/%s.xdf`) is made by hand and pinned by the research checks "
                       "(`tools/test_research_xdf_identity_05269854.py`), so it does not carry these limits; of its items "
                       "%s have one (hand limits included). The generated candidate `docs/research/05269854-generated-candidate.xdf` does "
                       "not carry them yet either: its geometry check compares the z-axis type flags, and three of its tables "
                       "(HighSpeedSparkRpm, SurgeJerkRetardOpen, IacGearStepCoolantPNAtx) need a signed display because their "
                       "range includes negative values (open, TODO.md). `tools/calcheck.py` checks an edited image against "
                       "all of them."
                       if en else
                       "XDF этого образа (`xdf/%s.xdf`) сделан вручную и закреплён исследовательскими проверками "
                       "(`tools/test_research_xdf_identity_05269854.py`), поэтому этих пределов не содержит; из его величин "
                       "предел есть у %s (вместе с ручными). Генерируемый кандидат `docs/research/05269854-generated-candidate.xdf` их "
                       "тоже пока не содержит: его проверка геометрии сравнивает флаги типа оси z, а трём его таблицам "
                       "(HighSpeedSparkRpm, SurgeJerkRetardOpen, IacGearStepCoolantPNAtx) нужен показ со знаком, потому что их "
                       "диапазон включает отрицательные значения (открыто, TODO.md). `tools/calcheck.py` проверяет изменённый "
                       "образ по всем ним.")
                      % (pn, ", ".join("`%s`" % n for n in inxdf) or "-"), ""]
            T += [
                  "| Item | Kind | Storage | Limit (raw) | Why |" if en else "| Величина | Вид | Хранение | Предел (сырой) | Почему |",
                  "|---|---|---|---|---|"]
            for name, r in sorted(recs(res)):
                if r["limit"]:
                    L = r["limit"]
                    row = "| `%s` $%04X | %s | %s | %d..%d | %s |" % (name, r["addr"], r["kind"], r["storage"], L["low"],
                                                                    L["high"], L["why"])
                    T.append(row if en else ru(row))
            T += ["", "Findings not applied (derived, mixed or partial):" if en else
                  "Находки без применения (после арифметики, смешанные или неполные):", ""]
            rows = []
            for name, r in sorted(recs(res)):
                if r["limit"]:
                    continue
                ev = r["events"]
                if not ev:
                    continue
                kinds = collections.Counter((k, dv) for k, det, pc, dv, via in ev if k not in ("zero-test", "var"))
                txt = ", ".join("%s%s %d" % (k, " (derived)" if dv else "", n) for (k, dv), n in sorted(kinds.items()))
                if r["storage"] == "unsigned" and any(k == "signed" for k, dv in kinds) or \
                        r["storage"] == "signed" and any(k == "unsigned" for k, dv in kinds) or \
                        any(k in ("clamp", "divisor") for k, dv in kinds):
                    ex = next(e for e in ev if e[0] in ("signed", "unsigned", "clamp", "divisor"))
                    h = hand.get(name)
                    if h and h.get("images", "*") != "*" and pn not in h["images"]:
                        h = None
                    if h:
                        dec = ("hand limit %d..%d: %s" % (h["low"], h["high"], h["why"])) if en else \
                              ("ручной предел %d..%d (причина — в annotations/xdf_limits.json)" % (h["low"], h["high"]))
                    elif name in reviewed:
                        dec = ("reviewed, %s" % reviewed[name]["why"]) if en else \
                              "проверено, без предела (причина — в annotations/xdf_limits.json)"
                    else:
                        dec = "not reviewed" if en else "не проверено"
                    row = "| `%s` $%04X | %s | %s | %s (e.g. %s at %s%s) |" % (
                        name, r["addr"], r["kind"], r["storage"], txt, ex[1], ex[2], (" via " + ex[4]) if ex[4] else "")
                    rows.append((row if en else ru(row)) + " %s |" % dec.replace("|", "/"))
            T += ["| Item | Kind | Storage | Findings | Decision |" if en else
                  "| Величина | Вид | Хранение | Находки | Решение |", "|---|---|---|---|---|"]
            T += rows or ["| - | | | | |"]
            mism, sugg = unit_check(res)
            T += ["", ("Unit check (items compared with or stored to the same RAM variable, against the unit most of "
                       "them carry):") if en else
                  ("Проверка единиц (величины, которые сравниваются с одной и той же переменной ОЗУ или пишутся в неё, "
                   "против единицы большинства из них):"), ""]
            ulines = ["| `%s` | %s | %s | %s (%d) |" % (n, u, v, m, k) for n, u, v, m, k in mism + sugg]
            T += ["| Item | Unit | Variable | Most items (count) |" if en else
                  "| Величина | Единица | Переменная | Большинство (сколько) |", "|---|---|---|---|"]
            T += ulines or ["| - | | | |"]
            T.append("")
        open(path, "w").write("\n".join(T))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("images", nargs="+")
    ap.add_argument("--write", action="store_true", help="write the applied limits to annotations/xdf_limits.json")
    ap.add_argument("--report", action="store_true", help="write docs/en|ru/xdf-limits.md")
    ap.add_argument("--json", help="dump all findings")
    ap.add_argument("--units", action="store_true", help="print items whose unit disagrees with the other items "
                                                          "compared with or stored to the same RAM variable")
    a = ap.parse_args()
    results = [analyse(p) for p in a.images]
    for pn, res in results:
        print("%s: %d items, %d limited" % (pn, len(res) - 1, sum(1 for n, r in res.items() if n != "__ram__" and r["limit"])))
        if a.units:
            mism, sugg = unit_check(res)
            for x in mism:
                print("  UNIT %-28s %-8s but %s is mostly %s (%d items)" % x)
            for x in sugg:
                print("  raw  %-28s %-8s %s is mostly %s (%d items)" % x)
        for name, r in sorted(recs(res)):
            if r["limit"]:
                print("  %-28s %d..%d  %s" % (name, r["limit"]["low"], r["limit"]["high"], r["limit"]["why"]))
    if a.json:
        json.dump({pn: res for pn, res in results}, open(a.json, "w"), indent=1, default=str)
    if a.write:
        p = os.path.join(ROOT, "annotations", "xdf_limits.json")
        doc = json.load(open(p))
        for pn, res in results:
            doc["auto"][pn] = {n: r["limit"] for n, r in sorted(recs(res)) if r["limit"]}
        json.dump(doc, open(p, "w"), indent=2, ensure_ascii=False)
        open(p, "a").write("\n")
    if a.report:
        write_report(results, os.path.join(ROOT, "docs", "en", "xdf-limits.md"),
                     os.path.join(ROOT, "docs", "ru", "xdf-limits.md"))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Find the calibration tables of an SBEC3 image from the calls to the table lookup routines.

    python3 tools/caltables.py roms/05293190AC.bin [--json out.json]

The lookup routines take the table address in X (XK is forced to 0, so all tables lie in bank 0).
For every call the code before it is searched for `LDX #table`, and for the registers that carry
the inputs. The table header then gives the size. Formats (see docs/en/calibration.md):

  2D   Lookup2D      n, flags, n x (x, y)                    x ascending, bytes
  2Dr  Lookup2DRev   n, -,     n x (y, x)                    the same with the pair reversed
  3D   Lookup3D      ny, nx, sign, nx axis bytes, ny x nx    row input 0-255, column input on the axis
  3Dn  Lookup3DNorm  ny, nx, sign, ny x nx                   both inputs 0-255 (no stored axis)
  ws   LookupWordStep n, n x (key, word hi, word lo)           keys descending: the first entry whose key
                                                               is at or below the input gives the word,
                                                               the last entry otherwise (128 KB images)
"""
import collections, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from analyse import Analysis

# lookup routines, found by the first 20 bytes of their code. The 256 KB program has them at
# $0C08E, $0C36A, $0C214 and $0C28C (05293190AC); the 128 KB programs use an older version of the
# 2D and 3D routines with the same table formats.
SIGNATURES = {
    "2D": ["342a3715379c275cc5003c02f801b730f8ffb72c", "342a3715379c275cc5003c02f801b72cf8ffb728"],
    "2Dr": ["34283715379cc500378700463c0248013783003a"],
    "3D": ["342a373ffff6275c274f277b3715379d8d075501", "342a37183715379c37193708275c3d03d800b30c"],
    "3Dn": ["342a373ffff6275c274f34013715379d8d075501", "342a37183715379c37193708450137013724275c"],
    "ws": ["c5003c014800b4043c033711b6f23cfd850127f7"],
}
NAMES = {"2D": "Lookup2D", "2Dr": "Lookup2DRev", "3D": "Lookup3D", "3Dn": "Lookup3DNorm", "ws": "LookupWordStep"}
ROUTINES = {}


def routines(data):
    """address -> table kind, for the lookup routines present in this image."""
    out = {}
    for kind, sigs in SIGNATURES.items():
        for sig in sigs:
            a = data.find(bytes.fromhex(sig))
            if a >= 0 and not a & 1:
                out[a] = kind
    return out
WRITES_X = {"LDX", "TZX", "TSX", "TYX", "XGDX", "XGEX", "XGXY", "PULM", "AIX", "ABX", "ADX", "AEX"}


def table_size(d, a, kind):
    if kind == "ws":
        return 1 + 3 * d[a]
    if kind in ("2D", "2Dr"):
        return 2 + 2 * d[a]
    ny, nx = d[a], d[a + 1]
    return 3 + (nx if kind == "3D" else 0) + nx * ny


def source_of(prev, reg):
    """Last instruction before the call that loads reg (A or B) directly, as text."""
    names = {"A": ("LDAA",), "B": ("LDAB",)}[reg]
    for p in prev:
        if p.mn in names:
            return "%s %s" % (p.mn, p.mode), dict(p.vals)
        if p.mn.startswith("JSR"):
            t = p.target()
            if t in ROUTINES:
                return "result of $%05X" % t, {}
            return None, {}
        if reg == "A" and p.mn in ("TBA", "PULM", "XGAB", "LDD") or reg == "B" and p.mn in ("TAB", "XGAB", "LDD"):
            return p.mn, {}
    return None, {}


def operand(desc, vals):
    if desc is None:
        return "?"
    if "gggg" in vals and "IND16, Z" in desc:
        return "$%04X,Z" % vals["gggg"]
    if "ff" in vals and "IND8, Z" in desc:
        return "$%02X,Z" % vals["ff"]
    if "hhll" in vals:
        return "$%04X" % vals["hhll"]
    if "ii" in vals:
        return "#$%02X" % vals["ii"]
    return desc


def predecessors(an):
    """address -> instructions that can run right before it (fall-through and branches)."""
    pred = collections.defaultdict(list)
    for a, ins in an.insn.items():
        nxt = a + ins.size
        if ins.falls_through() and nxt in an.insn:
            pred[nxt].append(ins)
        t = ins.target()
        if t is not None and t in an.insn and ins.mn not in ("JSR", "BSR", "LBSR"):
            pred[t].append(ins)
    return pred


def paths_back(an, pred, a, depth=14):
    """All instruction sequences (newest first) of up to depth instructions leading to a."""
    out = []

    def walk(addr, seq):
        ps = pred.get(addr, [])
        if len(seq) >= depth or not ps:
            out.append(seq)
            return
        for p in ps:
            if p in seq:
                out.append(seq)
                continue
            if p.mn in ("JSR", "RTS", "RTI"):
                out.append(seq + [p])
            else:
                walk(p.addr, seq + [p])
    walk(a, [])
    return out



def pointer_tables(data, paths):
    """Tables reached through a pointer table: LDAB #k, TBXK, LDX #p, AIX steps, LDX ff,X before the
    lookup call (O2SparkTrimCalc in families A and B selects one of four tables this way). Returns
    (table, inputs, None) per path, like the direct case; the inputs come from the same path."""
    out = []
    for prev in paths:
        ptr_ff, step, base, bank = None, 0, None, None
        for i, p in enumerate(prev):
            if ptr_ff is None:
                if p.mn == "LDX" and p.mode == "IND8, X":
                    ptr_ff = dict(p.vals)["ff"]
                    continue
                if p.mn in WRITES_X:
                    break
                continue
            if p.mn == "AIX":
                step += dict(p.vals)["ii"] if "ii" in dict(p.vals) else dict(p.vals).get("jjkk", 0)
                continue
            if p.mn == "LDX" and p.mode == "IMM16":
                base = dict(p.vals)["jjkk"]
                for q, r in zip(prev[i + 1:], prev[i + 2:] + [None]):
                    if q.mn == "TBXK":
                        if r is not None and r.mn == "LDAB" and r.mode == "IMM8":
                            bank = dict(r.vals)["ii"]
                        break
                    if q.mn in ("LDAB", "CLRB", "TAB", "PULM", "LDD"):
                        break
                break
            if p.mn in WRITES_X:
                break
        if ptr_ff is None or base is None or bank is None:
            continue
        at = (bank << 16 | base) + step + ptr_ff
        if at + 2 > len(data):
            continue
        tab = int.from_bytes(data[at:at + 2], "big")
        ina = operand(*source_of(prev, "A"))
        out.append((tab, (ina,), None))
    return out

WRITES_Y = {"LDY", "TZY", "TSY", "TXY", "XGDY", "XGEY", "XGXY", "PULM", "AIY", "ABY", "ADY", "AEY"}


def plausible_2d(d, an, t):
    """A 2D table header at t: 1-32 points, a known flags byte, in bank 0 and clear of code."""
    if not 0 < t < 0x8000 or t + 2 > len(d):
        return False
    n, fl = d[t], d[t + 1]
    if not 1 <= n <= 32 or fl not in (0x00, 0x20, 0x80):
        return False
    return not any(x in an.insn for x in range(t, t + 2 + 2 * n))


class Descriptors:
    """Tables reached through a descriptor: LDX ff,Y with Y set by LDY #base in the same routine or by
    the caller (a structure passed in Y), or X set by the caller with LDX #table. Used only for calls
    that the direct walk cannot resolve; each candidate must look like a table of the call's kind."""

    def __init__(self, data, an, pred):
        self.d, self.an, self.pred = data, an, pred
        self.callers = collections.defaultdict(list)
        for a, ins in an.insn.items():
            if ins.mn in ("JSR", "BSR", "LBSR") and ins.target() is not None:
                self.callers[ins.target()].append(ins)
        self.pure = {}

    def keeps(self, target, regs, depth=3):
        """True if the routine at target writes none of regs (X/Y) on any path to its RTS. Registers
        pushed at its start count as restored; calls are followed to depth levels."""
        key = (target, regs)
        if key in self.pure:
            return self.pure[key]
        self.pure[key] = False              # a call cycle counts as writing
        saved, seen, todo, ok = set(), set(), [target], True
        first = self.an.insn.get(target)
        if first is not None and first.mn == "PSHM":
            saved = {r for r in regs if self.pushes(first, r)}
        while todo and ok:
            a = todo.pop()
            if a in seen:
                continue
            seen.add(a)
            i = self.an.insn.get(a)
            if i is None or len(seen) > 400:
                ok = False
                break
            if i.mn in ("RTS",):
                continue
            if i.mn in ("JMP", "RTI"):
                ok = False
                break
            if i.mn == "JSR":
                if not (depth > 0 and i.target() is not None and
                        (all(r in saved for r in regs) or self.keeps(i.target(), regs, depth - 1))):
                    ok = False
                    break
            elif i.mn == "PULM":
                if any(self.pulls(i, r) and r not in saved for r in regs):
                    ok = False
                    break
            elif any(r not in saved and i.mn in (WRITES_X if r == "X" else WRITES_Y) and i.mn != "PSHM"
                     for r in regs):
                ok = False
                break
            if i.falls_through():
                todo.append(a + i.size)
            t = i.target()
            if t is not None and i.mn not in ("JSR", "BSR", "LBSR"):
                todo.append(t)
        self.pure[key] = ok
        return ok

    @staticmethod
    def pushes(p, reg):        # CPU16 PSHM mask: bit 2 X, bit 3 Y
        return p.mn == "PSHM" and bool(dict(p.vals).get("ii", 0) & (0x04 if reg == "X" else 0x08))

    @staticmethod
    def pulls(p, reg):         # CPU16 PULM mask: bit 4 X, bit 3 Y
        return p.mn == "PULM" and bool(dict(p.vals).get("ii", 0) & (0x10 if reg == "X" else 0x08))

    def scan(self, prev, reg):
        """prev (newest first) with each PULM that restores reg and the instructions back to its PSHM
        left out: the register then holds what it held before the PSHM."""
        out, pending = [], 0
        for p in prev:
            if self.pulls(p, reg):
                pending += 1
                continue
            if pending:
                if self.pushes(p, reg):
                    pending -= 1
                continue
            out.append(p)
        return out

    @staticmethod
    def writes(p, reg):
        if p.mn == "PULM":
            return bool(dict(p.vals).get("ii", 0) & (0x10 if reg == "X" else 0x08))
        if p.mn in ("A%s%s" % (r, reg) for r in "BED") or p.mn == "AI" + reg:
            return False       # index added to the base: handled as a loop or a step
        return p.mn in (WRITES_X if reg == "X" else WRITES_Y)

    def values(self, addr, reg, depth=3):
        """Possible values of X or Y right before addr: list of (value, bank of the code that set it)."""
        out = set()
        for raw in self.walk(addr, reg):
            prev = self.scan(raw, reg)
            hit = None
            for k, p in enumerate(prev):
                if p.mn == "LD" + reg and p.mode == "IMM16":
                    base = dict(p.vals)["jjkk"]
                    hit = [(base, p.addr >> 16)]
                    for q in prev[:k]:
                        if q.mn == "AI" + reg and dict(q.vals).get("ii"):
                            hit.append((base + dict(q.vals)["ii"], p.addr >> 16))
                    break
                if reg == "X" and p.mn == "LDX" and p.mode == "IND8, Y":
                    ff = dict(p.vals)["ff"]
                    hit = []
                    for base, bank in self.values(p.addr, "Y", depth):
                        for t in self.entries(base, bank, ff, p.addr):
                            hit.append((t, 0))
                    if not hit and depth > 0:
                        hit = list(self.stored(p.addr, ff, depth - 1))
                    break
                if self.writes(p, reg):
                    hit = []
                    break
            if hit is None and depth > 0 and raw and raw[-1].addr in self.callers:
                for c in self.callers[raw[-1].addr]:
                    out.update(self.values(c.addr, reg, depth - 1))
            elif hit is None and depth > 0 and not prev and addr in self.callers:
                for c in self.callers[addr]:
                    out.update(self.values(c.addr, reg, depth - 1))
            out.update(hit or [])
        if not out and depth > 0:
            # long routine: if nothing between its entry and addr sets the register (pushed and
            # pulled copies aside), it still holds what each caller passed
            starts = [k for k in self.callers if k <= addr]
            start = max(starts) if starts else None
            if start is not None and addr - start < 0x400:
                body = [self.an.insn[x] for x in sorted(self.an.insn) if start <= x < addr][::-1]
                if not any(self.writes(p, reg) or p.mn == "LD" + reg or
                           p.mn == "JSR" and not (p.target() is not None and self.keeps(p.target(), reg))
                           for p in self.scan(body, reg)):
                    for c in self.callers[start]:
                        out.update(self.values(c.addr, reg, depth - 1))
        return out

    def stored(self, addr, ff, depth):
        """X values a caller stored with STX ff,Y before calling the routine that reads LDX ff,Y."""
        out = set()
        for raw in self.walk(addr, "Y"):
            if any(self.writes(p, "Y") for p in self.scan(raw, "Y")) or not raw or raw[-1].addr not in self.callers:
                continue
            for c in self.callers[raw[-1].addr]:
                for cr in self.walk(c.addr, "Y"):
                    for q in self.scan(cr, "Y"):
                        if q.mn == "STX" and q.mode == "IND8, Y" and dict(q.vals)["ff"] == ff:
                            out.update(self.values(q.addr, "X", depth))
                            break
                        if self.writes(q, "Y"):
                            break
        return out

    def walk(self, addr, reg):
        """paths_back that steps over calls to routines that keep the register."""
        out = []

        def go(a, seq):
            ps = self.pred.get(a, [])
            if len(seq) >= 40 or not ps:
                out.append(seq)
                return
            for p in ps:
                if p in seq:
                    out.append(seq)
                    continue
                if p.mn in ("RTS", "RTI"):
                    out.append(seq + [p])
                elif p.mn == "JSR" and not (p.target() is not None and self.keeps(p.target(), reg)):
                    out.append(seq + [p])
                else:
                    go(p.addr, seq + [p])
        go(addr, [])
        return out

    def entries(self, base, bank, ff, at):
        """Table addresses in descriptors at base + ff; in a loop (CPE #limit and ADDE #step next to
        the read) one per step."""
        near = [self.an.insn[x] for x in self.an.insn if abs(x - at) < 48]
        step = next((dict(q.vals)["ii"] for q in near if q.mn == "ADDE" and q.mode == "IMM8"), None)
        loop = next((dict(q.vals)["jjkk"] for q in near if q.mn == "CPE" and q.mode == "IMM16"), None)
        n = loop // step if step and loop and loop % step == 0 and loop // step <= 32 else 1
        out = []
        for k in range(n):
            a = (bank << 16 | base) + k * (step if n > 1 else 0) + ff
            if a + 2 <= len(self.d):
                out.append(int.from_bytes(self.d[a:a + 2], "big"))
        return out



def y_tables(an, pred, at, depth=24):
    """Tables passed in Y and moved to X by TYX right before the lookup (05032017AA CalcBaseSpark:
    LDX #map; TXY; LDX #scale; ...; LDY #map2; JSR Lookup2D; LDAB; TYX; JSR Lookup3D). Walks back
    from the TYX through calls to the lookup routines, which keep Y; returns the LDY #imm values and
    the LDX #imm values moved by TXY."""
    out = set()

    def walk(addr, n, want_x, seen):
        ps = pred.get(addr, [])
        if not ps or n >= depth:
            return
        for p in ps:
            key = (p.addr, want_x)
            if key in seen:
                continue
            seen.add(key)
            if want_x:
                if p.mn == "LDX" and p.mode == "IMM16":
                    out.add(dict(p.vals)["jjkk"])
                    continue
                if p.mn in WRITES_X or p.mn in ("JSR", "RTS", "RTI"):
                    continue
            else:
                if p.mn == "LDY" and p.mode == "IMM16":
                    out.add(dict(p.vals)["jjkk"])
                    continue
                if p.mn == "TXY":
                    walk(p.addr, n + 1, True, seen)
                    continue
                if p.mn in WRITES_Y or p.mn in ("RTS", "RTI"):
                    continue
                if p.mn == "JSR" and p.target() not in ROUTINES:
                    continue
            walk(p.addr, n + 1, want_x, seen)
    walk(at, 0, False, set())
    return out

def find(data, an=None, deep=True):
    an = an or Analysis(data).run()
    ROUTINES.clear()
    ROUTINES.update(routines(data))
    pred = predecessors(an)
    tables = {}
    unresolved = []
    desc = None
    for a in sorted(an.insn):
        ins = an.insn[a]
        if ins.mn != "JSR" or ins.target() not in ROUTINES:
            continue
        kind = ROUTINES[ins.target()]
        found = []
        for prev in paths_back(an, pred, a):
            tabs = []
            for p in prev:
                if p.mn == "LDX" and p.mode == "IMM16":
                    tabs = [dict(p.vals)["jjkk"]]
                    break
                if p.mn == "TYX" and deep:
                    tabs = [t for t in sorted(y_tables(an, pred, p.addr)) if table_size(data, t, kind) < 0x400]
                    break
                if p.mn in WRITES_X:
                    break
            if not tabs:
                continue
            ina = operand(*source_of(prev, "A"))
            inb = operand(*source_of(prev, "B")) if kind == "3D" else None
            # for a row position that comes from another lookup: that lookup's call address
            src = None
            if ina.startswith("result of"):
                src = next((p.addr for p in prev if p.mn == "JSR"), None)
            for tab in tabs:
                found.append((tab, (ina, inb) if inb else (ina,), src))
        if not found:
            found = pointer_tables(data, paths_back(an, pred, a, depth=24))
        if deep and kind in ("2D", "2Dr"):
            # longer paths, calls to routines that keep X, tables passed by the caller or read from
            # descriptors: only tables the short walk did not find, and only plausible 2D headers
            desc = desc or Descriptors(data, an, pred)
            have = {f[0] for f in found}
            for t, bank in sorted(desc.values(a, "X")):
                if t not in have and plausible_2d(data, an, t):
                    found.append((t, ("?",), None))
        if not found:
            unresolved.append(a)
            continue
        dest = None
        b = a + ins.size
        for _ in range(6):
            n = an.insn.get(b)
            if n is None or n.mn in ("JSR", "RTS", "JMP", "BRA", "LBRA"):
                break
            if n.mn in ("STAA", "STAB", "STD", "STE") and n.mode.endswith(", Z"):
                v = dict(n.vals)
                dest = v.get("ff", v.get("gggg"))
                break
            b += n.size
        for tab, key, src in dict.fromkeys(found):
            t = tables.setdefault(tab, {"kind": kind, "size": table_size(data, tab, kind), "calls": [],
                                        "inputs": collections.Counter(), "dest": collections.Counter(),
                                        "row_calls": collections.Counter()})
            if src is not None:
                t["row_calls"][src] += 1
            if dest is not None:
                t["dest"][dest] += 1
            if a not in t["calls"]:
                t["calls"].append(a)
            t["inputs"][key] += 1
    # row_from: the table whose lookup result is used as the row (or 2D input) position
    by_call = {}
    for tab, t in tables.items():
        for c in t["calls"]:
            by_call[c] = tab
    for t in tables.values():
        rows = collections.Counter()
        for c, n in t.pop("row_calls").items():
            if c in by_call:
                rows[by_call[c]] += n
        t["row_from"] = rows
    return an, tables, unresolved


def describe(d, a, kind):
    if kind == "ws":
        return {"entries": [[d[a + 1 + 3 * i], int.from_bytes(d[a + 2 + 3 * i:a + 4 + 3 * i], "big")]
                            for i in range(d[a])]}
    if kind in ("2D", "2Dr"):
        n = d[a]
        pts = [(d[a + 2 + 2 * i], d[a + 3 + 2 * i]) for i in range(n)]
        if kind == "2Dr":
            pts = [(x, y) for y, x in pts]
        return {"points": n, "flags": d[a + 1], "xy": pts}
    ny, nx, sign = d[a], d[a + 1], d[a + 2]
    out = {"rows": ny, "cols": nx, "signed": sign != 0}
    p = a + 3
    if kind == "3D":
        out["x_axis"] = list(d[p:p + nx])
        p += nx
    out["data"] = [list(d[p + r * nx:p + (r + 1) * nx]) for r in range(ny)]
    return out


def main():
    path = sys.argv[1]
    d = open(path, "rb").read()
    an, tables, unresolved = find(d)
    kinds = collections.Counter(t["kind"] for t in tables.values())
    print("%d tables (%s), %d calls with the table not in an LDX #" % (
        len(tables), ", ".join("%s: %d" % kv for kv in sorted(kinds.items())), len(unresolved)))
    for a in sorted(tables):
        t = tables[a]
        ins = "; ".join(" x ".join(k) + ("" if n == 1 else " (%d)" % n) for k, n in t["inputs"].most_common(3))
        print("$%04X %-3s %4d bytes  %2d calls  in: %s" % (a, t["kind"], t["size"], len(t["calls"]), ins))
    if "--json" in sys.argv:
        out = {"%04X" % a: {"kind": t["kind"], "size": t["size"],
                            "row_from": ["%04X" % r for r in t["row_from"]],
                            "calls": ["%05X" % c for c in t["calls"]],
                            "inputs": [list(k) for k in t["inputs"]],
                            **describe(d, a, t["kind"])} for a, t in sorted(tables.items())}
        json.dump(out, open(sys.argv[sys.argv.index("--json") + 1], "w"), indent=1)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Find candidate races between program contexts of different interrupt levels (SBEC3, CPU16).

    python3 tools/isr_races.py roms/04887050.bin [--json out.json]

Static analysis of the code found by tools/analyse.py (the same as for tools/gen_source.py):

* Interrupt levels. The CPU16 takes an interrupt only if its level is above the interrupt priority
  mask (IPL, CCR bits 7-5); entering the handler sets IPL to that level. Levels come from the init
  code of the image (LDD/LDAA #value before the store): PICR (periodic timer level and vector), ICR
  (GPT level, vector base and the source on the adjusted-channel vector), QILR/QIVR (SCI level and
  vector). The autovectors $11-$17 are the
  external IRQ1-7 pins at levels 1-7. Vectors that point to the reset code, or whose code reaches
  it, restart the program and are left out; any other vector of unknown level counts as level 7.
* IPL along the code: data flow from each handler entry (IPL = its level) and from RESET (IPL 7).
  ORP #m raises the mask bits it sets, ANDP #m clears the bits it clears, PULM with CCR and RTI end
  the knowledge (any level). A call passes the IPL to the callee; after a callee that contains no
  ORP, ANDP or PULM CCR (also in its callees) the IPL is unchanged, otherwise it is the set at the
  callee's RTS.
* Shared memory: Z-relative accesses with offsets below $7000 (Z = $F8000), byte by byte (a 16-bit
  access covers two bytes): RAM below $0800 (128 KiB images) or $1000 (256 KiB images), the
  external I/O block above it (rows marked io). Accesses through X, Y or E are not resolved
  (counted only).

A pair of accesses in one context can be broken by a handler whose level is above the lowest IPL
possible at the first access and that writes (lost update, torn read) or reads as 16 bits (torn
write) the location:

  lost update  read and later written back by separate instructions
  torn read    the two bytes of a 16-bit value written by the handler read by separate instructions
  torn write   the two bytes of a 16-bit value read by the handler written by separate instructions
  clobbered    a location stored and later loaded again as a temporary, which the handler also
               writes (its value can be replaced in between; window TEMP_WINDOW)

Single instructions are atomic against interrupts (INC, DEC, BSET, BCLR, 16-bit loads and stores).
The window follows the straight-line path (fall-through, unconditional branches, over calls) for
at most WINDOW instructions while the IPL stays below the handler level.

Every result is a candidate for review: whether the handler path can run at that moment is not
decided here.
"""
import argparse, collections, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import gen_source as g
from analyse import Analysis

WINDOW = 24
TEMP_WINDOW = 64
RAM_TOP = 0x7000
REG = {v["name"]: int(k, 16) - 0xF8000 for k, v in json.load(open(os.path.join(ROOT, "annotations",
       "hc16z_registers.json"))).items() if not k.startswith("_")}
READ = {"LDAA", "LDAB", "LDD", "LDE", "LDX", "LDY", "LDZ", "LDS", "LDED", "ADDA", "ADDB", "ADDD", "ADDE",
        "ADCA", "ADCB", "ADCD", "ADCE", "SUBA", "SUBB", "SUBD", "SUBE", "SBCA", "SBCB", "SBCD", "SBCE",
        "ANDA", "ANDB", "ANDD", "ANDE", "ORAA", "ORAB", "ORD", "ORE", "EORA", "EORB", "EORD", "EORE"}
COMPARE = {"CMPA", "CMPB", "CPD", "CPE", "CPX", "CPY", "CPZ", "CPS", "BITA", "BITB", "TST", "TSTW",
           "BRSET", "BRCLR"}
WRITE = {"STAA", "STAB", "STD", "STE", "STX", "STY", "STZ", "STS", "STED", "CLR", "CLRW"}
RMW = {"INC", "DEC", "COM", "NEG", "ASL", "ASR", "LSR", "ROL", "ROR", "INCW", "DECW", "COMW", "NEGW",
       "ASLW", "ASRW", "LSRW", "ROLW", "RORW", "BSET", "BCLR", "BSETW", "BCLRW"}
WIDE = {"LDD", "LDE", "LDX", "LDY", "LDZ", "LDS", "ADDD", "ADDE", "ADCD", "ADCE", "SUBD", "SUBE", "SBCD",
        "SBCE", "ANDD", "ANDE", "ORD", "ORE", "EORD", "EORE", "CPD", "CPE", "CPX", "CPY", "CPZ", "CPS",
        "STD", "STE", "STX", "STY", "STZ", "STS", "CLRW", "TSTW", "INCW", "DECW", "COMW", "NEGW", "ASLW",
        "ASRW", "LSRW", "ROLW", "RORW", "BSETW", "BCLRW"}
CALLS = {"JSR", "BSR", "LBSR"}


def ram(i):
    """Z-relative RAM offset of an instruction's memory operand, else None."""
    if i.mode not in ("IND8, Z", "IND16, Z"):
        return None
    v = dict(i.vals)
    off = v.get("ff", v.get("gggg"))
    if off is None or off >= RAM_TOP:
        return None
    return off


def span(i):
    a = ram(i)
    if a is None:
        return ()
    return (a, a + 1) if i.mn in WIDE else (a,)


def unresolved(i):
    return i.mode in ("IND8, X", "IND8, Y", "IND16, X", "IND16, Y", "IND20, X", "IND20, Y", "E, X",
                      "E, Y", "E, Z")


class Flow:
    def __init__(self, an, img):
        self.an, self.img = an, img
        self.tables = {}
        for base, n in an.tables.items():
            self.tables[base] = [int.from_bytes(img[base + 2 * k:base + 2 * k + 2], "big") for k in range(n)]
        self.indirect = self._indirect()

    def _indirect(self):
        """Indexed JMP/JSR sites -> targets. Three forms: a word table the analysis found whose
        address the code loads within the ten instructions before the site; JMP base,X or
        JMP base,Y into a table of jump instructions at or just after the base (JMP/BRA/LBRA
        entries of equal size, e.g. JMP $F236,X with X = 4 * index, or JSR/BRA pairs such as the
        OBD monitor dispatcher JMP $2027A,Y); JMP 0,X with X from LDX #first ... CPX #limit
        over such a table."""
        an = self.an
        out = {}
        bases = sorted(self.tables)
        addrs = sorted(an.insn)
        pos = {a: k for k, a in enumerate(addrs)}
        jumps = ("JMP", "BRA", "LBRA")

        calls = ("JSR", "BSR", "LBSR")

        def entries(first, limit=None):
            i = an.insn.get(first)
            if i is None or i.mn not in jumps + calls:
                return []
            ts, x = [], first
            if i.mn in jumps:
                step = i.size
                while x in an.insn and an.insn[x].mn in jumps and an.insn[x].size == step and len(ts) < 32:
                    if limit is not None and x >= limit:
                        break
                    ts.append(x)
                    x += step
                return ts
            # JSR target / BRA out pairs; the last call may fall through to the common exit
            step = None
            while x in an.insn and an.insn[x].mn in calls and len(ts) < 32:
                if limit is not None and x >= limit:
                    break
                ts.append(x)
                n = x + an.insn[x].size
                j = an.insn.get(n)
                if j is None or j.mn not in ("BRA", "LBRA"):
                    break
                s = n + j.size - x
                if step is not None and s != step:
                    break
                step, x = s, n + j.size
            return ts

        def table_at(base):
            # the index may start above zero: accept a table that begins a few bytes after the base
            for d in (0, 2, 4, 6, 8):
                ts = entries(base + d)
                if ts and (d == 0 or (len(ts) > 1 and d % (ts[1] - ts[0]) == 0) or len(ts) == 1):
                    return ts
            return []

        for a, i in an.insn.items():
            if i.mn not in ("JMP", "JSR") or i.target() is not None:
                continue
            v = dict(i.vals)
            ts = []
            if i.mode in ("IND20, X", "IND20, Y") and v.get("zggggg", 0):
                ts = table_at(v["zggggg"])       # a table of jump instructions at the base
            if not ts and i.mode == "IND20, X" and not v.get("zggggg", 0):
                first = limit = None
                for b in reversed(addrs[max(0, pos[a] - 8):pos[a]]):
                    j = an.insn[b]
                    jv = dict(j.vals)
                    if j.mn == "CPX" and j.mode.startswith("IMM") and limit is None:
                        limit = jv.get("jjkk")
                    if j.mn == "LDX" and j.mode.startswith("IMM"):
                        first = jv.get("jjkk")
                        break
                if first is not None:
                    ts = entries((a & 0xF0000) | first, None if limit is None else (a & 0xF0000) | limit)
            if not ts:
                # a word table counts only if the code just before the site loads its full
                # address (IND20 offset) or its 16-bit address in the site's bank
                refs = set()
                for b in addrs[max(0, pos[a] - 10):pos[a] + 1]:
                    for f, val in an.insn[b].vals:
                        if f == "zggggg":
                            refs.add(val)
                        elif f in ("jjkk", "gggg", "hhll"):
                            refs.add((a & 0xF0000) | val)
                base = v.get("zggggg", 0) if i.mode in ("IND20, X", "IND20, Y") else 0
                ts = []
                for b in bases:
                    if b in refs:
                        for w in self.tables[b]:
                            # JMP base,X with X loaded from the table: the word is an offset
                            t = (base + w) & 0xFFFFF if base else w
                            if t in an.insn:
                                ts.append(t)
            if ts:
                out[a] = ts
        return out

    def succ(self, a):
        i = self.an.insn[a]
        out = list(self.indirect.get(a, ()))
        t = i.target()
        if t is not None and t in self.an.insn:
            out.append(t)
        if i.falls_through() and a + i.size in self.an.insn:
            out.append(a + i.size)
        return out

    def reach(self, roots, stop=()):
        seen, work = set(), list(roots)
        while work:
            a = work.pop()
            if a in seen or a not in self.an.insn or a in stop:
                continue
            seen.add(a)
            work.extend(self.succ(a))
        return seen

    def body(self, entry):
        seen, work, calls = set(), [entry], set()
        while work:
            a = work.pop()
            if a in seen or a not in self.an.insn:
                continue
            seen.add(a)
            i = self.an.insn[a]
            if i.mn in ("RTS", "RTI"):
                continue
            if i.mn in CALLS:
                if i.target() in self.an.insn:
                    calls.add(i.target())
                calls.update(self.indirect.get(a, ()))
                work.append(a + i.size)
                continue
            work.extend(self.succ(a))
        return seen, calls


def changes_ipl(i):
    return i.mn in ("ORP", "ANDP", "RTI") or (i.mn == "PULM" and "CCR" in str(i))


def ipl_flow(fl, starts):
    """Possible IPL values before each instruction. starts: [(entry, ipl)]."""
    an = fl.an
    entries = {i.target() for i in an.insn.values() if i.mn in CALLS and i.target() in an.insn}
    for t in fl.indirect.values():
        entries.update(t)
    direct, callees = {}, {}
    for e in entries:
        b, cs = fl.body(e)
        direct[e] = any(changes_ipl(an.insn[x]) for x in b)
        callees[e] = cs
    mod = {e for e, d in direct.items() if d}
    grew = True
    while grew:
        grew = False
        for e, cs in callees.items():
            if e not in mod and cs & mod:
                mod.add(e); grew = True
    rts = {e: {x for x in fl.body(e)[0] if an.insn[x].mn == "RTS"} for e in mod}
    state = collections.defaultdict(set)
    work = list(starts)
    for _ in range(200):                     # repeat until call continuations see all callee results
        while work:
            a, s = work.pop()
            if a not in an.insn or s in state[a]:
                continue
            state[a].add(s)
            i = an.insn[a]
            v = dict(i.vals)
            n = {s}
            if i.mn == "ORP":
                n = {s | ((v.get("jjkk", 0) >> 5) & 7)}
            elif i.mn == "ANDP":
                n = {s & ((v.get("jjkk", 0xFFFF) >> 5) & 7)}
            elif i.mn == "PULM" and "CCR" in str(i):
                n = set(range(8))
            elif i.mn == "RTI":
                continue
            if i.mn in CALLS:
                targets = [i.target()] if i.target() in an.insn else list(fl.indirect.get(a, ()))
                after = set()
                for t in targets:
                    for x in n:
                        work.append((t, x))
                    if t in mod:
                        for r in rts[t]:
                            after |= state.get(r, set())
                    else:
                        after |= n
                for x in after:
                    work.append((a + i.size, x))
                continue
            for b in fl.succ(a):
                for x in n:
                    work.append((b, x))
        for a, i in an.insn.items():         # requeue call continuations with new callee results
            if i.mn in CALLS and i.target() in mod and a in state:
                for r in rts[i.target()]:
                    for x in state.get(r, ()):
                        if x not in state[a + i.size]:
                            work.append((a + i.size, x))
        if not work:
            break
    return state


A_WRITERS = {"LDAA", "ADDA", "ADCA", "SUBA", "SBCA", "ANDA", "ORAA", "EORA", "INCA", "DECA", "NEGA",
             "COMA", "ASLA", "ASRA", "LSRA", "ROLA", "RORA", "TBA", "XGAB", "TDE", "PULM", "MUL", "EMUL",
             "IDIV", "FDIV", "EDIV", "XGDX", "XGDY", "XGDZ", "XGDE", "LDD", "ADDD", "SUBD", "ANDD", "ORD",
             "EORD", "ADCD", "SBCD", "ASLD", "ASRD", "LSRD", "ROLD", "RORD", "NEGD", "COMD", "SXT", "TSTA",
             "TED", "TXD", "TYD", "TZD", "TSD", "TPD", "ABA", "CLRD", "DAA", "ADE", "SDE"}


def walk_ipl(fl, entry, level, visit, limit=400000):
    """Context-sensitive walk of a handler with its call stack and the IPL. Accumulator A is
    tracked as a constant after LDAA #/CLRA (unknown after any other write) so that a TSTA
    followed by BEQ/BNE (LBEQ/LBNE) with a known A follows only the taken side: IC1 calls
    MapTpsFilters with A=$55, which never reaches the IPL-changing A=0 path. visit(a, ipl_before,
    ipl_after, stack) is called for every state; PULM with CCR and RTI end a path."""
    an = fl.an
    seen = set()
    work = [(entry, level, (), None, False)]
    steps = 0
    while work and steps < limit:
        a, ipl, stack, acc, tested = work.pop()
        key = (a, ipl, stack[-3:], acc, tested)
        if key in seen or a not in an.insn:
            continue
        seen.add(key)
        steps += 1
        i = an.insn[a]
        v = dict(i.vals)
        n = ipl
        if i.mn == "ORP":
            n = ipl | ((v.get("jjkk", 0) >> 5) & 7)
        elif i.mn == "ANDP":
            n = ipl & ((v.get("jjkk", 0xFFFF) >> 5) & 7)
        visit(a, ipl, n, stack)
        if i.mn == "RTI" or (i.mn == "PULM" and "CCR" in str(i)):
            continue
        nacc, ntest = acc, False
        if i.mn == "LDAA" and i.mode.startswith("IMM"):
            nacc = v.get("ii")
        elif i.mn in ("CLRA", "CLRD"):
            nacc = 0
        elif i.mn == "TSTA":
            ntest = acc is not None
        elif i.mn in A_WRITERS:
            nacc = None
        if i.mn == "RTS":
            if stack:
                work.append((stack[-1], n, stack[:-1], nacc, False))
            continue
        if i.mn in CALLS:
            ts = [i.target()] if i.target() in an.insn else list(fl.indirect.get(a, ()))
            if len(stack) < 16:
                for t in ts:
                    work.append((t, n, stack + (a + i.size,), nacc, False))
            continue
        succ = fl.succ(a)
        if tested and i.mn in ("BEQ", "BNE", "LBEQ", "LBNE") and i.target() in an.insn:
            taken = (acc == 0) == (i.mn in ("BEQ", "LBEQ"))
            succ = [i.target()] if taken else [a + i.size]
        for b in succ:
            work.append((b, n, stack, nacc, ntest))


def lowered(fl, entry, level, names):
    """ANDP instructions that lower the IPL below a handler's own level, with the call chain that
    reaches them (walk_ipl)."""
    out = {}

    def visit(a, ipl, n, stack):
        if n < ipl and n < level and a not in out:
            out[a] = [names(x) for x in stack]
    walk_ipl(fl, entry, level, visit)
    return out


def init_value(an, reg, wide):
    """Immediate stored to a register by the init code (LDD/LDAA #v directly before the store)."""
    off = REG[reg]
    addrs = sorted(an.insn)
    pos = {a: k for k, a in enumerate(addrs)}
    for a, i in an.insn.items():
        if i.mn in ("STD", "STAA", "STAB") and dict(i.vals).get("gggg") == off:
            p = an.insn[addrs[pos[a] - 1]]
            if p.mn in ("LDD", "LDAA", "LDAB") and p.mode.startswith("IMM"):
                v = dict(p.vals)
                return v.get("jjkk", v.get("ii")), i.mn
    return None, None


def levels(an):
    lv, info = {}, {}
    picr, _ = init_value(an, "PICR", True)
    if picr is not None:
        lv[picr & 0xFF] = ("PIT", (picr >> 8) & 7)
        info["PICR"] = "$%04X" % picr
    icr, _ = init_value(an, "ICR", True)
    if icr is not None:
        base = icr & 0xF0
        names = ["GPT adjusted", "GPT IC1", "GPT IC2", "GPT IC3", "GPT OC1", "GPT OC2", "GPT OC3", "GPT OC4",
                 "GPT IC4/OC5", "GPT TOF", "GPT PAOV", "GPT PAI"]
        ipa = icr >> 12                  # the source moved to the adjusted-channel vector (base + 0)
        if 1 <= ipa <= 11:
            names[0] = names[ipa] + " (adjusted, IPA $%X)" % ipa
        for k, n in enumerate(names):
            lv[base + k] = (n, (icr >> 8) & 7)
        info["ICR"] = "$%04X" % icr
    qilr, how = init_value(an, "QILR", False)
    if qilr is not None:
        if how == "STD":
            sci, qivr = qilr >> 8 & 7, qilr & 0xFE
        else:
            q, _ = init_value(an, "QIVR", False)
            sci, qivr = qilr & 7, (q or 0) & 0xFE
        lv[qivr] = ("SCI", sci)
        lv[qivr | 1] = ("QSPI", (qilr >> (11 if how == "STD" else 3)) & 7)
        info["QILR"] = "$%X" % qilr
    for n in range(1, 8):
        lv.setdefault(0x10 + n, ("IRQ%d" % n, n))
    return lv, info


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image")
    ap.add_argument("--json")
    a = ap.parse_args()
    img = open(a.image, "rb").read()
    pn = os.path.splitext(os.path.basename(a.image))[0]
    an = Analysis(img).run()
    try:
        own, ref = g.annotation_set(img, pn)
        names = g.Names(an, img, own, ref)
        rname = lambda off: names.ram_name(off) if hasattr(names, "ram_name") else (own.get("ram") or {}).get("%04X" % off)
    except Exception:
        names, rname = None, lambda off: None
    ramn = {}
    try:
        ramn = {int(k, 16): v for k, v in json.load(open(os.path.join(ROOT, "annotations", "ports", pn, "ram.json"))).items()
                if not k.startswith("_")} if os.path.exists(os.path.join(ROOT, "annotations", "ports", pn, "ram.json")) else \
               {int(k, 16): v for k, v in json.load(open(os.path.join(ROOT, "annotations", "ram.json"))).items() if not k.startswith("_")}
    except Exception:
        pass
    vname = lambda off: ramn.get(off, "$%04X" % off)
    fl = Flow(an, img)
    vecs = an.vectors()
    reset = vecs[0][0]
    lv, info = levels(an)
    handlers = {}
    restart = []
    for t, w in vecs:
        if t == reset or t not in an.insn:
            continue
        n = int(w.split()[1]) if w.startswith("vector") else None
        if reset in fl.reach([t]):
            restart.append(w)
            continue
        name, level = lv.get(n, ("vector $%02X" % n if n is not None else w, 7))
        handlers.setdefault(t, (name, level, w))
    ctx = {}                                # instruction -> set of context names
    for t, (name, level, _) in handlers.items():
        for x in fl.reach([t], stop={reset}):
            ctx.setdefault(x, set()).add(name)
    main_ctx = fl.reach([reset])
    for x in main_ctx:
        ctx.setdefault(x, set()).add("main")
    # IPL before each instruction: context-sensitive walks (call stack, constant A) from RESET and
    # every handler; an instruction no walk reached falls back to the context-insensitive flow
    state = collections.defaultdict(set)
    complete = True
    for t, lvl in [(reset, 7)] + [(t, lvl) for t, (_, lvl, _) in handlers.items()]:
        def visit(x, ipl, n, stack):
            state[x].add(ipl)
        walk_ipl(fl, t, lvl, visit)
    rough = ipl_flow(fl, [(reset, 7)] + [(t, lvl) for t, (_, lvl, _) in handlers.items()])
    for x, v in rough.items():
        if x not in state:
            state[x] = set(v)
    hl = {name: level for _, (name, level, _) in handlers.items()}
    written = collections.defaultdict(lambda: collections.defaultdict(set))   # byte -> handler -> insns
    read16 = collections.defaultdict(lambda: collections.defaultdict(set))
    write16 = collections.defaultdict(lambda: collections.defaultdict(set))
    unres = 0
    for x, cs in ctx.items():
        i = an.insn[x]
        for c in cs - {"main"}:
            if unresolved(i) and (i.mn in WRITE or i.mn in RMW):
                unres += 1
            if i.mn in WRITE or i.mn in RMW:
                for b in span(i):
                    written[b][c].add(x)
            if i.mn in WIDE and (i.mn in READ or i.mn in COMPARE) and ram(i) is not None:
                read16[ram(i)][c].add(x)
            if i.mn in WIDE and i.mn in WRITE and ram(i) is not None:
                write16[ram(i)][c].add(x)
    rname = lambda x: names.name(x) if names else "$%05X" % x
    def where(x):
        if not names:
            return "$%05X" % x
        best = max((k for k in names.labels if k <= x and not names.labels[k].startswith("L")), default=None) \
            if hasattr(names, "labels") else None
        return "$%05X (%s)" % (x, names.labels[best]) if best is not None else "$%05X" % x
    def window(x, lowest, limit=WINDOW):
        out, b = [], x
        i = an.insn[b]
        t = i.target()
        b = t if i.mn in ("BRA", "LBRA", "JMP") and t in an.insn else b + i.size
        while len(out) < limit and b in an.insn:
            j = an.insn[b]
            if not state.get(b) or min(state[b]) > lowest:
                break
            out.append(b)
            if j.mn in ("RTS", "RTI") or (j.mn == "JMP" and j.target() is None):
                break
            t = j.target()
            b = t if j.mn in ("BRA", "LBRA", "JMP") and t in an.insn else b + j.size
        return out
    found = {}
    for x, cs in ctx.items():
        i = an.insn[x]
        if not state.get(x) or i.mn in RMW:
            continue
        low = min(state[x])
        pre = {h for h, l in hl.items() if l > low}
        if not pre:
            continue
        w = None
        def pre_hits(table, b):
            return {h: ys for h, ys in table.get(b, {}).items() if h in pre and h not in cs}
        if i.mn in READ:
            for b in span(i):
                hit = pre_hits(written, b)
                if hit:
                    w = w if w is not None else window(x, low)
                    st = next((y for y in w if an.insn[y].mn in WRITE and b in span(an.insn[y])), None)
                    if st is not None:
                        found[("lost update", b, x, st)] = (hit, cs)
        if (i.mn in READ or i.mn in COMPARE) and i.mn not in WIDE and ram(i) is not None:
            b = ram(i)
            for lo in (b - 1, b):
                hit = pre_hits(write16, lo)
                if hit:
                    w = w if w is not None else window(x, low)
                    other = lo + 1 if b == lo else lo
                    nx = next((y for y in w if (an.insn[y].mn in READ or an.insn[y].mn in COMPARE)
                               and an.insn[y].mn not in WIDE and ram(an.insn[y]) == other), None)
                    if nx is not None:
                        found[("torn read", lo, x, nx)] = (hit, cs)
        if i.mn in WRITE and i.mn not in ("CLR", "CLRW"):
            for b in span(i):
                hit = pre_hits(written, b)
                if not hit:
                    continue
                for y in window(x, low, TEMP_WINDOW):
                    j = an.insn[y]
                    if b in span(j) and (j.mn in READ or j.mn in COMPARE):
                        found[("clobbered", b, x, y)] = (hit, cs)
                        break
                    if b in span(j) and (j.mn in WRITE or j.mn in RMW):
                        break
        if i.mn in WRITE and i.mn not in WIDE and ram(i) is not None:
            b = ram(i)
            for lo in (b - 1, b):
                hit = pre_hits(read16, lo)
                if hit:
                    w = w if w is not None else window(x, low)
                    other = lo + 1 if b == lo else lo
                    nx = next((y for y in w if an.insn[y].mn in WRITE and an.insn[y].mn not in WIDE
                               and ram(an.insn[y]) == other), None)
                    if nx is not None:
                        found[("torn write", lo, x, nx)] = (hit, cs)
    io_base = 0x1000 if len(img) > 0x20000 else 0x800
    rows = []
    for (kind, b, x, y), (hit, cs) in sorted(found.items(), key=lambda k: (k[0][0], k[0][2])):
        rows.append(dict(kind=kind, var=vname(b), addr="$%04X" % b, io=b >= io_base, first=where(x), second=where(y),
                         context=sorted(cs), ipl=sorted(state[x]),
                         handlers={h: ["$%05X" % z for z in sorted(ys)] for h, ys in sorted(hit.items())}))
    lowering = {}
    for t, (name, level, _) in handlers.items():
        if level == 0:
            continue
        for x, chain in lowered(fl, t, level, lambda r: where(r)).items():
            lowering.setdefault(name, []).append(dict(at=where(x), instruction=str(an.insn[x]).split(None, 1)[1].strip(),
                                                    returns_to=chain))
    rep = dict(image=pn, levels=info, ipl_lowered_in_handlers=lowering, handlers={"$%05X" % t: dict(name=n, level=l, vector=w)
                                                for t, (n, l, w) in sorted(handlers.items())},
               restart_vectors=len(restart), instructions=len(an.insn), main_context=len(main_ctx),
               unresolved_handler_writes=unres, indirect_sites=len(fl.indirect), candidates=rows)
    print("%s: %d instructions, %d in main context; init %s" % (pn, len(an.insn), len(main_ctx),
          ", ".join("%s %s" % kv for kv in info.items())))
    print("Handlers: %s; %d restart vectors left out" % (
        ", ".join("%s L%d" % (n, l) for _, (n, l, _) in sorted(handlers.items(), key=lambda kv: -kv[1][1])), len(restart)))
    print("Handler writes through X, Y or E not resolved: %d" % unres)
    for name, items in sorted(lowering.items()):
        for it in items:
            print("IPL lowered below the level of %s at %s (%s); returns to %s" % (
                name, it["at"], it["instruction"], " <- ".join(reversed(it["returns_to"])) or "the handler"))
    print("Candidates: %d" % len(rows))
    for r in rows:
        print("  %-11s %-28s %s%s  %s -> %s  ctx %s IPL %s  preempted by %s" % (
            r["kind"], r["var"], r["addr"], " io" if r["io"] else "", r["first"], r["second"], ",".join(r["context"]),
            ",".join(map(str, r["ipl"])), ", ".join("%s(L%d)" % (h, hl[h]) for h in r["handlers"])))
    if a.json:
        json.dump(rep, open(a.json, "w"), indent=1)
        open(a.json, "a").write("\n")


if __name__ == "__main__":
    main()

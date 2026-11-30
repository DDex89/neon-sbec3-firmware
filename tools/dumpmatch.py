"""Shift-tolerant comparison of a dump with a stock image (used by tools/dumpcheck.py).

Where tools/dumpcheck.py compares address by address, this module looks for every routine of the
stock image anywhere in the dump, so it still works when the dump is another program revision in
which code and tables have moved.

Routines: every call target, vector target and named label of the stock image that is decoded
code. A routine runs from its start over contiguous decoded instructions up to the next routine.

Each routine is classed as:
  same       identical bytes at the same address
  moved      identical bytes at another address
  relocated  the same instructions at another address, only addresses differ: EXT addresses
             (hhll, hhll2, zbhhll), IND20 offsets (zggggg), 16-bit immediates (jjkk) and long
             branch offsets (rrrr) are not compared
  remapped   as relocated, and the RAM offsets differ as well (IND16 and IND8 offsets, gggg and
             ff, not compared): the same code with another RAM layout
  partial    at least PARTIAL of its instructions (compared as for remapped) are found in order
             at one place; it counts with that fraction
  missing    not found

Where a routine was found, the address operands of its instructions are paired with those of the
dump. The pairs map stock addresses to dump addresses: calibration items read by the code are
located in the dump this way even when their values differ.
"""
import bisect, collections, difflib, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cpu16 import decode

MASK = {"hhll", "hhll2", "zbhhll", "zggggg", "jjkk", "rrrr"}
RAM_MASK = MASK | {"gggg", "ff"}
ADDRESS_FIELDS = {"hhll", "hhll2", "zbhhll", "zggggg", "jjkk"}
K = 3               # instructions per anchor
PARTIAL = 0.6
KEY_ROUTINES = ("CalcFuelPulse", "Lookup2D", "Lookup3D", "Lookup3DNorm", "Lookup2DRev", "CalcBaseSpark")


def sig(ins, mask=MASK):
    return (ins.key, tuple(None if f in mask else v for f, v in ins.vals))


def rsig(ins):
    return sig(ins, RAM_MASK)


class DumpIndex:
    """Instruction decode of the dump at every even address, with K-instruction anchors."""

    def __init__(self, dump):
        self.dump = dump
        self.ins = {}
        for a in range(0, len(dump) - 1, 2):
            i = decode(dump, a)
            if i is not None:
                self.ins[a] = i
        self.anchors = collections.defaultdict(list)
        for a in self.ins:
            key = self.run(a, K)
            if key is not None:
                self.anchors[key].append(a)

    def run(self, a, n):
        out = []
        for _ in range(n):
            i = self.ins.get(a)
            if i is None:
                return None
            out.append(rsig(i))
            a += i.size
        return tuple(out)

    def walk(self, a, n):
        out = []
        for _ in range(n):
            i = self.ins.get(a)
            if i is None:
                break
            out.append(i)
            a += i.size
        return out


def routines(an, names):
    starts = set(names.callers) | set(names.vec_of) | set(names.labels_ann)
    starts = {s for s in starts if s in an.insn}
    out = []
    for s in sorted(starts):
        body, a = [], s
        while a in an.insn and (a == s or a not in starts):
            body.append(an.insn[a])
            a += an.insn[a].size
        if len(body) >= K and a - s >= 8:
            out.append((s, names.name(s), body))
    return out


def evaluate(body, idx, start):
    """Candidate tuple for `body` placed at dump address `start`, or None."""
    got = idx.walk(start, len(body) + 8)
    if not got:
        return None
    if [sig(i) for i in got[:len(body)]] == [sig(i) for i in body]:
        return (start, "relocated", list(zip(body, got)))
    rsigs = [rsig(i) for i in body]
    gs = [rsig(i) for i in got]
    if gs[:len(rsigs)] == rsigs:
        return (start, "remapped", list(zip(body, got)))
    blocks = difflib.SequenceMatcher(None, rsigs, gs, autojunk=False).get_matching_blocks()
    n = sum(b.size for b in blocks)
    if n >= PARTIAL * len(rsigs):
        pairs = [(body[b.a + k], got[b.b + k]) for b in blocks for k in range(b.size)]
        return (start, "partial", pairs, n / len(rsigs))
    return None


def find(r, idx):
    """Candidates (dump start, class, aligned instruction pairs) for one routine, best first."""
    s, _, body = r
    raw = b"".join(i.raw for i in body)
    d = idx.dump
    size = len(raw)
    if d[s:s + size] == raw:
        return [(s, "same", list(zip(body, idx.walk(s, len(body)))))]
    hits, p = [], d.find(raw)
    while p >= 0 and len(hits) < 8:
        if not p & 1:
            hits.append(p)
        p = d.find(raw, p + 1)
    if hits:
        return [(h, "moved", list(zip(body, idx.walk(h, len(body))))) for h in hits]
    sigs = [sig(i) for i in body]
    rsigs = [rsig(i) for i in body]
    votes = collections.Counter()
    offs = [i.addr - s for i in body]
    for k in range(0, len(body) - K + 1, max(1, len(body) // 12)):
        for a in idx.anchors.get(tuple(rsigs[k:k + K]), ())[:16]:
            votes[a - offs[k]] += 1
    out = [c for c in (evaluate(body, idx, start) for start, _ in votes.most_common(4)) if c]
    out.sort(key=rank)
    return out


def rank(c):
    """Lower is better: whole matches first, then partial ones by their matched fraction."""
    return {"same": 0, "moved": 0, "relocated": 0, "remapped": 1}[c[1]] if len(c) == 3 else 2 - c[3]


def match(an, names, idx, cal_items):
    """Compare one stock image with the dump index. cal_items: address -> name of calibration
    items and scalars of the stock image."""
    rs = routines(an, names)
    cand = {r[0]: find(r, idx) for r in rs}
    # Pass 1: unambiguous results give the shift of their region; pass 2 picks, for every
    # ambiguous routine, the candidate whose shift equals that of the nearest decided routine.
    decided = {s: c[0] for s, c in cand.items() if len(c) == 1}
    keys = sorted(decided)
    shifts = [decided[s][0] - s for s in keys]
    body_of = {r[0]: r[2] for r in rs}
    for s, c in cand.items():
        whole = c and c[0][1] in ("same", "moved", "relocated", "remapped")
        if len(c) == 1 and whole:
            continue
        j = bisect.bisect_left(keys, s)
        near = [shifts[x] for x in (j - 1, j) if 0 <= x < len(keys) and decided[keys[x]][1] != "partial"]
        want = near[0] if near else 0
        if not whole:   # a changed or missing routine: try it where its neighbours moved to
            e = evaluate(body_of[s], idx, s + want)
            if e and (not c or rank(e) <= rank(c[0]) + 0.05):
                c = [e] + c
        if c:
            decided[s] = min(c, key=lambda x: (rank(x) > rank(c[0]) + 0.05, abs((x[0] - s) - want), rank(x)))
    by_class = collections.Counter()
    weighted = 0.0
    total = 0
    result = {}
    amap = collections.defaultdict(collections.Counter)
    for s, name, body in rs:
        size = sum(i.size for i in body)
        total += size
        c = decided.get(s)
        cls = c[1] if c else "missing"
        by_class[cls] += size
        weighted += size * (c[3] if cls == "partial" else 0 if cls == "missing" else 1)
        result[s] = dict(name=name, size=size, cls=cls, at=c[0] if c else None)
        if c:
            for a, b in c[2]:
                if a.key != b.key:
                    continue
                for (f, va), (_, vb) in zip(a.vals, b.vals):
                    if f in ADDRESS_FIELDS:
                        amap[va][vb] += 1
    score = weighted / total if total else 0.0
    located = {}
    for a, name in cal_items.items():
        if a in amap:
            located[a] = (name, amap[a].most_common(1)[0][0])
    return dict(routines=result, by_class=dict(by_class), total=total, score=score, located=located,
                regions=regions(result))


def regions(result, least=64):
    """Runs of routines that keep the same shift: (stock first, stock last, shift). Only routines
    found whole count, and runs shorter than `least` bytes are left out: a short routine can also
    match a look-alike elsewhere."""
    out = []
    for s in sorted(result):
        r = result[s]
        if r["at"] is None or r["cls"] == "partial":
            continue
        sh = r["at"] - s
        if out and out[-1][2] == sh:
            out[-1][1] = s + r["size"] - 1
        else:
            out.append([s, s + r["size"] - 1, sh])
    return [g for g in out if g[1] - g[0] + 1 >= least]


def key_routines(m):
    out = []
    for s, r in sorted(m["routines"].items()):
        if r["name"] in KEY_ROUTINES:
            out.append(dict(name=r["name"], stock="$%05X" % s, cls=r["cls"],
                            dump=("$%05X" % r["at"]) if r["at"] is not None else None))
    return out

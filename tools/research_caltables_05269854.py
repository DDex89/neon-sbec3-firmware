#!/usr/bin/env python3
"""RESEARCH ONLY: CAL-DISCOVERY-19 exact stock 05269854 candidate.

Derived from caltables.py blob 53709f057d1cecdc724b26df5895f0996af96619.
Not native-tested or approved for release. Uses a reviewed pointer manifest instead of
unrestricted cross-call walking; conservative row source handling.

Find the calibration tables of an SBEC3 image from the calls to the table lookup routines.

    python3 tools/caltables.py roms/05293190AC.bin [--json out.json]

The lookup routines take the table address in X (XK is forced to 0, so all tables lie in bank 0).
For every call the code before it is searched for `LDX #table`, and for the registers that carry
the inputs. The table header then gives the size. Formats (see docs/en/calibration.md):

  2D   Lookup2D      n, flags, n x (x, y)                    x ascending, bytes
  2Dr  Lookup2DRev   n, -,     n x (y, x)                    the same with the pair reversed
  3D   Lookup3D      ny, nx, sign, nx axis bytes, ny x nx    row input 0-255, column input on the axis
  3Dn  Lookup3DNorm  ny, nx, sign, ny x nx                   both inputs 0-255 (no stored axis)
"""
import collections, hashlib, json, os, sys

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
}
NAMES = {"2D": "Lookup2D", "2Dr": "Lookup2DRev", "3D": "Lookup3D", "3Dn": "Lookup3DNorm"}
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


ROM_SHA256 = "aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38"
MANIFEST = os.path.join(ROOT, "docs", "en", "05269854-calibration-discovery-19.json")


def reviewed_pointers(data):
    """Return exact-ROM-only reviewed 2D pointer sets. Fail closed on any mismatch."""
    if len(data) != 131072 or hashlib.sha256(data).hexdigest() != ROM_SHA256:
        raise ValueError("research discovery requires exact stock 05269854")
    with open(MANIFEST, encoding="utf-8") as f:
        m = json.load(f)
    if m["rom"]["previouslyVerifiedSha256"] != ROM_SHA256:
        raise ValueError("manifest ROM digest mismatch")
    tables = {}
    for row in m["tables"]:
        a = int(row["address"], 16)
        if not 0 <= a < 0xFFFF or a in tables:
            raise ValueError("manifest table address/duplicate")
        b = bytes(row["bytes"])
        if (row["kind"] != "2D" or not 1 <= data[a] <= 64
                or data[a + 1] not in (0x20, 0x80)
                or len(b) != table_size(data, a, "2D")
                or data[a:a + len(b)] != b):
            raise ValueError("manifest table mismatch at %04X" % a)
        tables[a] = row
    calls = {}
    for row in m["calls"]:
        a = int(row["call"], 16)
        if not 0 <= a <= len(data) - 4 or a & 1:
            raise ValueError("manifest call address")
        if bytes(row["opcode"]) != bytes.fromhex("FA00E400") or data[a:a + 4] != bytes(row["opcode"]):
            raise ValueError("manifest call mismatch at %05X" % a)
        ts = {int(t, 16) for t in row["targets"]}
        if not ts or not ts <= tables.keys() or a in calls:
            raise ValueError("manifest pointer set mismatch at %05X" % a)
        calls[a] = ts
    return calls


def resolve_rows(row_calls, by_call):
    """Only publish a row scale if every represented source resolves to one common table."""
    rows = collections.Counter()
    ambiguous = {}
    for c, n in row_calls.items():
        choices = by_call.get(c, set())
        if len(choices) != 1:
            ambiguous[c] = sorted(choices)
        else:
            rows[next(iter(choices))] += n
    if ambiguous or len(rows) > 1:
        return collections.Counter(), {"calls": ambiguous, "possible_scales": sorted(rows)}
    return rows, {}


def find(data, an=None):
    explicit = reviewed_pointers(data)
    an = an or Analysis(data).run()
    seen_explicit = set()
    ROUTINES.clear()
    ROUTINES.update(routines(data))
    pred = predecessors(an)
    tables = {}
    unresolved = []
    for a in sorted(an.insn):
        ins = an.insn[a]
        if ins.mn != "JSR" or ins.target() not in ROUTINES:
            continue
        kind = ROUTINES[ins.target()]
        found = []
        for prev in paths_back(an, pred, a):
            tab = None
            for p in prev:
                if p.mn == "LDX" and p.mode == "IMM16":
                    tab = dict(p.vals)["jjkk"]
                    break
                if p.mn in WRITES_X:
                    break
            if tab is None:
                continue
            ina = operand(*source_of(prev, "A"))
            inb = operand(*source_of(prev, "B")) if kind == "3D" else None
            # for a row position that comes from another lookup: that lookup's call address
            src = None
            if ina.startswith("result of"):
                src = next((p.addr for p in prev if p.mn == "JSR"), None)
            found.append((tab, (ina, inb) if inb else (ina,), src))
        if a in explicit:
            if kind != "2D":
                raise ValueError("manifest target is not decoded Lookup2D at %05X" % a)
            seen_explicit.add(a)
            auto = {tab for tab, _, _ in found}
            # Do not infer input values or row provenance for restored pointers.
            found.extend((tab, ("?",), None) for tab in sorted(explicit[a] - auto))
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
    if seen_explicit != set(explicit):
        raise ValueError("manifest calls absent from decoder: %s" % sorted(set(explicit) - seen_explicit))
    by_call = collections.defaultdict(set)
    for tab, t in tables.items():
        for c in t["calls"]:
            by_call[c].add(tab)
    # Lexical source_of() does not prove every register-producing path. Only the four
    # independently reviewed stock main-map row scales are admitted for inverse labels.
    reviewed_scales = {0x0715: 0x0483, 0x07C2: 0x048F,
                       0x1497: 0x0483, 0x1544: 0x048F}
    for a, t in tables.items():
        rows, ambiguous = resolve_rows(t.pop("row_calls"), by_call)
        t["row_candidates"] = rows
        t["row_from"] = collections.Counter()
        if a in reviewed_scales and reviewed_scales[a] in tables and t["kind"] in ("3D", "3Dn"):
            t["row_from"][reviewed_scales[a]] = 1
        elif t["kind"] in ("3D", "3Dn"):
            ambiguous["policy"] = "position-only; complete row provenance not reviewed"
        if ambiguous:
            t["row_ambiguous"] = ambiguous
    return an, tables, unresolved


def describe(d, a, kind):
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
                            "row_candidates": ["%04X" % r for r in t.get("row_candidates", {})],
                            "row_ambiguous": t.get("row_ambiguous", {}),
                            "calls": ["%05X" % c for c in t["calls"]],
                            "inputs": [list(k) for k in t["inputs"]],
                            **describe(d, a, t["kind"])} for a, t in sorted(tables.items())}
        json.dump(out, open(sys.argv[sys.argv.index("--json") + 1], "w"), indent=1)


WORD_STEP_MANIFEST = os.path.join(ROOT, "docs", "en", "05269854-calibration-word-step.json")


def word_step_items(data, cal, an):
    """Represent reviewed packed triples without exposing the count byte.
    
    Each grid uses one disjoint contiguous byte range. The two outputs stay
    separate unsigned bytes; no timing or physical-unit inference.
    """
    with open(WORD_STEP_MANIFEST, encoding="utf-8") as f:
        m = json.load(f)
    if m["romBlob"] != "e61e8c99813e95d2cfb4c8327c58bb2922fd01d0":
        raise ValueError("word-step manifest ROM identity")
    expected = {0x1148, 0x1166, 0x1176, 0x119A, 0x266D}
    seen = set()
    pending = {}
    spans = [(a, a + t["size"]) for a, t in cal.items.items()]
    spans += [(a, a + t.get("size", 1)) for a, t in cal.scalars.items()]
    for row in m["tables"]:
        a = int(row["address"], 16)
        if a not in expected or a in seen:
            raise ValueError("word-step address or duplicate")
        seen.add(a)
        n = data[a]
        size = 1 + 3 * n
        if (not 1 <= n <= 64 or n != row["count"] or size != row["size"]
                or data[a:a + size] != bytes(row["bytes"])):
            raise ValueError("word-step header/payload mismatch at %04X" % a)
        xs = data[a + 1:a + size:3]
        if any(x <= y for x, y in zip(xs, xs[1:])):
            raise ValueError("word-step thresholds not strictly descending")
        if any(lo < a + size and a < hi for lo, hi in spans):
            raise ValueError("word-step overlap at %04X" % a)
        if any(x in an.insn for x in range(a, a + size)):
            raise ValueError("word-step overlaps decoded code")
        spans.append((a, a + size))
        name = "WordStep_%04X" % a
        pending[a + 1] = dict(kind="grid", name=name, size=3 * n,
                             rows=n, cols=3, calls=[], cur={
                                 "category": "Research raw",
                                 "desc": "LookupWordStep header $%04X (count excluded); "
                                         "columns: threshold raw, high counter, low counter. "
                                         "Descending step selection, no physical units." % a})
    if seen != expected:
        raise ValueError("word-step manifest incomplete")
    return pending


def verify_word_step_xdf(path):
    """Strict geometry check for the five research-only grids.
    
    Stock xdfcheck checks bounds but does not enforce grid dimensions
    or treat missing grids as errors.
    """
    from xml.etree import ElementTree as ET
    root = ET.parse(path).getroot()
    with open(WORD_STEP_MANIFEST, encoding="utf-8") as f:
        manifest = json.load(f)
    tables = root.findall("XDFTABLE")
    for row in manifest["tables"]:
        a = int(row["address"], 16)
        name = "WordStep_%04X" % a
        matches = [t for t in tables if t.findtext("title") == name]
        if len(matches) != 1:
            raise ValueError("%s missing or duplicate" % name)
        axes = [ax for ax in matches[0].findall("XDFAXIS")
                if ax.find("EMBEDDEDDATA") is not None]
        if len(axes) != 1 or axes[0].get("id") != "z":
            raise ValueError("%s unexpected embedded axes" % name)
        z = axes[0]
        d = z.find("EMBEDDEDDATA")
        expected = {"mmedaddress": a + 1, "mmedelementsizebits": 8,
                    "mmedrowcount": row["count"], "mmedcolcount": 3,
                    "mmedtypeflags": 0, "mmedmajorstridebits": 0,
                    "mmedminorstridebits": 0}
        for key, value in expected.items():
            if int(d.get(key, "-1"), 0) != value:
                raise ValueError("%s incorrect %s" % (name, key))
        math = z.find("MATH")
        if math is None or math.get("equation") != "X":
            raise ValueError("%s non-raw equation" % name)


def install_research_layout():
    """Use the same isolated layout for scratch generation and checking."""
    import gen_source
    base = gen_source.Calibration

    class ResearchCalibration(base):
        def __init__(self, data, an, names, own=gen_source.load):
            super().__init__(data, an, names, own)
            items = word_step_items(data, self, an)
            self.items.update(items)
            self.labels.update({a: t["name"] for a, t in items.items()})

    gen_source.Calibration = ResearchCalibration


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[2] in ("--xdf", "--check"):
        mode = sys.argv[2]
        rom, output = sys.argv[1], os.path.realpath(sys.argv[3])
        root = os.path.realpath(os.path.join(ROOT, "out", "research"))
        identity = None
        if len(sys.argv) != 4:
            if (len(sys.argv) != 6 or sys.argv[4] not in ("--identity-ledger", "--init-identity-ledger")
                    or (mode == "--check" and sys.argv[4] != "--identity-ledger")):
                raise ValueError("invalid identity ledger mode")
            ledger = os.path.realpath(sys.argv[5])
            if (os.path.commonpath([root, ledger]) != root or ledger == root
                    or ledger == output or not ledger.endswith(".json")):
                raise ValueError("identity ledger must be a separate JSON under out/research")
            identity = ledger, sys.argv[4] == "--init-identity-ledger"
        if os.path.basename(rom) != "05269854.bin":
            raise ValueError("name ROM 05269854.bin for correct annotation selection")
        if os.path.commonpath([root, output]) != root or output == root:
            raise ValueError("research XDF under out/research only")
        if mode == "--xdf" and os.path.exists(output):
            raise ValueError("refusing overwrite")
        if mode == "--check" and not os.path.isfile(output):
            raise ValueError("research XDF not found")
        with open(rom, "rb") as f:
            reviewed_pointers(f.read())
        sys.modules["caltables"] = sys.modules[__name__]
        install_research_layout()
        sys.argv = [sys.argv[0], rom, output]
        if mode == "--xdf":
            os.makedirs(os.path.dirname(output), exist_ok=True)
            import xdf
            # No physical units inferred from RAM symbol names in this scratch XDF.
            # Explicitly reviewed annotations still apply.
            xdf.INPUT_UNITS.clear()
            if identity is None:
                xdf.main()
            else:
                import tempfile
                from pathlib import Path
                from research_xdf_identity import publish
                with tempfile.TemporaryDirectory(dir=os.path.dirname(output)) as scratch:
                    generated = os.path.join(scratch, "generated.xdf")
                    sys.argv[2] = generated
                    xdf.main()
                    verify_word_step_xdf(generated)
                    seed = Path(ROOT) / "docs/research/05269854-curated-candidate.xdf"
                    publish(generated, output, identity[0], seed, identity[1])
                print("Research identity ledger applied; strict geometry and release checks remain separate.")
        else:
            verify_word_step_xdf(output)
            if identity is not None:
                from pathlib import Path
                from research_xdf_identity import check
                seed = Path(ROOT) / "docs/research/05269854-curated-candidate.xdf"
                print("Identity ledger: %d matching items" % check(output, identity[0], seed))
            import xdfcheck
            xdfcheck.main()
    else:
        main()

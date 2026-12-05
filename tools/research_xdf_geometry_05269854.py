#!/usr/bin/env python3
"""Read-only geometry comparison for CAL-DISCOVERY-24 (not an XDF generator)."""
import argparse
import json
from pathlib import Path
from xml.etree import ElementTree as ET


def geometry(address, bits, rows, cols, major, minor, flags):
    if bits != 8 or min(rows, cols) < 1 or rows * cols > 4096:
        raise ValueError("unsupported element width or dimensions")
    if address < 0 or major < 0 or minor < 0 or major % 8 or minor % 8:
        raise ValueError("invalid byte addressing")
    stride = major // 8 or (cols if rows > 1 else 1)
    step = minor // 8 or 1
    cells = tuple(address + r * stride + c * (step if rows > 1 else stride)
                  for r in range(rows) for c in range(cols))
    if len(set(cells)) != len(cells):
        raise ValueError("duplicate cell address")
    return bits, rows, cols, flags, cells


def expected(g):
    return geometry(int(g["address"], 16), g["elementBits"], g["rows"],
                    g["cols"], g["majorStrideBits"], g["minorStrideBits"], g["typeFlags"])


def observed(d):
    def number(key, default=0):
        return int(d.get(key, str(default)), 0)
    return geometry(number("mmedaddress", -1), number("mmedelementsizebits", 8),
                    number("mmedrowcount", 1), number("mmedcolcount", 1),
                    number("mmedmajorstridebits"), number("mmedminorstridebits"),
                    number("mmedtypeflags"))


def compare(root, manifest, curated=False):
    all_rows = manifest["tables"]
    if len(all_rows) != 347 or len({r["address"] for r in all_rows}) != 347:
        raise ValueError("unexpected manifest inventory")
    rows = [r for r in all_rows if not curated or "curated" in r["sources"]]
    by_z = {int(r["embedded"]["z"]["address"], 16): r for r in rows}
    if len(by_z) != len(rows) or (curated and len(rows) != 45):
        raise ValueError("ambiguous manifest or curated inventory")
    errors, extra, seen, matched = [], [], set(), set()
    for t in root.findall("XDFTABLE"):
        name = t.findtext("title") or "unnamed"
        try:
            axes = t.findall("XDFAXIS")
            by_axis = {a.get("id"): a for a in axes}
            if len(axes) != 3 or set(by_axis) != {"x", "y", "z"}:
                raise ValueError("missing, duplicate or unexpected axis")
            if any(len(a.findall("EMBEDDEDDATA")) > 1 for a in axes):
                raise ValueError("duplicate embedded data")
            z = by_axis["z"].find("EMBEDDEDDATA")
            if z is None:
                raise ValueError("missing embedded z")
            addr = int(z.get("mmedaddress", "-1"), 0)
            r = by_z.get(addr)
            if r is None:
                extra.append({"title": name, "zAddress": hex(addr)})
                continue
            header = r["address"]
            if header in seen:
                raise ValueError("duplicate expected table " + header)
            seen.add(header)
            emb = r["embedded"]
            actual = {k: a.find("EMBEDDEDDATA") for k, a in by_axis.items()
                      if a.find("EMBEDDEDDATA") is not None}
            if set(actual) != set(emb):
                raise ValueError("unexpected embedded axis set")
            for k, g in emb.items():
                if observed(actual[k]) != expected(g):
                    raise ValueError("axis " + k + " geometry mismatch")
            nz, nx = emb["z"]["rows"], emb["z"]["cols"]
            for k, n in (("x", nx), ("y", nz)):
                a = by_axis[k]
                if int(a.findtext("indexcount", "-1")) != n:
                    raise ValueError("axis " + k + " indexcount mismatch")
                if k not in emb:
                    indexes = [int(label.get("index", "-1")) for label in a.findall("LABEL")]
                    if indexes != list(range(n)):
                        raise ValueError("axis " + k + " label indexes mismatch")
            matched.add(header)
        except (ValueError, TypeError, KeyError) as e:
            errors.append({"title": name, "error": str(e)})
    missing = sorted({r["address"] for r in rows} - matched)
    return {"expected": len(rows), "matched": len(matched), "missing": missing,
            "extra": extra, "errors": errors,
            "pass": not (missing or extra or errors)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("xdf", type=Path)
    p.add_argument("--manifest", type=Path, default=Path(__file__).resolve().parents[1] /
                   "docs/en/05269854-calibration-discovery-24-geometry.json")
    p.add_argument("--curated", action="store_true", help="require only the 45 curated tables")
    a = p.parse_args()
    result = compare(ET.parse(a.xdf).getroot(), json.loads(a.manifest.read_text(encoding="utf-8")), a.curated)
    print(json.dumps(result, indent=2))
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Read-only structural checks for the stock 05269854 XDF profile."""
import argparse
import json
from pathlib import Path
from xml.etree import ElementTree as ET

ITEMS = {"XDFTABLE", "XDFCONSTANT", "XDFFLAG"}


def check(root):
    errors = []

    def one(parent, tag, context):
        children = parent.findall(tag)
        if len(children) != 1:
            errors.append(f"{context}: expected one {tag}, found {len(children)}")
        return children[0] if children else None

    def number(value, context):
        try:
            return int(value, 0)
        except (TypeError, ValueError):
            errors.append(f"{context}: invalid integer")
            return None

    if root.tag != "XDFFORMAT" or root.get("version") != "1.60":
        errors.append("unexpected root or version")
    header = one(root, "XDFHEADER", "root")
    category_ids = []
    if header is not None:
        offset = one(header, "BASEOFFSET", "header")
        if offset is not None and any(number(offset.get(k), k) != 0 for k in ("offset", "subtract")):
            errors.append("unexpected base offset")
        region = one(header, "REGION", "header")
        if region is not None and (number(region.get("startaddress"), "region start") != 0 or
                                   number(region.get("size"), "region size") != 131072):
            errors.append("unexpected ROM region")
        category_ids = [number(c.get("index"), "category index") for c in header.findall("CATEGORY")]
        if category_ids != list(range(len(category_ids))):
            errors.append("noncontiguous or duplicate category indices")
    ids, titles = set(), set()
    items = [n for n in root if n.tag in ITEMS]
    references = 0
    for item in items:
        ident = number(item.get("uniqueid"), "item ID")
        if ident is None or ident <= 0 or ident in ids:
            errors.append("invalid or duplicate item ID")
        ids.add(ident)
        title_node = one(item, "title", "item")
        title = (title_node.text or "").strip() if title_node is not None else ""
        if not title or title in titles:
            errors.append("blank or duplicate title")
        titles.add(title)
        for ref in item.findall("CATEGORYMEM"):
            references += 1
            cat = number(ref.get("category"), "category reference")
            if cat is None or not 1 <= cat <= len(category_ids):
                errors.append("category reference outside header")
        if item.tag == "XDFTABLE":
            axes = item.findall("XDFAXIS")
            if len(axes) != 3 or {a.get("id") for a in axes} != {"x", "y", "z"}:
                errors.append("missing or duplicate axis")
            for axis in axes:
                if axis.get("id") in ("x", "y"):
                    count = one(axis, "indexcount", "display axis")
                    if count is not None:
                        n = number(count.text, "indexcount")
                        if n is None or n < 1:
                            errors.append("invalid display indexcount")
                for label in axis.findall("LABEL"):
                    if not (label.get("value") or "").strip():
                        errors.append("missing label value")
    if not items:
        errors.append("no calibration items")
    return {"pass": not errors, "items": len(items), "categories": len(category_ids),
            "categoryReferences": references, "errors": errors}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("xdf", type=Path)
    args = p.parse_args()
    try:
        result = check(ET.parse(args.xdf).getroot())
    except (ET.ParseError, OSError) as exc:
        result = {"pass": False, "errors": [str(exc)]}
    print(json.dumps(result, indent=2))
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

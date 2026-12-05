#!/usr/bin/env python3
"""Compare external numeric observations with the CAL67 synthetic reference."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

REFERENCE_SHA = "1e0338b0a7e7ec9d734a33c4b082b559522bae76e45c627fb1305c3cee8cfdbf"


def compare(reference_bytes, observations, knots_only=False):
    if sha256(reference_bytes).hexdigest() != REFERENCE_SHA:
        raise ValueError("Reference digest mismatch")
    reference = {}
    for row in map(json.loads, reference_bytes.splitlines()):
        if not knots_only or row["category"] == "knot":
            reference[row["fixture"], row["x"]] = row
    seen = set()
    counts = Counter()
    errors = []
    for row in observations:
        if not isinstance(row, dict) or set(row) != {"fixture", "x", "actual"}:
            raise ValueError("Invalid observation schema")
        fixture, x, actual = row["fixture"], row["x"], row["actual"]
        if type(fixture) is not str or type(x) is not int or type(actual) is not int:
            raise ValueError("Invalid observation type")
        if not 0 <= x <= 255 or not -128 <= actual <= 127:
            raise ValueError("Observation out of range")
        key = fixture, x
        if key not in reference or key in seen:
            raise ValueError("Unexpected or duplicate observation key")
        seen.add(key)
        ref = reference[key]
        category = ref["category"]
        expected = ref["signed_expected"]
        counts[category] += 1
        if actual != expected:
            counts[category + "_mismatch"] += 1
            errors.append(dict(ref, actual=actual, error=actual-expected))
    if seen != reference.keys():
        raise ValueError("Incomplete observations: %d missing" % (len(reference)-len(seen)))
    errors.sort(key=lambda r: (r["fixture"], r["x"]))
    return dict(cases=len(seen), mismatches=len(errors), counts=dict(counts),
                errors=errors, provenance="not assessed by this comparator")


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON field: " + key)
        result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("observations", type=Path)
    parser.add_argument("--knots-only", action="store_true")
    args = parser.parse_args()
    try:
        result = compare(args.reference.read_bytes(),
                         (json.loads(line, object_pairs_hook=unique_fields)
                          for line in args.observations.read_text(encoding="utf-8").splitlines()),
                         args.knots_only)
    except (ValueError, OSError) as exc:
        parser.exit(2, str(exc) + "\n")
    print(json.dumps(result, sort_keys=True))
    return int(result["mismatches"] != 0)


if __name__ == "__main__":
    raise SystemExit(main())

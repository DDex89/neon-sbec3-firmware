#!/usr/bin/env python3
"""Strict read-only geometry check for the full research XDF, by class."""
import argparse
import copy
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from research_xdf_geometry_05269854 import compare, geometry, observed


def compare_classes(root, manifest, layout):
    # One explicitly inventoried class member in the historical full output.
    # All other tables remain subject to the unmodified strict table validator.
    records = [r for r in layout['conditionLists'] if r['address'] == '2FF1']
    if len(records) != 1 or any(records[0].get(k) != v for k, v in
                                dict(count=6, size=25, valid=True).items()):
        raise ValueError('condition-list manifest does not match reviewed class')
    header = int(records[0]['address'], 16)
    count = records[0]['count']
    title = 'CondList2FF1'
    ordinary = copy.deepcopy(root)
    candidates = [n for n in ordinary.findall('XDFTABLE') if n.findtext('title') == title]
    errors = []
    if len(candidates) != 1:
        errors.append('expected exactly one separate class member')
    else:
        n = candidates[0]
        try:
            axes = n.findall('XDFAXIS')
            a = {x.get('id'): x for x in axes}
            if len(axes) != 3 or set(a) != {'x', 'y', 'z'}:
                raise ValueError('invalid axis inventory')
            if a['x'].findall('EMBEDDEDDATA') or a['y'].findall('EMBEDDEDDATA') or len(a['z'].findall('EMBEDDEDDATA')) != 1:
                raise ValueError('invalid embedded storage inventory')
            z = a['z'].find('EMBEDDEDDATA')
            if observed(z) != geometry(header + 1, 8, count, 4, 0, 0, 0):
                raise ValueError('separate class geometry mismatch')
            if len(a['z'].findall('MATH')) != 1 or a['z'].find('MATH').get('equation') != 'X':
                raise ValueError('separate class raw equation mismatch')
            for key, size in [('x', 4), ('y', count)]:
                if len(a[key].findall('indexcount')) != 1 or int(a[key].findtext('indexcount')) != size:
                    raise ValueError('separate class index count mismatch')
                if [int(x.get('index', '-1')) for x in a[key].findall('LABEL')] != list(range(size)):
                    raise ValueError('separate class label indexes mismatch')
        except (ValueError, TypeError, KeyError) as exc:
            errors.append(str(exc))
        else:
            ordinary.remove(n)
    tables = compare(ordinary, manifest)
    return {'ordinary': tables, 'separate': {'expected': 1, 'matched': int(not errors),
            'errors': errors}, 'pass': tables['pass'] and not errors}


def main():
    root = Path(__file__).resolve().parents[1] / 'docs/en'
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('xdf', type=Path)
    p.add_argument('--manifest', type=Path, default=root / '05269854-calibration-discovery-24-geometry.json')
    p.add_argument('--layout', type=Path, default=root / '05269854-calibration-discovery-21-layout.json')
    args = p.parse_args()
    result = compare_classes(ET.parse(args.xdf).getroot(),
                             json.loads(args.manifest.read_text(encoding='utf-8')),
                             json.loads(args.layout.read_text(encoding='utf-8')))
    print(json.dumps(result, indent=2))
    return 0 if result['pass'] else 1


if __name__ == '__main__':
    raise SystemExit(main())

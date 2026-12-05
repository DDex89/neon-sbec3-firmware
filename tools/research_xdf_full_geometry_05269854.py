#!/usr/bin/env python3
"""Strict read-only research geometry, including the separately inventoried condition list."""
import argparse
import json
from pathlib import Path
from xml.etree import ElementTree as ET

from research_xdf_geometry_05269854 import compare, observed, geometry

BASE = Path(__file__).resolve().parents[1] / 'docs/en'
TITLE = 'CondList2FF1'
HEADER = '2FF1'


def check(root, tables, layout):
    ordinary = compare(root, tables)
    errors = []
    records = [r for r in layout['conditionLists'] if r['address'] == HEADER]
    candidates = [n for n in root.findall('XDFTABLE') if n.findtext('title') == TITLE]
    try:
        if len(records) != 1 or len(candidates) != 1:
            raise ValueError('expected exactly one declared condition-list record and node')
        record, node = records[0], candidates[0]
        if (record['count'], record['size'], record['valid'], record['overlaps']) != (6, 25, True, []):
            raise ValueError('condition-list manifest shape mismatch')
        rows, cols = record['count'], 4
        address = int(record['address'], 16) + 1
        axes = node.findall('XDFAXIS')
        by_id = {a.get('id'): a for a in axes}
        if len(axes) != 3 or set(by_id) != {'x', 'y', 'z'}:
            raise ValueError('invalid condition-list axes')
        for k, n in [('x', cols), ('y', rows)]:
            axis = by_id[k]
            if axis.findall('EMBEDDEDDATA') or int(axis.findtext('indexcount', '-1')) != n:
                raise ValueError('invalid display axis ' + k)
            if [int(label.get('index', '-1')) for label in axis.findall('LABEL')] != list(range(n)):
                raise ValueError('invalid display indexes ' + k)
        z = by_id['z']
        data = z.findall('EMBEDDEDDATA')
        if len(data) != 1 or observed(data[0]) != geometry(address, 8, rows, cols, 0, 0, 0):
            raise ValueError('condition-list storage geometry mismatch')
        if any(len(a.findall('MATH')) != 1 or a.find('MATH').get('equation') != 'X' for a in axes):
            raise ValueError('condition-list raw equation mismatch')
        if ordinary['extra'] != [{'title': TITLE, 'zAddress': hex(address)}]:
            raise ValueError('unexpected extra table inventory')
    except (ValueError, TypeError, KeyError) as exc:
        errors.append(str(exc))
    ok = ordinary['matched'] == ordinary['expected'] and not ordinary['missing'] and not ordinary['errors'] and not errors
    return {'pass': ok, 'ordinary': ordinary, 'condition_list': {'expected': 1, 'observed': len(candidates), 'errors': errors}, 'scope': 'research geometry only; not release approval'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('xdf', type=Path)
    p.add_argument('--manifest', type=Path, default=BASE/'05269854-calibration-discovery-24-geometry.json')
    p.add_argument('--layout', type=Path, default=BASE/'05269854-calibration-discovery-21-layout.json')
    args = p.parse_args()
    result = check(ET.parse(args.xdf).getroot(), json.loads(args.manifest.read_text(encoding='utf-8')), json.loads(args.layout.read_text(encoding='utf-8')))
    print(json.dumps(result, indent=2))
    return 0 if result['pass'] else 1


if __name__ == '__main__':
    raise SystemExit(main())

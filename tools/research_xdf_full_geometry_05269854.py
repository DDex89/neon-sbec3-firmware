#!/usr/bin/env python3
"""Strict read-only research geometry, including the separately inventoried condition list and the
two structures that are not 2D tables: KnockRpmSteps (word list) and FaultTable (fault rows). Those two
are optional (the CAL81 snapshot has neither), but when present each must match its geometry. The
other condition lists of the layout manifest (those of the OBD monitor table) are optional in the same
way: each one present must match its manifest record."""
import argparse
import json
from pathlib import Path
from xml.etree import ElementTree as ET

from research_xdf_geometry_05269854 import compare, observed, geometry, load_manifest, CORRECTIONS

BASE = Path(__file__).resolve().parents[1] / 'docs/en'
TITLE = 'CondList2FF1'
HEADER = '2FF1'
ROM = Path(__file__).resolve().parents[1] / 'roms/05269854.bin'
# Structures outside the 2D-table manifest, with the ROM evidence for their size:
# KnockRpmSteps: KnockThresholdCalc and KnockCylinderRetard walk it with AIX #2 up to CPX #$1C7D
# (37 7C 1C 7D, twice), so 5 words from $1C75, ascending. FaultTable: 10-byte rows whose first
# byte is the row index, 0 to 207, and the byte after the last row is not 208.
SPECIALS = [('KnockRpmSteps', 0x1C75, 5, 2), ('FaultTable', 0x3505, 208, 10)]


def rom_evidence(rom):
    errors = []
    if rom.count(bytes.fromhex('377C1C7D')) != 2:
        errors.append('KnockRpmSteps end bound CPX #$1C7D not found twice')
    words = [int.from_bytes(rom[0x1C75 + 2 * i:0x1C77 + 2 * i], 'big') for i in range(5)]
    if words != sorted(set(words)):
        errors.append('KnockRpmSteps words not strictly ascending')
    if any(rom[0x3505 + 10 * r] != r for r in range(208)) or rom[0x3505 + 2080] == 208:
        errors.append('FaultTable row index bytes do not give 208 rows')
    return errors


def cond_node(record, node, what):
    """Check one condition-list node against its manifest record; returns its data address."""
    rows, cols = record['count'], 4
    address = int(record['address'], 16) + 1
    axes = node.findall('XDFAXIS')
    by_id = {a.get('id'): a for a in axes}
    if len(axes) != 3 or set(by_id) != {'x', 'y', 'z'}:
        raise ValueError('invalid %s axes' % what)
    for k, n in [('x', cols), ('y', rows)]:
        axis = by_id[k]
        if axis.findall('EMBEDDEDDATA') or int(axis.findtext('indexcount', '-1')) != n:
            raise ValueError('invalid display axis ' + k if what == 'condition-list' else 'invalid %s display axis %s' % (what, k))
        if [int(label.get('index', '-1')) for label in axis.findall('LABEL')] != list(range(n)):
            raise ValueError('invalid display indexes ' + k if what == 'condition-list' else 'invalid %s display indexes %s' % (what, k))
    z = by_id['z']
    data = z.findall('EMBEDDEDDATA')
    if len(data) != 1 or observed(data[0]) != geometry(address, 8, rows, cols, 0, 0, 0):
        raise ValueError('%s storage geometry mismatch' % what)
    if any(len(a.findall('MATH')) != 1 or a.find('MATH').get('equation') != 'X' for a in axes):
        raise ValueError('%s raw equation mismatch' % what)
    return address


def special(root, title, address, rows, cols):
    nodes = [n for n in root.findall('XDFTABLE') if n.findtext('title') == title]
    if not nodes:
        return False
    if len(nodes) != 1:
        raise ValueError('expected at most one %s node' % title)
    axes = {a.get('id'): a for a in nodes[0].findall('XDFAXIS')}
    if set(axes) != {'x', 'y', 'z'}:
        raise ValueError('invalid %s axes' % title)
    for k, n in [('x', cols), ('y', rows)]:
        if axes[k].findall('EMBEDDEDDATA') or int(axes[k].findtext('indexcount', '-1')) != n:
            raise ValueError('invalid %s display axis %s' % (title, k))
    data = axes['z'].findall('EMBEDDEDDATA')
    if len(data) != 1 or observed(data[0]) != geometry(address, 8, rows, cols, 0, 0, 0):
        raise ValueError('%s storage geometry mismatch' % title)
    return True


def check(root, tables, layout, rom=None):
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
        address = cond_node(record, node, 'condition-list')
        declared = [{'title': TITLE, 'zAddress': hex(address)}]
        by_address = {r['address']: r for r in layout['conditionLists']}
        for node in root.findall('XDFTABLE'):
            title = node.findtext('title') or ''
            if not title.startswith('CondList') or title == TITLE:
                continue
            rec = by_address.get(title[8:])
            if rec is None or not rec['valid'] or rec['overlaps'] or rec['count'] == 0:
                continue          # not a declared list: stays an unexpected extra
            if sum(1 for n in root.findall('XDFTABLE') if n.findtext('title') == title) != 1:
                raise ValueError('duplicate ' + title)
            declared.append({'title': title, 'zAddress': hex(cond_node(rec, node, title))})
        present = []
        for title, at, n_rows, n_cols in SPECIALS:
            if special(root, title, at, n_rows, n_cols):
                declared.append({'title': title, 'zAddress': hex(at)})
                present.append(title)
        key = lambda e: e['zAddress']
        if sorted(ordinary['extra'], key=key) != sorted(declared, key=key):
            raise ValueError('unexpected extra table inventory')
        if rom is not None and present:
            errors.extend(rom_evidence(rom))
    except (ValueError, TypeError, KeyError) as exc:
        errors.append(str(exc))
    ok = ordinary['matched'] == ordinary['expected'] and not ordinary['missing'] and not ordinary['errors'] and not errors
    return {'pass': ok, 'ordinary': ordinary, 'condition_list': {'expected': 1, 'observed': len(candidates), 'errors': errors},
            'declared_structures': [t for t, *_ in SPECIALS], 'scope': 'research geometry only; not release approval'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('xdf', type=Path)
    p.add_argument('--manifest', type=Path, default=BASE/'05269854-calibration-discovery-24-geometry.json')
    p.add_argument('--corrections', type=Path, default=CORRECTIONS,
                   help='recorded corrections to the manifest (--no-corrections: the manifest as recorded)')
    p.add_argument('--no-corrections', action='store_true')
    p.add_argument('--layout', type=Path, default=BASE/'05269854-calibration-discovery-21-layout.json')
    p.add_argument('--rom', type=Path, default=ROM)
    args = p.parse_args()
    manifest = load_manifest(args.manifest, None if args.no_corrections else args.corrections)
    result = check(ET.parse(args.xdf).getroot(), manifest, json.loads(args.layout.read_text(encoding='utf-8')),
                   args.rom.read_bytes())
    print(json.dumps(result, indent=2))
    return 0 if result['pass'] else 1


if __name__ == '__main__':
    raise SystemExit(main())

#!/usr/bin/env python3
"""Verify the published CAL81 research snapshot without ROM or file writes."""
import argparse
import hashlib
import json
from pathlib import Path
from xml.etree import ElementTree as ET

import research_xdf_identity as identity
from research_xdf_envelope_05269854 import check as envelope
from research_xdf_full_geometry_05269854 import check as full_geometry

ROOT = Path(__file__).resolve().parents[1]
PINS = {
    '05269854-research.xdf': '1c8460f6e8ddeb070abdf2224deb4060020660629925e4e948b9ceb3f38f97d8',
    '05269854-identity-ledger.json': '9a51f299a283d871d46a6534e9324b2a2234ddd75794ef8c705fd55b739beb5e',
    '05269854-legacy.xdf': 'ad4e29470fb3ea59821b4b8630d846c1405b97402608a9c1208caeaba6f6d645',
}


def verify(directory, root=ROOT):
    results = {}
    errors = []
    for name, pin in PINS.items():
        try:
            digest = hashlib.sha256((directory / name).read_bytes()).hexdigest()
            results[name] = {'sha256': digest, 'match': digest == pin}
            if digest != pin:
                errors.append(name + ': snapshot digest mismatch')
        except OSError as exc:
            results[name] = {'match': False}
            errors.append(name + ': ' + str(exc))
    report = {'pass': False, 'files': results, 'errors': errors,
              'scope': 'pinned research snapshot, not release qualification'}
    if errors:
        return report
    try:
        research = directory / '05269854-research.xdf'
        ledger = directory / '05269854-identity-ledger.json'
        legacy = directory / '05269854-legacy.xdf'
        seed = root / 'docs/research/05269854-curated-candidate.xdf'
        canonical = root / 'xdf/05269854.xdf'
        metadata = root / 'docs/en'
        tables = json.loads((metadata / '05269854-calibration-discovery-24-geometry.json').read_text(encoding='utf-8'))
        layout = json.loads((metadata / '05269854-calibration-discovery-21-layout.json').read_text(encoding='utf-8'))
        a, b = ET.parse(legacy).getroot(), ET.parse(research).getroot()
        old, new = identity.items(a), identity.items(b)
        count = identity.check(research, ledger, seed)
        report['ledger_items'] = count
        if count != 424 or old.keys() != new.keys():
            raise ValueError('unexpected item inventory')
        report['envelope'] = envelope(b)
        report['geometry'] = full_geometry(b, tables, layout)
        for label, baseline, expected in [('canonical', canonical, 37), ('curated', seed, 121)]:
            prior = identity.items(ET.parse(baseline).getroot())
            if len(prior) != expected or any(k not in new or new[k][1] != v[1] for k, v in prior.items()):
                raise ValueError(label + ' ID preservation failed')
            report[label + '_ids'] = len(prior)
        for key, (node, _, _) in new.items():
            node.set('uniqueid', old[key][0].get('uniqueid'))
        report['non_id_xml_equal'] = ET.tostring(a) == ET.tostring(b)
        if not all((report['envelope']['pass'], report['geometry']['pass'], report['non_id_xml_equal'])):
            raise ValueError('snapshot consistency check failed')
    except (OSError, ValueError, TypeError, KeyError, ET.ParseError) as exc:
        errors.append(str(exc))
        return report
    report['pass'] = True
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory', nargs='?', type=Path, default=ROOT / 'docs/research/cal81')
    args = p.parse_args()
    result = verify(args.directory)
    print(json.dumps(result, sort_keys=True, indent=2))
    return 0 if result['pass'] else 1


if __name__ == '__main__':
    raise SystemExit(main())

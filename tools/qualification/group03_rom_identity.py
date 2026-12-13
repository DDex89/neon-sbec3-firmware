#!/usr/bin/env python3
"""Read-only exact identity check for group 03 ROM inventory; no emulation."""
import argparse
import hashlib
import json
import re
import tempfile
from pathlib import Path

LANES = {
    '04887050': 'B01', '04887051': 'B01',
    '05293013AC': 'B01', '05293014AC': 'B01', '05269854': 'B02',
}
SIZE = 128 * 1024
CATALOGUE_COMMIT = "16e7e1e461672872e23bf2ffefcbec71cf9d3918"
CATALOGUE_SHA256 = "30ca2d3e9936c29f12548b09faac7913f4aa3a30d4b61da20d22c5b50228cc6b"
ROW = re.compile(r'^\|\s*`([A-Z0-9]+)\.bin`\s*\|\s*(\d+)\s*KB\s*\|\s*`([0-9a-f]{64})`\s*\|\s*$')


def inventory(text):
    entries = {}
    for line in text.splitlines():
        match = ROW.fullmatch(line)
        if not match or match[1] not in LANES:
            continue
        pn, kb, digest = match.groups()
        if pn in entries or int(kb) * 1024 != SIZE:
            raise ValueError('duplicate or inconsistent inventory: ' + pn)
        entries[pn] = digest
    if set(entries) != set(LANES) or len(set(entries.values())) != len(LANES):
        raise ValueError('missing or ambiguous group 03 inventory')
    return entries


def verified_inventory(raw):
    if hashlib.sha256(raw).hexdigest() != CATALOGUE_SHA256:
        raise ValueError("CATALOGUE_DIGEST_MISMATCH")
    return inventory(raw.decode("utf-8"))


def identify(path, entries, expected=None):
    # Read no more than one supported image plus one byte.
    with Path(path).open('rb') as stream:
        data = stream.read(SIZE + 1)
    if len(data) != SIZE:
        return {'status': 'BLOCKED', 'reason': 'WRONG_SIZE'}
    digest = hashlib.sha256(data).hexdigest()
    matches = [pn for pn, value in entries.items() if value == digest]
    if len(matches) != 1:
        return {'status': 'BLOCKED', 'reason': 'UNKNOWN_OR_AMBIGUOUS', 'sha256': digest}
    pn = matches[0]
    if expected is not None and pn != expected:
        return {'status': 'BLOCKED', 'reason': 'EXPECTED_ID_CONFLICT', 'sha256': digest}
    return {'status': 'IDENTITY_MATCH', 'part_number': pn, 'lane': LANES[pn],
            'bytes': SIZE, 'sha256': digest, 'runtime_qualified': False}


def self_test(catalogue=None):
    # Synthetic identities only; no original ROMs or CPU execution.
    samples = {pn: bytes([i]) * SIZE for i, pn in enumerate(LANES, 1)}
    rows = [f'| `{pn}.bin` | 128 KB | `{hashlib.sha256(data).hexdigest()}` |'
            for pn, data in samples.items()]
    entries = inventory('\n'.join(rows))
    checks = []
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / 'unrelated_name.bin'
        for pn, data in samples.items():
            p.write_bytes(data)
            result = identify(p, entries, pn)
            checks.append(result.get('part_number') == pn and result.get('lane') == LANES[pn])
        p.write_bytes(samples['04887050'])
        checks.append(identify(p, entries, '04887051')['reason'] == 'EXPECTED_ID_CONFLICT')
        p.write_bytes(b'x' * SIZE)
        checks.append(identify(p, entries)['reason'] == 'UNKNOWN_OR_AMBIGUOUS')
        for length in (SIZE - 1, SIZE + 1):
            p.write_bytes(b'x' * length)
            checks.append(identify(p, entries)['reason'] == 'WRONG_SIZE')
    for invalid in (rows[:-1], rows + [rows[0]], rows[:-1] + [rows[-1].replace(entries['05269854'], entries['04887050'])],
                    rows[:-1] + [rows[-1].replace('128 KB', '256 KB')]):
        try:
            inventory('\n'.join(invalid))
        except ValueError:
            checks.append(True)
        else:
            checks.append(False)
    if catalogue is not None:
        raw = catalogue.read_bytes()
        checks.append(set(verified_inventory(raw)) == set(LANES))
        for invalid in (b'!' + raw[1:], raw + b'\n', raw.replace(b'\n', b'\r\n')):
            try:
                verified_inventory(invalid)
            except ValueError as exc:
                checks.append(str(exc) == 'CATALOGUE_DIGEST_MISMATCH')
            else:
                checks.append(False)
    print(json.dumps({'scope': 'host checks; no original ROMs', 'passed': sum(checks),
                      'total': len(checks), 'native_executions': 0}))
    return 0 if all(checks) else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inventory', type=Path)
    parser.add_argument('--expected', choices=LANES)
    parser.add_argument('--self-test', action='store_true')
    parser.add_argument('image', nargs='?', type=Path)
    args = parser.parse_args()
    if args.self_test:
        return self_test(args.inventory)
    if args.inventory is None or args.image is None:
        parser.error('--inventory and image are required')
    try:
        entries = verified_inventory(args.inventory.read_bytes())
        result = identify(args.image, entries, args.expected)
        result['catalogue_commit'] = CATALOGUE_COMMIT
        result['catalogue_sha256'] = CATALOGUE_SHA256
    except (OSError, ValueError) as exc:
        result = {'status': 'BLOCKED', 'reason': str(exc)}
    print(json.dumps(result, sort_keys=True))
    return 0 if result['status'] == 'IDENTITY_MATCH' else 2


if __name__ == '__main__':
    raise SystemExit(main())

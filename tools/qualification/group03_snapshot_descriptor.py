#!/usr/bin/env python3
"""Offline descriptor integrity checks; never loads or restores model state."""
import hashlib
import json
import re
from pathlib import Path

CATALOGUE_SHA = '30ca2d3e9936c29f12548b09faac7913f4aa3a30d4b61da20d22c5b50228cc6b'
PARTS = {'04887050', '04887051', '05293013AC', '05293014AC', '05269854'}
KEYS = {'part_number', 'image_sha256', 'profile_sha256', 'model_commit', 'format_version'}
FIELDS = KEYS | {'payload_sha256', 'payload_bytes'}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def check(current, saved, payload, inventory):
    def valid(key):
        return (type(key) is dict and set(key) == KEYS
                and all(type(key[k]) is str for k in KEYS - {'format_version'})
                and key['part_number'] in PARTS
                and inventory.get(key['part_number']) == key['image_sha256']
                and re.fullmatch('[0-9a-f]{64}', key['image_sha256']) is not None
                and re.fullmatch('[0-9a-f]{64}', key['profile_sha256']) is not None
                and re.fullmatch('[0-9a-f]{40}', key['model_commit']) is not None
                and type(key['format_version']) is int and key['format_version'] == 1)
    if type(saved) is not dict or set(saved) != FIELDS or not valid(current):
        return 'BLOCKED_DESCRIPTOR'
    key = {k: saved[k] for k in KEYS}
    if not valid(key):
        return 'BLOCKED_DESCRIPTOR'
    if key != current:
        return 'BLOCKED_IDENTITY_MISMATCH'
    if (type(payload) is not bytes or type(saved['payload_bytes']) is not int
            or saved['payload_bytes'] != len(payload)
            or type(saved['payload_sha256']) is not str
            or saved['payload_sha256'] != digest(payload)):
        return 'BLOCKED_PAYLOAD_INTEGRITY'
    return 'DESCRIPTOR_MATCH_RUNTIME_UNQUALIFIED'


def self_test(catalogue):
    raw = catalogue.read_bytes()
    if digest(raw) != CATALOGUE_SHA:
        raise ValueError('catalogue mismatch')
    rows = re.findall(r'^\|\s*`([A-Z0-9]+)\.bin`\s*\|\s*128 KB\s*\|\s*`([0-9a-f]{64})`\s*\|\s*$', raw.decode(), re.M)
    selected = [(pn, sha) for pn, sha in rows if pn in PARTS]
    inventory = dict(selected)
    if len(selected) != 5 or set(inventory) != PARTS or len(set(inventory.values())) != 5:
        raise ValueError('catalogue identities inconsistent')
    keys = [dict(part_number=pn, image_sha256=sha, profile_sha256=digest(pn.encode()),
                 model_commit='1'*40, format_version=1) for pn, sha in sorted(inventory.items())]
    payload = b'host descriptor test only'
    def descriptor(key):
        return dict(key, payload_sha256=digest(payload), payload_bytes=len(payload))
    checks = {}
    for a in keys:
        for b in keys:
            want = 'DESCRIPTOR_MATCH_RUNTIME_UNQUALIFIED' if a == b else 'BLOCKED_IDENTITY_MISMATCH'
            checks[a['part_number']+'/'+b['part_number']] = check(a, descriptor(b), payload, inventory) == want
    a = keys[0]
    d = descriptor(a)
    controls = {
        'profile_change': (dict(d, profile_sha256='2'*64), payload, 'BLOCKED_IDENTITY_MISMATCH'),
        'model_change': (dict(d, model_commit='2'*40), payload, 'BLOCKED_IDENTITY_MISMATCH'),
        'wrong_version': (dict(d, format_version=2), payload, 'BLOCKED_DESCRIPTOR'),
        'boolean_version': (dict(d, format_version=True), payload, 'BLOCKED_DESCRIPTOR'),
        'wrong_image': (dict(d, image_sha256='3'*64), payload, 'BLOCKED_DESCRIPTOR'),
        'bad_profile_type': (dict(d, profile_sha256=[]), payload, 'BLOCKED_DESCRIPTOR'),
        'extra_field': (dict(d, extra=1), payload, 'BLOCKED_DESCRIPTOR'),
        'missing_field': ({k:v for k,v in d.items() if k!='payload_bytes'}, payload, 'BLOCKED_DESCRIPTOR'),
        'wrong_size': (dict(d, payload_bytes=len(payload)+1), payload, 'BLOCKED_PAYLOAD_INTEGRITY'),
        'boolean_size': (dict(d, payload_bytes=True), payload, 'BLOCKED_PAYLOAD_INTEGRITY'),
        'wrong_digest': (dict(d, payload_sha256='0'*64), payload, 'BLOCKED_PAYLOAD_INTEGRITY'),
        'changed_bytes': (d, b'X'+payload[1:], 'BLOCKED_PAYLOAD_INTEGRITY'),
        'truncated': (d, payload[:-1], 'BLOCKED_PAYLOAD_INTEGRITY'),
        'mutable_payload': (d, bytearray(payload), 'BLOCKED_PAYLOAD_INTEGRITY'),
    }
    for name, (saved, data, want) in controls.items():
        checks[name] = check(a, saved, data, inventory) == want
    result = dict(scope='offline descriptor only; no state restore', catalogue_sha256=digest(raw),
                  script_sha256=digest(Path(__file__).read_bytes()), checks=checks,
                  passed=sum(checks.values()), total=len(checks), runtime_executions=0)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if all(checks.values()) else 1


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inventory', required=True, type=Path)
    raise SystemExit(self_test(parser.parse_args().inventory))

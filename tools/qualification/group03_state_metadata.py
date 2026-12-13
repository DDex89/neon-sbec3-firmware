#!/usr/bin/env python3
"""Host-only metadata checks; no emulator state restoration or hardware I/O."""
import hashlib
import json
import re
from dataclasses import dataclass, replace
from itertools import product
from pathlib import Path

from group03_rom_identity import LANES, verified_inventory

HEX64 = re.compile(r'[0-9a-f]{64}')
HEX40 = re.compile(r'[0-9a-f]{40}')


@dataclass(frozen=True)
class StateKey:
    part_number: str
    image_sha256: str
    profile_sha256: str
    model_commit: str
    format_version: int = 1


def valid(key, inventory):
    return (type(key) is StateKey and key.part_number in LANES
            and inventory.get(key.part_number) == key.image_sha256
            and bool(HEX64.fullmatch(key.image_sha256))
            and bool(HEX64.fullmatch(key.profile_sha256))
            and bool(HEX40.fullmatch(key.model_commit))
            and type(key.format_version) is int and key.format_version == 1)


def compare_metadata(current, saved, inventory):
    """Exact metadata equality is necessary, never sufficient, for reuse."""
    if not valid(current, inventory) or not valid(saved, inventory):
        return 'BLOCKED_INVALID_METADATA'
    if current != saved:
        return 'BLOCKED_METADATA_MISMATCH'
    return 'METADATA_MATCH_RUNTIME_UNQUALIFIED'


def self_test(catalogue):
    inventory = verified_inventory(catalogue.read_bytes())
    keys = [StateKey(pn, digest, hashlib.sha256(('synthetic:' + pn).encode()).hexdigest(),
                     '1' * 40) for pn, digest in inventory.items()]
    checks = []
    for a, b in product(keys, repeat=2):
        expected = ('METADATA_MATCH_RUNTIME_UNQUALIFIED' if a == b
                    else 'BLOCKED_METADATA_MISMATCH')
        checks.append({'case': a.part_number + '/' + b.part_number,
                       'pass': compare_metadata(a, b, inventory) == expected})
    key = keys[0]
    controls = [
        ('profile_change', replace(key, profile_sha256='2' * 64), 'BLOCKED_METADATA_MISMATCH'),
        ('model_change', replace(key, model_commit='2' * 40), 'BLOCKED_METADATA_MISMATCH'),
        ('wrong_image', replace(key, image_sha256='3' * 64), 'BLOCKED_INVALID_METADATA'),
        ('unknown_part', replace(key, part_number='UNKNOWN'), 'BLOCKED_INVALID_METADATA'),
        ('format_change', replace(key, format_version=2), 'BLOCKED_INVALID_METADATA'),
        ('invalid_profile', replace(key, profile_sha256='bad'), 'BLOCKED_INVALID_METADATA'),
        ('invalid_model', replace(key, model_commit='bad'), 'BLOCKED_INVALID_METADATA'),
        ('boolean_format', replace(key, format_version=True), 'BLOCKED_INVALID_METADATA'),
    ]
    for name, changed, expected in controls:
        checks.append({'case': name, 'pass': compare_metadata(key, changed, inventory) == expected})
    print(json.dumps({'scope': 'host metadata only', 'checks': checks,
                      'passed': sum(x['pass'] for x in checks), 'total': len(checks),
                      'runtime_executions': 0}, indent=2))
    return 0 if all(x['pass'] for x in checks) else 1


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--self-test', action='store_true', required=True)
    parser.add_argument('--inventory', type=Path, required=True)
    args = parser.parse_args()
    raise SystemExit(self_test(args.inventory))

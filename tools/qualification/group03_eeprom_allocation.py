#!/usr/bin/env python3
"""Constructor-only allocation checks using synthetic host data; no device operations."""
import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from dataclasses import fields
from pathlib import Path

PIN = '4a426d6b0c7ed3193f4f6c0f95e2f3a85dce7e2b'
SOURCES = {
    'tools/cpu16.py': '9da4a5068bda97cd35f7b0f7556c166edeee2085',
    'tools/cpu16_isa.json': '7cc7427ae08bd042e4ec007aab8f3458257d5742',
    'tools/cpu16frames.py': '2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7',
    'tools/cpu16sim.py': '6d3b53e241085d4f686af59a06cb5a3c05315d37',
    'patches/spark/v2/stock_vss_eeprom_audit.py': 'ae373c92f19b8847088bc536e84304818f7b747c',
    'patches/spark/v2/stock_bus_reference_audit.py': '2f0a64351a947cc0ee8f412b3ae8371caeb64e8e',
    'patches/spark/v2/stock_ccd_receive_audit.py': 'bed119a6ba8bf37e466a2558f2b8510ec60f7b23',
    'patches/spark/v2/stock_ic1_knock_audit.py': '2c451eee5256e66eb331a11d6f51702e8e9ae9d8',
    'patches/spark/v2/stock_obd_reset_retention_audit.py': '11759c31590f9c8aa6c27d1c461334afc6b80736',
    'patches/spark/v2/stock_fuel_distance_audit.py': '5c1e6fc322a2edd39843ca75350a70723f4c3ebf',
}
LOGS = ('transfers', 'programs', 'reports')


def probe(factory, layout, replies):
    # These are inert host objects, not firmware or device transactions.
    ring = bytearray(b'abcdefgh')
    other = bytearray(b'ABCDEFGH')
    a = factory(bytes(64), layout, ring, replies)
    b = factory(bytes(64), layout, other, replies)
    checks = {'distinct_eeprom': a.eeprom is not b.eeprom,
              'initial_a': a.eeprom[:8] == ring,
              'initial_b': b.eeprom[:8] == other,
              'initial_length': len(a.eeprom) == len(b.eeprom) == 512}
    ring[0] = 0
    other[0] = 0
    checks['input_copy_a'] = a.eeprom[0] == ord('a')
    checks['input_copy_b'] = b.eeprom[0] == ord('A')
    prior_a, prior_b = bytes(a.eeprom), bytes(b.eeprom)
    a.eeprom[-1] ^= 1
    checks['left_to_right'] = bytes(b.eeprom) == prior_b
    new_a = bytes(a.eeprom)
    b.eeprom[-2] ^= 1
    checks['right_to_left'] = bytes(a.eeprom) == new_a and new_a != prior_a
    for name in LOGS:
        x, y = getattr(a, name), getattr(b, name)
        checks[name + '_distinct'] = x is not y
        checks[name + '_initial_empty'] = not x and not y
        x.append('host_probe')
        checks[name + '_no_cross_mutation'] = not y
    fresh = factory(bytes(64), layout, b'abcdefgh', replies)
    checks['fresh_eeprom_distinct'] = fresh.eeprom is not a.eeprom and fresh.eeprom is not b.eeprom
    checks['fresh_eeprom_content'] = bytes(fresh.eeprom) == prior_a
    for name in LOGS:
        checks[name + '_fresh'] = not getattr(fresh, name) and getattr(fresh, name) is not getattr(a, name)
    checks['initial_idle'] = all(x.pending is None and x.polls == 0 and not x.write_enabled for x in (a, b, fresh))
    checks['zero_steps'] = all(x.steps == 0 for x in (a, b, fresh))
    return {'checks': checks, 'passed': sum(checks.values()), 'total': len(checks),
            'caller_aliases': {'layout': a.layout is b.layout, 'replies': a.replies is b.replies},
            'cpu_steps': 0}


def self_test():
    class Toy:
        def __init__(self, image, layout, ring, replies):
            self.layout, self.replies = layout, replies
            self.eeprom = bytearray(512)
            self.eeprom[:8] = ring
            self.transfers, self.programs, self.reports = [], [], []
            self.pending, self.polls, self.write_enabled, self.steps = None, 0, False, 0

    class Shared(Toy):
        shared = bytearray(512)
        def __init__(self, *args):
            super().__init__(*args)
            self.shared[:] = self.eeprom
            self.eeprom = self.shared

    good = probe(Toy, (), ())
    bad = probe(Shared, (), ())
    detected = not bad['checks']['distinct_eeprom'] and not bad['checks']['left_to_right']
    return {'scope': 'toy harness only', 'result': good, 'negative_detected': detected,
            'status': 'PASS' if good['passed'] == good['total'] and detected else 'FAIL'}


def worker(root):
    sys.path.insert(0, str(root / 'patches/spark/v2'))
    sys.path.insert(0, str(root / 'tools'))
    from stock_vss_eeprom_audit import MileageCpu, Layout, DeviceReplies
    layout = Layout(**{f.name: 0 for f in fields(Layout)})
    result = probe(MileageCpu, layout, DeviceReplies())
    return {'scope': 'pinned constructor only; inert synthetic inputs', 'result': result,
            'status': 'PASS' if result['passed'] == result['total'] else 'FAIL'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--self-test', action='store_true')
    mode.add_argument('--recore', type=Path)
    mode.add_argument('--worker', type=Path)
    p.add_argument('--output', type=Path)
    a = p.parse_args()
    if a.self_test:
        report = self_test()
    elif a.worker:
        report = worker(a.worker)
    else:
        report = {'scope': 'constructor-only host objects; no device operations', 'pin': PIN,
                  'python': sys.version, 'sources': {}, 'status': 'BLOCKED'}
        try:
            with tempfile.TemporaryDirectory() as t:
                dest = Path(t)
                for name, expected in SOURCES.items():
                    raw = subprocess.check_output(['git', '-C', str(a.recore), 'show', f'{PIN}:{name}'])
                    blob = hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()
                    if blob != expected:
                        raise ValueError('source mismatch: ' + name)
                    path = dest / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(raw)
                    report['sources'][name] = {'blob': blob, 'sha256': hashlib.sha256(raw).hexdigest()}
                q = subprocess.run([sys.executable, '-I', str(Path(__file__).resolve()), '--worker', str(dest)],
                                   capture_output=True, text=True, timeout=30)
                report['worker_exit'] = q.returncode
                report['worker_stderr'] = q.stderr
                report['worker'] = json.loads(q.stdout)
                report['status'] = report['worker']['status'] if q.returncode in (0, 1) else 'BLOCKED'
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            report['error'] = str(exc)
    text = json.dumps(report, indent=2, sort_keys=True) + '\n'
    if a.output:
        a.output.write_text(text, encoding='utf-8')
    print(text, end='')
    return 0 if report['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())

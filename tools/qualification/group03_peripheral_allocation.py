#!/usr/bin/env python3
"""Constructor-only host object checks on a pinned offline model."""
import argparse
import copy
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

PIN = '804af3afbc053940aba680dd3c234df2c558ce55'
SOURCES = {
    'cpu16.py': '9da4a5068bda97cd35f7b0f7556c166edeee2085',
    'cpu16_isa.json': '7cc7427ae08bd042e4ec007aab8f3458257d5742',
    'cpu16sim.py': '6d3b53e241085d4f686af59a06cb5a3c05315d37',
    'cpu16frames.py': '2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7',
    'crank_cam_fixture.py': 'd7a0543a9dc427ccf768d5a93d2e177f3edce901',
}
OWNED = ('pin', 'adc_in', 'adc_mux', 'therm', 'tic', 'oc_pins', 'oc_log',
         'isr_log', 'events', 'isr_stack', 'faults', 'div_overflows')
BORROWED = ('eq', 'edges', 'timeline')


def probe(factory, clock_factory):
    checks = {}
    # No ROM or instruction execution. All inputs are synthetic host objects.
    def inputs():
        return dict(image=bytes(1024), eq={}, init_pins={'cam': 0, 'crank': 0},
                    edges=[], timeline=clock_factory(), start_deg=0, adc={}, fsys=1e6)

    a, b = factory(**inputs()), factory(**inputs())
    for name in OWNED + BORROWED:
        x, y = getattr(a, name), getattr(b, name)
        checks[name + '_distinct'] = x is not y
        old = copy.deepcopy(y.seg if name == 'timeline' else y)
        target = x.seg if name == 'timeline' else x
        if isinstance(target, list):
            target.append('__host_probe__')
        elif isinstance(target, dict):
            target['__host_probe__'] = 1
        else:
            raise TypeError(name)
        checks[name + '_no_cross_mutation'] = (y.seg if name == 'timeline' else y) == old
    fresh = factory(**inputs())
    for name in OWNED + BORROWED:
        x, y = getattr(fresh, name), getattr(b, name)
        checks[name + '_fresh'] = x is not y and (x.seg == y.seg if name == 'timeline' else x == y)
    shared = inputs()
    c, d = factory(**shared), factory(**shared)
    aliases = {name: getattr(c, name) is getattr(d, name) for name in BORROWED}
    checks['shared_pins_copied'] = c.pin is not d.pin and c.pin is not shared['init_pins']
    checks['shared_adc_copied'] = c.adc_in is not d.adc_in and c.adc_in is not shared['adc']
    checks['zero_steps'] = all(x.steps == 0 for x in (a, b, fresh, c, d))
    return {'checks': checks, 'passed': sum(checks.values()), 'total': len(checks),
            'shared_input_aliases': aliases, 'cpu_steps': 0}


def self_test():
    class Clock:
        def __init__(self):
            self.seg = []

    class Toy:
        def __init__(self, **kw):
            for name in OWNED:
                setattr(self, name, {} if name in OWNED[:6] or name == 'faults' else [])
            self.pin = dict(kw['init_pins'])
            self.adc_in = dict(kw['adc'])
            for name in BORROWED:
                setattr(self, name, kw[name])
            self.steps = 0

    class Bad(Toy):
        shared_events = []
        def __init__(self, **kw):
            super().__init__(**kw)
            self.events = self.shared_events

    good = probe(Toy, Clock)
    bad = probe(Bad, Clock)
    detected = not bad['checks']['events_distinct'] and not bad['checks']['events_no_cross_mutation']
    # Known alias observations are findings, not passing isolation checks.
    ok = good['passed'] == good['total'] and detected and all(good['shared_input_aliases'].values())
    return {'scope': 'toy harness only', 'result': good, 'negative_detected': detected,
            'status': 'PASS' if ok else 'FAIL'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--self-test', action='store_true')
    mode.add_argument('--stock', type=Path)
    mode.add_argument('--worker', type=Path)
    p.add_argument('--output', type=Path)
    a = p.parse_args()
    if a.self_test:
        report = self_test()
    elif a.worker:
        sys.path.insert(0, str(a.worker))
        from crank_cam_fixture import Bench, Timeline
        r = probe(Bench, lambda: Timeline([(0, 1), (1, 1)], 1e6))
        report = {'scope': 'actual constructor; separate caller inputs', 'result': r,
                  'status': 'PASS' if r['passed'] == r['total'] else 'FAIL'}
    else:
        report = {'scope': 'constructor-only; no instructions or device I/O', 'pin': PIN,
                  'python': sys.version, 'sources': {}, 'status': 'BLOCKED'}
        try:
            with tempfile.TemporaryDirectory() as t:
                dest = Path(t)
                for name, expected in SOURCES.items():
                    raw = subprocess.check_output(['git', '-C', str(a.stock), 'show', f'{PIN}:tools/{name}'])
                    blob = hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()
                    if blob != expected:
                        raise ValueError('source mismatch: ' + name)
                    (dest / name).write_bytes(raw)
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

#!/usr/bin/env python3
"""Constructor adapter for isolated host sessions; no execution or restore."""
import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from group03_input_ownership import own_inputs

PIN = '804af3afbc053940aba680dd3c234df2c558ce55'
SOURCES = {
    'cpu16.py': '9da4a5068bda97cd35f7b0f7556c166edeee2085',
    'cpu16_isa.json': '7cc7427ae08bd042e4ec007aab8f3458257d5742',
    'cpu16sim.py': '6d3b53e241085d4f686af59a06cb5a3c05315d37',
    'cpu16frames.py': '2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7',
    'crank_cam_fixture.py': 'd7a0543a9dc427ccf768d5a93d2e177f3edce901',
}
REQUIRED = {'image', 'eq', 'init_pins', 'edges', 'timeline_points', 'start_deg', 'adc', 'fsys'}


def new_session(data, model_factory, timeline_factory):
    owned = own_inputs(data)
    if not REQUIRED <= owned.keys() or owned.keys() - REQUIRED - {'cost'}:
        raise ValueError('invalid constructor fields')
    points = owned.pop('timeline_points')
    if type(points) not in (list, tuple) or len(points) < 2:
        raise ValueError('invalid timeline points')
    if type(owned['fsys']) not in (int, float) or owned['fsys'] <= 0:
        raise ValueError('invalid clock')
    last = None
    for point in points:
        if type(point) not in (list, tuple) or len(point) != 2:
            raise ValueError('invalid timeline point')
        angle, rate = point
        if type(angle) not in (int, float) or type(rate) not in (int, float) or rate <= 0 or (last is not None and angle <= last):
            raise ValueError('invalid timeline order/rate')
        last = angle
    owned['timeline'] = timeline_factory(points, owned['fsys'])
    return model_factory(**owned)


def probe(model, clock):
    data = dict(image=bytes(1024), eq={}, init_pins={'cam': 0, 'crank': 0},
                edges=[], timeline_points=[[0, 1], [1, 1]], start_deg=0,
                adc={}, fsys=1e6)
    a, b = new_session(data, model, clock), new_session(data, model, clock)
    checks = {'different_models': a is not b, 'different_timeline': a.timeline is not b.timeline,
              'different_segments': a.timeline.seg is not b.timeline.seg,
              'same_initial_segments': a.timeline.seg == b.timeline.seg}
    for attr, key in [('eq', 'eq'), ('edges', 'edges'), ('pin', 'init_pins'), ('adc_in', 'adc')]:
        x, y = getattr(a, attr), getattr(b, attr)
        checks[attr + '_owned'] = x is not y and x is not data[key] and y is not data[key]
        checks[attr + '_initial_equal'] = x == y
        if type(x) is list:
            x.append('host_probe')
            checks[attr + '_isolated'] = not y and not data[key]
        else:
            x['host_probe'] = 1
            checks[attr + '_isolated'] = 'host_probe' not in y and 'host_probe' not in data[key]
    original_segments = list(b.timeline.seg)
    a.timeline.seg.append('host_probe')
    checks['timeline_mutation_isolated'] = b.timeline.seg == original_segments
    data['edges'].append('caller_probe')
    checks['caller_mutation_isolated'] = 'caller_probe' not in a.edges and 'caller_probe' not in b.edges
    data['edges'].clear()
    fresh = new_session(data, model, clock)
    checks['fresh_model'] = fresh is not a and fresh is not b
    checks['fresh_timeline'] = fresh.timeline is not a.timeline and fresh.timeline.seg == original_segments
    checks['fresh_inputs'] = all(getattr(fresh, attr) == getattr(b, attr) for attr in ('eq', 'edges', 'pin', 'adc_in'))
    checks['zero_steps'] = a.steps == b.steps == fresh.steps == 0
    invalid = [dict(data, timeline=object()), dict(data, fsys=0),
               dict(data, timeline_points=[[0, 1], [0, 1]]),
               dict(data, timeline_points=[[0, 0], [1, 1]])]
    calls = []
    def forbidden(**kw):
        calls.append(kw)
        raise AssertionError('invalid input reached factory')
    for i, item in enumerate(invalid):
        try:
            new_session(item, forbidden, clock)
        except ValueError:
            checks['invalid_' + str(i)] = True
        else:
            checks['invalid_' + str(i)] = False
    checks['invalid_never_constructed'] = not calls
    return dict(checks=checks, passed=sum(checks.values()), total=len(checks), cpu_steps=0)


def self_test():
    class Clock:
        def __init__(self, points, fsys):
            self.seg = list(points)

    class Model:
        def __init__(self, **kw):
            self.eq, self.edges, self.timeline = kw['eq'], kw['edges'], kw['timeline']
            self.pin, self.adc_in = dict(kw['init_pins']), dict(kw['adc'])
            self.steps = 0

    return probe(Model, Clock)


def model_test(repo):
    evidence = {}
    with tempfile.TemporaryDirectory(prefix='group03_session_') as tmp:
        for name, expected in SOURCES.items():
            raw = subprocess.check_output(['git', '-C', str(repo), 'show', f'{PIN}:tools/{name}'])
            blob = hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()
            if blob != expected:
                raise ValueError('source mismatch: ' + name)
            (Path(tmp) / name).write_bytes(raw)
            evidence[name] = dict(blob=blob, sha256=hashlib.sha256(raw).hexdigest())
        sys.path.insert(0, tmp)
        from crank_cam_fixture import Bench, Timeline
        return dict(scope='pinned model constructor only', pin=PIN, sources=evidence,
                    result=probe(Bench, Timeline))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument('--self-test', action='store_true')
    modes.add_argument('--stock', type=Path)
    args = parser.parse_args()
    report = dict(python=sys.version, script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    try:
        report.update(dict(scope='toy constructor only', result=self_test()) if args.self_test else model_test(args.stock))
        result = report['result']
        report['status'] = 'PASS' if result['passed'] == result['total'] else 'FAIL'
    except (OSError, ValueError, ImportError, subprocess.SubprocessError) as exc:
        report.update(status='BLOCKED', error=str(exc))
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())

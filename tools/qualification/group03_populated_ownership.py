#!/usr/bin/env python3
"""Host allocation checks with inert populated data; no execution or restore."""
import argparse
import hashlib
import json
import sys
from pathlib import Path
import group03_session_factory_current as factory


def probe(model, clock):
    # Deliberately non-operational edge records. Never step either model.
    # Leave eq empty: a populated real symbol map requires separate evidence.
    source = dict(image=bytes(1024), eq={}, init_pins={'cam': 0, 'crank': 0},
                  edges=[['host-marker', [1, 2]]],
                  timeline_points=[[0, 1], [1, 1], [2, 1]], start_deg=0,
                  adc={'host-marker': 17}, fsys=1e6)
    a = factory.new_session(source, model, clock)
    b = factory.new_session(source, model, clock)
    checks = {}
    def check(name, condition):
        checks[name] = bool(condition)
    check('distinct_models', a is not b)
    check('distinct_timelines', a.timeline is not b.timeline)
    check('distinct_segments', a.timeline.seg is not b.timeline.seg)
    check('nonempty_equal_segments', len(a.timeline.seg) >= 2 and a.timeline.seg == b.timeline.seg)
    for attr, key in [('eq', 'eq'), ('edges', 'edges'), ('pin', 'init_pins'), ('adc_in', 'adc')]:
        x, y = getattr(a, attr), getattr(b, attr)
        check(attr + '_owned', x is not y and x is not source[key] and y is not source[key])
        check(attr + '_equal', x == y)
    check('populated_edges', a.edges == b.edges == source['edges'])
    check('populated_adc', a.adc_in['host-marker'] == b.adc_in['host-marker'] == 17)
    check('nested_edge_owned', a.edges[0] is not b.edges[0] and a.edges[0][1] is not b.edges[0][1] and a.edges[0][1] is not source['edges'][0][1])
    a.edges[0][1].append(3)
    a.adc_in['host-marker'] = 18
    a.pin['host-marker'] = 1
    a.eq['host-marker'] = 1
    a.timeline.seg.append('host-marker')
    check('left_edge_isolated', b.edges[0][1] == source['edges'][0][1] == [1, 2])
    check('left_adc_isolated', b.adc_in['host-marker'] == source['adc']['host-marker'] == 17)
    check('left_pin_isolated', 'host-marker' not in b.pin and 'host-marker' not in source['init_pins'])
    check('left_eq_isolated', not b.eq and not source['eq'])
    check('left_timeline_isolated', 'host-marker' not in b.timeline.seg)
    b.edges[0][1].append(4)
    check('right_edge_isolated', a.edges[0][1] == [1, 2, 3] and source['edges'][0][1] == [1, 2])
    source['edges'][0][1].append(5)
    source['adc']['host-marker'] = 19
    check('caller_edge_isolated', a.edges[0][1] == [1, 2, 3] and b.edges[0][1] == [1, 2, 4])
    check('caller_adc_isolated', a.adc_in['host-marker'] == 18 and b.adc_in['host-marker'] == 17)
    fresh = factory.new_session(source, model, clock)
    check('fresh_model', fresh is not a and fresh is not b)
    check('fresh_nested_values', fresh.edges[0][1] == [1, 2, 5] and fresh.edges[0][1] is not source['edges'][0][1])
    check('fresh_adc', fresh.adc_in['host-marker'] == 19)
    check('fresh_pin_eq', 'host-marker' not in fresh.pin and not fresh.eq)
    check('fresh_timeline', fresh.timeline is not b.timeline and fresh.timeline.seg == b.timeline.seg)
    check('zero_steps', a.steps == b.steps == fresh.steps == 0)
    return dict(checks=checks, passed=sum(checks.values()), total=len(checks), cpu_steps=0)


def toy():
    class Clock:
        def __init__(self, points, fsys):
            self.seg = list(points)
    class Model:
        def __init__(self, **kw):
            self.eq, self.edges, self.timeline = kw['eq'], kw['edges'], kw['timeline']
            self.pin, self.adc_in = dict(kw['init_pins']), dict(kw['adc'])
            self.steps = 0
    return probe(Model, Clock)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument('--self-test', action='store_true')
    modes.add_argument('--stock', type=Path)
    args = parser.parse_args()
    report = dict(python=sys.version, script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  factory_sha256=hashlib.sha256(Path(factory.__file__).read_bytes()).hexdigest())
    try:
        if args.self_test:
            report.update(scope='toy populated host ownership only', result=toy())
        else:
            # Reuse the previously verified exact-source constructor loader.
            factory.probe = probe
            report.update(factory.model_test(args.stock))
            report['scope'] = 'pinned populated inert host constructor only'
        r = report['result']
        report['status'] = 'PASS' if r['passed'] == r['total'] and r['checks']['zero_steps'] else 'FAIL'
    except Exception as exc:
        report.update(status='BLOCKED', error=type(exc).__name__ + ': ' + str(exc))
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())

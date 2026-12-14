#!/usr/bin/env python3
"""Host-only copy boundary for plain session input data; no model execution."""
import json
import math


def own_inputs(data):
    """Return independently owned plain-data tree; reject opaque objects/cycles.

    Aliased mutable branches are deliberately copied separately. A live model
    object must be constructed separately by its owner from plain input data.
    """
    def clone(value, active, depth):
        if depth > 64:
            raise ValueError('input nesting exceeds 64')
        kind = type(value)
        if kind in (str, bytes, int, bool, type(None)):
            return value
        if kind is float:
            if not math.isfinite(value):
                raise ValueError('nonfinite input')
            return value
        if kind not in (dict, list, tuple, bytearray):
            raise ValueError('unsupported input type: ' + kind.__name__)
        if id(value) in active:
            raise ValueError('cyclic input')
        active.add(id(value))
        try:
            if kind is bytearray:
                return bytearray(value)
            if kind is dict:
                result = {}
                for key, item in value.items():
                    if type(key) not in (str, int):
                        raise ValueError('unsupported mapping key')
                    result[key] = clone(item, active, depth + 1)
                return result
            items = [clone(item, active, depth + 1) for item in value]
            return tuple(items) if kind is tuple else items
        finally:
            active.remove(id(value))

    if type(data) is not dict:
        raise ValueError('session inputs must be a plain mapping')
    return clone(data, set(), 0)


def self_test():
    shared = [{'label': 'original', 'bytes': bytearray(b'abc')}]
    source = {'eq': {'nested': shared}, 'edges': shared,
              'timeline_points': ((0, 1.0), (1, 2.0)),
              'init_pins': {'sample': [True]}, 'adc': {1: [3]}}
    a, b = own_inputs(source), own_inputs(source)
    checks = {
        'initial_value_equivalence': a == b == source,
        'distinct_roots': a is not b and a is not source,
        'distinct_nested_lists': a['eq']['nested'] is not b['eq']['nested'],
        'distinct_nested_maps': a['edges'][0] is not b['edges'][0],
        'no_internal_mutable_alias': a['edges'] is not a['eq']['nested'],
        'distinct_bytearray': a['edges'][0]['bytes'] is not b['edges'][0]['bytes'],
    }
    a['edges'][0]['label'] = 'changed'
    a['edges'][0]['bytes'][0] = 0
    a['init_pins']['sample'].append(False)
    a['adc'][1].append(4)
    checks['left_to_right'] = b == source
    checks['left_to_original'] = source['edges'][0]['label'] == 'original' and source['edges'][0]['bytes'] == b'abc'
    checks['nested_dictionary_isolation'] = b['init_pins']['sample'] == [True] and b['adc'][1] == [3]
    checks['internal_branch_isolation'] = a['eq']['nested'][0]['label'] == 'original'
    b['edges'][0]['label'] = 'right'
    checks['right_to_left'] = a['edges'][0]['label'] == 'changed'
    source['edges'][0]['label'] = 'caller'
    checks['caller_to_session'] = a['edges'][0]['label'] == 'changed' and b['edges'][0]['label'] == 'right'
    fresh = own_inputs(source)
    checks['fresh_session'] = fresh == source and fresh['edges'] is not source['edges']
    checks['immutable_tuple_value'] = fresh['timeline_points'] == ((0, 1.0), (1, 2.0))
    cycle = []
    cycle.append(cycle)
    deep = []
    for _ in range(66):
        deep = [deep]

    class Opaque:
        def __deepcopy__(self, memo):
            raise AssertionError('must not invoke user hook')

    class ListSubclass(list):
        pass

    invalid = {'cycle': {'x': cycle}, 'opaque': {'x': Opaque()},
               'subclass': {'x': ListSubclass()}, 'bad_key': {False: 1},
               'nan': {'x': float('nan')}, 'inf': {'x': float('inf')},
               'excess_depth': {'x': deep}, 'non_mapping_root': []}
    for name, value in invalid.items():
        try:
            own_inputs(value)
        except ValueError:
            checks['reject_' + name] = True
        else:
            checks['reject_' + name] = False
    passed = sum(checks.values())
    print(json.dumps({'scope': 'plain host input ownership only', 'checks': checks,
                      'passed': passed, 'total': len(checks), 'cpu_steps': 0},
                     indent=2, sort_keys=True))
    return 0 if passed == len(checks) else 1


if __name__ == '__main__':
    raise SystemExit(self_test())

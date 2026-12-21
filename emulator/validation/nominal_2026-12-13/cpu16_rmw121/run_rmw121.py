#!/usr/bin/env python3
"""Selected Q03 RMW nominal replay on pinned synthetic CPU16 core."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import types

REV = 'afa7bdb4043e2b3341a329a5c1bcca48dba3304e'
PINS = {
    'cpu16sim.py': 'f5c4cfb51094d65720a95ce361888025dac3b65c',
    'cpu16frames.py': 'eb61ab99665496de6c06d94efd42b32c1cb49e58',
    'cpu16.py': '9da4a5068bda97cd35f7b0f7556c166edeee2085',
    'cpu16_isa.json': '63f0b9ba88564ec65ea8768e58d8545180a14047',
    'cpu16_q03_rmw_ccr_regression.py': 'ea155bd27c77e615354c9cf387cd7ca31f62a3e4',
    'cpu16_rmw_halfcarry_regression.py': '358388032087cf4cf1b9f9e4230a852634038a7c',
    'cpu16_memory_regression.py': 'dcb7be8b64589e401dcf19a9725eb3d89d525b84',
}
SELECTION = 'a34606f75818e292b56a06163f74fa0b4844e613'


def require(ok, label):
    if not ok:
        raise RuntimeError(label)


def fingerprint(path):
    b = path.read_bytes()
    return dict(bytes=len(b), gitBlob=hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest(),
                sha256=hashlib.sha256(b).hexdigest())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('source', 'selection', 'report'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    require(__debug__, 'assertions disabled')
    root = a.source.resolve()
    inputs = {n: fingerprint(root / n) for n in PINS}
    inputs['selection'] = fingerprint(a.selection)
    require({n: v['gitBlob'] for n, v in inputs.items()} == {**PINS, 'selection': SELECTION}, 'input pins')
    s = json.loads(a.selection.read_bytes())
    rows = {r['formId']: r for r in s['forms']}
    prior = set(s['baseline'])
    require(len(rows) == len(s['forms']) == 121 and len(prior) == len(s['baseline']) == 582 and not prior.intersection(rows), 'selection')
    isa = json.loads((root / 'cpu16_isa.json').read_bytes())
    for key, row in rows.items():
        spec = isa[key]
        require((row['mnemonic'], row['mode'], row['bytes']) == (spec['mn'], spec['mode'], spec['size']), key)
        require(row['mode'] != 'INH' and row['clt'] in (4, 6, 8) and row['expected'] == 256, key)
    sys.path.insert(0, str(root))
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    require(RawFrameCPU.step is CPU.step, 'step observer assumption')
    source = (root / 'cpu16_q03_rmw_ccr_regression.py').read_text()
    # Exact historical fixture; restrict only target and two total guards in memory.
    changes = [('assert len(TARGET)==len(set(TARGET))==141', 'assert len(TARGET)==len(set(TARGET))==121'),
               ('assert sum(counts.values())==36096', 'assert sum(counts.values())==30976')]
    for before, after in changes:
        require(source.count(before) == 1, 'fixture guard mismatch')
        source = source.replace(before, after)
    fixture = types.ModuleType('selected_q03')
    fixture.__file__ = str(root / 'cpu16_q03_rmw_ccr_regression.py')
    exec(compile(source, fixture.__file__, 'exec'), fixture.__dict__)
    require(len(set(fixture.TARGET)) == len(fixture.TARGET) == 141 and set(rows) <= set(fixture.TARGET), 'historical target')
    fixture.TARGET = [key for key in fixture.TARGET if key in rows]
    original = CPU.step
    counts = Counter()
    modes = Counter()
    def observe(c, pc):
        result = original(c, pc)
        key = c.ins.key
        require(key in rows, 'unselected form ' + key)
        counts[key] += 1
        modes[key, type(c).__name__] += 1
        return result
    CPU.step = observe
    try:
        fixture.run(root)
    finally:
        CPU.step = original
    require(dict(counts) == {k: row['expected'] for k, row in rows.items()}, 'historical counts')
    require(dict(modes) == {(k, cls): 128 for k in rows for cls in ('CPU', 'RawFrameCPU')}, 'cross-core counts')
    completed = sum(counts.values())
    nominal = sum(counts[k] * row['clt'] for k, row in rows.items())
    require((completed, nominal) == (30976, 235008), 'batch totals')
    for name in ('cpu16sim', 'cpu16frames', 'cpu16', 'cpu16_rmw_halfcarry_regression', 'cpu16_memory_regression'):
        require(Path(sys.modules[name].__file__).resolve().parent == root, 'import path ' + name)
    report = dict(id='CPU16-NOMINAL-RMW121-NATIVE-20261213', status='PASS', firmwareRevision=REV,
                  runner=fingerprint(Path(__file__)), inputs=inputs, python=sys.version, forms=len(rows),
                  instructionSteps=completed, nominalClt=nominal, historicalHistogramMatches=len(rows),
                  priorForms=len(prior), overlap=0, prospectiveCumulativeForms=len(prior)+len(rows),
                  completedByForm=[dict(formId=k, completed=counts[k], nominalClt=counts[k]*rows[k]['clt'],
                                        CPU=modes[k, 'CPU'], RawFrameCPU=modes[k, 'RawFrameCPU']) for k in sorted(rows)],
                  observedClt=None, physicalClt=None, newUniqueSemanticCoverage=0)
    a.report.mkdir(parents=True, exist_ok=True)
    target = a.report / 'rmw121.json'
    require(not target.exists(), 'refuse overwrite')
    target.write_text(json.dumps(report, indent=2) + '\n')
    print('RMW121 PASS', len(rows), completed, nominal)


if __name__ == '__main__':
    main()

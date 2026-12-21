#!/usr/bin/env python3
"""Replay only the 22 outstanding fixed register-transfer forms in synthetic memory."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

REV = 'afa7bdb4043e2b3341a329a5c1bcca48dba3304e'
PINS = {
    'cpu16sim.py': 'f5c4cfb51094d65720a95ce361888025dac3b65c',
    'cpu16frames.py': 'eb61ab99665496de6c06d94efd42b32c1cb49e58',
    'cpu16.py': '9da4a5068bda97cd35f7b0f7556c166edeee2085',
    'cpu16_isa.json': '63f0b9ba88564ec65ea8768e58d8545180a14047',
    'cpu16_register_transfer_regression.py': '9b5957106f3b681b9b63dffc91295f8b49551480',
}
SELECTION = '41d84cbdad151a787f4cdf32ab5413062c0cdcd3'

def require(ok, message):
    if not ok:
        raise RuntimeError(message)

def fingerprint(path):
    b = path.read_bytes()
    return dict(bytes=len(b), gitBlob=hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest(),
                sha256=hashlib.sha256(b).hexdigest())

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('source', 'selection', 'report'):
        p.add_argument('--' + name, required=True, type=Path)
    a = p.parse_args()
    require(__debug__, 'assertions disabled')
    root = a.source.resolve()
    inputs = {n: fingerprint(root / n) for n in PINS}
    inputs['selection'] = fingerprint(a.selection)
    require({n: v['gitBlob'] for n,v in inputs.items()} == {**PINS, 'selection': SELECTION}, 'input pins')
    selection = json.loads(a.selection.read_bytes())
    rows = {r['formId']:r for r in selection['forms']}
    prior = set(selection['baseline'])
    require(len(rows) == len(selection['forms']) == 22 and len(prior) == len(selection['baseline']) == 703 and not prior.intersection(rows), 'selection')
    isa = json.loads((root/'cpu16_isa.json').read_bytes())
    for key, row in rows.items():
        spec = isa[key]
        require((row['mnemonic'],row['mode'],row['bytes']) == (spec['mn'],spec['mode'],spec['size']), key)
        require(row['mode']=='INH' and row['clt']==2 and row['expected']==800, key)
    sys.path.insert(0, str(root))
    import cpu16_register_transfer_regression as fixture
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    require(RawFrameCPU.step is CPU.step, 'shared step assumption')
    defs = ('MOVES','EXCHANGES','INDEX','TO_BANK','FROM_BANK')
    selected_mn = {r['mnemonic'] for r in rows.values()}
    original_defs = {n: getattr(fixture,n) for n in defs}
    require(len(selected_mn)==22 and sum(len(d) for d in original_defs.values())==34, 'historical domain')
    counts=Counter(); modes=Counter()
    original=CPU.step
    def observe(c,pc):
        result=original(c,pc)
        key=c.ins.key
        require(key in rows, 'unselected form '+key)
        counts[key]+=1
        modes[key,type(c).__name__]+=1
        return result
    try:
        for n,d in original_defs.items():
            setattr(fixture,n,{k:v for k,v in d.items() if k in selected_mn})
        require(set().union(*(set(getattr(fixture,n)) for n in defs))==selected_mn,'filtered definitions')
        CPU.step=observe
        fixture.main()
    finally:
        CPU.step=original
        for n,d in original_defs.items():setattr(fixture,n,d)
    require(dict(counts)=={k:r['expected'] for k,r in rows.items()},'historical histogram')
    require(dict(modes)=={(k,cls):400 for k in rows for cls in ('CPU','RawFrameCPU')},'per-core counts')
    for n in ('cpu16','cpu16sim','cpu16frames','cpu16_register_transfer_regression'):
        require(Path(sys.modules[n].__file__).resolve().parent==root,'import path '+n)
    completed=sum(counts.values()); nominal=sum(counts[k]*rows[k]['clt'] for k in counts)
    require((completed,nominal)==(17600,35200),'totals')
    report=dict(id='CPU16-NOMINAL-REGISTER22-NATIVE-20261213',status='PASS',firmwareRevision=REV,
                runner=fingerprint(Path(__file__)),inputs=inputs,python=sys.version,forms=len(rows),
                instructionSteps=completed,nominalClt=nominal,historicalHistogramMatches=len(rows),
                priorForms=len(prior),overlap=0,prospectiveCumulativeForms=len(prior)+len(rows),
                completedByForm=[dict(formId=k,completed=counts[k],nominalClt=counts[k]*rows[k]['clt'],CPU=modes[k,'CPU'],RawFrameCPU=modes[k,'RawFrameCPU']) for k in sorted(rows)],
                observedClt=None,physicalClt=None,newUniqueSemanticCoverage=0,scope='register data and bank transfers, PC, no ordinary data access; historical fixture does not assert full CCR')
    a.report.mkdir(parents=True,exist_ok=True)
    target=a.report/'register22.json'
    require(not target.exists(),'refuse overwrite')
    target.write_text(json.dumps(report,indent=2)+'\n')
    print('REGISTER22 PASS',len(rows),completed,nominal)

if __name__=='__main__':main()

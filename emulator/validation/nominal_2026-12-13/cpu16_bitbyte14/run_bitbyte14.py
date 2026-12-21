#!/usr/bin/env python3
"""Nominal BCLR/BSET replay, exact historical oracle in synthetic CPU16 memory."""
from collections import Counter
from pathlib import Path
import argparse, hashlib, json, sys

REV = 'afa7bdb4043e2b3341a329a5c1bcca48dba3304e'
PINS = {
    'cpu16sim.py': 'f5c4cfb51094d65720a95ce361888025dac3b65c',
    'cpu16frames.py': 'eb61ab99665496de6c06d94efd42b32c1cb49e58',
    'cpu16.py': '9da4a5068bda97cd35f7b0f7556c166edeee2085',
    'cpu16_isa.json': '63f0b9ba88564ec65ea8768e58d8545180a14047',
    'cpu16_memory_regression.py': 'dcb7be8b64589e401dcf19a9725eb3d89d525b84',
    'cpu16_bit_byte_regression.py': 'd00b6d173549ed5d3362e0007705666a8dd109ae',
}
SELECTION = '810088e328e9e24f8dbc997bc9bfcc985390f230'

def fingerprint(p):
    b=p.read_bytes()
    return dict(bytes=len(b),gitBlob=hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest(),sha256=hashlib.sha256(b).hexdigest())

def require(ok,label):
    if not ok: raise RuntimeError(label)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('source','selection','report'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();root=a.source.resolve();require(__debug__,'assertions disabled')
    inputs={n:fingerprint(root/n) for n in PINS};inputs['selection']=fingerprint(a.selection)
    require({n:x['gitBlob'] for n,x in inputs.items()}=={**PINS,'selection':SELECTION},'source pins')
    s=json.loads(a.selection.read_bytes());rows={r['formId']:r for r in s['forms']};prior=set(s['baseline'])
    require(len(rows)==len(s['forms'])==14 and len(prior)==len(s['baseline'])==725 and not prior.intersection(rows),'disjoint selection')
    isa=json.loads((root/'cpu16_isa.json').read_bytes())
    for k,r in rows.items():
        spec=isa[k];require((r['mnemonic'],r['mode'],r['bytes'],r['clt'])==(spec['mn'],spec['mode'],spec['size'],8),k)
    sys.path.insert(0,str(root))
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    import cpu16_bit_byte_regression as fixture
    require(RawFrameCPU.step is CPU.step,'step observer assumption')
    require(fixture.targets()=={k:(r['mnemonic'],r['mode']) for k,r in rows.items()},'fixture target domain')
    counts=Counter();modes=Counter();original=CPU.step
    def observe(c,pc):
        result=original(c,pc);k=c.ins.key;require(k in rows,'unselected form');counts[k]+=1;modes[k,type(c).__name__]+=1;return result
    CPU.step=observe
    try:fixture.run(root)
    finally:CPU.step=original
    require(dict(counts)=={k:r['expected'] for k,r in rows.items()},'Q02 histogram')
    require(dict(modes)=={(k,cls):r['expected']//2 for k,r in rows.items() for cls in ('CPU','RawFrameCPU')},'per-core histogram')
    completed=sum(counts.values());nominal=sum(counts[k]*r['clt'] for k,r in rows.items());require((completed,nominal)==(561024,4488192),'totals')
    for n in ('cpu16sim','cpu16frames','cpu16','cpu16_bit_byte_regression','cpu16_memory_regression'):
        require(Path(sys.modules[n].__file__).resolve().parent==root,'import '+n)
    report=dict(id='CPU16-NOMINAL-BITBYTE14-NATIVE-20261213',status='PASS',firmwareRevision=REV,runner=fingerprint(Path(__file__)),inputs=inputs,python=sys.version,forms=len(rows),instructionSteps=completed,nominalClt=nominal,historicalHistogramMatches=len(rows),priorForms=len(prior),overlap=0,prospectiveCumulativeForms=len(prior)+len(rows),completedByForm=[dict(formId=k,completed=counts[k],nominalClt=counts[k]*rows[k]['clt'],CPU=modes[k,'CPU'],RawFrameCPU=modes[k,'RawFrameCPU']) for k in sorted(rows)],observedClt=None,physicalClt=None,newUniqueSemanticCoverage=0)
    a.report.mkdir(parents=True,exist_ok=True);target=a.report/'bitbyte14.json';require(not target.exists(),'refuse overwrite');target.write_text(json.dumps(report,indent=2)+'\n');print('BITBYTE14 PASS',len(rows),completed,nominal)

if __name__=='__main__':main()

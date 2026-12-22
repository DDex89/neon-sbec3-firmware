#!/usr/bin/env python3
"""Replay the exact Q01 ordinary-data fixture on pinned synthetic CPU16 sources."""
from collections import Counter
from pathlib import Path
import hashlib, json, sys

ROOT=Path(__file__).resolve().parent
CORE=ROOT/'core'
PINS={
    'core/cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085',
    'core/cpu16sim.py':'f5c4cfb51094d65720a95ce361888025dac3b65c',
    'core/cpu16frames.py':'eb61ab99665496de6c06d94efd42b32c1cb49e58',
    'core/cpu16_isa.json':'63f0b9ba88564ec65ea8768e58d8545180a14047',
    'core/cpu16_gap_data_regression.py':'f00c8f153ddab89673d5a49afb07a2b4f3301e49',
    'selection.json':'11cd7ecde483eb39d1b1065f620bf8dd0425c69e',
}

def fingerprint(p):
    b=p.read_bytes()
    return dict(bytes=len(b),gitBlob=hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest(),sha256=hashlib.sha256(b).hexdigest())

def require(ok,label):
    if not ok: raise RuntimeError(label)

def main():
    require(__debug__,'assertions disabled')
    target=ROOT/'report/gapdata9.json'
    require(not target.exists(),'refuse overwrite')
    inputs={n:fingerprint(ROOT/n) for n in PINS}
    require({n:v['gitBlob'] for n,v in inputs.items()}==PINS,'input pins')
    for n,v in inputs.items(): print('PIN',n,v['gitBlob'],flush=True)
    s=json.loads((ROOT/'selection.json').read_bytes()); rows={r['formId']:r for r in s['forms']}; prior=set(s['baseline'])
    require(len(rows)==len(s['forms'])==9 and len(prior)==len(s['baseline'])==739 and not prior.intersection(rows),'selection domain')
    sys.path.insert(0,str(CORE))
    from cpu16sim import CPU,Halt
    from cpu16frames import RawFrameCPU
    import cpu16_gap_data_regression as fixture
    require(RawFrameCPU.step is CPU.step,'shared step observer')
    counts=Counter(); stops=Counter(); original=CPU.step
    def observe(c,pc):
        try: result=original(c,pc)
        except Halt:
            stops[c.ins.key.upper(),type(c).__name__]+=1
            raise
        counts[c.ins.key.upper(),type(c).__name__]+=1
        return result
    CPU.step=observe
    try: fixture.main()
    finally: CPU.step=original
    require(dict(counts)=={(k,cls):r['expected']//2 for k,r in rows.items() for cls in ('CPU','RawFrameCPU')},'completed histogram')
    require(dict(stops)=={('3721','CPU'):3,('3721','RawFrameCPU'):3},'policy stop histogram')
    for n in ('cpu16sim','cpu16frames','cpu16','cpu16_gap_data_regression'):
        require(Path(sys.modules[n].__file__).resolve().parent==CORE,'import '+n)
    completed=sum(counts.values()); nominal=sum(n*rows[k]['clt'] for (k,cls),n in counts.items())
    require((completed,nominal)==(45040,122720),'totals')
    report=dict(id='CPU16-NOMINAL-GAPDATA9-NATIVE-20261213',status='PASS',firmwareRevision='afa7bdb4043e2b3341a329a5c1bcca48dba3304e',selectionRevision='55d6a00a9534c75b076cce3b66305ace4e0c1ca1',runner=fingerprint(Path(__file__)),inputs=inputs,python=sys.version,forms=9,instructionSteps=completed,nominalClt=nominal,historicalHistogramMatches=9,priorForms=len(prior),overlap=0,prospectiveCumulativeForms=748,completedByForm=[dict(formId=k,completed=sum(counts[k,c] for c in ('CPU','RawFrameCPU')),nominalClt=rows[k]['clt']*rows[k]['expected'],CPU=counts[k,'CPU'],RawFrameCPU=counts[k,'RawFrameCPU']) for k in sorted(rows)],policyStops=[dict(formId=k,core=c,count=n) for (k,c),n in sorted(stops.items())],observedClt=None,physicalClt=None,newUniqueSemanticCoverage=0,scope='Exact historical synthetic ordinary-data fixture; DAA V undefined; policy stops excluded from completions and CLT. No ROM, physical timing or hardware qualification.')
    target.parent.mkdir(exist_ok=True); target.write_text(json.dumps(report,indent=2)+'\n')
    print('GAPDATA9 PASS',len(rows),completed,nominal,'policy stops',sum(stops.values()))

if __name__=='__main__':main()

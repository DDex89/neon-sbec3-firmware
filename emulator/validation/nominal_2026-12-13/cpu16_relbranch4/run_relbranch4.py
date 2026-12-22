#!/usr/bin/env python3
"""Offline synthetic single-instruction relative-branch qualification."""
import hashlib, json, sys
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parent
CORE=ROOT/"core"
PINS={
    "core/cpu16.py":"9da4a5068bda97cd35f7b0f7556c166edeee2085",
    "core/cpu16sim.py":"f5c4cfb51094d65720a95ce361888025dac3b65c",
    "core/cpu16frames.py":"eb61ab99665496de6c06d94efd42b32c1cb49e58",
    "core/cpu16_isa.json":"63f0b9ba88564ec65ea8768e58d8545180a14047",
    "core/cpu16_relative_branch_regression.py":"f8a3affcc4f207abf12ab484f08d4ac4ec812840",
    "core/cpu16_memory_regression.py":"dcb7be8b64589e401dcf19a9725eb3d89d525b84",
    "selection.json":"8e2b1a12d617b8f222f83f88ef79b8e2915dc9c8",
}
def need(ok,label):
    if not ok: raise RuntimeError(label)
def fingerprint(p):
    b=p.read_bytes()
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),
                gitBlob=hashlib.sha1(b"blob %d\0"%len(b)+b).hexdigest())
def main():
    need(__debug__,"assertions disabled")
    inputs={n:fingerprint(ROOT/n) for n in PINS}
    need({n:v["gitBlob"] for n,v in inputs.items()}==PINS,"input pins")
    s=json.loads((ROOT/"selection.json").read_bytes())
    rows={r["formId"]:r for r in s["forms"]}
    prior=set(s["baseline"])
    need(set(rows)=={"3780","3781","B0","B1"} and len(s["forms"])==4
         and len(prior)==len(s["baseline"])==767 and not prior.intersection(rows),"selection")
    controls=s["review"]["additionalFixtureControls"]
    need(len(controls)==42 and not set(rows).intersection(controls)
         and sum(controls.values())==268032,"control domain")
    sys.path.insert(0,str(CORE))
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    import cpu16_relative_branch_regression as fixture
    import cpu16_memory_regression
    need(RawFrameCPU.step is CPU.step,"shared observer")
    for n in ("cpu16","cpu16sim","cpu16frames","cpu16_relative_branch_regression","cpu16_memory_regression"):
        need(Path(sys.modules[n].__file__).resolve().parent==CORE,"import "+n)
    counts=Counter()
    original=CPU.step
    def observe(c,pc):
        result=original(c,pc)
        k=c.ins.key.upper()
        need(k in rows or k in controls,"unexpected form")
        counts[k,type(c).__name__]+=1
        return result
    CPU.step=observe
    try: fixture.run(CORE)
    finally: CPU.step=original
    expected={**{k:r["expected"] for k,r in rows.items()},**controls}
    need(dict(counts)=={(k,c):n//2 for k,n in expected.items()
                        for c in ("CPU","RawFrameCPU")},"per-variant histogram")
    steps=sum(n for (k,c),n in counts.items() if k in rows)
    clt=sum(n*rows[k]["clt"] for (k,c),n in counts.items() if k in rows)
    need((steps,clt,sum(counts.values()))==(5376,26880,273408),"totals")
    def row(k,n):
        return dict(formId=k,completed=n,CPU=counts[k,"CPU"],RawFrameCPU=counts[k,"RawFrameCPU"])
    report=dict(id="CPU16-NOMINAL-RELBRANCH4-NATIVE-20261213",status="PASS",
                firmwareRevision="afa7bdb4043e2b3341a329a5c1bcca48dba3304e",
                python=sys.version,inputs=inputs,runner=fingerprint(Path(__file__)),
                forms=4,priorForms=767,overlap=0,prospectiveCumulativeForms=771,
                instructionSteps=steps,nominalClt=clt,
                completedByForm=[dict(row(k,rows[k]["expected"]),nominalClt=rows[k]["expected"]*rows[k]["clt"]) for k in sorted(rows)],
                additionalControls=[row(k,n) for k,n in sorted(controls.items())],
                additionalControlSteps=sum(controls.values()),fixtureTotalSteps=sum(counts.values()),
                observedClt=None,physicalClt=None,newUniqueSemanticCoverage=0,
                scope="Offline synthetic single-step relative and bit-branch checks, no target execution. Controls excluded from fixed-form and nominal aggregate.")
    target=ROOT/"report/relbranch4.json"
    need(not target.exists(),"refuse overwrite")
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print("RELBRANCH4 PASS",steps,clt,"separate controls",sum(controls.values()),flush=True)
if __name__=="__main__": main()

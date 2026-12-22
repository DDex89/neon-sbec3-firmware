#!/usr/bin/env python3
"""Offline synthetic system-model qualification; no hardware or external IRQ claim."""
import hashlib,json,sys,runpy
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parent
CORE=ROOT/"core"
PINS={
    "core/cpu16.py":"9da4a5068bda97cd35f7b0f7556c166edeee2085",
    "core/cpu16sim.py":"f5c4cfb51094d65720a95ce361888025dac3b65c",
    "core/cpu16frames.py":"eb61ab99665496de6c06d94efd42b32c1cb49e58",
    "core/cpu16_isa.json":"63f0b9ba88564ec65ea8768e58d8545180a14047",
    "core/cpu16_system_regression.py":"232f74c4f0a81d7f45f243d73d089ebac66259fe",
    "selection.json":"104a093b417e88df62c535e0840124187eb02e64",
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
    need(set(rows)=={"2777","3720","27F3","27F7"} and len(s["forms"])==4
         and len(prior)==len(s["baseline"])==778 and not prior.intersection(rows),"selection")
    controls=s["review"]["additionalFixtureControls"]
    need(controls=={"274C":2,"27F1":12,"37A6":163},"control domain")
    expected={**{k:r["expected"] for k,r in rows.items()},**controls}
    variants=s["review"]["expectedPerVariant"]
    need(set(variants)==set(expected),"variant domain")
    need(all(sum(variants[k].values())==n and set(variants[k])=={"CPU","RawFrameCPU"}
             for k,n in expected.items()),"variant totals")
    sys.path.insert(0,str(CORE))
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    need(RawFrameCPU.step is CPU.step,"shared observer")
    for n in ("cpu16","cpu16sim","cpu16frames"):
        need(Path(sys.modules[n].__file__).resolve().parent==CORE,"import "+n)
    counts=Counter()
    original=CPU.step
    def observe(c,pc):
        result=original(c,pc)
        k=c.ins.key.upper()
        need(k in expected,"unexpected completed form")
        counts[k,type(c).__name__]+=1
        return result
    CPU.step=observe
    try: runpy.run_path(str(CORE/"cpu16_system_regression.py"),run_name="__main__")
    finally: CPU.step=original
    need(dict(counts)=={(k,c):n for k,v in variants.items() for c,n in v.items()},"per-variant histogram")
    steps=sum(n for (k,c),n in counts.items() if k in rows)
    clt=sum(n*rows[k]["clt"] for (k,c),n in counts.items() if k in rows)
    need((steps,clt,sum(counts.values()))==(512,6736,689),"totals")
    def row(k,n):
        return dict(formId=k,completed=n,CPU=counts[k,"CPU"],RawFrameCPU=counts[k,"RawFrameCPU"])
    report=dict(id="CPU16-NOMINAL-SYSTEM4-NATIVE-20261213",status="PASS",
                firmwareRevision="afa7bdb4043e2b3341a329a5c1bcca48dba3304e",
                python=sys.version,inputs=inputs,runner=fingerprint(Path(__file__)),
                forms=4,priorForms=778,overlap=0,prospectiveCumulativeForms=782,
                instructionSteps=steps,nominalClt=clt,
                completedByForm=[dict(row(k,rows[k]["expected"]),nominalClt=rows[k]["expected"]*rows[k]["clt"]) for k in sorted(rows)],
                additionalControls=[row(k,n) for k,n in sorted(controls.items())],
                additionalControlSteps=sum(controls.values()),fixtureTotalSteps=sum(counts.values()),
                observedClt=None,physicalClt=None,newUniqueSemanticCoverage=0,
                scope="Historical synthetic system-model checks; rejected operations excluded. Host accepted IRQ only; no external recognition or physical timing.")
    target=ROOT/"report/system4.json"
    need(not target.exists(),"refuse overwrite")
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print("SYSTEM4 PASS",steps,clt,"separate controls",sum(controls.values()),flush=True)
if __name__=="__main__": main()

#!/usr/bin/env python3
"""Offline synthetic ordinary-call CCR replay and nominal reference accounting."""
import hashlib,json,sys
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parent
CORE=ROOT/"core"
PINS={
    "core/cpu16.py":"9da4a5068bda97cd35f7b0f7556c166edeee2085",
    "core/cpu16sim.py":"f5c4cfb51094d65720a95ce361888025dac3b65c",
    "core/cpu16frames.py":"eb61ab99665496de6c06d94efd42b32c1cb49e58",
    "core/cpu16_isa.json":"63f0b9ba88564ec65ea8768e58d8545180a14047",
    "core/cpu16_ordinary_call_ccr_regression.py":"61ce0a4f5088b14e0f3a0aa72ffb5a11c3b660c3",
    "selection.json":"575259a127984d12b0b1e73fa782d0810239745a",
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
    need(set(rows)=={"36","27F9","FA"} and len(s["forms"])==3
         and len(prior)==len(s["baseline"])==782 and not prior.intersection(rows),"selection")
    controls=s["review"]["additionalFixtureControls"]
    need(controls=={"27F7":24576},"control domain")
    sys.path.insert(0,str(CORE))
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    import cpu16_ordinary_call_ccr_regression as fixture
    need(RawFrameCPU.step is CPU.step,"shared observer")
    for n in ("cpu16","cpu16sim","cpu16frames","cpu16_ordinary_call_ccr_regression"):
        need(Path(sys.modules[n].__file__).resolve().parent==CORE,"import "+n)
    counts=Counter()
    original=CPU.step
    def observe(c,pc):
        result=original(c,pc)
        k=c.ins.key.upper()
        need(k in rows or k in controls,"unexpected completed form")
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
    need((steps,clt,sum(counts.values()))==(24576,245760,49152),"totals")
    def row(k,n):
        return dict(formId=k,completed=n,CPU=counts[k,"CPU"],RawFrameCPU=counts[k,"RawFrameCPU"])
    report=dict(id="CPU16-NOMINAL-FRAMES3-NATIVE-20261213",status="PASS",
                firmwareRevision="afa7bdb4043e2b3341a329a5c1bcca48dba3304e",
                fixtureRevision="ab01cd263b74c0a64ab416c1b83d7dfb517203dd",
                python=sys.version,inputs=inputs,runner=fingerprint(Path(__file__)),
                forms=3,priorForms=782,overlap=0,prospectiveCumulativeForms=785,
                instructionSteps=steps,nominalClt=clt,
                completedByForm=[dict(row(k,rows[k]["expected"]),nominalClt=rows[k]["expected"]*rows[k]["clt"]) for k in sorted(rows)],
                additionalControls=[row("27F7",24576)],additionalControlSteps=24576,
                fixtureTotalSteps=sum(counts.values()),observedClt=None,physicalClt=None,
                newUniqueSemanticCoverage=0,
                scope="Ordinary in-bank synthetic calls and returns; shared interpreter. Supporting RTS excluded. No raw-frame selftest, injected frames, hardware or observed timing.")
    target=ROOT/"report/frames3.json"
    need(not target.exists(),"refuse overwrite")
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print("FRAMES3 PASS",steps,clt,"separate RTS",24576,flush=True)
if __name__=="__main__": main()

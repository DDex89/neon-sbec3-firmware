#!/usr/bin/env python3
"""Pinned offline ordinary stack-data qualification; multi-register controls separate."""
import hashlib, json, sys
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent
CORE = ROOT / "core"
PINS = {
    "core/cpu16.py": "9da4a5068bda97cd35f7b0f7556c166edeee2085",
    "core/cpu16sim.py": "f5c4cfb51094d65720a95ce361888025dac3b65c",
    "core/cpu16frames.py": "eb61ab99665496de6c06d94efd42b32c1cb49e58",
    "core/cpu16_isa.json": "63f0b9ba88564ec65ea8768e58d8545180a14047",
    "core/cpu16_stack_data_regression.py": "a397b38714d374b019da9c6362e67073b43eae14",
    "selection.json": "73683a42b5f4931427b776fa5925b281a630e020",
}

def need(ok, label):
    if not ok:
        raise RuntimeError(label)

def fingerprint(p):
    b = p.read_bytes()
    return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest(),
                gitBlob=hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest())

def main():
    need(__debug__, "assertions disabled")
    inputs = {n: fingerprint(ROOT/n) for n in PINS}
    need({n:v["gitBlob"] for n,v in inputs.items()} == PINS, "input pins")
    s = json.loads((ROOT/"selection.json").read_bytes())
    rows = {r["formId"]:r for r in s["forms"]}
    prior = set(s["baseline"])
    need(len(rows)==len(s["forms"])==4 and len(prior)==len(s["baseline"])==760
         and not prior.intersection(rows), "selection domain")
    controls = s["review"]["additionalFixtureControls"]
    need(controls=={"34":4096,"35":4096}, "control selection")
    sys.path.insert(0,str(CORE))
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    import cpu16_stack_data_regression as fixture
    need(fixture.TARGET=={**{k:r["mnemonic"] for k,r in rows.items()},
                         "34":"PSHM","35":"PULM"}, "fixture domain")
    need(RawFrameCPU.step is CPU.step, "observer assumption")
    for name in ("cpu16sim","cpu16frames","cpu16","cpu16_stack_data_regression"):
        need(Path(sys.modules[name].__file__).resolve().parent==CORE, "import "+name)
    counts=Counter()
    original=CPU.step
    def observe(c,pc):
        result=original(c,pc)
        key=c.ins.key.upper()
        need(key in rows or key in controls, "unexpected fixture form")
        counts[key,type(c).__name__]+=1
        return result
    CPU.step=observe
    try:
        fixture.run(CORE)
    finally:
        CPU.step=original
    expected={**{k:r["expected"] for k,r in rows.items()},**controls}
    need(dict(counts)=={(k,c):n//2 for k,n in expected.items()
                        for c in ("CPU","RawFrameCPU")}, "per-core histogram")
    completed=sum(n for (k,c),n in counts.items() if k in rows)
    clt=sum(n*rows[k]["clt"] for (k,c),n in counts.items() if k in rows)
    need((completed,clt,sum(counts.values()))==(32768,163840,40960),"totals")
    def row(k,n):
        return dict(formId=k,completed=n,CPU=counts[k,"CPU"],RawFrameCPU=counts[k,"RawFrameCPU"])
    report=dict(id="CPU16-NOMINAL-STACKDATA4-NATIVE-20261213",status="PASS",
                firmwareRevision="afa7bdb4043e2b3341a329a5c1bcca48dba3304e",
                python=sys.version,inputs=inputs,runner=fingerprint(Path(__file__)),
                forms=4,priorForms=760,overlap=0,prospectiveCumulativeForms=764,
                instructionSteps=completed,nominalClt=clt,fixtureTotalSteps=sum(counts.values()),
                additionalControlSteps=sum(controls.values()),
                completedByForm=[dict(row(k,rows[k]["expected"]),nominalClt=rows[k]["expected"]*rows[k]["clt"]) for k in sorted(rows)],
                additionalControls=[row(k,n) for k,n in sorted(controls.items())],
                newUniqueSemanticCoverage=0,observedClt=None,physicalClt=None,
                scope="Bounded synthetic ordinary stack data; multi-register controls excluded from fixed-form and nominal aggregate.")
    target=ROOT/"report/stackdata4.json"
    need(not target.exists(),"refuse overwrite")
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print("STACKDATA4 PASS",completed,clt,"separate controls",sum(controls.values()))

if __name__=="__main__":
    main()

#!/usr/bin/env python3
"""Synthetic MAC fixed-form replay, RMAC controls and model stops accounted separately."""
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
    "core/cpu16_mac_regression.py":"cb45c8db095a7421b4d5621e2825cba21b058db6",
    "selection.json":"fe559b8880ff6119736345e507b297f603378e4a",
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
    need(set(rows)=={"7B"} and len(s["forms"])==1
         and len(prior)==len(s["baseline"])==766 and not prior.intersection(rows),"selection")
    controls=s["review"]["additionalFixtureControls"]
    policy=s["review"]["expectedPolicyStops"]
    need(controls=={"FB":2524} and policy=={"7B":6,"FB":6},"control domain")
    sys.path.insert(0,str(CORE))
    from cpu16sim import CPU,Halt
    from cpu16frames import RawFrameCPU
    import cpu16_mac_regression as fixture
    need(RawFrameCPU.step is CPU.step,"shared observer")
    for n in ("cpu16","cpu16sim","cpu16frames","cpu16_mac_regression"):
        need(Path(sys.modules[n].__file__).resolve().parent==CORE,"import "+n)
    counts,stops=Counter(),Counter()
    original=CPU.step
    def observe(c,pc):
        try: result=original(c,pc)
        except Halt:
            stops[c.ins.key.upper(),type(c).__name__]+=1
            raise
        k=c.ins.key.upper()
        need(k in rows or k in controls,"unexpected form")
        counts[k,type(c).__name__]+=1
        return result
    CPU.step=observe
    try: fixture.main()
    finally: CPU.step=original
    expected={**{k:r["expected"] for k,r in rows.items()},**controls}
    need(dict(counts)=={(k,c):n//2 for k,n in expected.items()
                        for c in ("CPU","RawFrameCPU")},"completed histogram")
    need(dict(stops)=={(k,c):n//2 for k,n in policy.items()
                       for c in ("CPU","RawFrameCPU")},"stop histogram")
    steps=sum(n for (k,c),n in counts.items() if k in rows)
    clt=sum(n*rows[k]["clt"] for (k,c),n in counts.items() if k in rows)
    need((steps,clt,sum(counts.values()),sum(stops.values()))==(6568,78816,9092,12),"totals")
    def row(k,n):
        return dict(formId=k,completed=n,CPU=counts[k,"CPU"],RawFrameCPU=counts[k,"RawFrameCPU"])
    report=dict(id="CPU16-NOMINAL-MAC1-NATIVE-20261213",status="PASS",
                firmwareRevision="afa7bdb4043e2b3341a329a5c1bcca48dba3304e",
                python=sys.version,inputs=inputs,runner=fingerprint(Path(__file__)),
                forms=1,priorForms=766,overlap=0,prospectiveCumulativeForms=767,
                instructionSteps=steps,nominalClt=clt,
                completedByForm=[dict(row("7B",steps),nominalClt=clt)],
                additionalControls=[row("FB",2524)],additionalControlSteps=2524,
                fixtureTotalSteps=sum(counts.values()),policyStopCount=sum(stops.values()),
                policyStops=[dict(formId=k,core=c,count=n) for (k,c),n in sorted(stops.items())],
                observedClt=None,physicalClt=None,newUniqueSemanticCoverage=0,
                scope="Synthetic MAC arithmetic and state; RMAC atomic model control excluded from fixed credit, undefined mask stops excluded; no hardware timing or interruptibility claim.")
    target=ROOT/"report/mac1.json"
    need(not target.exists(),"refuse overwrite")
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print("MAC1 PASS",steps,clt,"RMAC controls",2524,"policy stops",12,flush=True)

if __name__=="__main__": main()

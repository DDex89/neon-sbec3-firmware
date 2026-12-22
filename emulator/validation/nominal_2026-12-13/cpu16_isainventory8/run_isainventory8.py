#!/usr/bin/env python3
"""Offline ISA inventory: separate full-table dispatch smoke from word-mask cases."""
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
    "core/cpu16_isa_inventory.py":"cf340fb66a8422b0415cef8c0ebf67ab28eef65e",
    "selection.json":"0bae4c1f580adec32df6e44901850ef8da16d6c3",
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
    need(set(rows)=={"2708","2709","2718","2719","2728","2729","2738","2739"}
         and len(s["forms"])==8 and len(prior)==len(s["baseline"])==785
         and not prior.intersection(rows),"selection")
    table=json.loads((CORE/"cpu16_isa.json").read_bytes())
    need(len(table)==842 and prior.union(rows)<=set(table),"ISA domain")
    sys.path.insert(0,str(CORE))
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    import cpu16_isa_inventory as fixture
    need(RawFrameCPU.step is CPU.step,"shared observer")
    for n in ("cpu16","cpu16sim","cpu16frames","cpu16_isa_inventory"):
        need(Path(sys.modules[n].__file__).resolve().parent==CORE,"import "+n)
    counts=Counter()
    phase=None
    original=CPU.step
    dispatch=fixture.check_dispatch
    masks=fixture.check_word_bit_masks
    def observe(c,pc):
        result=original(c,pc)
        k=c.ins.key.upper()
        need(phase in ("dispatch","wordmask"),"unexpected execution phase")
        counts[phase,k,type(c).__name__]+=1
        return result
    def dispatch_phase(t):
        nonlocal phase
        need(phase is None and set(t)==set(table),"dispatch phase")
        phase="dispatch"
        try: return dispatch(t)
        finally: phase=None
    def mask_phase():
        nonlocal phase
        need(phase is None,"wordmask phase")
        phase="wordmask"
        try: return masks()
        finally: phase=None
    CPU.step=observe
    fixture.check_dispatch=dispatch_phase
    fixture.check_word_bit_masks=mask_phase
    try: fixture.main()
    finally:
        CPU.step=original
        fixture.check_dispatch=dispatch
        fixture.check_word_bit_masks=masks
    variants=("CPU","RawFrameCPU")
    expected={("dispatch",k,c):1 for k in table for c in variants}
    expected.update({("wordmask",k,c):r["expected"]//2 for k,r in rows.items() for c in variants})
    need(dict(counts)==expected,"phase/form/variant histogram")
    steps=sum(n for (p,k,c),n in counts.items() if p=="wordmask")
    clt=sum(n*rows[k]["clt"] for (p,k,c),n in counts.items() if p=="wordmask")
    smoke=sum(n for (p,k,c),n in counts.items() if p=="dispatch")
    smoke_selected=sum(n for (p,k,c),n in counts.items() if p=="dispatch" and k in rows)
    need((steps,clt,smoke,smoke_selected,sum(counts.values()))==(64,640,1684,16,1748),"totals")
    report=dict(id="CPU16-NOMINAL-ISAINVENTORY8-NATIVE-20261213",status="PASS",
                firmwareRevision="afa7bdb4043e2b3341a329a5c1bcca48dba3304e",
                python=sys.version,inputs=inputs,runner=fingerprint(Path(__file__)),
                forms=8,priorForms=785,overlap=0,prospectiveCumulativeForms=793,
                instructionSteps=steps,nominalClt=clt,
                completedByForm=[dict(formId=k,completed=r["expected"],
                    CPU=counts["wordmask",k,"CPU"],RawFrameCPU=counts["wordmask",k,"RawFrameCPU"],
                    nominalClt=r["expected"]*r["clt"]) for k,r in sorted(rows.items())],
                dispatchForms=len(table),dispatchSteps=smoke,dispatchSelectedSteps=smoke_selected,
                dispatchOtherSteps=smoke-smoke_selected,dispatchPerVariant={c:len(table) for c in variants},
                additionalControlSteps=smoke,fixtureTotalSteps=sum(counts.values()),
                decoderComparisons=5*len(table),observedClt=None,physicalClt=None,
                newUniqueSemanticCoverage=0,
                scope="Selected synthetic word-mask checks only; full-table dispatch smoke separately counted. No complete ISA semantic, observed timing or hardware claim.")
    target=ROOT/"report/isainventory8.json"
    need(not target.exists(),"refuse overwrite")
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print("ISAINVENTORY8 PASS",steps,clt,"dispatch smoke",smoke,flush=True)
if __name__=="__main__": main()

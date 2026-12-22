#!/usr/bin/env python3
"""Independent, offline audit of the admitted Group 07 CONSUMER10 archive.
Usage: python audit_consumer10.py ORIGINAL_CONSUMER10.zip ORIGINAL_MAPTPS07.zip
No emulator execution, no changes to either input archive.
"""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import zipfile

SOURCE = "c1c27611af370f5a1e6a0342215c2caac6e066d6"
ROM = "aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38"
RUNNER = "e99263a678ec92d7a9d15d2221a25f52e5df58e2b36059d05125ad6998f802b8"
ORIGINAL = "bfa7c5772ab2285fd8b60791b35dad395abceec5260d357c0ac9f10fdce8631c"
BASELINE = "690225c702e546a43fba32b29f916cc4b0c532a41f29530da8099d78f50d5b7e"
# Independent RAM-field map, derived from the recorded operand contract.
SITES = {
    0x16774: ("LDAA", 0x32b, "map_working"),
    0x167ac: ("LDAA", 0x32b, "map_working"),
    0x167d0: ("SUBA", 0x32b, "map_working"),
    0x167e2: ("LDAB", 0x31b, "tps_relative"),
    0x16830: ("CMPA", 0x31b, "tps_relative"),
    0x1684e: ("CMPA", 0x31b, "tps_relative"),
    0x168ae: ("LDAA", 0x31b, "tps_relative"),
    0x11c86: ("CMPA", 0x32f, "tps_working"),
    0x11c90: ("LDAA", 0x32f, "tps_working"),
    0x11c94: ("SUBA", 0x009, "tps_baseline"),
    0x11c9a: ("STAA", 0x31b, "tps_relative"),
    0x11c9e: ("LDAA", 0x32f, "tps_working"),
    0x7e66: ("LDAA", 0x329, "map_history"),
    0x7e6a: ("CMPA", 0x32b, "map_working"),
    0x7ea6: ("LDAA", 0x32d, "tps_history"),
    0x7eaa: ("CMPA", 0x32f, "tps_working"),
}
REQUIRED = {0x16774,0x168ae,0x11c90,0x11c94,0x11c9a,0x7e66,0x7e6a,0x7ea6,0x7eaa}

def require(ok, label):
    if not ok:
        raise ValueError(label)

def digest(b):
    return hashlib.sha256(b).hexdigest()

def archive(path, expected):
    data=Path(path).read_bytes()
    require(digest(data)==expected, "archive digest "+str(path))
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        require(z.testzip() is None, "CRC")
        require(len(z.namelist())==len(set(z.namelist())), "duplicate members")
        files={n:z.read(n) for n in z.namelist()}
    listed={}
    for line in files.pop("SHA256SUMS.txt").decode().splitlines():
        h,n=line.split(maxsplit=1)
        require(n not in listed, "duplicate manifest name")
        listed[n]=h
    require(set(files)==set(listed), "manifest completeness")
    for n,b in files.items():
        require(digest(b)==listed[n], "member digest "+n)
    return files

def audit_row(r):
    pc=r["pc"]
    mn,off,field=SITES[pc]
    require((r["mn"],r["offset"],r["address"])==(mn,off,0xf8000+off),"operand")
    require(len(r["accesses"])==1,"access count")
    a=r["accesses"][0];v=a["value"]
    before,after=r["before"],r["after"]
    ea,eb=r["before_a"],r["before_b"]
    require(0<=v<=255 and v==a["memory"],"access value")
    require(a["address"]==r["address"],"effective address")
    require(r["clock"]<=a["clock"]<=r["end_clock"],"access clock")
    require(0<=r["stage"]<=5,"stage")
    expected=before.copy()
    if mn=="STAA":
        require(a["kind"]=="write" and v==ea,"store")
        expected[field]=v
    else:
        require(a["kind"]=="read","read kind")
        value=before[field] >> 8 if field.endswith("_history") else before[field]
        require(v==value,"read snapshot")
        if mn=="LDAA": ea=v
        elif mn=="LDAB": eb=v
        elif mn=="SUBA": ea=(ea-v)&255
        elif mn=="CMPA": pass # CCR not recorded; no flag claim.
    require(after==expected,"snapshot after")
    require((r["after_a"],r["after_b"])==(ea,eb),"A/B semantics")
    require(r["match"] is True,"runner match flag")

def audit(new,old):
    f=archive(new,ORIGINAL); b=archive(old,BASELINE)
    s=json.loads(f["summary.json"])
    require(s["status"]=="NATIVE_CONSUMER10_SCOPED_PASS","native status")
    require(s["source_commit"]==SOURCE and s["rom_sha256"]==ROM and s["runner_sha256"]==digest(f["runner.py"])==RUNNER,"provenance")
    require(s["run_ok"] and s["nativeAttempted"] and s["newNativeExecutions"]==1 and not s["cam_errors"] and not s["division_overflows"],"execution")
    require(s["physical"]=="DEFERRED" and s["acquisition_identity"]=="UNKNOWN" and s["additive_global_coverage"]==0,"scope")
    prior=json.loads(b["summary.json"])
    for k in ("source_commit","rom_sha256","pins","schedule","boot_clock","events","filter_rows","coefficient_rows","comparable","noncomparable","matches"):
        require(s[k]==prior[k],"baseline summary "+k)
    same={n: f[n]==b[n] for n in ("trace.csv","maptps07_observations.json")}
    require(all(same.values()),"baseline byte equality")
    trace=list(csv.DictReader(io.StringIO(f["trace.csv"].decode())))
    require(Counter(r["event"] for r in trace)==s["events"],"trace events")
    obs=json.loads(f["consumer10_observations.json"])
    require(not obs["incomplete"],"incomplete")
    rows=obs["rows"]; counts=Counter(r["pc"] for r in rows)
    require(REQUIRED<=set(counts)<=set(SITES),"site coverage")
    require(len(rows)==s["consumer_rows"]==s["consumer_matches"] and s["consumer_incomplete"]==0,"summary count")
    require(all(a["end_clock"]<=b["clock"] for a,b in zip(rows,rows[1:])),"monotonic clock")
    require({hex(p):counts[p] for p in SITES}==s["consumer_sites"],"summary site counts")
    per={}
    for p,(mn,off,field) in SITES.items():
        rr=[r for r in rows if r["pc"]==p]
        for i,r in enumerate(rr):
            try: audit_row(r)
            except ValueError as e: raise ValueError(f"{hex(p)} row {i}: {e}") from e
        per[hex(p)]={"mn":mn,"offset":hex(off),"count":len(rr),"stages":dict(Counter(str(r["stage"]) for r in rr)),
                     "values":sorted({r["accesses"][0]["value"] for r in rr})}
    # Correlate the observed 5-instruction TPS publication sequence per occurrence.
    seq=[0x11c86,0x11c90,0x11c94,0x11c9a,0x11c9e]
    tps=[r for r in rows if r["pc"] in seq]
    require(len(tps)%len(seq)==0,"TPS sequence count")
    for i in range(0,len(tps),5):
        c,l,sub,store,prev=tps[i:i+5]
        require([r["pc"] for r in (c,l,sub,store,prev)]==seq,"TPS sequence order")
        require(l["after_a"]==sub["before_a"] and sub["after_a"]==store["before_a"],"TPS A propagation")
        require(store["after"]["tps_relative"]==(l["accesses"][0]["value"]-sub["accesses"][0]["value"])%256,"relative publication")
    # The comparison flags are not logged. Record unequal operands, not outcomes.
    diff={hex(p):sum(r["before_a"]!=r["accesses"][0]["value"] for r in rows if r["pc"]==p) for p in (0x7e6a,0x7eaa)}
    return dict(status="INDEPENDENT_CONSUMER10_AUDIT_PASS",archive_sha256=ORIGINAL,baseline_sha256=BASELINE,
                source_commit=SOURCE,rom_sha256=ROM,runner_sha256=RUNNER,
                member_hashes={n:digest(v) for n,v in f.items()},baseline_byte_equal=same,
                trace_rows=len(trace),selected_observations=len(rows),read_count=sum(r["mn"]!="STAA" for r in rows),
                write_count=counts[0x11c9a],observed_sites=len(counts),total_selected_sites=len(SITES),
                required_sites_observed=len(REQUIRED),zero_sites=[hex(p) for p in SITES if not counts[p]],
                tps_publication_sequences=len(tps)//5,filter_compare_unequal_operands=diff,sites=per,
                flags_verified=False,physical="DEFERRED",acquisition_identity="UNKNOWN",new_native_executions_by_audit=0,
                additive_global_coverage=0)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("consumer10");p.add_argument("maptps07");a=p.parse_args()
    print(json.dumps(audit(a.consumer10,a.maptps07),indent=2))

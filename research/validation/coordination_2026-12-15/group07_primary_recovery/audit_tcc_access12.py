#!/usr/bin/env python3
"""Independent archive-only check; does not run archived scripts."""
import argparse,zipfile,io,json,hashlib,csv
from pathlib import Path
from collections import Counter
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError(msg)
def read(path):
    b=Path(path).read_bytes()
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        need(z.testzip() is None and len(z.namelist())==len(set(z.namelist())),'CRC/duplicate')
        fs={n:z.read(n) for n in z.namelist()}
    manifest={}
    for l in fs.pop('SHA256SUMS.txt').decode().splitlines():
        h,n=l.split(maxsplit=1);need(n not in manifest,'duplicate manifest');manifest[n]=h
    need(set(manifest)==set(fs) and all(sha(fs[n])==v for n,v in manifest.items()),'member hashes')
    return sha(b),fs,manifest
OFF={0x16774:0x32b,0x167ac:0x32b,0x167d0:0x32b,0x167e2:0x31b,0x16830:0x31b,0x1684e:0x31b,0x168ae:0x31b}
# Static branch targets decoded from exact ROM; target and fall-through.
GATES={0x1675c:(0x168a6,0x16762),0x16772:(0x1677c,0x16774),0x1677c:(0x167bc,0x16782),
0x1678a:(0x167bc,0x1678c),0x1678c:(0x167bc,0x16792),0x16792:(0x167a2,0x16798),0x167a0:(0x167bc,0x167a2),
0x167aa:(0x167cc,0x167ac),0x167b4:(0x167cc,0x167b6),0x167ba:(0x16804,0x167bc),0x167d4:(0x16804,0x167d6),
0x167d6:(0x167f0,0x167dc),0x167dc:(0x167fa,0x167e2),0x167ea:(0x167f6,0x167ec),0x16800:(0x167bc,0x16802),
0x1680c:(0x1681a,0x1680e),0x16810:(0x1681a,0x16812),0x1681e:(0x16828,0x16824),0x16834:(0x167bc,0x16838),
0x16852:(0x167bc,0x16856),0x1685c:(0x16890,0x1685e),0x1685e:(0x16868,0x16864),0x16868:(0x16872,0x1686e),
0x16872:(0x167bc,0x16878),0x16878:(0x167bc,0x1687e),0x1687e:(0x167bc,0x16884),0x16884:(0x167bc,0x1688a),
0x1689c:(0x168a2,0x1689e),0x168a8:(0x16a3e,0x168ae)}
def audit(path,prior):
    h,f,m=read(path);p0,p,pm=read(prior)
    need(p0=='87829338fbfb564d04f7b11acc2eda795b75d63aa05ab82f59d9222b1a0680fd','prior archive')
    x=json.loads(f['summary.json']);old=json.loads(p['summary.json'])
    need(x['status']=='NATIVE_TCC_ACCESS12_SCOPED_PASS' and x['run_ok'] and not x['cam_errors'] and not x['division_overflows'] and x['newNativeExecutions']==1,'run result')
    need(x['runner_sha256']==m['runner.py'],'runner pin')
    for k in ('source_commit','rom_sha256','pins','boot_clock','run_ok','events','counts','vector43_returns','blend_summary','downward_ratio_stores'):
        need(x[k]==old[k],'prior summary '+k)
    same={}
    for n in ('trace.csv','tcc_ratio08_observations.json'):
        same[n]={'byte_equal':f[n]==p[n],'newline_normalized_equal':f[n].replace(b'\r\n',b'\n')==p[n].replace(b'\r\n',b'\n')}
        need(same[n]['newline_normalized_equal'],'prior export '+n)
    o=json.loads(f['tcc_access12.json']);rows=o['rows'];calls=o['calls']
    need(o['pending'] is None and o['open_call'] is None,'incomplete')
    need(all(a['end_clock']<=b['clock'] for a,b in zip(rows,rows[1:])),'row chronology')
    counts=Counter();branches=Counter();stages={};compare=[];gates=0
    for r in rows:
        pc=r['pc'];nxt=r['next_pc']
        if pc in GATES:
            need(nxt in GATES[pc],'gate target');branches[(hex(pc),hex(nxt))]+=1;gates+=1
        else:
            need(pc in OFF,'site identity')
            off=OFF[pc];need(len(r['accesses'])==1,'read count')
            a=r['accesses'][0];v=a['value'];need(a['address']==0xf8000+off and v==r['before'][hex(off)],'read value/addr')
            need(r['before']==r['after'],'selected read changed RAM')
            aa,bb=r['a'],r['b']
            if pc in (0x16774,0x167ac,0x168ae):aa=v
            elif pc==0x167e2:bb=v
            elif pc==0x167d0:aa=(aa-v)&255
            else:compare.append([pc,r['a'],v])
            need((r['after_a'],r['after_b'])==(aa,bb),'register result')
            if pc in (0x167d0,0x16830,0x1684e):
                need(bool(r['after_ccr']&0x100)==(r['a']<v) and bool(r['after_ccr']&0x400)==(r['a']==v),'C/Z comparison')
            counts[pc]+=1;stages.setdefault(hex(pc),Counter())[str(r['stage'])]+=1
    trace=list(csv.DictReader(io.StringIO(f['trace.csv'].decode())))
    cin=[r for r in trace if r['event']=='CONTROL_IN'];cout=[r for r in trace if r['event']=='CONTROL_OUT']
    need(len(cin)==len(cout)==len(calls),'control counts')
    for a,b,c in zip(cin,cout,calls):
        need(c['pcs'][0]==0x1675c and c['pcs'][-1]==0x168a6,'control call PCs')
        need(int(a['clock'])==c['clock'] and int(b['clock'])==c['end_clock'],'paired control clocks')
        need(int(a['command'])==c['before']['0x47e'] and int(b['command'])==c['after']['0x47e'],'command crosswalk')
        need(all([p,n] in c['gates'] for p,n in zip(c['pcs'],c['pcs'][1:]) if p in GATES),'actual successor consistency')
    return dict(status='INDEPENDENT_TCC_ACCESS12_PASS',archive_sha256=h,prior=p0,member_hashes=m,baseline=same,
       reads=sum(counts.values()),site_counts={hex(p):counts[p] for p in OFF},stages=stages,
       branches={a+'->'+b:n for (a,b),n in sorted(branches.items())},branch_records=gates,control_calls=len(calls),
       command_transitions=dict(Counter(str(c['before']['0x47e'])+'->'+str(c['after']['0x47e']) for c in calls)),
       newly_reached=[hex(p) for p in OFF if p not in (0x16774,0x168ae) and counts[p]],zero=[hex(p) for p in OFF if not counts[p]],
       physical='DEFERRED',additive_global_coverage=0)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('new');a.add_argument('prior');p=a.parse_args();print(json.dumps(audit(p.new,p.prior),indent=2))

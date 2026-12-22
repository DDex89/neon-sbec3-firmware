#!/usr/bin/env python3
"""Independent archive audit for exact 05269854 digital fuel-processing evidence."""
import sys, hashlib, zipfile, json
from collections import Counter
from pathlib import Path
def check(c,m):
    if not c: raise ValueError(m)
def sha(x):return hashlib.sha256(x).hexdigest()
def audit(path):
    archive_bytes=Path(path).read_bytes()
    with zipfile.ZipFile(path) as z:
        check(z.testzip() is None and len(set(z.namelist()))==len(z.namelist()),'CRC/duplicate')
        fs={n:z.read(n) for n in z.namelist()}
    lines=fs.pop('SHA256SUMS.txt').decode().splitlines()
    manifest=dict((n,h) for h,n in (l.split(maxsplit=1) for l in lines))
    check(len(manifest)==len(lines) and set(manifest)==set(fs) and all(sha(fs[n])==h for n,h in manifest.items()),'hashes')
    s=json.loads(fs['summary.json']); o=json.loads(fs['observations.json'])
    check(s==o['result'] and s['runner_sha256']==manifest['runner.py'],'result identity')
    check(s['status']=='NATIVE_FUELSENDER15_SCOPED_PASS' and s['rom_sha256']=='aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38','status/ROM')
    check(o['trace']==o['reference'] and len(o['trace']['passes'])==40,'trace identity')
    codes=s['digital_codes'];check(len(codes)==1 and codes[0] in (16,128,240,0,255),'single code')
    code=codes[0]
    for i,p in enumerate(o['trace']['passes']):
        check(p['index']==i and p['requested']==code and not p['cam_errors'] and not p['div_overflows'],'boundary')
    producers=[w for w in o['watched'] if w['address']==0xf8328]
    check(producers==s['raw_producers'],'producer crosswalk')
    check(len(producers)==5 and [x['pass_index'] for x in producers]==list(range(4,40,8)),'natural cadence')
    check(all(x['value']==x['memory']==code for x in producers),'producer value')
    last=None; reads=Counter(); calls=[]
    allrows=o['selected_events']
    queries=[r for r in allrows if r['pc']==0x10fdc and r['mux']==7]
    writes=[r for r in allrows if r['pc']==0x10fe0 and r['mux']==7]
    check(len(queries)==len(writes)==len(producers),'producer read/write count')
    for q,w,p in zip(queries,writes,producers):
        check(q['pass_index']==w['pass_index']==p['pass_index'] and q['clock']<=w['clock']<=p['clock'],'producer pair')
        check(q['queries']==[[2,7,code]] and q['accesses']==[['r',0xff715,code]] and q['after_b']==code,'channel 2 selector 7')
        check(w['accesses']==[['w',0xf8328,code]],'actual dynamic store')

    for r in allrows:
        if r['pc'] in (0x11000,0x1100c,0x11048,0x11054,0x14b90):
            last=max((p for p in producers if p['clock']<=r['clock']),key=lambda p:p['clock'])
            check(r['accesses']==[['r',0xf8328,last['value']]] and r['raw']==last['value'],'read provenance')
            reads[hex(r['pc'])]+=1
    for t in s['transitions']:
        rs={r['pc']:r for r in allrows if r['pass_index']==t['pass_index']}
        v=t['raw']; a=rs[0x11014]['a']; b=rs[0x1105c]['a']
        # Independently inspect known stock table segment (204,17) -> (227,0).
        for call,ret,table in ((0x10ff8,0x10ffc,0x3d4d),(0x11040,0x11044,0x3d41)):
            x=rs[call]['a']; check(x==224 and rs[call]['ix']==table,'table input / address')
            expected_correction=17-(17*(x-204)//23)
            check(rs[ret]['a']==rs[ret]['b']==expected_correction,'stock compensation interpolation')

        # Recalculate saturation from actual signed correction lookup result at BPL.
        for src,correct in ((0x10ffc,a),(0x11044,b)):
            k=rs[src]['b']; k=k-256 if k>=128 else k
            check(correct==min(255,max(0,v+k)),'signed correction/saturation')
        old=rs[0x11028]['b']; k=rs[0x1102e]['a']; diff=a-old
        expected=old+(1 if diff>=0 else -1)*((abs(diff)*k+255)//256)
        check([a,b,old,expected,k]==[t[x] for x in ('first_corrected','second_corrected','old_filtered','filtered','coef')],'reference transition')
        for pc,addr,val in [(0x1101c,0xf846c,a),(0x11034,0xf824b,expected),(0x11064,0xf846b,b)]:
            check(rs[pc]['accesses']==[['w',addr,val]],'publication')
        calls.append([t['pass_index'],v,a,b,old,expected])
    check(set(t[1] for t in calls)==set(codes),'input domain')
    return dict(status='INDEPENDENT_FUELSENDER15_PASS',archive_sha256=sha(archive_bytes),member_hashes=manifest,raw_producers=len(producers),actual_reads=dict(reads),transitions=calls,trace_boundary_equal=40,physical='DEFERRED',additive_global_coverage=0)
if __name__=='__main__':print(json.dumps(audit(sys.argv[1]),indent=2))

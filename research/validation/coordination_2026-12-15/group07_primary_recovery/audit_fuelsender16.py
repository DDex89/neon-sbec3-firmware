#!/usr/bin/env python3
"""Read-only, independent raw provenance, signed interpolation and persistent filter oracle."""
import hashlib,json,sys,zipfile
from pathlib import Path
from collections import Counter
def check(c,m):
    if not c: raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def signed(v):return v-256 if v>=128 else v
def interp(x):
    points=[(180,47),(204,17),(227,0),(236,-7)]
    if x<=points[0][0]:return points[0][1]
    if x>=points[-1][0]:return points[-1][1]
    for (a,ya),(b,yb) in zip(points,points[1:]):
        if a<=x<=b:return ya+(1 if yb>=ya else -1)*(abs(yb-ya)*(x-a)//(b-a))
    raise ValueError('range')
def audit(path):
    with zipfile.ZipFile(path) as z:
        check(z.testzip() is None and len(set(z.namelist()))==len(z.namelist()),'CRC/duplicates')
        fs={n:z.read(n) for n in z.namelist()}
    lines=fs.pop('SHA256SUMS.txt').decode().splitlines()
    manifest=dict((n,h) for h,n in (l.split(maxsplit=1) for l in lines))
    check(len(lines)==len(manifest) and set(fs)==set(manifest) and all(sha(fs[n])==h for n,h in manifest.items()),'member hashes')
    s=json.loads(fs['summary.json']);o=json.loads(fs['observations.json'])
    check(s==o['result'] and s['runner_sha256']==manifest['runner.py'],'summary/runner pin')
    check(s['rom_sha256']=='aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38' and s['source_pin']=='c1c27611af370f5a1e6a0342215c2caac6e066d6','exact ROM/source')
    check(s['status']=='NATIVE_FUELSENDER16_SCOPED_PASS' and o['trace']==o['reference'],'native state equality')
    stages=[[0,240,180],[64,0,236],[128,128,227],[192,100,232]]
    check(s['stages']==stages and len(o['trace']['passes'])==256,'stage design')
    for i,p in enumerate(o['trace']['passes']):
        check(p['index']==i and [p['requested'],p['battery_requested']]==stages[i//64][1:] and not p['cam_errors'] and not p['div_overflows'],'boundary')
    rows=o['selected_events'];w=o['watched']
    pubs={addr:[r for r in w if r['address']==addr] for addr in [0xf8328,0xf8337,0xf8317,0xf824b]}
    for addr,key in [(0xf8328,'raw_producers'),(0xf8337,'battery_producers'),(0xf8317,'battery_work')]:
        check(pubs[addr]==s[key],'summary producer crosswalk '+key)
    check(len(pubs[0xf8328])==32 and [r['pass_index'] for r in pubs[0xf8328]]==list(range(4,256,8)),'mux cadence')
    main_battery=[r for r in pubs[0xf8337] if r['pc']==0x10f58]
    irq_battery=[r for r in pubs[0xf8337] if r['pc']==0x5588]
    check(len(main_battery)==256 and [r['pass_index'] for r in main_battery]==list(range(256)),'main battery ADC cadence')
    check(len(main_battery)+len(irq_battery)==len(pubs[0xf8337]) and irq_battery,'battery writer classification')
    check(all(r['value']==stages[r['pass_index']//64][2] for r in pubs[0xf8337]),'battery writers follow requested code')
    check(all(r['memory']==r['value'] for r in w),'watched memory readback')
    def producer_pair(read_pc,store_pc,addr,query,stage_col,sel):
        publications=[p for p in pubs[addr] if p['pc']==store_pc]
        reads=[r for r in rows if r['pc']==read_pc and r['mux']==sel]
        stores=[r for r in rows if r['pc']==store_pc and r['mux']==sel]
        check(len(reads)==len(stores)==len(publications),'producer cardinality')
        for r,t,p in zip(reads,stores,publications):
            v=stages[p['pass_index']//64][stage_col]
            check(r['pass_index']==t['pass_index']==p['pass_index'] and r['clock']<=t['clock']<=p['clock'],'producer chronology')
            check(r['queries']==[[query,sel,v]] and r['after_b']==v and r['accesses']==[['r',0xff711+query*2,v]],'ADC query/read')
            check(t['accesses']==[['w',addr,v]] and p['value']==v,'dynamic publication')
    producer_pair(0x10fdc,0x10fe0,0xf8328,2,1,7)
    producer_pair(0x10f54,0x10f58,0xf8337,3,2,0)
    def last(addr,clock):return max((p for p in pubs[addr] if p['clock']<=clock),key=lambda p:p['clock'])
    # Battery processing observed (do not extrapolate to all gain/EEPROM states).
    work_rows=[r for r in rows if r['pc']==0x121b2]
    check(len(work_rows)==len(pubs[0xf8317])==64 and [r['pass_index'] for r in work_rows]==list(range(1,256,4)),'battery work natural cadence')
    for r,p in zip(work_rows,pubs[0xf8317]):
        check(r['pass_index']==p['pass_index'] and r['a']==p['value'] and r['accesses']==[['w',0xf8317,p['value']]],'work publication')
        check(p['value']==last(0xf8337,r['clock'])['value'],'observed battery work follows current raw')
    reads=Counter()
    for r in rows:
        if r['pc'] in (0x11000,0x1100c,0x11048,0x11054,0x14b90):
            p=last(0xf8328,r['clock'])
            check(r['accesses']==[['r',0xf8328,p['value']]] and r['raw']==p['value'],'fuel raw lifetime')
            reads[hex(r['pc'])]+=1
    calls=[];prev=o['trace']['initial']['filtered']
    check([t['pass_index'] for t in s['transitions']]==[31,95,159,223],'natural fuel call cadence')
    check(len(pubs[0xf824b])==len(s['transitions']),'filter publication count')
    for t in s['transitions']:
        i=t['pass_index'];rs={r['pc']:r for r in rows if r['pass_index']==i}
        raw=t['raw'];xt=rs[0x10ff8]['a'];corr=interp(xt);target=min(255,max(0,raw+corr))
        for load,call,ret,tab in [(0x10ff0,0x10ff8,0x10ffc,0x3d4d),(0x11038,0x11040,0x11044,0x3d41)]:
            p=last(0xf8317,rs[load]['clock'])
            check(rs[load]['accesses']==[['r',0xf8317,p['value']]] and rs[load]['after_a']==xt==p['value'],'battery work provenance')
            check(rs[call]['a']==xt and rs[call]['ix']==tab,'table input/identity')
            check(signed(rs[ret]['a'])==signed(rs[ret]['b'])==corr,'signed interpolation')
        check(rs[0x11014]['a']==rs[0x1105c]['a']==target,'signed saturation')
        old=rs[0x11028]['b'];coef=rs[0x1102e]['a'];delta=target-old
        check(old==prev and coef==32,'persistent state/stock coefficient')
        expected=old+(1 if delta>=0 else -1)*((abs(delta)*coef+255)//256)
        for pc,addr,val in [(0x1101c,0xf846c,target),(0x11034,0xf824b,expected),(0x11064,0xf846b,target)]:
            check(rs[pc]['accesses']==[['w',addr,val]],'actual publication')
        check([raw,xt,corr,target,target,old,expected,coef]==[t[k] for k in ('raw','battery_work','signed_correction','first_corrected','second_corrected','old_filtered','filtered','coef')],'result crosswalk')
        check(raw==stages[i//64][1] and xt==stages[i//64][2],'consumer stage')
        calls.append([i,raw,xt,corr,target,old,expected]);prev=expected
    check(calls==[[31,240,180,47,255,0,32],[95,0,236,-7,0,32,28],[159,128,227,0,128,28,41],[223,100,232,-3,97,41,48]],'known test vector')
    return dict(status='INDEPENDENT_FUELSENDER16_PASS',archive_sha256=sha(Path(path).read_bytes()),member_hashes=manifest,paired_boundaries=256,raw_producers=len(pubs[0xf8328]),battery_raw_producers=len(pubs[0xf8337]),battery_main_adc_producers=len(main_battery),battery_irq_writes=len(irq_battery),battery_work_producers=len(pubs[0xf8317]),actual_fuel_reads=dict(reads),transitions=calls,physical='DEFERRED',additive_global_coverage=0)
if __name__=='__main__':print(json.dumps(audit(sys.argv[1]),indent=2))

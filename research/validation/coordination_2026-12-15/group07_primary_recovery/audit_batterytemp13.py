#!/usr/bin/env python3
"""Independent read-only BATTERYTEMP13 artifact review."""
import argparse,hashlib,json,zipfile
from pathlib import Path
from collections import Counter
def req(v,msg):
    if not v:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def interp(points,x):
    if x<=points[0][0]:return points[0][1]
    if x>=points[-1][0]:return points[-1][1]
    for (a,b),(c,d) in zip(points,points[1:]):
        if a<=x<=c:
            sign=1 if d>=b else -1
            return b+sign*(abs(d-b)*(x-a)//(c-a))
    raise ValueError('table')
def audit(path):
    raw=Path(path).read_bytes()
    with zipfile.ZipFile(path) as z:
        req(z.testzip() is None and len(z.namelist())==len(set(z.namelist())),'CRC')
        f={n:z.read(n) for n in z.namelist()}
    m={}
    for l in f.pop('SHA256SUMS.txt').decode().splitlines():
        h,n=l.split(maxsplit=1);req(n not in m,'duplicate');m[n]=h
    req(set(f)==set(m) and all(sha(f[n])==v for n,v in m.items()),'manifest')
    s=json.loads(f['summary.json']);d=json.loads(f['observations.json'])
    req(s==d['result'] and s['runner_sha256']==m['runner.py'] and s['status']=='NATIVE_BATTERYTEMP13_SCOPED_PASS','summary')
    req(s['rom_sha256']=='aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38','ROM')
    req(d['trace']==d['reference'] and len(d['trace']['passes'])==40,'boundary equality')
    passes=d['trace']['passes'];events=d['selected_events'];w=d['watched']
    req(len(events)==96 and len(w)==15,'counts')
    req(all(wr['value']==wr['memory'] for wr in w),'actual write value')
    req(all(a['clock']<=b['clock'] for a,b in zip(events,events[1:])),'ordering')
    codes=[16,128,240,0,255]
    cases=[]
    for i,code in enumerate(codes):
        lo=i*8;hi=lo+8;rows=[r for r in events if lo<=r['pass_index']<hi];writes=[r for r in w if lo<=r['pass_index']<hi]
        req(all(p['requested']==code for p in passes[lo:hi]),'requested stage')
        need=lambda pc:[r for r in rows if r['pc']==pc]
        reads=[r for r in need(0x10fd0) if r['mux']==4];req(len(reads)==1 and reads[0]['queries']==[[1,4,code]] and reads[0]['after_b']==code,'mux query')
        addr={0xf8316,0xf8315,0xf8415};req({r['address'] for r in writes}==addr and len(writes)==3,'three watched publications')
        by={r['address']:r for r in writes}
        req(by[0xf8316]['value']==code and by[0xf8316]['pc']==0x10fd4 and by[0xf8316]['pass_index']==lo,'raw publish')
        rawread=need(0x11fde);req(len(rawread)==1 and rawread[0]['accesses']==[['r',0xf8316,code]],'raw consumer')
        tab=need(0x12024);sub=need(0x12028)
        proc=by[0xf8315]['value'];old=rawread[0]['processed']
        if 5<=code<=250:
            req(len(tab)==len(sub)==1 and not need(0x1203a),'normal branch')
            t=tab[0];v=interp(s['table_points'][hex(t['ix'])],code)
            req(sub[0]['a']==sub[0]['b']==v,'table result')
            expected=(v-1)&255 if v<old else ((v+1)&255 if v-old>=3 else old)
            req(proc==expected,'processed result')
            route='normal';target=v
        else:
            req(not tab and len(need(0x1203a))==len(need(0x12044))==1 and not need(0x1204a),'observed diagnostic path')
            req(proc==code,'published invalid raw code');route='diagnostic_calls_no_default';target=None
        r=need(0x12174);q=need(0x12178)
        req(len(r)==len(q)==1 and r[0]['a']==proc,'correction input')
        v=interp(s['table_points']['0x4064'],proc)
        req(q[0]['a']==v and by[0xf8415]['value']==max(216,v),'correction result')
        req(passes[hi-1]['raw']==code and passes[hi-1]['processed']==proc and passes[hi-1]['correction']==max(216,v),'end stage')
        cases.append(dict(input=code,raw_publication_pass=lo,processing_pass=rawread[0]['pass_index'],route=route,lookup=target,processed=proc,correction=max(216,v)))
    return dict(status='INDEPENDENT_BATTERYTEMP13_PASS',archive_sha256=sha(raw),member_hashes=m,boundary_equal=40,cases=cases,
      actual_mux_publications=5,normal_table_checks=3,correction_checks=5,diagnostic_call_sites=4,default_path_visits=0,
      physical='DEFERRED',semantic_role='battery-temperature processing candidate, not physical pin or calibration',additive_global_coverage=0)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive');a=p.parse_args();print(json.dumps(audit(a.archive),indent=2))

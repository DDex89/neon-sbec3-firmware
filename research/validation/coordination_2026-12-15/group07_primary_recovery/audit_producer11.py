#!/usr/bin/env python3
"""Read-only independent producer11 evidence audit; no archived code is executed."""
import argparse
from collections import Counter
import hashlib, io, json, zipfile
from pathlib import Path

def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
    if not v:raise ValueError(m)
def read(path):
    data=Path(path).read_bytes()
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        need(z.testzip() is None,'CRC')
        need(len(set(z.namelist()))==len(z.namelist()),'duplicate file')
        f={n:z.read(n) for n in z.namelist()}
    m={}
    for line in f.pop('SHA256SUMS.txt').decode().splitlines():
        h,n=line.split(maxsplit=1);need(n not in m,'duplicate digest');m[n]=h
    need(set(m)==set(f),'manifest coverage')
    need(all(sha(f[n])==h for n,h in m.items()),'member SHA')
    return sha(data),f,m

def compare(path,prior):
    h,f,m=read(path);ph,p,pm=read(prior)
    need(ph=='bfa7c5772ab2285fd8b60791b35dad395abceec5260d357c0ac9f10fdce8631c','prior identity')
    x=json.loads(f['summary.json']);y=json.loads(p['summary.json'])
    need(x['runner_sha256']==m['runner.py'],'runner hash')
    need(x['status']=='NATIVE_PRODUCER11_SCOPED_PASS' and x['run_ok'] and x['newNativeExecutions']==1 and not x['cam_errors'] and not x['division_overflows'],'native status')
    for k in ('source_commit','rom_sha256','pins','boot_clock','events','schedule','filter_rows','coefficient_rows','consumer_rows','consumer_sites'):
        need(x[k]==y[k],'prior summary '+k)
    baseline={}
    for n in ('trace.csv','maptps07_observations.json','consumer10_observations.json'):
        a,b=f[n],p[n]
        same=a==b;normalized=a.replace(b'\r\n',b'\n')==b.replace(b'\r\n',b'\n')
        need(same or normalized,'baseline mismatch '+n)
        baseline[n]={'byte_equal':same,'newline_normalized_equal':normalized}
    ob=json.loads(f['producer11_observations.json']);rows=ob['rows'];w=ob['write_census']
    need(not ob['incomplete'],'incomplete selected record')
    need(all(a['end_clock']<=b['clock'] for a,b in zip(rows,rows[1:])),'monotonic records')
    counts=Counter(r['pc'] for r in rows)
    need(len(rows)==x['selected_rows'],'selected count')
    readpcs={0x4946:(0,0xff711,'a'),0x10f74:(6,0xff71d,'b'),0x12412:(0,0xff711,'a')}
    for r in (r for r in rows if r['pc'] in readpcs):
        ch,addr,reg=readpcs[r['pc']]
        need(len(r['accesses'])==len(r['queries'])==1,'result access cardinality')
        a=r['accesses'][0];q=r['queries'][0]
        need((a['kind'],a['address'],q['channel'])==('read',addr,ch),'result access')
        need(a['value']==q['value']==q['requested']==r['after_'+reg],'fixture code propagation')
        need(q['acquisition_id'] is None and q['completion_clock'] is None,'unknown conversion')
    # Independently track last observed raw producer writes and publication values at each site.
    # Use write census for chronology; read snapshots must match the last write where available.
    watched={'0x31a':0xf831a,'0x32f':0xf832f,'0x32b':0xf832b,'0x33e':0xf833e,'0x33f':0xf833f}
    need(all(a['clock']<=b['clock'] for a,b in zip(w,w[1:])),'write chronology')
    need(all(r['value']==r['memory'] and r['address'] in watched.values() for r in w),'write census memory')
    last={};j=0;matched=0
    for r in rows:
        while j<len(w) and w[j]['clock']<r['clock']:
            a=w[j];last[a['address']]=a['value'];j+=1
        for k,addr in watched.items():
            if addr in last:
                need(r['before'][k]==last[addr],f'last write at {hex(r["pc"])} {k}')
                matched+=1
    # Native input/output relation for each MAP read, without integer units or guessed converter timing.
    map_rows=[r for r in rows if r['pc'] in (0x12412,0x12446,0x1244c,0x12454,0x12458,0x1245e,0x12460,0x1246a)]
    episodes=[];active=None
    for r in map_rows:
        pc=r['pc']
        if pc==0x12412:
            need(active is None,'MAP overlap');active={}
        need(active is not None and pc not in active,'MAP order/duplicate')
        active[pc]=r
        if pc==0x1246a:episodes.append(active);active=None
    need(active is None,'MAP incomplete')
    values=Counter();normal=limp=optional=0
    for ep in episodes:
        inp=ep[0x12412]['accesses'][0]['value'];scaled=ep[0x12458]['a'];pub=ep[0x1246a]['accesses'][0]['value']
        x0=ep[0x12454]['a'];need(scaled==min(255,(244*x0+5596)//256),'scale oracle')
        if 0x12446 in ep:limp+=1
        else:
            raw=ep[0x1244c]['accesses'][0]['value']
            need(x0==(inp+raw)//2,'first average');normal+=1
        if 0x1245e in ep:
            optional+=1;need(pub==(scaled+ep[0x12460]['accesses'][0]['value'])//2,'second average')
        else:need(pub==scaled,'publication')
        values[(inp,pub)]+=1
    tps=Counter((r['before']['0x31a'],r['accesses'][0]['value']) for r in rows if r['pc']==0x11adc)
    return dict(status='INDEPENDENT_PRODUCER11_PASS',archive_sha256=h,prior_sha256=ph,member_sha256=m,
                baseline=baseline,selected_rows=len(rows),adc_result_rows=sum(counts[k] for k in readpcs),
                observed_write_rows=len(w),last_write_snapshot_checks=matched,site_counts={hex(k):v for k,v in sorted(counts.items())},
                map_episodes=len(episodes),normal=normal,limp=limp,optional=optional,
                map_input_to_published=[dict(input=k[0],published=k[1],count=v) for k,v in sorted(values.items())],
                tps_raw_to_working=[dict(raw=k[0],working=k[1],count=v) for k,v in sorted(tps.items())],
                acquisition_identity='UNKNOWN',physical='DEFERRED',new_native_by_audit=0,additive_global_coverage=0)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('producer11');ap.add_argument('consumer10');a=ap.parse_args()
    print(json.dumps(compare(a.producer11,a.consumer10),indent=2))

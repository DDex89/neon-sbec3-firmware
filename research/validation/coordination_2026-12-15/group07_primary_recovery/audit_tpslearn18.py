#!/usr/bin/env python3
"""Archive-only independent TPSLEARN18 audit; does not execute runner."""
import argparse, hashlib, json, zipfile
from collections import Counter
from pathlib import Path
def req(c,m):
    if not c:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def audit(path):
    data=Path(path).read_bytes()
    with zipfile.ZipFile(path) as z:
        req(z.testzip() is None and len(set(z.namelist()))==len(z.namelist()),'CRC/duplicate')
        files={n:z.read(n) for n in z.namelist()}
    manifest=dict((n,h) for h,n in [r.split(maxsplit=1) for r in files.pop('SHA256SUMS.txt').decode().splitlines()])
    req(set(manifest)==set(files) and all(sha(files[n])==h for n,h in manifest.items()),'manifest')
    s=json.loads(files['summary.json']);o=json.loads(files['observations.json'])
    req(o['summary']==s and s['runner_sha256']==manifest['runner.py'],'summary/runner')
    req(s['rom_sha256']=='aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38' and s['source_pin']=='c1c27611af370f5a1e6a0342215c2caac6e066d6','identity')
    w=o['writes'];rel=o['relative'];g=o['gates']
    req(all(r['address']==0xf8009 and r['value']==r['after']['baseline'] for r in w),'baseline store')
    req(all(r['address']==0xf831b and r['value']==r['after']['relative'] for r in rel),'relative store')
    req(all(a['after']['baseline']==b['before']['baseline'] and a['after']['clock']<=b['before']['clock'] for a,b in zip(w,w[1:])),'baseline continuity')
    selected=[r for r in rel if r['active'] and r['pc']==0x11c9a]
    req(all(r['value']==max(0,r['before']['working']-r['before']['baseline']) for r in selected),'relative arithmetic')
    learn=[]
    for r in w:
        if not r['active'] or r['before']['baseline']==r['value']:continue
        pc=r['pc'];a=r['before'];old=a['baseline'];new=r['value']
        if pc==0x11c7c:
            req(not a['state']&8 and a['switch']&1 and a['rpm_hi']>=48 and a['map']<93 and new==min(old+1,61),'qualified increment')
        elif pc==0x11b38:
            req(not a['state']&128 and a['delay']==0 and a['running']&128 and a['counter'] and a['working']<old and a['timer']==1 and new==((old or 61)-1)&255,'downward learning')
        elif pc==0x11b72:
            req(not a['state']&0x90 and old+1<a['working'] and new==(old+1)&255,'opening increment')
        elif pc==0x11ac0:
            req(new==64,'fault substitution')
            continue
        else:continue
        learn.append(dict(pc=hex(pc),clock=a['clock'],stage=r['stage'],old=old,new=new,raw=a['raw'],working=a['working'],state=a['state'],map=a['map'],rpm_hi=a['rpm_hi'],switch=a['switch']))
    for r in o['switch_reads']:
        req(r['pc']==0x12270 and r['returned']==((r['before']&254)|s['stage_schedule'][r['stage']][2]),'external MMIO input')
    req(len(o['main'])==s['passes'] and len(o['switch_reads'])==s['switch_reads'],'count')
    status=s['status']
    if status=='NATIVE_TPSLEARN18_SCOPED_PASS':
        req(o['error'] is None and not s['division_overflows'] and not s['cam_errors'] and len(learn)>0,'qualified result')
        req(len(o['changes'])==len(s['stage_schedule'])-1,'stage completion')
    elif status=='NATIVE_TPSLEARN18_NO_LEARNING':
        req(o['error'] is None and not learn,'no-learning classification')
    else:req(o['error'] is not None,'failed prefix classification')
    incident=None
    if o.get('division'):
        d=o['division'][-7:]
        req([r['pc'] for r in d]==[0xa3fe,0xa402,0xa406,0xa40a,0xa40e,0xa410,0xa414],'incident instruction path')
        def signed(v,bits):return v-(1<<bits) if v&(1<<(bits-1)) else v
        m=d[4]['registers'];z=d[-1]['registers']
        dividend=signed((z['e']<<16)|z['d'],32);divisor=signed(z['ix'],16)
        req(dividend==signed(m['e'],16)*signed(m['d'],16) and divisor==1920,'incident operands')
        q=abs(dividend)//abs(divisor)*(-1 if (dividend<0)!=(divisor<0) else 1)
        req(not -32768<=q<=32767 and s['division_overflows']==[0xa414],'overflow reference')
        incident=dict(pc='0xA414',clock=d[-1]['clock'],dividend=dividend,divisor=divisor,quotient=q,ccr=z['ccr'],source_words=d[-1]['ram'])
    return dict(status='INDEPENDENT_TPSLEARN18_ARCHIVE_PASS',incident=incident,native_status=status,archive_sha256=sha(data),manifest=manifest,relative_checks=len(selected),learned=len(learn),transitions=learn,writer_counts=dict(Counter(hex(r['pc']) if r['pc'] is not None else 'unknown' for r in w)),model_errors=s['division_overflows'],physical='DEFERRED',retention='OPEN',additive_global_coverage=0)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive');a=p.parse_args();print(json.dumps(audit(a.archive),indent=2))

#!/usr/bin/env python3
"""Independent evidence verifier: cross-check JSONL against pinned ROM bytes and oracle."""
import collections,hashlib,json,pathlib,sys
if not __debug__:raise RuntimeError('Assertions required')
directory=pathlib.Path(sys.argv[1]);build=pathlib.Path(sys.argv[2])
maps={
'05269833AH':('D','91cb7e264c3cc657153ccab9c8137ef2ae12d96ce5dae670ed29a4a3ed6af9da',0x3843e,101,0xdca6),
'05269833AI':('E','37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd',0x38448,102,0xdc18),
'05293190AC':('F','f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea',0x38448,105,0xdc36),
'05032017AA':('G','0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4',0x38450,103,0xdc50)}
tot=collections.Counter();out={}
for name,(family,h,offset,n,main) in maps.items():
    image=(build/(name+'.bin')).read_bytes();assert hashlib.sha256(image).hexdigest()==h
    assert not (directory/(name+'.stderr')).read_bytes()
    rows=[json.loads(x) for x in (directory/(name+'.jsonl')).read_text().splitlines()]
    assert len(rows)==2*(n+4)
    table=[list(map(lambda x:int.from_bytes(x,'big'),(image[i:i+2],image[i+2:i+4]))) for i in range(offset,offset+n*4,4)]
    info={}
    for mode in ('warm','cold'):
        seq=[r for r in rows if r['mode']==mode];assert all(r['rom']==name and r['family']==family for r in seq)
        p,*cases,s=seq;assert p['kind']=='prefix' and s['kind']=='summary'
        assert p['table']==table and p['events']['marker'][3]==(0x4ab5 if mode=='warm' else 0x4ab6)
        assert len(p['lded'])==(2 if mode=='cold' else 0)
        for x in p['lded']:
            assert bytes.fromhex(x['op'])==image[x['pc']:x['pc']+4] and x['ed']==int.from_bytes(image[x['address']:x['address']+4],'big')
        assert [r['fail'] for r in cases]==[-1,*range(n),'all']
        assert s['cases']==s['first_main']==n+2 and s['single_timeout']==n and s['all_timeout']==s['success']==1
        mode_steps=0
        for r in cases:
            assert r['kind']=='case' and r['first_main']==main and r['stack']==[15,0x8ffe]
            assert r['marker']==p['events']['marker'][3]
            k=r['fail'];expected=[[y,0 if k=='all' or k==i else (x*37+41)%256] for i,(x,y) in enumerate(table)]
            assert r['mapped']==expected and r['requests']==[x for x,y in table]
            assert r['restore_digest']==hashlib.sha256(bytes(v for _,v in expected)).hexdigest()
            assert bool(r['restore_hwerror']&2)==(k!=-1) and bool(r['restore_busy']&32)==(k in (n-1,'all'))
            assert r['prefix_steps']==p['steps'] and r['total_path_steps']==p['steps']+r['suffix_steps']
            assert r['lock_step']+1==r['total_path_steps']
            assert [((q[2]>>3)&1)*256+q[3] for q in r['frames']]==r['requests']
            assert all(q[1]==0x0201 and q[2]&7==3 for q in r['frames'])
            assert len(r['main_ram_sha256'])==64
            mode_steps+=r['suffix_steps']
        assert mode_steps==s['suffix_steps']
        tot.update(prefixes=1,cases=len(cases),nominal=1,single_timeout=n,all_timeout=1,
                   actual_steps=p['steps']+mode_steps,lded=len(p['lded']),mapped_bytes=n*len(cases))
        info[mode]={'first_main':hex(main),'cases':len(cases),'nominal_steps':cases[0]['total_path_steps'],
                    'min_steps':min(r['total_path_steps'] for r in cases),'max_steps':max(r['total_path_steps'] for r in cases),
                    'prefix_steps':p['steps'],'lded_pc':[hex(x['pc']) for x in p['lded']],
                    'main_hwerror_values':sorted(set(r['main_hwerror'] for r in cases)),
                    'main_busy_values':sorted(set(r['main_busy'] for r in cases))}
    out[name]={'family':family,'rows':n,'modes':info}
assert tot['cases']==838 and tot['single_timeout']==822 and tot['nominal']==tot['all_timeout']==tot['prefixes']==8 and tot['lded']==8
print(json.dumps({'status':'VERIFIED','totals':dict(tot),'roms':out},indent=2,sort_keys=True))

#!/usr/bin/env python3
"""Independent log verifier, exact expected counts and ROM-derived targets."""
import collections,hashlib,json,pathlib,sys
if not __debug__:raise RuntimeError('Assertions required')
d=pathlib.Path(sys.argv[1]);build=pathlib.Path(sys.argv[2])
maps={
'05269833AH':('D','91cb7e264c3cc657153ccab9c8137ef2ae12d96ce5dae670ed29a4a3ed6af9da',0x3843e,101,0xdca6,0x23916,0xdf26),
'05269833AI':('E','37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd',0x38448,102,0xdc18,0x23ace,0xde96),
'05293190AC':('F','f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea',0x38448,105,0xdc36,0x23ae0,0xdeb8),
'05032017AA':('G','0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4',0x38450,103,0xdc50,0x23ae6,0xdede)}
tot=collections.Counter();per={}
def rows(f):
    assert not (d/(f+'.stderr')).read_bytes()
    return [json.loads(x) for x in (d/(f+'.jsonl')).read_text().splitlines()]
for name,(family,h,table,n,main,adc_wait,wait_main) in maps.items():
    im=(build/(name+'.bin')).read_bytes();assert hashlib.sha256(im).hexdigest()==h
    assert im[adc_wait:adc_wait+4]==bytes.fromhex('2a01770f')
    # PIT vector from real ROM.
    handler=int.from_bytes(im[0x70:0x72],'big')
    restore=hashlib.sha256(bytes((int.from_bytes(im[i:i+2],'big')*37+41)%256 for i in range(table,table+n*4,4))).hexdigest()
    r=rows(name);assert len(r)==39
    for mode,frames in (('warm',4),('cold',7)):
        rr=[x for x in r if x['mode']==mode];cases=rr[:-1];summary=rr[-1]
        assert summary['kind']=='summary' and summary['cases']==len(cases)==2+3*frames
        expected=[(-1,0),*((i,t) for i in range(frames) for t in (1,254,255)),('all',255)]
        assert [(x['ordinal'],x['delay']) for x in cases]==expected
        assert sum(x['steps'] for x in cases)==summary['steps']
        baseline=cases[0]
        for x in cases:
            assert x['rom']==name and x['family']==family and x['kind']=='case'
            assert x['first_main']==main and x['marker']==(0x4ab5 if mode=='warm' else 0x4ab6)
            assert x['stack']==[15,0x8ffe] and x['restore_rows']==n and x['restore_digest']==restore
            tx=x['early_frames'];assert [t['index'] for t in tx]==list(range(len(tx)))
            failures=0
            for t in tx:
                delay=x['delay'] if x['ordinal'] in ('all',t['index']) else 0
                assert t['delay']==delay and t['polls']==min(delay+1,255)
                assert t['return_a']==max(255-delay,0) and t['timeout']==(delay==255)
                if t['timeout']:assert t['hwerror']&2;failures+=1
                assert t['return_step']>t['step']
            assert failures==x['early_timeouts']
            if x['delay']<255:
                assert x['main_ram_sha256']==baseline['main_ram_sha256']
                assert x['steps']-baseline['steps']==x['delay']*3
            if x['ordinal']=='all':assert failures==len(tx)
            if x['delay']==255 and isinstance(x['ordinal'],int):assert failures==1
            if mode=='cold':
                want=bytearray(8)
                for t in tx:
                    if t['sel']==0x301 and not t['timeout']:
                        k=t['lo'];want[k:k+4]=bytes((i*37+41)%256 for i in range(k,k+4))
                assert x['startup_bytes']==want.hex()
            else:assert x['startup_bytes'] is None
            tot.update(early_cases=1,early_steps=x['steps'],early_transfers=len(tx),early_failed_transfers=failures)
            if x['delay']==255 and isinstance(x['ordinal'],int):
                tot.update(single_timeout_cases=1)
                tot.update(timeout_flag_cleared=int(not x['main_hwerror']&2),timeout_flag_preserved=int(bool(x['main_hwerror']&2)))
            elif x['ordinal']=='all':tot.update(all_timeout_cases=1)
            elif x['delay']:tot.update(delayed_success_cases=1)
            else:tot.update(nominal_cases=1)
    per[name]={}
    for profile in ('main','ccf'):
        rr=rows(profile+'_'+name);assert len(rr)==8
        assert [(r['mode'],r['period']) for r in rr]==[(m,p) for m in ('warm','cold') for p in (None,256,1024,4096)]
        result=[]
        for x in rr:
            assert x['rom']==name and x['family']==family
            assert x['picr']==0x338 and x['pitr']==7 and x['vector']==0x38 and x['handler']==handler and x['level']==3
            assert x['error'] is None and not x['in_irq']
            assert x['wait_pc']==wait_main
            events=x['irq_events']
            if profile=='main':
                assert x['status']=='BOUND_OTHER' and x['endpoint']==adc_wait and x['wait_visits']==0
            elif x['period'] is None:
                assert x['status']=='BOUND_WAIT' and x['wait_visits']>0 and x['final_loop']==0
            else:
                assert x['status']=='MAIN_RETURN' and x['endpoint']==main and x['final_loop']==0
                assert x['stack']==[15,0x8ffe] and x['wait_visits']>0 and len(events)>=14
                assert x['ccf'] and x['ccf_reads']>0
            if x['period'] is None:assert not events
            for e in events:
                assert e['before']==e['after'] and e['return_step']>e['step']
                assert (e['loop_after']-e['loop_before'])%256==(e['pit_after']-e['pit_before'])%256 in (0,1)
            assert (x['final_pit']-x['initial_pit'])%256==sum((e['pit_after']-e['pit_before'])%256 for e in events)%256
            tot.update(main_cases=1,irq_returns=len(events),main_steps=x['main_steps'],main_boot_steps=x['boot_steps'])
            tot.update({x['status']:1})
            result.append({'mode':x['mode'],'period':x['period'],'status':x['status'],'irq_returns':len(events),'main_steps':x['main_steps']})
        per[name][profile]=result
assert tot['early_cases']==148 and tot['single_timeout_cases']==44 and tot['delayed_success_cases']==88
assert tot['all_timeout_cases']==tot['nominal_cases']==8
assert tot['timeout_flag_cleared']==20 and tot['timeout_flag_preserved']==24
assert tot['main_cases']==64 and tot['MAIN_RETURN']==24 and tot['BOUND_WAIT']==8 and tot['BOUND_OTHER']==32
print(json.dumps({'status':'VERIFIED_SCOPED','totals':dict(tot),'roms':per},sort_keys=True,indent=2))

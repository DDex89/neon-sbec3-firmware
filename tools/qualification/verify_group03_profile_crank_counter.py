#!/usr/bin/env python3
"""Revalidate preserved ROM-PROFILE-13 observations after identifying stock IRQ counter clears.

Original execution archives are immutable. Replace ONLY the incorrect c==iteration
ordinal assertion, using a bus-event replay + exact-ROM decode of every write.
All other original assertions remain intact. No new native runs claimed.
Also record exact static callsites/gates for the five changed FaultTable rows.
"""
import argparse
from collections import Counter,defaultdict
from datetime import datetime,timezone
import json
from pathlib import Path
import zipfile
from group03_profile_loader import ROOT,catalogue,load_profile,sha256,git_blob
from run_group03_profile_loader import find_images,owner_roots,ROWS
from run_group03_profile_reset_entry import EXPECTED
from run_group03_profile_mainloop import require
from cpu16sim import RAM_BASE
from cpu16 import decode

def witness(image,pc):
    i=decode(image,pc)
    require(i is not None,'cannot decode witness')
    return dict(pc=pc,opcode=i.mn,mode=i.mode,operands=dict(i.vals),raw=i.raw.hex())

def gate(image,pc,mn,addr,mask):
    i=witness(image,pc)
    require(i['opcode']==mn and i['operands'].get('hhll')==addr and i['operands'].get('mm')==mask,'wrong option gate')
    return dict(i,option_address=addr,option_value=image[addr],mask=mask,branch_taken=bool(image[addr]&mask)==(mn=='BRSET'))

def static(image,pn):
    p=load_profile(image,pn);b=pn.startswith('052930')
    sites={
       96:[0x192ae] if b else [0x1496e],
       114:[0x1dcb4,0x1dd40] if b else [0x1b3e6,0x1b472],
       137:[0x1de70] if b else [0x1b5a2],
       152:[0x1e22e,0x1e28e] if b else [0x1b912,0x1b972]}
    direct={}
    for row,pcs in sites.items():
        ptr=p.fault_start+10*row;ls=[]
        for pc in pcs:
            i=decode(image,pc);j=decode(image,pc+i.size)
            require(i.mn=='LDY' and i.mode=='IMM16' and dict(i.vals)['jjkk']==ptr and j.mn=='JSR' and j.target()==p.rf_addr,'immediate callsite mismatch')
            ls.append(dict(load=witness(image,pc),call=witness(image,j.addr),pointer=ptr))
        direct[str(row)]=ls
    ptr=p.fault_start+10*139
    tbl=0x16f0c if b else 0x13cb8
    load=0x16fea if b else 0x13dc8
    cmp=0x17008 if b else 0x13de6
    br=0x1700e if b else 0x13dec
    jump=0x17014 if b else 0x13df2
    call=0x17048 if b else 0x13e26
    table=[int.from_bytes(image[tbl+2*k:tbl+2*k+2],'big') for k in range(8)];masks=list(image[tbl-8:tbl])
    require(table[2]==ptr and masks==[128,64,32,16,8,4,2,1],'QSPI output descriptor mismatch')
    i=decode(image,load);j=decode(image,cmp);k=decode(image,jump);l=decode(image,call)
    require(i.mn=='LDY' and dict(i.vals)['jjkk']==tbl&0xffff and j.mn=='CPY' and dict(j.vals)['jjkk']==ptr and k.mn=='BRA' and k.target()==call and l.mn=='JSR' and l.target()==p.rf_addr,'QSPI dispatch mismatch')
    gates={
      'P1698_manual_skip':gate(image,0x1928c if b else 0x14952,'BRSET',0x325,0x20),
      'P1899_monitor_first':gate(image,0x1dc56 if b else 0x1b388,'BRCLR',0x32d if b else 0x32b,0x40),
      'P1899_manual_skip_first':gate(image,(0x1dc56 if b else 0x1b388)+6,'BRSET',0x325,0x20),
      'P1899_monitor_second':gate(image,0x1dcd2 if b else 0x1b404,'BRCLR',0x32d if b else 0x32b,0x40),
      'P1899_manual_skip_second':gate(image,(0x1dcd2 if b else 0x1b404)+6,'BRSET',0x325,0x20),
      'P1487_variant_skip':gate(image,br,'BRSET',0x31d,1),
      'P0703_monitor_skip':gate(image,0x1e1d8 if b else 0x1b8bc,'BRCLR',0x32e if b else 0x32c,2)}
    return dict(sha256=p.digest,report_fault=p.rf_addr,direct=direct,gates=gates,
        qspi=dict(table_address=tbl,table=table,masks=masks,slot=2,load=witness(image,load),compare=witness(image,cmp),
        branch=witness(image,br),jump=witness(image,jump),call=witness(image,call)),
        row_attributes={str(r):p.fault_table[r*10+3] for r in ROWS})

def verify_counter(image,r,o):
    lay=r['layout'];pos=RAM_BASE+lay['counter']
    records=r['candidate']['records'];untraced=r['untraced']['records'];watched=o['watched']
    require(len(records)==len(untraced)==len(watched),'trace length mismatch')
    # Reset baseline zero from the first exact scan; validate every observed R/W thereafter.
    # In the presence of IRQs, a preceding firmware clear is also allowed, but not arbitrary writes.
    curr={pos:0,pos+1:0};results=[];resets=[];write_sites={}
    for rec,baseline,events in zip(records,untraced,watched):
        checks=dict(original_boundary_match=all(rec[k]==baseline[k] for k in ('state','steps','clocks','entry_attempts')))
        scan=[];valid_reads=True;valid_writes=True;groups=defaultdict(list);low_incs=0
        for e in events:
            a=e['a'];v=e['v'];pc=e['pc']
            if a not in curr:continue
            if e['op']=='R':
                valid_reads &= curr[a]==v
                if pc is not None and lay['start']<=pc<lay['end'] and not e['irq']:scan.append((a,v))
            elif e['op']=='W':
                if pc is None:
                    valid_writes=False;continue
                d=witness(image,pc);ops=d['operands']
                valid_writes &= d['mode']=='IND16, Z' and e.get('stored')==v
                if d['opcode']=='INC':
                    valid_writes &= ops.get('gggg')==a-RAM_BASE and v==(curr[a]+1)&255 and e['irq']==0
                    if a==pos+1:low_incs+=1
                elif d['opcode']=='CLRW':
                    valid_writes &= ops.get('gggg')==lay['counter'] and v==0 and e['irq']>0
                    groups[(e['step'],pc)].append(dict(a=a,v=v,irq=e['irq'],before=curr[a]))
                else:valid_writes=False
                q=write_sites.setdefault(str(pc),dict(d,write_count=0));q['write_count']+=1
                curr[a]=v
            else:valid_writes=False
        for (step,pc),ws in groups.items():
            valid_writes &= [x['a'] for x in ws]==[pos,pos+1] and all(x['v']==0 for x in ws)
            resets.append(dict(pass_index=rec['index'],step=step,pc=pc,before=(ws[0]['before']<<8|ws[1]['before']) if len(ws)==2 else None,writes=ws))
        checks.update(all_observed_counter_reads_consistent=bool(valid_reads),
            all_counter_writes_decode_and_match=bool(valid_writes),exactly_one_mainloop_low_increment=low_incs==1,
            exact_scan_read_value=len(scan)==2 and scan[0][0]==pos and scan[1][0]==pos+1 and rec['counter']==(scan[0][1]<<8|scan[1][1]))
        results.append(dict(index=rec['index'],counter=rec['counter'],old_ordinal_check=rec['checks']['natural_counter'],
            final_counter=curr[pos]<<8|curr[pos+1],checks=checks,passed=all(checks.values())))
    return dict(passes=results,reset_witnesses=resets,write_sites=write_sites,status='PASS' if all(c['passed'] for c in results) else 'FAIL')

def read_archive(path):
    with zipfile.ZipFile(path) as z:
        require(z.testzip() is None,'CRC failure')
        for line in z.read('SHA256SUMS.txt').decode().splitlines():
            h,n=line.split('  ');require(h==sha256(z.read(n)),'manifest failure')
        return json.loads(z.read('result.json')),json.loads(z.read('observations.json'))

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--rom-dir',type=Path,action='append',default=[]);ap.add_argument('--owner-search',action='store_true')
    ap.add_argument('--summary',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args()
    report=dict(scope=__doc__,original_summary_sha256=sha256(args.summary.read_bytes()),profiles={},static={},historical_native_coverage=417,additive_coverage=0,runtime_profiles_qualified=0)
    orig=json.loads(args.summary.read_text())
    require(orig['runner_sha256']==sha256((ROOT/'tools/qualification/run_group03_profile_crank_running.py').read_bytes()),'original runner changed')
    require(all(git_blob((ROOT/k).read_bytes())==v for k,v in orig['core_blobs'].items()),'original core pin differs')
    found,_=find_images(args.rom_dir+(owner_roots() if args.owner_search else []),catalogue())
    for pn in EXPECTED:
        if pn not in found:continue
        image,_=found[pn];report['static'][pn]=static(image,pn)
        for s,c in orig['profiles'].get(pn,{}).items():
            path=args.summary.parent/c['evidence']['filename'];require(sha256(path.read_bytes())==c['evidence']['sha256'],'archive hash mismatch')
            r,o=read_archive(path);out=dict(archive=c['evidence'],original_status=r['status'],original_passed=r.get('passed',0),original_total=r.get('total',0))
            if 'candidate' not in r:
                out.update(status='BLOCKED_OR_EXECUTION_FAILURE',error=r.get('error'));report['profiles'].setdefault(pn,{})[s]=out;continue
            require(r['sha256']==sha256(image),'ROM identity mismatch')
            v=verify_counter(image,r,o)
            # Do not erase failed original rows; replace exactly one predicate per observed pass.
            old_count=sum(c['old_ordinal_check'] for c in v['passes'])
            new_count=sum(c['passed'] for c in v['passes'])
            passed=r['passed']-old_count+new_count
            require(r['total']==len(r['checks'])+sum(len(x['checks']) for x in r['candidate']['records']),'original count mismatch')
            out.update(status='PASS' if passed==r['total'] else 'FAIL',counter=v,corrected_passed=passed,corrected_total=r['total'],
                old_ordinal_failures=len(v['passes'])-old_count,
                surviving_failed_checks=[k for k,b in r['checks'].items() if not b],
                surviving_failed_pass_checks=[dict(index=x['index'],failed=[k for k,b in x['checks'].items() if not b and k!='natural_counter']) for x in r['candidate']['records'] if any(not b and k!='natural_counter' for k,b in x['checks'].items())])
            report['profiles'].setdefault(pn,{})[s]=out
            print(pn,s,out['status'],passed,r['total'],'old ordinal failures',out['old_ordinal_failures'],'IRQ clears',len(v['reset_witnesses']),flush=True)
            if out['status']!='PASS':print([x for x in v['passes'] if not x['passed']],out['surviving_failed_checks'],out['surviving_failed_pass_checks'],flush=True)
    rs=[r for p in report['profiles'].values() for r in p.values()]
    report.update(corrected_passed=sum(r.get('corrected_passed',0) for r in rs),corrected_total=sum(r.get('corrected_total',0) for r in rs),
        original_ordinal_failures=sum(r.get('old_ordinal_failures',0) for r in rs),counter_write_replay_passes=sum(len(r.get('counter',{}).get('passes',[])) for r in rs),
        irq_clears=sum(len(r.get('counter',{}).get('reset_witnesses',[])) for r in rs),runner_sha256=sha256(Path(__file__).read_bytes()))
    report['status']='PASS' if len(rs)==15 and len(report['static'])==5 and all(r['status']=='PASS' for r in rs) else 'PARTIAL_OR_FAIL'
    args.out.mkdir(parents=True,exist_ok=True)
    target=args.out/f'GROUP03_PROFILE_CRANK_COUNTER_REVALIDATION_{datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%fZ")}.zip'
    raw=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode()
    with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED) as z:
        z.writestr('result.json',raw);z.writestr('SHA256SUMS.txt',sha256(raw)+'  result.json\n')
    print(report['status'],report['corrected_passed'],report['corrected_total'],report['original_ordinal_failures'],report['irq_clears']);print(target,'SHA256='+sha256(target.read_bytes()))
    return 0 if report['status']=='PASS' else 1
if __name__=='__main__':raise SystemExit(main())

#!/usr/bin/env python3
"""Independent evidence, ROM and routing gate. Does not emulate physical peripherals."""
import argparse, hashlib, json, pathlib, re, sys, zipfile
if not __debug__: raise RuntimeError("assertions required")
P=pathlib.Path
def sha(b):return hashlib.sha256(b).hexdigest()
def fsha(p):return sha(p.read_bytes())
def rows(p):return [json.loads(x) for x in p.read_text().splitlines()]
def load(p):return json.loads(p.read_text())
def manifest(p):
    for line in (p/'SHA256SUMS.txt').read_text().splitlines():
        h, name=line.split(maxsplit=1);name=name.lstrip('*')
        assert fsha(p/name)==h,(p,name)
C='04_FAMILY_C_REKEY_RESTORE_G05_CANDIDATE_20261218'
B='04_B04_SIBLING_G05_RESET_MAIN_20261218'
S='04_FAMILY_C_COMPOSITION_B04_SIBLING_20261218'
G3='GROUP03_SIBLING_CANDIDATE_ADMISSION_20261217_063207_532488Z'
F3='GROUP03_FAULT_TABLE_DELTA_20261217_194659_951819Z'
INPUTS={C:'2db88bab133e7f5e79f18a922cd33ab81012f17c2628360b580bf18efda050f5',B:'e23b29b29746362cc1ee756f3bf568df575891ac97958d360914c482c521f7b0',S:'075423b75f1fead20158514aa5707efaf617e5df6e8e0c20c505155285a4a6d6',G3:'ae23d3979ad600c1486d9710fceb6f169dfc8c34780dbaf8fa5972cb4dc412fe',F3:'6685b3746c7be37c3dc0d913ace6ee7e43af556db3f0b431810930ef01a62dc4'}
CORE={'cpu16sim.py':'e25e892c6c3335bcdff2a11519dc8727e1ea3d53041223c1eaa7be21f888f479','cpu16.py':'b4f2055a5c6beb8e3e8428bfd698806967778ee0251c32931803bf4dd173554b','cpu16_isa.json':'21282fd2a52d9b0154bedbe3c6099a89894c5b79b00e6c7f53bca81b8a39d96f','cpu16frames.py':'ffd8ab86932565e82c53d6a0ee9687afcf5d64515006efd54a158621c511701a'}
ROMS={
'05007038':('C','82581758ea9cfbe3f45e01e27b425a1569caa99b6170c1f88fd6cdab9694f651',131072,0x1ea80,88,0x739a),
'05293148AA':('C','1c39aaef1f4702d2c4aeb1c35612083495a25a243705c62e99df11ba4ecb3951',131072,0x1ea80,88,0x739a),
'05269833AH':('D','91cb7e264c3cc657153ccab9c8137ef2ae12d96ce5dae670ed29a4a3ed6af9da',262144,0x3843e,101,0xdca6),
'05269833AI':('E','37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd',262144,0x38448,102,0xdc18),
'05293190AC':('F','f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea',262144,0x38448,105,0xdc36),
'05032017AA':('G','0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4',262144,0x38450,103,0xdc50)}
a=argparse.ArgumentParser()
for k in ('stock','g05','inputs','extracted','evidence','auto','delayed'):a.add_argument('--'+k,type=P,required=True)
a=a.parse_args()
for name,h in INPUTS.items():
    assert fsha(a.inputs/(name+'.zip'))==h
    manifest(a.extracted/name)
    with zipfile.ZipFile(a.inputs/(name+'.zip')) as z:
        for x in z.infolist():
            if not x.is_dir(): assert z.read(x)==(a.extracted/name/x.filename).read_bytes(),x.filename
assert fsha(a.auto)=='ae7c02999ccef7b735241aca2ebfb582e92fed769d60215e6c6c1f55c4bcc1d3'
assert fsha(a.delayed)=='c9ce0a566c6fd6f0d91af921917ee700bc45f954279003fd39cffce34961764b'
for p in (a.auto,a.delayed):
    with zipfile.ZipFile(p) as z:
        for name,h in CORE.items():assert sha(z.read('core/'+name))==fsha(a.g05/'core'/name)==h
manifest(a.g05)
pins=(a.extracted/S/'GIT_BLOBS.txt').read_text().splitlines()
assert len(pins)==36
for line in pins:
    h,name=line.split(maxsplit=1);b=(a.stock/name).read_bytes()
    assert hashlib.sha1(('blob %d\0'%len(b)).encode()+b).hexdigest()==h,name
sys.path[:0]=[str((a.g05/'core').resolve()),str((a.g05/'dependencies').resolve()),str(a.g05.resolve())]
from cpu16frames import RawFrameCPU
from mmio_routing import AddressMap,Kind,Region
from mmio_integration import RoutedDataMixin,RegisterFixture
from timer_mmio import TimerBank,TimerSpec
class Routed(RoutedDataMixin,RawFrameCPU):pass
one=frozenset({1});two=frozenset({2});none=frozenset()
regions=(Region('vectors',0,512,Kind.MMIO,two,none,True),
         Region('stack',0x8f00,0x9100,Kind.RAM,two,two,True),
         Region('timer',0x34000,0x34003,Kind.MMIO,one,one,False))
def route_gate(image):
    result={}
    for label,rs in [('full_fixture',regions),*[(r.name,(r,)) for r in regions]]:
        cpu=Routed(image);bank=TimerBank((TimerSpec('probe',3,1,2),));vf=RegisterFixture(bytes(512))
        dev={k:v for k,v in [('timer',bank),('vectors',vf)] if any(r.name==k for r in rs)}
        before=bytes(cpu.mem)
        expected=any(r.start<len(image) and r.kind is not Kind.ROM for r in rs)
        try:cpu.bind_data_bus(AddressMap(rs),dev)
        except ValueError as e:
            assert expected and str(e)=='core ROM conflict' and not hasattr(cpu,'data_bus')
            result[label]='REJECT_CORE_ROM_CONFLICT'
        else:
            assert not expected
            result[label]='BIND_ONLY_NOT_ADMITTED'
        assert bytes(cpu.mem)==before and not cpu.reads and not cpu.writes and not vf.calls
    return result
common={'SYNCR_L':0xFFA05,'TCNT_L':0xFF90B,'ADCMCR':0xFF700,'ADCSTAT':0xFF70E,
        'SPCR1':0xFFC1A,'SPCR2':0xFFC1C,'SPSR':0xFFC1F,'TR1':0xFFD22,**{f'RJURR{i}_L':0xFF711+2*i for i in range(8)}}
out={'status':'SCOPED_PASS','stock_pin':'5727a09a52372e7e90ea4d02606fefc776e0c22f','verified_git_blobs':len(pins),'source_archives':INPUTS,'core_sha256':CORE,'g05_input_sha256':fsha(a.delayed),'profiles':{},'group03':{}}
total=steps=ldeds=0
for name,(family,h,size,offset,n,main) in ROMS.items():
    image=(a.stock/'build'/(name+'.bin')).read_bytes();assert len(image)==size and sha(image)==h
    eq=(a.stock/'src'/name/'00_equates.asm').read_text()
    addresses={m[1]:int(m[2],16) for m in re.finditer(r'^\s*(\w+)\s+equ\s+\$[0-9a-fA-F]+\s*;\s*\$([0-9a-fA-F]+)',eq,re.M|re.I)}
    wanted=common|({'RR2':0xFFD04,'RR3':0xFFD06} if family!='C' else {})
    assert all(addresses.get(k)==v for k,v in wanted.items()),name
    table=[[int.from_bytes(image[i:i+2],'big'),int.from_bytes(image[i+2:i+4],'big')] for i in range(offset,offset+4*n,4)]
    log=a.evidence/('family_c_candidate.jsonl' if family=='C' else name+'.jsonl')
    ref=a.extracted/(C if family=='C' else B)/('g05_restore_candidate.jsonl' if family=='C' else name+'.jsonl')
    assert log.read_bytes()==ref.read_bytes() and not log.with_suffix('.stderr').read_bytes()
    data=[x for x in rows(log) if x['rom']==name]
    profile={'family':family,'image_sha256':h,'bytes':size,'table_rows':n,'first_main':hex(main),'replay_sha256':fsha(log),'exact_reference_match':True,'equates_from_pinned_annotations':{k:hex(v) for k,v in wanted.items()},'routing_gate':route_gate(image),'core_candidate':'SCOPED_PASS','coordinator':'NOT_ADMITTED','physical':'NOT_ADMITTED','production_loader':'NOT_ADMITTED','modes':{}}
    for mode in ('warm','cold'):
        p,*cases,s=[x for x in data if x['mode']==mode]
        assert p['kind']=='prefix' and s['kind']=='summary' and p['table']==table
        l=p['lded'];l=([l] if l else []) if family=='C' else l
        assert len(l)==(0 if mode=='warm' else 1 if family=='C' else 2)
        for v in l:
            assert bytes.fromhex(v.get('opcode',v.get('op')))==image[v['pc']:v['pc']+4]
            ed=bytes.fromhex(v['ed']) if isinstance(v['ed'],str) else v['ed'].to_bytes(4,'big')
            assert ed==image[v['address']:v['address']+4]
        key='fail_at' if family=='C' else 'fail'
        assert [x[key] for x in cases]==[-1,*range(n)]+([] if family=='C' else ['all'])
        for x in cases:
            k=x[key];assert x['first_main']==main and x['marker']==(0x4ab5 if mode=='warm' else 0x4ab6)
            if family=='C':
                assert x['attempted']==[q for q,_ in table[:n if k==-1 else k+1]]
                assert x['committed']==[[d,(q*37+41)&255] for q,d in table[:n if k==-1 else k]]
                assert x['restore_stop']==(0x1ec9c if k==-1 else 0x1ecc0)
            else:
                assert x['mapped']==[[d,0 if k=='all' or k==i else (q*37+41)&255] for i,(q,d) in enumerate(table)]
        count=len(cases);ns=p['steps']+sum(x['suffix_steps'] for x in cases)
        assert s['cases']==s['first_main']==count and s['suffix_steps']==sum(x['suffix_steps'] for x in cases)
        total+=count;steps+=ns;ldeds+=len(l)
        profile['modes'][mode]={'cases':count,'actual_steps_counting_shared_prefix_once':ns,'lded':l}
    out['profiles'][name]=profile
for name,v in load(a.extracted/G3/'result.json')['profiles'].items():
    d=load(a.extracted/F3/'result.json')['profiles'][name]
    assert not v['runtime_qualified'] and not v['production_loader_qualified']
    assert v['host_probe']['passed']==v['host_probe']['total']==19 and v['host_probe']['cpu_steps']==0
    assert v['passed']==v['total']==9 and d['rows']==208 and d['changed_bytes']==5 and d['field_change_counts']['attributes']==5
    out['group03'][name]={'host_constructor_checks':9,'host_isolation_checks':19,'fault_table_rows':208,'changed_attributes':5,'native_executions':0,'runtime':'NOT_ADMITTED','host_only_prior_evidence':True}
assert total==1194 and ldeds==10
out['totals']={'replayed_cases':total,'actual_steps_counting_shared_prefix_once':steps,'cold_lded_events':ldeds,'roms':len(ROMS),'novel_isa_cases':0,'new_route_gate_probes':24}
print(json.dumps(out,indent=2,sort_keys=True))

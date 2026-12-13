
import json, hashlib, sys, traceback
from pathlib import Path
ROOT=Path(sys.argv[1]); OUT=Path(sys.argv[2]); expected=json.loads(sys.argv[3])
sys.path.insert(0,str(ROOT/'patches/spark/v2'))
import stock_vss_eeprom_audit as f

def need(ok, label):
    if not ok: raise AssertionError(label)

def state(cpu, l, dst):
    return {'flags':cpu.ram_byte(l.flags),'address':cpu.ram_word(l.address),
            'mirror':cpu.ram_word(dst),'device':cpu.eeprom[0x1e0:0x1e2].hex(),
            'programs':len(cpu.programs),'reports':len(cpu.reports),
            'cursor':cpu.ram_byte(l.flags+1)}

def case(image,l,values):
    # Published nominal table-readback example, extended to two complete
    # transactions. All request inputs are directed synthetic fixture inputs.
    cursor,dst=f.readback_entry(image,l,0x1e0)
    c2,d2=f.readback_entry(image,l,0x1e1)
    need(c2==cursor+2 and d2==dst+1,'adjacent descriptor pair')
    cpu=f.prepare(image,l,0x032f,1)
    cpu.ram_word(dst,0x3a6c)
    old=0x3a6c; trace=[]
    initial=bytes(cpu.eeprom)
    for v in values:
        before=bytes(cpu.eeprom); start=len(cpu.programs)
        f.seed_non_ring(cpu,0x1e0,v)
        trace.append({'stage':'request','value':v,**state(cpu,l,dst)})
        f.checked_call(cpu,l.write_service)
        trace.append({'stage':'program','value':v,**state(cpu,l,dst)})
        need(len(cpu.programs)==start+1 and cpu.programs[-1]==(0x1e0,v),'one expected program')
        need(bytes(cpu.eeprom)==before[:0x1e0]+v.to_bytes(2,'big')+before[0x1e2:],'device write scope')
        need(cpu.ram_word(dst)==old,'mirror before verification')
        f.checked_call(cpu,l.write_service)
        trace.append({'stage':'verified','value':v,**state(cpu,l,dst)})
        need(cpu.ram_byte(l.flags)==2 and cpu.ram_word(l.address)==0xffff,'nominal completion')
        need(cpu.ram_byte(l.flags+1)==(cursor-2)&255,'readback cursor')
        need(not cpu.reports and cpu.ram_word(dst)==old,'nominal verify and old mirror')
        f.checked_call(cpu,l.write_queue)
        trace.append({'stage':'readback_high','value':v,**state(cpu,l,dst)})
        need(cpu.ram_word(dst)==((v&0xff00)|(old&255)),'first byte mirror')
        f.checked_call(cpu,l.write_queue)
        trace.append({'stage':'readback_low','value':v,**state(cpu,l,dst)})
        need(cpu.ram_word(dst)==v and cpu.ram_byte(l.flags+1)==c2,'second byte mirror')
        need(len(cpu.programs)==start+1,'readback does not program')
        need(bytes(cpu.eeprom)==before[:0x1e0]+v.to_bytes(2,'big')+before[0x1e2:],'readback preserves device')
        need(cpu.ram_word(l.mileage)==0x1234 and not cpu.reports,'unrelated fixture state')
        old=v
    need(len(cpu.programs)==2,'two complete programs')
    need(bytes(cpu.eeprom)==initial[:0x1e0]+values[-1].to_bytes(2,'big')+initial[0x1e2:],'final device scope')
    return trace

rows=[]
patterns=[(0x7bd4,0x26e1),(0x26e1,0x7bd4),(0x1234,0x5678),(0x5678,0x1234)]
for pn,wanted in expected.items():
    p=ROOT/'roms'/f'{pn}.bin'
    try:
        image=p.read_bytes(); need(len(image)==131072 and hashlib.sha256(image).hexdigest()==wanted,'ROM identity')
        l=f.LAYOUTS[f.SIBLINGS.get(pn,pn)]
    except Exception as e:
        rows.append({'rom':pn,'status':'BLOCKED','error':str(e)}); continue
    for vals in patterns:
        row={'rom':pn,'rom_sha256':wanted,'values':list(vals),'mode':'directed_synthetic_nominal'}
        try: row.update(status='PASS',trace=case(image,l,vals))
        except Exception as e: row.update(status='FAIL',error=str(e),traceback=traceback.format_exc())
        rows.append(row)
        print(pn, [hex(x) for x in vals],row['status'],row.get('error',''),flush=True)
        OUT.write_text(json.dumps(rows,indent=2),encoding='utf-8')
OUT.write_text(json.dumps(rows,indent=2),encoding='utf-8')
print('DIRECTED PASS',sum(r['status']=='PASS' for r in rows),'/',len(expected)*len(patterns),flush=True)
sys.exit(0 if len(rows)==16 and all(r['status']=='PASS' for r in rows) else 1)

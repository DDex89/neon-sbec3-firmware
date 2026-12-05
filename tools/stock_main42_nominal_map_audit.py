#!/usr/bin/env python3
"""MAIN-42: selected nominal MAP acquisition and filter arithmetic regression.
Run with the stock source tree and private canonical ROM directory. No timing,
peripheral or IRQ model; no writes to input images. Use Python without -O.
"""
from pathlib import Path
import sys,re,hashlib,itertools
if len(sys.argv)!=3 or not __debug__:
    raise SystemExit('usage: python stock_main42_nominal_map_audit.py SOURCE_ROOT ROM_DIR (without -O)')
root=Path(sys.argv[1]).resolve();roms=Path(sys.argv[2]).resolve();sys.path.insert(0,str(root/'tools'))
from cpu16sim import CPU
from cpu16frames import RawFrameCPU
from cpu16 import decode
references={'04887050':'04887050','04887051':'04887050','05293013AC':'05293013AC','05293014AC':'05293013AC','05269854':'05269854','05007038':'05007038','05293148AA':'05007038','05269833AH':'05269833AH','05269833AI':'05269833AI','05269834AJ':'05269833AI','05293190AC':'05293190AC'}
variants={v:(ref,(roms/(v+'.bin')).read_bytes()) for v,ref in references.items()}
for name in ('cpu16.py','cpu16sim.py','cpu16frames.py','cpu16_isa.json'):
 b=(root/'tools'/name).read_bytes().replace(b'\r\n',b'\n');print(name,hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def body(image,addr):
 a=addr
 while a<addr+4096:
  i=decode(image,a);a+=i.size
  if i.mn=='RTS':return image[addr:a]
 raise AssertionError('no return')
results=[]
for v,(ref,image) in variants.items():
 src=root/'src'/ref;eq={k:int(s,16) for k,s in re.findall(r'^([\w]+)\s+equ\s+\$([A-Fa-f0-9]+)',(src/'00_equates.asm').read_text(),re.M|re.I)}
 labels={}
 for b in src.glob('bank*.asm'):
  for name,addr in re.findall(r'^; (\w+) \(\$([A-Fa-f0-9]+)\)',b.read_text(),re.M):labels[name]=int(addr,16)
 if ref=='05269854':eq.update(MapLast=0x329,MapFilterCoef=0x32c,MapRawStart=0x33e,ReadMapA81=0x33f,ManifoldVacuum=0x324,ThrottleLast=0x32d,Throttle=0x32f)
 if v!=ref:
  for lab in ['ReadMap','MapTpsFilters','FilterWord','RawScaleF4']+(['RawScale69'] if len(image)>131072 else []):assert body(image,labels[lab])==body(variants[ref][1],labels[lab]),(v,lab)
 opt,mask=(0x323,2) if ref in ['04887050','05293013AC','05269854'] else (0x32e,8) if ref=='05007038' else (0x337,8)
 smooth=bool(image[opt]&mask);n=0;traces=[];maxr=maxf=0
 for cls in (CPU,RawFrameCPU):
  trace=hashlib.sha256()
  for initial,coef,baro in itertools.product((30*256+127,100*256+31,160*256+255),(0,32,128,255),(180,220)):
   cpu=cls(image,0x800 if len(image)==131072 else 0x1000)
   def put(k,x):cpu.ram_byte(eq[k],x)
   def get(k):return cpu.ram_byte(eq[k])
   cpu.ram_word(eq['MapLast'],initial);cpu.ram_word(eq['ThrottleLast'],80*256+43);put('Throttle',80);put('MapFilterCoef',coef);put('MapRawStart',100);put('ReadMapA81',110);put('Baro',baro);put('EngineRpm',10);put('ADCSTAT_L',1)
   w=initial;old=110
   for raw in (100,120,140,160,180,160,140,120,100,80,120,150):
    put('RJURR0_L',raw);cpu.reset_regs();sp=cpu.sp;steps=cpu.call(labels['ReadMap'],max_steps=1000);maxr=max(maxr,steps)
    scaled=min(255,((raw+100)//2*244+0x15dc)//256)
    m=(scaled+old)//2 if smooth else scaled
    if smooth:old=scaled
    assert get('Map')==m,(v,raw,get('Map'),m);assert get('ManifoldVacuum')==max(baro-m,0),(v,'vacuum');assert cpu.sp==sp
    if 'MapRaw' in eq:assert get('MapRaw')==raw,(v,'raw')
    if len(image)>131072:assert get('ReadMapA82')==(m*105+128)//256,(v,'alt')
    assert get('ReadMapA81')==old
    cpu.reset_regs();cpu.a=1;sp=cpu.sp;steps=cpu.call(labels['MapTpsFilters'],max_steps=1000);maxf=max(maxf,steps)
    if w//256<m:w=m*256 if coef==0 else w+(m-w//256)*coef
    assert cpu.ram_word(eq['MapLast'])==w,(v,'filter',raw,w,cpu.ram_word(eq['MapLast']));assert cpu.ram_word(eq['ThrottleLast'])==80*256+43;assert get('MapFilterCoef')==coef;assert cpu.sp==sp;assert get('Map')==m
    trace.update(bytes((m,get('ManifoldVacuum'),w>>8,w&255)));n+=1
   assert bytes(cpu.mem[:len(image)])==image
  traces.append(trace.hexdigest())
 assert traces[0]==traces[1]
 print(v,'PASS',n,'pairs',2*n,'calls','max instructions',maxr,maxf,'trace',traces[0][:16],flush=True);results.append(n)
print('TOTAL',sum(results),'pairs',sum(results)*2,'calls')

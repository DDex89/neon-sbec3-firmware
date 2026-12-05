#!/usr/bin/env python3
"""MAIN-39 read-only isolated instruction-model tests. No IRQ, peripherals or timing."""
import pathlib,sys,hashlib,random
if len(sys.argv)!=3: raise SystemExit('usage: python stock_main39_pressure_audit.py TOOLS_DIR ROM_DIR')
sys.path.insert(0,str(pathlib.Path(sys.argv[1]).resolve()))
ROM_DIR=pathlib.Path(sys.argv[2])
from cpu16sim import CPU,RAM_BASE,Halt
from cpu16frames import RawFrameCPU
from cpu16 import decode
V={'04887050': 58950, '04887051': 58950, '05293013AC': 59206, '05293014AC': 59206, '05269854': 58950}
EDGE=(0,1,2,63,127,128,192,254,255); COEFF=(0,1,2,63,127,128,254,255); LOW=(0,1,127,255)
CASES={(h*256+l,t,c) for h in EDGE for l in LOW for t in EDGE for c in COEFF}
CASES|={(h*256+l,t,c) for h,t in ((0,255),(255,0),(127,128),(128,127)) for l in (0,255) for c in range(256)}
CASES=sorted(CASES)
def expected(w,t,c):return t*256 if c==0 else w+(t-(w//256))*c
def one(cpu,entry,off,w,t,c,i):
 cpu.ix=0x8000+off;cpu.set_k((0xA12F,0x012F,0xFFFF,0x0000)[i%4]);cpu.e=(i*373+0x9876)&65535;cpu.set_ccr((0x20B0,0x0F00,0x00E0,0xD100)[i%4]);cpu.d=(i*19)&65535
 saved=(cpu.e,cpu.k(),cpu.sp,cpu.sk,cpu.ix);cpu.ram_byte(off-1,0xA5);cpu.ram_word(off,w);cpu.ram_word(off+2,256*t+c);cpu.ram_byte(off+4,0x5A)
 steps=cpu.call(entry);got=cpu.ram_word(off);assert got==expected(w,t,c),(w,t,c,got);assert min(w>>8,t)<=got>>8<=max(w>>8,t)
 assert (cpu.e,cpu.k(),cpu.sp,cpu.sk,cpu.ix)==saved
 assert cpu.ram_word(off+2)==256*t+c and cpu.ram_byte(off-1)==0xA5 and cpu.ram_byte(off+4)==0x5A
 stack=(cpu.sk<<16)|cpu.sp;assert cpu.writes=={RAM_BASE+off,RAM_BASE+off+1}|set(range(stack-6,stack+2));assert steps==(9 if c==0 else 16)
 return got
wrong=(lambda w,t,c:w if c==0 else expected(w,t,c),lambda w,t,c:(expected(w,t,c)>>8)<<8,lambda w,t,c:(w+(t-(w>>8))*((c+128)%256-128))&65535 if c else t*256,lambda w,t,c:(w+(t-(w>>8))*(256-c))&65535 if c else t*256)
common=None;total=history=negative=guard=0
for v,entry in V.items():
 image=(ROM_DIR/(v+'.bin')).read_bytes();a=entry
 for m in 'PSHM LDAB TBXK LDE LDAB BEQ LDAA MUL XGDE MUL NEGE ADE ADDE STE PULM RTS'.split():
  ins=decode(image,a);assert ins.mn==m;a+=ins.size
 body=image[entry:a];common=body if common is None else common;assert body==common
 traces=[]
 for cls in (CPU,RawFrameCPU):
  cpu=cls(image,0x800 if len(image)==0x20000 else 0x1000);mask=[False]*4;trace=hashlib.sha256()
  for i,(w,t,c) in enumerate(CASES):
   got=one(cpu,entry,0x100+(i&1),w,t,c,i);trace.update(got.to_bytes(2,'big'))
   for j,f in enumerate(wrong):mask[j]|=got!=f(w,t,c)
  assert all(mask);negative+=sum(mask)
  rng=random.Random(3901)
  histories=[(0x00FF,[(255,1)]*128),(0xFF00,[(0,1)]*128),(0xFFFF,[(0,255)]*128),(0,[(255,255)]*128),(0x807F,[(128,255)]*128),(0x00FF,[(0,0),(255,255)]*64),(0x1234,[(rng.randrange(256),rng.randrange(256)) for _ in range(128)])]
  for w,inputs in histories:
   for j,(t,c) in enumerate(inputs):w=one(cpu,entry,0x120,w,t,c,j);trace.update(w.to_bytes(2,'big'));history+=1
  assert bytes(cpu.mem[:len(image)])==image
  for c in (0,255):
   stopped=cls(image,0x800 if len(image)==0x20000 else 0x1000);stopped.ix=0x8100;stopped.ram_word(0x100,0xFFFF);stopped.ram_word(0x102,c)
   try:stopped.call(entry,max_steps=1)
   except Halt as exc:assert 'step limit' in str(exc);guard+=1
   else:raise AssertionError('step limit failed')
  traces.append(trace.hexdigest());total+=len(CASES)
 assert traces[0]==traces[1]
 print(v,'PASS',len(CASES),'isolated + 896 history per mode; trace',traces[0][:16],flush=True)
print('PASS isolated per ROM',len(CASES),'isolated executions',total,'history executions',history,'total',total+history,'wrong oracle checks',negative,'guard stops',guard,'body bytes',len(common))


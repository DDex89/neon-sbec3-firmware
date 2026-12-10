"""Stock AH offline diagnostic initialization and ordinary calibration gate.
No EEPROM, security routines, hardware, interrupts or modified ROM.
Usage: python ah_diag_mode.py /path/to/05269833AH.bin
"""
from pathlib import Path
from hashlib import sha1,sha256
from collections import Counter
import sys
from cpu16 import decode
from cpu16sim import CPU
PINS={'cpu16sim.py':'6d3b53e241085d4f686af59a06cb5a3c05315d37','cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085','cpu16_isa.json':'7cc7427ae08bd042e4ec007aab8f3458257d5742'}
r=Path(sys.argv[1]).read_bytes(); assert len(r)==262144 and sha256(r).hexdigest()=='91cb7e264c3cc657153ccab9c8137ef2ae12d96ce5dae670ed29a4a3ed6af9da'
print('Python',sys.version.split()[0],'ROM',sha256(r).hexdigest(),flush=True)
for n,p in PINS.items():
 b=Path(__file__).with_name(n).read_bytes().replace(b'\r\n',b'\n');h=sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();assert h==p;print('pin',n,h)
assert decode(r,0xdbc2).target()==0x243b0 and decode(r,0xdbc6).target()==0x3865a and decode(r,0xdbd2).target()==0xdc0e
assert r[0x32c]&0x80==0
B=0xf8000; END=B+4096; CTRL=0xc39; OUT=0x944; PCI=0xa09; TX=0xa21
P=0xffa41; WD=0xffa27; SYNCR=0xffa04
class Bench(CPU):
 def __init__(self):
  super().__init__(r);self.mmio=[]
 def rb(self,a):
  a&=0xfffff;assert a<len(r) or B<=a<END or a in (P,SYNCR),('read',hex(a));return super().rb(a)
 def wb(self,a,v):
  a&=0xfffff;assert B<=a<END or a in (P,WD),('write',hex(a));
  if a in (P,WD):self.mmio.append((a,v&255))
  return super().wb(a,v)
def run(c,a,end):
 c.jump(a)
 while (pc:=(c.pk<<16)|c.pc)!=end:
  assert c.steps<300,hex(pc);c.step(pc)
 return c.steps
def oracle(buf):
 # Diagnostic mirrors update on change of source versus cached state only.
 req=bool(buf[CTRL]&0x40); old=bool(buf[CTRL]&0x20)
 if req!=old:
  buf[CTRL]=(buf[CTRL]&0xdf)|(0x20 if req else 0);buf[PCI]=(buf[PCI]&0xdf)|(0x20 if req else 0);buf[TX]|=1
 req=bool(buf[CTRL]&0x10); old=bool(buf[CTRL]&8)
 if req!=old:
  buf[CTRL]=(buf[CTRL]&0xf7)|(8 if req else 0);buf[PCI]=(buf[PCI]&0x7f)|(0x80 if req else 0);buf[OUT]=(buf[OUT]&0x7f)|(0 if req else 0x80);buf[TX]|=1
C=Counter();c=Bench()
for seed in (0,0x55,0xaa,0xff):
 for ipl in (0,0xe0):
  for v in range(256):
   c.reset_regs();c._ccr_aux=ipl;c.mem[B:END]=bytes([seed])*4096;c.ram_byte(CTRL,v);c.mmio=[];expected=bytearray(c.mem[B:END]);oracle(expected)
   n=c.call(0x243b0,100);assert c.sp==0x8ffe and c.ccr()&0xe0==ipl and not c.mmio
   assert c.mem[B:END-32]==expected[:-32];assert c.writes <= {B+CTRL,B+OUT,B+PCI,B+TX,END-2,END-1,END-4,END-3}
   C.update(diag_cases=1,diag_steps=n)
  print(f'PASS diag seed={seed:02X} IPL={ipl:02X} all 256 control bytes',flush=True)
for seed in (0,0x55,0xaa,0xff):
 for v in range(256):
  c.reset_regs();c._ccr_aux=0;c.mem[B:END]=bytes([seed])*4096;c.ram_byte(CTRL,v);c.mem[P]=seed;c.mem[SYNCR]=0;c.mmio=[];c.reads=set();c.writes=set()
  expected=bytearray(c.mem[B:END]);expected[TX]|=0x40;expected[CTRL]=(v|0x10)&0xf7;oracle(expected)
  n=run(c,0xdbae,0xdbc6);assert c.mem[B:END-32]==expected[:-32] and c.sp==0x8ffe and c.ccr()&0xe0==0
  assert c.mmio==[(P,seed&0xdf),(P,seed|0x20),(WD,0x55),(WD,0xaa)],c.mmio
  C.update(caller_cases=1,caller_steps=n,watchdog_writes=len(c.mmio))
 print(f'PASS caller seed={seed:02X} all 256 control bytes; stopped before EEPROM',flush=True)
for v in range(256):
 c.reset_regs();c._ccr_aux=0;c.mem[B:END]=bytes([v])*4096;c.mmio=[];c.reads=set();c.writes=set();expected=bytes(c.mem[B:END]);n=run(c,0xdbd2,0xdc0e)
 assert n==1 and c.mem[B:END]==expected and not c.writes and not c.mmio and c.sp==0x8ffe
 C.update(gate_cases=1,gate_steps=n)
assert c.mem[:len(r)]==r
print('TOTAL',dict(C),flush=True)

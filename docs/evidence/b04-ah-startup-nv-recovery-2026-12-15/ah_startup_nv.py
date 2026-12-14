"""Read-only RAM ring qualification of stock AH NvInit. No EEPROM or MMIO."""
from pathlib import Path
from hashlib import sha1,sha256
from collections import Counter
import sys
from cpu16 import decode
from cpu16sim import CPU
PINS={'cpu16sim.py':'6d3b53e241085d4f686af59a06cb5a3c05315d37','cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085','cpu16_isa.json':'7cc7427ae08bd042e4ec007aab8f3458257d5742'}
r=Path(sys.argv[1]).read_bytes();assert len(r)==262144 and sha256(r).hexdigest()=='91cb7e264c3cc657153ccab9c8137ef2ae12d96ce5dae670ed29a4a3ed6af9da'
print('Python',sys.version.split()[0],'ROM',sha256(r).hexdigest())
for n,p in PINS.items():
 b=Path(__file__).with_name(n).read_bytes().replace(b'\r\n',b'\n');h=sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();assert h==p;print('pin',n,h)
assert decode(r,0xdc1e).target()==0xe884 and decode(r,0xe892).target()==0xcb76
B=0xf8000;END=B+4096;RING=0x17f;FLAG=0x18a;VAL=0x187;AGE=0x189
class Bench(CPU):
 def rb(self,a):
  a&=0xfffff;assert a<len(r) or B<=a<END,('read',hex(a));return super().rb(a)
 def wb(self,a,v):
  a&=0xfffff;assert B<=a<END and not B+RING<=a<B+RING+8,('write',hex(a));return super().wb(a,v)
c=Bench(r);C=Counter()
def case(kind,seed,flags,words,expected,valid,ipl):
 c.mem[B:END]=bytes([seed])*4096
 for i,w in enumerate(words):c.ram_word(RING+i*2,w)
 c.ram_byte(FLAG,flags);c.ram_byte(0xf8,seed&0xfe)
 before=bytes(c.mem[B:END]);c.reset_regs();c.set_ccr(ipl<<5)
 n=c.call(0xe884,1000)
 exp=bytearray(before);allowed=set()
 if not flags&128:
  exp[VAL:VAL+2]=expected.to_bytes(2,'big');exp[FLAG]=flags|128|(0 if valid else 16)|(64 if expected>=40000 else 0)
  if expected<40000:exp[AGE]=93
  allowed=set(range(0xf0,0xf9))
  assert bool(c.ram_byte(0xf8)&1)==valid
  assert c.ram_byte(0xf0)==0 and c.ram_byte(0xf1)==4
  assert all(B+RING+i in c.reads for i in range(8))
 else:
  assert n==2 and not any(B+RING<=a<B+RING+8 for a in c.reads)
 assert c.sp==0x8ffe and (c.ccr()&0xe0)==ipl<<5
 diff=[(hex(i),x,y) for i,(x,y) in enumerate(zip(c.mem[B:END-32],exp[:-32])) if x!=y and i not in allowed];assert not diff,diff[:10]
 assert all((a-B in allowed or a-B in {VAL,VAL+1,AGE,FLAG} or a>=END-32) for a in c.writes)
 C.update({kind+'_cases':1,kind+'_steps':n})
 print(f'PASS {kind} seed={seed:02X} flags={flags:02X} IPL={ipl} result={c.ram_word(VAL):04X} steps={n}')
# All already-initialized flag bytes across four background fills. No ring access.
for seed in (0,0x55,0xaa,0xff):
 for f in range(128,256):case('initialized',seed,f,(10,11,12,13),None,None,7 if seed&1 else 0)
# Ordinary sequential histories, four positions, boundary of saturation and word limit.
for seed in (0,0x55,0xaa,0xff):
 for f in range(128):
  for pos in range(4):
   for end in (4,100,39999,40000,40001,65535):
    w=[0]*4
    for j in range(4):w[(pos-j)%4]=end-j
    case('ordered',seed,f,w,end,True,7 if seed&1 else 0)
# No adjacent increments, explicitly cleared scratch bit. No stale-bit exploration.
for seed in (0,0x55,0xaa,0xff):
 for f in range(128):
  for v in (0,1,39999,40000):case('flat',seed,f,(v,)*4,v,False,7 if seed&1 else 0)
assert c.mem[:len(r)]==r
print('TOTAL',dict(C))

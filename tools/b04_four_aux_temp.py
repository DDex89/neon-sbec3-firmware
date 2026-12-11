"""Original ROM auxiliary sensor startup; stop before IacResetBaro if called."""
from pathlib import Path
from hashlib import sha1,sha256
from collections import Counter
import sys
from cpu16 import decode
from cpu16sim import CPU
PINS={'cpu16sim.py':'6d3b53e241085d4f686af59a06cb5a3c05315d37','cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085','cpu16_isa.json':'7cc7427ae08bd042e4ec007aab8f3458257d5742'}
ROMS={'05269833AI':'37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd','05269834AJ':'936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3','05293190AC':'f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea','05032017AA':'0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4'}
B=0xf8000;END=0xf9000
class Bench(CPU):
 def rb(self,a):
  a&=0xfffff;assert a<self.rom_size or B<=a<END,('read',hex(a));return super().rb(a)
 def wb(self,a,v):
  a&=0xfffff;assert B<=a<END,('write',hex(a));return super().wb(a,v)
def interp(points,raw):
 if raw<=points[0][0]:return points[0][1]
 if raw>=points[-1][0]:return points[-1][1]
 for (x0,y0),(x1,y1) in zip(points,points[1:]):
  if x0<=raw<=x1:
   n=(raw-x0)*abs(y1-y0)//(x1-x0)
   return y0+(n if y1>=y0 else -n)
 raise AssertionError(raw)
def run(name,r):
 g=int(name=='05032017AA');d=0x3e*g
 start=0xd8d6+d;call=0xd96e+d;skip=0xd972+d
 sites=[0xd8ee+d,0xd928+d,0xd93c+d]
 assert all(decode(r,p).target()==0xc08e for p in sites)
 assert decode(r,call).mn=='JSR'
 assert not(r[0x330]&5 or r[0x333]&0x40 or r[0x33d]&8)
 assert [r[decode(r,p+d).vals[0][1]] for p in (0xd8d6,0xd8de,0xd8e4,0xd90e,0xd914)]==[224,251,3,250,5]
 acp,btp=[decode(r,p+d).vals[0][1] for p in (0xd8ea,0xd91a)]
 def table(p):
  assert r[p+1]==0x80;return [(r[p+2+2*i],r[p+3+2*i]) for i in range(r[p])]
 aT=table(acp);bT=table(btp)
 assert aT==[(9,0),(240,255)]
 assert bT==[(0,213),(47,173),(75,158),(100,148),(130,138),(160,128),(189,118),(222,103),(241,88),(255,71)]
 print('TABLES',name,hex(acp),aT,hex(btp),bT,'options',r[0x330:0x334].hex(),hex(r[0x33d]),flush=True)
 counts=Counter()
 def audit(ac,bt,marker,seed):
  c=Bench(r);c.mem[B:END]=bytes([seed])*4096;c.ram_word(6,marker);c.ram_byte(0xa87+4*g,ac);c.ram_byte(0xa59+5*g,bt)
  before=bytearray(c.mem[B:END]);sp=c.sp;c.jump(start);calls=[]
  while (pc:=(c.pk<<16)|c.pc) not in (call,skip):
   assert c.steps<1000,hex(pc)
   if pc in sites:calls.append((pc,c.ix,c.a))
   c.step(pc)
  av=3<=ac<251;bv=5<=bt<=250;a=interp(aT,ac) if av else 224;b=interp(bT,bt) if bv else 190
  expected=[]
  if av:expected.append((sites[0],acp,ac))
  if bv:expected.append((sites[1],btp,bt))
  assert calls==expected,(name,calls,expected)
  before[0xa88+4*g]=a;before[0xa5a+5*g]=before[0xa5e+5*g]=b
  if marker==0x4ab6:before[0x194]=b
  if av:before[0xc5d]=a
  if bv:before[0xc5d]=b
  assert pc==(call if marker==0x4ab6 else skip),(marker,hex(pc))
  assert c.mem[B:END-32]==before[:-32],(name,ac,bt,marker,[(hex(i),x,y) for i,(x,y) in enumerate(zip(c.mem[B:END-32],before[:-32])) if x!=y][:20])
  assert c.mem[:len(r)]==r and c.sp==sp and c.ccr()&0xe0==0xe0
  counts.update(cases=1,steps=c.steps,lookups=len(calls),ac_default=int(not av),bt_default=int(not bv),iac_call_gate=int(pc==call),iac_skip=int(pc==skip))
  print(f'PASS {name} AC={ac:02X}->{a:02X} BAT={bt:02X}->{b:02X} marker={marker:04X} seed={seed:02X} lookup={len(calls)} steps={c.steps} stop={pc:05X}')
 for marker in (0x4ab5,0x4ab6):
  for raw in range(256):audit(raw,255-raw,marker,0x55)
 for marker in (0x4ab4,0,0xffff):
  for ac,bt in ((2,4),(3,5),(250,250),(251,251)):audit(ac,bt,marker,0xa5)
 print('ROM TOTAL',name,dict(counts),flush=True);return counts
if __name__=='__main__':
 print('Python',sys.version.split()[0],flush=True)
 for n,p in PINS.items():
  raw=Path(__file__).with_name(n).read_bytes().replace(b'\r\n',b'\n');h=sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest();assert h==p;print('pin',n,h,flush=True)
 assert len(sys.argv)==5;total=Counter()
 for (name,h),path in zip(ROMS.items(),sys.argv[1:]):
  r=Path(path).read_bytes();assert len(r)==262144 and sha256(r).hexdigest()==h;print('ROM',name,h,flush=True);total.update(run(name,r))
 print('TOTAL',dict(total),flush=True)

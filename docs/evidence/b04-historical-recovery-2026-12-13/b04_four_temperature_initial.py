"""Offline original-ROM ECT/IAT startup conversion, independent table oracle."""
from pathlib import Path
from hashlib import sha1,sha256
from collections import Counter
import sys
from cpu16 import decode
from cpu16sim import CPU
PINS={'cpu16sim.py':'6d3b53e241085d4f686af59a06cb5a3c05315d37','cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085','cpu16_isa.json':'7cc7427ae08bd042e4ec007aab8f3458257d5742'}
ROMS={'05269833AI':'37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd','05269834AJ':'936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3','05293190AC':'f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea','05032017AA':'0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4'}
B=0xf8000; END=0xf9000; IO=0xf9012
class Bench(CPU):
 def rb(self,a):
  a&=0xfffff;assert a<self.rom_size or B<=a<END or a==IO,('read',hex(a),hex(self.ins.addr));return super().rb(a)
 def wb(self,a,v):
  a&=0xfffff;assert B<=a<END,('write',hex(a),hex(self.ins.addr));return super().wb(a,v)
def interp(points,raw):
 if raw<=points[0][0]:return points[0][1]
 if raw>=points[-1][0]:return points[-1][1]
 for (x0,y0),(x1,y1) in zip(points,points[1:]):
  if x0<=raw<=x1:return y0-(raw-x0)*(y0-y1)//(x1-x0)
 raise AssertionError(raw)
def run(name,r):
 g=name=='05032017AA';d=0x3e*g;start=0xd83c+d;stop=0xd8d6+d
 sites=[0xd85e+d,0xd878+d,0xd888+d,0xd8b2+d]
 assert all(decode(r,p).target()==0xc08e for p in sites)
 hot,cold,init2,init=[decode(r,p+d).vals[0][1] for p in (0xd850,0xd85a,0xd874,0xd884)]
 assert (hot,cold,init2,init)==({'05269833AI':(0x7057,0x7047,0x1534,0x57d),'05269834AJ':(0x7057,0x7047,0x1534,0x57d),'05293190AC':(0x7057,0x7047,0x15c0,0x609),'05032017AA':(0x705b,0x704b,0x1a5f,0x583)}[name])
 def table(p):
  n=r[p];assert r[p+1]==0x80;return [(r[p+2+2*i],r[p+3+2*i]) for i in range(n)]
 T={p:table(p) for p in (hot,cold,init2,init)}
 assert T[hot]==[(66,255),(87,241),(197,181),(255,141)] and T[cold]==[(0,211),(83,171),(215,120),(230,110),(241,100),(246,94),(255,73)]
 for p,t in T.items():print('TABLE',name,hex(p),t,flush=True)
 assert [r[decode(r,p+d).vals[0][1]] for p in (0xd83c,0xd844,0xd84a,0xd890,0xd898,0xd89e,0xd8c2,0xd8cc)]==[174,253,26,174,253,26,255,255]
 assert decode(r,0xc1a0).mn=='STAA';lookup=decode(r,0xc1a0).vals[0][1];assert lookup==0xc5d
 def temperature(raw,rangebit):return interp(T[cold if rangebit else hot],raw) if 26<=raw<253 else 174
 counts=Counter(); outputs=set()
 def audit(er,ar,mode,initial):
  c=Bench(r);c.mem[B:END]=b'\x55'*4096;c.ram_byte(0xa6c+4*g,er);c.ram_byte(0xa61+5*g,ar);c.ram_byte(0x6c7,initial);c.mem[IO]=mode
  before=bytearray(c.mem[B:END]);sp=c.sp;c.jump(start);calls=[]
  while (pc:=(c.pk<<16)|c.pc)!=stop:
   assert c.steps<1000,hex(pc)
   if pc in sites:calls.append((pc,c.ix,c.a))
   c.step(pc)
  et=temperature(er,mode&8);at=temperature(ar,mode&16);x=et if 26<=er<253 else er;v2=interp(T[init2],x);v1=interp(T[init],et)
  expected=[]
  if 26<=er<253:expected.append((sites[0],cold if mode&8 else hot,er))
  expected.extend([(sites[1],init2,x),(sites[2],init,et)])
  if 26<=ar<253:expected.append((sites[3],cold if mode&16 else hot,ar))
  assert calls==expected,(name,calls,expected)
  for off in (0xa6a,0xa6e,0xa6d,0xa68):before[off+4*g]=et
  before[0xa62+5*g]=at;before[0x803]=at;before[0xa6b+4*g]=v2;before[0xc00]=v1;before[lookup]=at if 26<=ar<253 else v1
  gate=et==at==255;before[0x6c7]=initial|(8 if gate else 0)
  assert c.mem[B:END-32]==before[:-32],(name,er,ar,mode,[(hex(i),a,b) for i,(a,b) in enumerate(zip(c.mem[B:END-32],before[:-32])) if a!=b][:20])
  assert c.mem[:len(r)]==r and c.sp==sp and c.ccr()&0xe0==0xe0 and c.mem[IO]==mode
  counts.update(cases=1,steps=c.steps,lookups=len(calls),ect_default=int(not 26<=er<253),iat_default=int(not 26<=ar<253),hot_gate=int(gate),hot_bit=int(bool(c.ram_byte(0x6c7)&8)))
  outputs.add((v2,v1));print(f'PASS {name} ECT={er:02X}->{et:02X} IAT={ar:02X}->{at:02X} range={mode:02X} init={v2:02X}/{v1:02X} flags={initial:02X}->{c.ram_byte(0x6c7):02X} lookup={len(calls)} steps={c.steps} stop={pc:05X}')
 for mode in (0,8,16,24):
  for raw in range(256):audit(raw,255-raw,mode,0x40)
 for er,ar in ((26,26),(66,66),(67,66),(66,67),(25,26),(26,253),(253,253)):
  for initial in (0x40,0x48):audit(er,ar,0,initial)
 print('ROM TOTAL',name,dict(counts),'init pairs',sorted(outputs),flush=True);return counts
if __name__=='__main__':
 print('Python',sys.version.split()[0],flush=True)
 for n,p in PINS.items():
  b=Path(__file__).with_name(n).read_bytes().replace(b'\r\n',b'\n');h=sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();assert h==p;print('pin',n,h,flush=True)
 assert len(sys.argv)==5;total=Counter()
 for (name,h),path in zip(ROMS.items(),sys.argv[1:]):
  r=Path(path).read_bytes();assert len(r)==262144 and sha256(r).hexdigest()==h;print('ROM',name,h,flush=True);total.update(run(name,r))
 print('TOTAL',dict(total),flush=True)

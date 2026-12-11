"""Offline original-ROM reset setup, stop before device transfer. No physical MMIO."""
from pathlib import Path
from hashlib import sha1,sha256
import sys
from cpu16sim import CPU
from cpu16 import decode
PINS={'cpu16sim.py':'6d3b53e241085d4f686af59a06cb5a3c05315d37','cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085','cpu16_isa.json':'7cc7427ae08bd042e4ec007aab8f3458257d5742'}
ROMS={'05269833AI':'37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd','05269834AJ':'936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3','05293190AC':'f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea','05032017AA':'0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4'}
B=0xf8000; RSR=0xffa07
COUNTER_SHA='6a52cbceda040b1f9c3eee7a9b2804ad32d9e3be70ab710e23e5c976918bf54f'
def w(a,v):return [(B+a,v>>8),(B+a+1,v&255)]
def b(a,v):return [(B+a,v)]
def expected(r,g,pa):
 s=w(0x7a24,7)+w(0x7a22,0x338)+b(0x7a21,0x94)+w(0x7a44,0xff)+w(0x7a46,0)+w(0x7a48,5)+w(0x7a4c,5)+w(0x7a50,0x400)+w(0x7a54,0xff90)
 for a in range(0x7a58,0x7a75,4):s+=w(a,0)
 s+=b(0x7a41,0)+b(0x7a19,0)+w(0x7a4a,0x6bb0 if g and r[0x32e]&2 else 0x6830)+w(0x7a4e,0x7030)+w(0x7a56,0x7870)+w(0x7a52,0)
 for a in range(0x7a5a,0x7a77,4):s+=w(a,0)
 s+=b(0x7a17,0xfc)+b(0x7a15,0)+b(0x7a1f,0x14)+b(0x7a1d,0xe0)
 s+=w(0x7900,7)+w(0x7904,0xb340)+b(0x7906,0x78)+b(0x7908,8)
 s+=b(0x790c,(0x65 if pa else 0x75) if r[0x32a]&0xe0 else 0x55)+b(0x791e,0x2a|bool(r[0x32b]&0x20))+b(0x791f,0xa9 if r[0x337]&0x80 else 0x29)+b(0x7920,5|(0 if r[0x32b]&0x80 else 2)|(0x80 if r[0x337]&0x80 else 0))+b(0x7921,0x12)+b(0x7924,0xfb)
 assert not r[0x335]&4 # exact stock configurations only
 s+=w(0x100c,3 if r[0x32e]&4 else 0x803)+w(0x7c00,0x4089)+b(0x7c04,0x1b)+b(0x7c05,0xfe)+b(0x7c15,0xf8)+b(0x7c17,0xfe)
 q=0x38260+(8 if g else 0)
 s += [(0xffd40+i,r[q+i]) for j in range(14,-1,-2) for i in (j,j+1)]
 s+=b(0x7c16,0x7b)+w(0x7c18,0x8108)+w(0x7c1a,0x32)+w(0x7c1c,0)+b(0x7c1e,0)+b(0x7a41,0)+b(0x7a41,0x20)+b(0x7a27,0x55)+b(0x7a27,0xaa)
 return s
class Bench(CPU):
 def __init__(self,r,allowed):
  super().__init__(r);self.mm=[];self.allowed=allowed;self.rsr_reads=0
 def rb(self,a):
  a&=0xfffff;assert a<len(self.rom) or B<=a<B+4096 or a in self.allowed,('read',hex(a),hex(self.ins.addr))
  if a==RSR:self.rsr_reads+=1
  return super().rb(a)
 def wb(self,a,v):
  a&=0xfffff;assert B<=a<B+4096 or a in self.allowed,('write',hex(a),hex(self.ins.addr))
  if a in self.allowed:self.mm.append((a,v&255))
  return super().wb(a,v)
def count(v,rsr,hi,lo):return (min(15,(v>>4)+bool(rsr&hi))<<4)|min(15,(v&15)+bool(rsr&lo))
def case(r,g,marker,pa,rsr,x,y):
 e=expected(r,g,pa); c=Bench(r,{a for a,v in e}|{RSR,0xffa04});c.rom=r
 c.ram_word(6,marker);c.ram_byte(0xa,0xa3 if marker==0x4ab5 else 0x80);c.ram_byte(8,x);c.ram_byte(9,y);c.ram_byte(0x945+2*g,0xd5);c.ram_byte(0x94a+2*g,0xe3)
 c.mem[RSR]=rsr;c.mem[0xffa04]=0x7f;c.mem[0xff90c]=pa;c.mem[0xff924]=3
 c.mem[0xffd40:0xffd50]=b'\x55'*16;before=bytes(c.mem[B:B+0x2ee]);c.jump(0xd0ee);stop=0xd300 if g else 0xd2f6;calls=[]
 while (p:=(c.pk<<16)|c.pc)!=stop:
  assert c.steps<1000,hex(p)
  if decode(r,p).mn=='JSR':calls.append(p)
  c.step(p)
 assert c.mm==e, ([(i,a,v) for i,(a,v) in enumerate(zip(c.mm,e)) if a!=v][:8],len(c.mm),len(e))
 assert c.rsr_reads==4 and (c.ram_byte(8),c.ram_byte(9))==(count(x,rsr,0x80,0x20),count(y,rsr,0x10,0x40))
 assert c.ram_word(6)==marker and c.ram_byte(0xa)==before[10] and c.ram_byte(0x945+2*g)==0 and c.ram_byte(0x94a+2*g)==0
 assert {i for i,(a,v) in enumerate(zip(before,c.mem[B:B+0x2ee])) if a!=v}<={8,9}
 assert calls==([0xd2cc,0xd2f4] if g else [0xd2c2,0xd2ea]) and c.sp==0x8ffe and c.ccr()&0xe0==0xe0 and c.mem[:len(r)]==r
 return c.steps,len(c.mm)
def main():
 print('Python',sys.version.split()[0])
 for n,p in PINS.items():
  raw=Path(__file__).with_name(n).read_bytes().replace(b'\r\n',b'\n');h=sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest();assert h==p;print('pin',n,h)
 args=sys.argv[1:]; items=list(ROMS.items())
 if args and args[0]=="--from-f":args=args[1:];items=items[2:]
 elif args and args[0]=="--g":args=args[1:];items=items[3:]
 assert len(args)==len(items)
 total=[0,0,0]
 for (name,h),path in zip(items,args):
  r=Path(path).read_bytes();assert len(r)==262144 and sha256(r).hexdigest()==h;g=name=='05032017AA';d=10 if g else 0
  assert sha256(r[0xd1b8+d:0xd200+d]).hexdigest()==COUNTER_SHA
  assert decode(r,0xd2c2+d).target()==0x38270+(8 if g else 0) and decode(r,0xd2f6+d).target()==0x382f2+(8 if g else 0)
  n=steps=wr=0
  for mask in range(16):
   for marker in (0x4ab5,0x4ab6):
    for pa in (0,0x80):
     for x,y,lo in ((0x0e,0xe0,0),(0xf0,0x0f,15)):
      s,wc=case(r,g,marker,pa,(mask<<4)|lo,x,y);n+=1;steps+=s;wr+=wc
  print(f'PASS {name} {h} {n}/128 steps={steps} writes={wr} RSR_reads={4*n} stop={0xd2f6+d:05X} options='+','.join(f'{r[a]:02X}' for a in (0x32a,0x32b,0x32e,0x335,0x337)),flush=True)
  total=[a+b for a,b in zip(total,(n,steps,wr))]
 print('TOTAL',total,'flat MMIO, no QSPI transfers, no First Main',flush=True)
if __name__=='__main__':main()

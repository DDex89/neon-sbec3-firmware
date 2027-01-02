"""Offline initial Reset composition. No hardware, EEPROM or MainLoop execution."""
from pathlib import Path
from hashlib import sha1,sha256
from collections import Counter
import sys
from cpu16sim import CPU
from b04_four_setup import PINS,ROMS,expected,count,RSR
from b04_four_io_composition import B,END,SCI,BUS,PORT,ADC,io_expected
from b04_four_qspi import E,SPSR,SPCR1,SPCR2,RR1,Q
PREFIX=[(0xffa04,0x7f),(0xffa05,0x80),(0xffa00,0x61),(0xffa01,0x48),(0xffb05,0xff),(0xffb06,0x80),(0xffb07,0),(0xffb00,8),(0xffa41,0),(0xffa41,0x20),(0xffa27,0x55),(0xffa27,0xaa)]
class Bench(CPU):
 def __init__(self,r,g,status,delays,allowed):
  super().__init__(r); self.allowed=allowed;self.g=g;self.status=status;self.delays=delays
  self.events=[];self.sums=[];self.rsr=0;self.bus=[];self.polls=[];self.transfers=[];self.rr=0
 def rb(self,a):
  a&=0xfffff;assert a<self.rom_size or B<=a<END or a in self.allowed,('read',hex(a),hex(self.ins.addr))
  if self.ins.addr==0xc40c:self.sums.append(a)
  if a==RSR:self.rsr+=1
  if a in BUS:self.bus.append(a)
  if a==SPSR and self.ins.addr==0x382a0+8*self.g:
   self.polls[-1]+=1
   if self.polls[-1]==self.delays[len(self.polls)-1]:
    self.mem[SPSR]|=128
    if len(self.polls)==1:self.mem[RR1:RR1+2]=bytes([0xa5,self.status])
  if a in (RR1,RR1+1):self.rr+=1
  return super().rb(a)
 def wb(self,a,v):
  a&=0xfffff;assert B<=a<END or a in self.allowed,('write',hex(a),hex(self.ins.addr))
  self.events.append((a,v&255));super().wb(a,v)
  if a==SPCR1 and self.ins.addr==0x38296+8*self.g:
   sel=self.rw(SPCR2);k=sel&255;self.transfers.append((sel,self.rw(0xffd20+2*k),self.mem[0xffd40+k]));self.polls.append(0)
 def peripheral(self):return [(a,v) for a,v in self.events if not B<=a<END]
def case(r,g,seed,match,status,first,second):
 pa=0x80 if seed else 0;rsr=0xf0 if seed else 0x20
 setup=expected(r,g,pa);io=io_expected(r);allowed={a for a,v in PREFIX+setup+SCI+io}|set(BUS)|Q|{RR1,RR1+1,RSR,PORT,ADC}
 c=Bench(r,g,status,(first,second),allowed)
 c.mem[B:END]=bytes((seed+17*i)&255 for i in range(4096));c.mem[B+0xf0:B+0x100]=bytes(16)
 check=sum(c.mem[B+10:B+0x2ee])&65535;c.ram_word(6,(check+(not match))&65535)
 c.mem[RSR]=rsr;c.mem[0xff90c]=pa;c.mem[0xff924]=3;c.mem[SPSR]=0x11;c.mem[RR1:RR1+2]=bytes([0x5c,status]);c.mem[ADC]=0x99
 for i,a in enumerate(BUS):c.mem[a]=(seed+i*37)&255
 initial=bytes(c.mem[B:END]);e=bytearray(initial);bus_before=bytes(c.mem[a] for a in BUS)
 marker=0x4ab5 if match else 0x4ab6;d=10*g
 e[6:8]=marker.to_bytes(2,'big');e[10]=(e[10]|2) if match else 0x80;e[0xc5d:0xc5f]=check.to_bytes(2,'big')
 points={};qevents=None;pre_marker=None;marker_events_start=None
 stop=(0xd538+20*g) if match else (0xd458+d)
 c.jump(0xd08c)
 while (pc:=(c.pk<<16)|c.pc)!=stop:
  assert c.steps<15000,hex(pc)
  if pc==0xd0ee:
   assert c.sums==list(range(B+10,B+0x2ee)) and c.peripheral()==PREFIX
   assert c.mem[B:END-32]==e[:-32] and c.sp==0x8ffe;points['retention']=c.steps
  if pc==0xd2f6+d:
   e[8]=count(e[8],rsr,0x80,0x20);e[9]=count(e[9],rsr,0x10,0x40);e[0x945+2*g]=0;e[0x94a+2*g]=0
   assert c.peripheral()==PREFIX+setup and c.rsr==4
   assert c.mem[B:END-32]==e[:-32] and c.sp==0x8ffe;points['setup']=c.steps
  if pc==0xd2fa+d:
   two=not(status&1) and bool(status&12);ds=[first]+([second] if two else []);counts=[255 if x is None else x for x in ds];timeouts=sum(x is None for x in ds)
   assert c.transfers==[(0x101,0x500,0x4b)]+([(0x202,0x100,0x4b)] if two else []) and c.polls==counts and c.rr==2
   if timeouts:e[0x6b6]|=2
   assert c.mem[B:END-32]==e[:-32] and c.sp==0x8ffe and c.mem[SPSR]==0x11
   qevents=c.peripheral();points['qspi']=c.steps
  if pc==0xd318+d:
   assert c.peripheral()==qevents+SCI and c.mem[B:END-32]==e[:-32];points['sci']=c.steps
  if pc==0xd432+d:
   assert c.peripheral()==qevents+SCI+io and c.mem[B:END-32]==e[:-32] and c.bus==BUS
   pre_marker=bytes(c.mem[B:END]);marker_events_start=len(c.events);points['io']=c.steps
  c.step(pc)
 assert len(points)==5 and pre_marker is not None and c.sp==0x8ffe and c.ccr()&0xe0==0xe0 and c.mem[:len(r)]==r
 exp=bytearray(pre_marker);exp[10]&=0xef;writes=[(B+10,exp[10])]
 if match:
  exp[0x2ee:]=bytes(4096-0x2ee);writes += [(PORT,0),(ADC,0x30)]+[(a,0) for a in range(B+0x2ee,END)]
  assert c.mem[PORT]==0 and c.mem[ADC]==0x30 and c.ix==0x9000
 else:
  exp[0:2]=pre_marker[0xf0:0xf2];exp[4:6]=pre_marker[0xf2:0xf4];exp[2:4]=pre_marker[0xf4:0xf6];exp[8:10]=b'\0\0';writes += [(B+i,exp[i]) for i in (0,1,4,5,2,3,8,9)]
  assert c.mem[PORT]==0 and c.mem[ADC]==0x99
 assert c.mem[B:END]==exp and c.events[marker_events_start:]==writes and bytes(c.mem[a] for a in BUS)==bus_before
 return Counter(cases=1,warm=int(match),cold=int(not match),steps=c.steps,checksum_reads=len(c.sums),rsr_reads=c.rsr,bus_reads=len(c.bus),transfers=len(c.transfers),polls=sum(c.polls),timeouts=timeouts,writes=len(c.events)),points,stop

def main():
 print('Python',sys.version.split()[0],flush=True)
 for n,p in PINS.items():
  b=Path(__file__).with_name(n).read_bytes().replace(b'\r\n',b'\n');h=sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();assert h==p;print('pin',n,h,flush=True)
 for n in ('b04_four_setup.py','b04_four_io_composition.py','b04_four_qspi.py'):
  print('reused oracle',n,sha256(Path(__file__).with_name(n).read_bytes()).hexdigest(),flush=True)
 assert len(sys.argv)==5;total=Counter()
 for (name,h),path in zip(ROMS.items(),sys.argv[1:]):
  r=Path(path).read_bytes();assert len(r)==262144 and sha256(r).hexdigest()==h;g=int(name=='05032017AA');t=Counter()
  for seed in (0,0x55):
   for match in (True,False):
    for status,first,second in ((0,1,3),(4,3,3),(0,None,3),(4,1,None)):
     v,points,stop=case(r,g,seed,match,status,first,second);t.update(v)
     print(f'PASS {name} seed={seed:02X} match={match} status={status:02X} delays={first},{second} stop={stop:05X} {dict(v)} checkpoints={points}',flush=True)
  print('ROM TOTAL',name,h,dict(t),flush=True);total.update(t)
 print('TOTAL',dict(total),flush=True)
if __name__=='__main__':main()

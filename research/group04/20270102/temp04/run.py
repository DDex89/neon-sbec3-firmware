from scan import im
from cpu16sim import CPU
import hashlib,csv
if not __debug__:raise RuntimeError()
assert hashlib.sha256(im).hexdigest()=='0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4'
assert im[0x330]==34 and im[0x32e]==62 and im[0x4e6:0x4ea]==bytes([57,55,58,57])
c=CPU(im);r=memoryview(c.mem)[0xf8000:0xf9000]
def start(s,x):
 c.reset_regs();r[:]=bytes(4096);c.iy=0x89a4;c.yk=15
 r[0x9a6:0x9a8]=x.to_bytes(2,'big')
 c.call({16:0x31586,23:0x316ee,26:0x315a4}[s],100)
def block(pc,*ends):
 c.jump(pc)
 for _ in range(80):
  a=(c.pk<<16)|c.pc
  if a in ends:return a
  c.step(a)
 raise RuntimeError()
w=csv.writer(open('temp04/flags.csv','w'));w.writerow(['input','signed','mask','fault_mask'])
for x in range(256):
 start(23,x<<8);y=x*115//256-10
 assert r[0x9c1]==y%256
 block(0x3a08c,0x3a0c0);v=r[0xf2]
 assert v==8*(y>=58)+4*(y>57)+2*(y>=57)+(y>55)
 r[0x6be]|=2;block(0x3a08c,0x3a0c0);assert not r[0xf2]
 w.writerow([x,y,v,0])
 start(16,x*4);assert r[0xa20]==x and r[0xa21]==2
 assert block(0x2c42a,0x2c4b2,0x2c48e)==0x2c4b2
 r[0xa5e]=255-x;block(0x2c6ee,0x2c708);assert c.a==255-x
 start(26,x*257);assert c.rw(0xf8a1e)==257*x and r[0xa21]==0
assert c.mem[:len(im)]==im
print('OK')

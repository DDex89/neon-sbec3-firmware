"""Selected native Family C EEPROM transactions; synthetic QSPI, no timing or IRQ."""
from hashlib import sha256
from itertools import product
from pathlib import Path
from cpu16sim import CPU

HASHES = {'05007038':'82581758ea9cfbe3f45e01e27b425a1569caa99b6170c1f88fd6cdab9694f651',
          '05293148AA':'1c39aaef1f4702d2c4aeb1c35612083495a25a243705c62e99df11ba4ecb3951'}
ADDR, DATA, FLAGS, CURSOR, DELAY = 0x5fa,0x5fc,0x5fe,0x5ff,0x602
SERVICE, QUEUE = 0x1ed14,0x1ebe0

class Fixture(CPU):
    def __init__(self,image):
        super().__init__(image,ram_size=0x800)
        self.ee=bytearray([0x5a]*512)
        self.programs=[]
        self.selector=0
        self.fail=None
        self.status=0
        self.corrupt=False
    def wb(self,a,v):
        super().wb(a,v)
        if a!=0xffc1d: return
        self.selector=self.mem[0xffc1c]*256+self.mem[0xffc1d]
        if self.selector in (0x605,0x705) and self.fail!=self.selector:
            a=((self.mem[0xffd2a]>>3)&1)*256+self.mem[0xffd2b]
            data=bytes([self.mem[0xffd2d]])
            if self.selector==0x705: data+=bytes([self.mem[0xffd2f]])
            assert a+len(data)<=512
            self.ee[a:a+len(data)]=data
            self.programs.append((a,data))
    def rb(self,a):
        if a==0xffc1f:
            self.reads.add(a)
            return 0 if self.fail==self.selector else 0x80
        if a==0xffd03: return self.status
        if a in (0xffd12,0xffd13):
            base=((self.mem[0xffd30]>>3)&1)*256+self.mem[0xffd31]
            return self.ee[(base+a-0xffd12)%512] ^ (0xff if self.corrupt else 0)
        return super().rb(a)
    def request(self,a,word):
        self.ram_word(ADDR,a);self.ram_word(DATA,0xa73c)
        self.ram_byte(FLAGS,0xc0 if word else 0x80)
        self.ram_byte(CURSOR,0xff)
    def run(self,entry=SERVICE):
        self.call(entry)

def audit(image):
    rows=[int.from_bytes(image[i:i+2],'big') for i in range(0x1ea80,0x1ebe0,4)]
    split=0
    for a,word in product(range(512),(False,True)):
        c=Fixture(image);c.request(a,word);c.run()
        crossing=word and a%4==3
        payload=b'\xa7\x3c' if word and not crossing else b'\xa7'
        assert c.programs==[(a,payload)],(a,word,c.programs)
        assert c.ram_byte(FLAGS)==(0xb0 if crossing else 0xe0 if word else 0xa0)
        c.run()
        expected=(0x10 if crossing else 0)|(2 if a in rows else 0)
        assert c.ram_word(ADDR)==0xffff and c.ram_byte(FLAGS)==expected,(a,word,hex(c.ram_byte(FLAGS)))
        if a in rows: assert c.ram_byte(CURSOR)==(rows.index(a)-1)&255
        c.run();assert c.programs==[(a,payload)]
        split+=crossing
    # Selected failure cases, no ReportFault bypass: preexisting P1696 explicitly seeded.
    failures=0
    for a,word,mode in product((0,0x97,0xc4,0x1ff),(False,True),('enable','program','busy','mismatch')):
        c=Fixture(image);c.request(a,word);c.ram_byte(0x223,2)
        if mode=='enable': c.fail=0x404
        if mode=='program': c.fail=0x605 if not word or a%4==3 else 0x705
        c.run()
        if mode in ('busy','mismatch'):
            if mode=='busy':
                c.status=1;c.run();assert c.ram_byte(FLAGS)&1
            else: c.corrupt=True
            c.run()
        assert c.ram_word(ADDR)==0xffff and not(c.ram_byte(FLAGS)&0xa1),(a,word,mode)
        failures+=1
    # Real producer -> write -> readback queue -> real next producer, selected order.
    c=Fixture(image);c.ram_byte(0x5b3,4);c.run(0x10158)
    assert c.ram_word(ADDR)==0x97 and c.ram_word(DATA)==0x4ab5
    c.run();c.run();assert c.ee[0x97:0x99]==b'\x4a\x5a' and c.ram_byte(FLAGS)==0x12
    c.run(QUEUE);assert c.ram_byte(FLAGS)==0x10 and c.ram_byte(0x5b7)==0x4a
    c.ram_word(0x11c,0x1234);c.ram_byte(0x11f,0x20);c.run(0x7df8)
    assert c.ram_word(ADDR)==0xc4 and c.ram_byte(FLAGS)==0xd0
    c.run();assert c.programs[-1]==(0xc5,b'\x34\x34'),c.programs
    c.run();assert c.ee[0xc4:0xc7]==b'\x5a\x34\x34'
    # Controls with clean flags, and key-off scheduling after new write setup.
    c=Fixture(image);c.ram_word(0x11c,0x1234);c.ram_byte(0x11f,0x20);c.run(0x7df8);c.run();c.run()
    assert c.programs==[(0xc4,b'\x12\x34')]
    for delay in range(1,9):
        c=Fixture(image);c.request(0xc4,True);c.ram_byte(DELAY,delay);c.run();c.run(QUEUE)
        assert c.ram_byte(DELAY)==8
        c.ram_byte(0x800,8);c.run(0x75fc);assert c.ram_byte(DELAY)==7
    return 1024,split,failures,2,8

if __name__=='__main__':
    for name,h in HASHES.items():
        image=Path('build',name+'.bin').read_bytes();assert sha256(image).hexdigest()==h
        print(name,audit(image),flush=True)

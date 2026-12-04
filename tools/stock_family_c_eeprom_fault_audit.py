"""Family C selected native EEPROM failure paths; no electrical QSPI or IRQ model."""
from hashlib import sha256
from pathlib import Path
from itertools import product
from stock_family_c_eeprom_write_audit import Fixture, HASHES, ADDR, DATA, FLAGS, QUEUE

class FailureFixture(Fixture):
    def __init__(self,image):
        super().__init__(image)
        self.suppress_program=False
        self.read_timeouts=0
    def wb(self,a,v):
        old=self.ee[:] if self.suppress_program else None
        n=len(self.programs)
        super().wb(a,v)
        if old is not None and len(self.programs)!=n: self.ee[:]=old
        if a==0xffc1d and self.selector==0x908 and self.fail==0x908:
            self.read_timeouts+=1

def timeout(image):
    count=direct=retry=0
    for word,a,values in [(False,0xc4,range(256)),(True,0x97,range(256)),(True,0xc4,(0,1,7,8,9,0xff,0x100,0x108,0xffff))]:
        for value in values:
            c=FailureFixture(image);c.suppress_program=True
            data=value if word and a==0xc4 else value<<8
            c.request(a,word);c.ram_word(DATA,data);c.run()
            c.fail=0x908;c.run()
            match=(data==8 if word and a==0xc4 else value==0)
            assert c.read_timeouts==1 and c.ee==bytearray([0x5a]*512)
            if match:
                assert c.ram_word(ADDR)==0xffff and not(c.ram_byte(FLAGS)&0xa1)
                assert not(c.ram_byte(0x238) or c.ram_byte(0x239))
                direct+=1
            else:
                # Word low-byte mismatch takes busy/retry path first.
                if word and a==0xc4 and data>>8==0:
                    assert c.ram_byte(FLAGS)&1 and not(c.ram_byte(FLAGS)&0x40);c.run()
                    assert c.read_timeouts==2 and c.ram_word(ADDR)==0xffff and not(c.ram_byte(0x238) or c.ram_byte(0x239))
                    retry+=1
                else:
                    assert c.ram_word(ADDR)==0xffff and c.ram_byte(0x238)==0x31
                    assert c.ram_byte(0x23a)==1
            count+=1
    return count,direct,retry

def pending(image):
    # All use actual write-enable timeout, native ReportFault and FaultPendingAge.
    for mode in ('free','second','full','age'):
        c=FailureFixture(image);c.fail=0x404
        if mode in ('second','full'):
            c.ram_byte(0x238,0x20);c.ram_byte(0x23a,50)
        if mode=='full':
            c.ram_byte(0x239,0x21);c.ram_byte(0x23b,50)
        for i in range(12):
            c.request(0xc4,False);c.run()
            mature=mode in ('free','second') and i>=8
            assert bool(c.ram_byte(0x223)&2)==mature,(mode,i)
            assert bool(c.ram_byte(0x154)&2)==mature,(mode,i)
            if mode=='age':
                c.run(0x19b34);assert c.ram_byte(0x238)==c.ram_byte(0x23a)==0
            if mode=='full':
                assert (c.ram_byte(0x238),c.ram_byte(0x239))==(0x20,0x21)
            if mode=='second' and i<8: assert c.ram_byte(0x23b)==i+1
    return 48

def repeat(image):
    for clear in (False,True):
        c=FailureFixture(image);c.ram_byte(0x5b3,4)
        c.run(0x10158);c.run();c.run(QUEUE);c.run();c.run(QUEUE)
        assert c.ram_byte(FLAGS)==0x10 and c.ram_byte(0x5b3)==6
        if clear:
            # Independent native diagnostic read helper clears the stale flag.
            c.d=0x97;c.run(0x1ea48);assert c.ram_byte(FLAGS)==0
        c.run(0x10158);assert c.ram_word(ADDR)==9
        c.run();c.run()
        assert c.programs==[(0x97,b'\x4a'),(9,b'\x00') if clear else (10,b'\xb5')]
    return 2

if __name__=='__main__':
    for name,h in HASHES.items():
        image=Path('build',name+'.bin').read_bytes();assert sha256(image).hexdigest()==h
        print(name,'timeout',timeout(image),'pending',pending(image),'repeat',repeat(image),flush=True)

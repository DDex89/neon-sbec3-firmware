"""Selected Family C reset publication and SRI continuation, supplied persistence."""
from hashlib import sha256
from itertools import product
from pathlib import Path
from stock_family_c_eeprom_write_audit import Fixture, HASHES, ADDR, DATA, FLAGS

class Ring(Fixture):
    def __init__(self,image,words):
        super().__init__(image)
        self.words=words
        self.refresh()
    def refresh(self):
        self.mem[0xffd18:0xffd20]=b''.join(w.to_bytes(2,'big') for w in self.words)
    def wb(self,a,v):
        super().wb(a,v)
        if a==0xffc1d and self.selector==0xf0b:
            self.refresh() # supplied QSPI receive words, not electrical persistence


def oracle(words):
    candidates=[(w,i) for i,w in enumerate(words) if (w-words[(i-1)%4])&0xffff==1]
    return (max(candidates)[0],(max(candidates)[1]+1)%4) if candidates else (words[0],1)


def until(c,entry,stops,limit=20000):
    c.jump(entry)
    for _ in range(limit):
        pc=c.pk*65536+c.pc
        if pc in stops:return pc
        c.step(pc)
    raise AssertionError(hex(pc))


def audit(image):
    count=firstdiff=rollover=0
    for pos,old,mode,warm in product(range(4),(0x2ff,0xffff),('old','new','hi','lo'),(False,True)):
        words=[0]*4
        for j in range(4):words[(pos-j)%4]=(old-j)&0xffff
        slot=(pos+1)%4;new=(old+1)&0xffff;prior=words[slot]
        words[slot]={'old':prior,'new':new,'hi':(new&0xff00)|(prior&255),'lo':(prior&0xff00)|(new&255)}[mode]
        value,nextslot=oracle(words)
        c=Ring(image,words);c.ram_word(6,0x4ab5 if warm else 0x4ab6);c.ram_word(0x2d,old)
        stop=until(c,0x6d6a,{0x6dc0,0x6e18})
        assert stop==(0x6e18 if warm else 0x6dc0)
        assert c.ram_word(0x2d)==(old if warm else value),(pos,old,mode,warm,words,value,c.ram_word(0x2d))
        firstdiff+=not warm and value!=words[0]
        # Independent selected SRI call with clear ring scratch; not continuous Main.
        c.ram_byte(0xf8,0);c.ram_byte(0x618,4);c.run(0x13580)
        assert c.ram_word(ADDR)==2*nextslot and c.ram_word(DATA)==(value+1)&0xffff
        assert c.ram_word(0x2d)==(value+1)&0xffff
        rollover+=old==0xffff and mode=='new' and c.ram_word(DATA)==0
        count+=1
    # No valid pair: compare fresh scratch vs supplied stale success bit.
    for stale in (0,1):
        c=Ring(image,[0x100,0x200,0x300,0x400]);c.ram_byte(0xf8,stale);c.ram_byte(0x618,4);c.run(0x13580)
        if stale:
            assert c.ram_word(ADDR)==2 and c.ram_word(DATA)==0x101 and c.ram_byte(FLAGS)&0x80
            assert not c.ram_byte(0x223)&1
        else:
            assert c.ram_byte(0x223)&1 and not c.ram_byte(FLAGS)&0x80
    # Actual independent NvInit ring search sets Scratch8.0; no manual stale-bit seed.
    c=Ring(image,[0x100,0x200,0x300,0x400])
    for i,v in enumerate((10,11,12,13)):c.ram_word(0x114+2*i,v)
    c.run(0x7d78);assert c.ram_byte(0xf8)&1 and c.ram_word(0x11c)==13
    c.ram_byte(0x618,4);c.run(0x13580)
    assert c.ram_word(ADDR)==2 and c.ram_word(DATA)==0x101 and c.ram_byte(FLAGS)&0x80
    assert not c.ram_byte(0x223)&1
    return count,firstdiff,rollover,3

if __name__=='__main__':
    for name,h in HASHES.items():
        image=Path('build',name+'.bin').read_bytes();assert sha256(image).hexdigest()==h
        print(name,audit(image),flush=True)

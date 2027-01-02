#!/usr/bin/env python3
"""B04 direct native EEPROM restore slices, synthetic QSPI readiness/data only."""
import hashlib,pathlib,sys
if not __debug__:raise RuntimeError('Assertions required')
from stock_b04_sibling_admission import CPU,RAM_BASE,ROMS,checkpins,emit
MAPS={
 '05269833AH':(0x3865a,0x3843e,0x385d2,0x94a,0x94b),
 '05269833AI':(0x38668,0x38448,0x385e0,0x94a,0x94b),
 '05293190AC':(0x38674,0x38448,0x385ec,0x94a,0x94b),
 '05032017AA':(0x38674,0x38450,0x385ec,0x94c,0x94d)}
def data(a):return(a*37+0x29)&255
class Restore(CPU):
    def __init__(self,image,table,fail):
        super().__init__(image,ram_size=0x1000)
        self.table=table;self.fail=fail;self.requests=[];self.mapped=[];self.active=False
        self.dest={RAM_BASE+b for a,b in table}
    def wb(self,a,v):
        super().wb(a,v)
        if a==0xffc1d and self.mem[0xffc1c:0xffc1e]==b'\x02\x01':
            cmd=self.mem[0xffd22];lo=self.mem[0xffd23]
            assert cmd&7==3;self.requests.append(((cmd>>3)&1)*256+lo);self.active=True
        if a in self.dest:self.mapped.append([a-RAM_BASE,v&255])
    def rb(self,a):
        if a==0xffc1f:
            self.reads.add(a)
            return 0 if self.active and (self.fail=='all' or len(self.requests)-1==self.fail) else 0x80
        if a==0xffd04 and self.active:
            self.reads.add(a);return data(self.requests[-1])
        if a==0xffd05 and self.active:self.reads.add(a);return 0x5a
        return super().rb(a)
def audit(name,image,table,entry,flag,cursor,busy):
    n=len(table);total=0
    for fail in (-1,*range(n),'all','busy'):
        c=Restore(image,table,fail)
        for a,b in table:c.ram_byte(b,data(a)^255)
        c.ram_byte(flag,0xa5)
        if fail=='busy':c.ram_byte(busy,0x80)
        c.call(entry)
        expected=[]
        for i,(a,b) in enumerate(table):
            v=a>>8 if fail=='busy' else 0 if fail=='all' or fail==i else data(a)
            expected.append([b,v]);assert c.ram_byte(b)==v,(name,fail,i,c.ram_byte(b),v)
        assert c.mapped==expected,(name,fail)
        assert c.requests==([] if fail=='busy' else [a for a,b in table])
        assert c.ram_byte(cursor)==255 and c.ram_byte(flag)==(0xa5 if fail=='busy' else 0)
        assert bool(c.ram_byte(0x6b6)&2)==(fail not in (-1,'busy'))
        assert bool(c.ram_byte(busy)&0x20)==(fail in ('busy','all',n-1))
        assert c.mem[:len(image)]==image
        total+=c.steps
        emit(rom=name,kind='restore',fail=fail,requests=len(c.requests),writes=len(c.mapped),steps=c.steps,
             hwerror=c.ram_byte(0x6b6),system_flags=c.ram_byte(busy),mapped_sha256=hashlib.sha256(bytes(v for b,v in expected)).hexdigest())
    emit(rom=name,kind='summary',status='SCOPED_PASS',entry=entry,table_rows=n,cases=n+3,steps=total,table=table)
def main():
    checkpins()
    for name,(_,h,*rest) in ROMS.items():
        image=pathlib.Path('build',name+'.bin').read_bytes()
        assert len(image)==262144 and hashlib.sha256(image).hexdigest()==h
        entry,a,b,flag,cursor=MAPS[name]
        table=[(int.from_bytes(image[i:i+2],'big'),int.from_bytes(image[i+2:i+4],'big')) for i in range(a,b,4)]
        assert len({x for x,y in table})==len({y for x,y in table})==len(table)
        audit(name,image,table,entry,flag,cursor,rest[-1])
if __name__=='__main__':main()

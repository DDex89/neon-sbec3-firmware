"""Offline E2 intermediate digital sequence, synthetic register storage only.
No hardware interface or physical timing model. Exact original ROMs only.
"""
from pathlib import Path
from hashlib import sha1,sha256
from collections import Counter
import sys,json
from cpu16 import decode
from cpu16sim import CPU
B=0xf8000;END=B+4096
PINS={'cpu16sim.py':'6d3b53e241085d4f686af59a06cb5a3c05315d37','cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085','cpu16_isa.json':'7cc7427ae08bd042e4ec007aab8f3458257d5742'}
ROMS={'05269833AI':'37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd','05269834AJ':'936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3','05293190AC':'f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea','05032017AA':'0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4'}
# Only shadow addresses, not real devices. Reject unexpected accesses.
def addr(off):return (B+off)&0xfffff
SC2,TX,RX,SC1,STAT,PC,SYN,WD,IN,CTL=map(addr,(0x7c1c,0x7d20,0x7d00,0x7c1a,0x7c1f,0x7a41,0x7a04,0x7a27,0x1000,0x1004))
W={SC2,SC2+1,TX,TX+1,SC1,STAT,PC,WD,IN,IN+1,CTL,CTL+1}
R=W|{RX,RX+1,SYN}
class Bench(CPU):
    def rb(self,a):
        a&=0xfffff;assert a<self.rom_size or B<=a<END or a in R,('read guard',hex(a))
        if a in R:
            if a==STAT and self.active_pc==self.poll_pc:
                assert 0<=self.phase<2;self.polls[self.phase]+=1
                if self.polls[self.phase]>self.delays[self.phase]:self.mem[a]|=128
            self.io_reads.append((a,self.mem[a]))
        return super().rb(a)
    def wb(self,a,v):
        a&=0xfffff;assert B<=a<END or a in W,('write guard',hex(a))
        if a in W:self.io_writes.append((a,v&255))
        return super().wb(a,v)

def run(n,r):
    g=n=='05032017AA';start=0xd74a if g else 0xd70c;stop=start+76
    wait=0x3829a if g else 0x38292;table=0x7047 if g else 0x7043;out=0x93e if g else 0x93c
    assert r[table:table+4]==bytes.fromhex('605090a0')
    assert decode(r,start+12).target()==wait and decode(r,start+24).target()==wait
    assert decode(r,stop).mn=='LDAA'
    c=Bench(r);c.poll_pc=wait+14;total=Counter()
    for k,seed in enumerate((0,85,170,255)):
        for index in range(4):
            for case,delays in enumerate(((0,0),(1,3),(7,1),(15,7))):
                for clock in (0,64):
                    c.reset_regs();c.mem[B:END]=bytes([seed])*4096;c.reads.clear();c.writes.clear();c.io_reads=[];c.io_writes=[];c.phase=-1;c.polls=[0,0];c.delays=delays
                    word=((seed^index)<<8)|(case*17+index);reply=((255-seed)<<8)|(index*17+case)
                    c.ram_byte(0x55 if g else 0x54,index);c.d=word
                    for a in R:c.mem[a]=seed
                    c.mem[SYN]=clock;c.mem[RX:RX+2]=reply.to_bytes(2,'big')
                    exp=bytearray(c.mem[B:END]);exp[out:out+2]=reply.to_bytes(2,'big')
                    expected=[(SC2,0),(SC2+1,0),(TX,word>>8),(TX+1,word&255),(PC,seed&~32),(PC,seed|32),(WD,0x55),(WD,0xaa)]
                    for phase in range(2):expected.extend([(STAT,seed&127),(SC1,seed|128),(STAT,seed&127)])
                    expected.extend([(IN,r[table+index]),(IN+1,0),(CTL,0xf0),(CTL+1,0),(CTL,0),(CTL+1,0)])
                    c.jump(start);calls=Counter();delay_args=[]
                    while (p:=(c.pk<<16)|c.pc)!=stop:
                        assert c.steps<2048,('budget',n,hex(p));c.active_pc=p;calls[p]+=1
                        if p==wait:c.phase+=1
                        if p==0xc4a4:delay_args.append(c.e)
                        c.step(p)
                    assert c.phase==1 and c.polls==[v+1 for v in delays],(n,c.polls,delays)
                    assert calls[wait]==2 and calls[0xc440]==1 and delay_args==[30,80]
                    assert c.io_writes==expected,(n,seed,index,case,clock,c.io_writes,expected)
                    assert [a for a,v in c.io_reads]==[SC2,SC2+1,PC,SYN,PC]+[STAT,SC1]+[STAT]*(delays[0]+2)+[STAT,SC1]+[STAT]*(delays[1]+2)+[RX,RX+1,CTL,CTL+1],(n,c.io_reads)
                    assert c.mem[B:END-32]==exp[:-32],(n,'RAM')
                    assert c.mem[:len(r)]==r and c.sp==0x8ffe and c.ccr()&0xe0==0xe0
                    total.update(cases=1,steps=c.steps,wait_calls=2,polls=sum(c.polls),delay_calls=2)
                    print('PASS',n,seed,index,case,clock,c.polls[0],c.polls[1],c.steps)
    return total

def main():
    print('Python',sys.version.split()[0]);print('MODE synthetic register sequence, no hardware')
    for n,h in PINS.items():
        b=Path(__file__).with_name(n).read_bytes();assert sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==h;print('PIN',n,h)
    total=Counter()
    for n,h in ROMS.items():
        r=(Path(sys.argv[1])/(n+'.bin')).read_bytes();assert len(r)==262144 and sha256(r).hexdigest()==h;print('SHA256',n,h)
        x=run(n,r);total.update(x);print('ROM TOTAL',n,json.dumps(dict(x),sort_keys=True))
    print('TOTAL',json.dumps(dict(total),sort_keys=True))
if __name__=='__main__':main()

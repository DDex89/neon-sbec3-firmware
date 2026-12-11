"""Offline digital polling boundary qualification; reuse pinned shadow fixture.
No hardware, no ROM modifications, no physical timing assumptions.
"""
import sys,json
from pathlib import Path
from collections import Counter
from hashlib import sha1,sha256
from b04_e2_qspi_shadow import Bench, PINS, ROMS, B, END, R, SC2, TX, RX, SC1, STAT, PC, SYN, WD, IN, CTL, decode

BASE_PIN='275b870d678b5796f1b1e6a9bd1f5ef98328e82a'
SCHEDULES=((254,0),(255,0),(0,254),(0,255),(255,255),(254,255),(255,254))

def run(n,r):
    g=n=='05032017AA'; start=0xd74a if g else 0xd70c;stop=start+76
    wait=0x3829a if g else 0x38292; table=0x7047 if g else 0x7043;out=0x93e if g else 0x93c
    assert decode(r,start+12).target()==wait and decode(r,start+24).target()==wait
    assert decode(r,wait+26).mn=='BSET' and dict(decode(r,wait+26).vals)=={'mm':2,'gggg':0x6b6}
    assert r[table:table+4]==bytes.fromhex('605090a0')
    c=Bench(r);c.poll_pc=wait+14;total=Counter()
    for index,seed in enumerate((0,85,170,255)):
        for mode,delays in enumerate(SCHEDULES):
            for clock in (0,64):
                c.reset_regs();c.mem[B:END]=bytes([seed])*4096;c.reads.clear();c.writes.clear();c.io_reads=[];c.io_writes=[];c.phase=-1;c.polls=[0,0];c.delays=delays
                word=((seed^index)<<8)|(mode*17+index);reply=((255-seed)<<8)|(index*17+mode)
                c.ram_byte(0x55 if g else 0x54,index);c.d=word
                for a in R:c.mem[a]=seed
                c.mem[SYN]=clock;c.mem[RX:RX+2]=reply.to_bytes(2,'big')
                exp=bytearray(c.mem[B:END]);exp[out:out+2]=reply.to_bytes(2,'big')
                timeout=[d==255 for d in delays];polls=[min(d+1,255) for d in delays]
                if any(timeout):exp[0x6b6]|=2
                expected=[(SC2,0),(SC2+1,0),(TX,word>>8),(TX+1,word&255),(PC,seed&~32),(PC,seed|32),(WD,0x55),(WD,0xaa)]
                read_expected=[SC2,SC2+1,PC,SYN,PC]
                for d,t,p in zip(delays,timeout,polls):
                    expected.extend([(STAT,seed&127),(SC1,seed|128)])
                    if not t:expected.append((STAT,seed&127))
                    read_expected.extend([STAT,SC1]+[STAT]*(p+int(not t)))
                expected.extend([(IN,r[table+index]),(IN+1,0),(CTL,0xf0),(CTL+1,0),(CTL,0),(CTL+1,0)])
                read_expected.extend([RX,RX+1,CTL,CTL+1])
                c.jump(start);calls=Counter();delay_args=[];returns=[]
                while (p:=(c.pk<<16)|c.pc)!=stop:
                    assert c.steps<4096,('budget',n,hex(p));c.active_pc=p;calls[p]+=1
                    if p==wait:c.phase+=1
                    if p==wait+32:returns.append((c.phase,c.a,c.z,c.ram_byte(0x6b6)))
                    if p==0xc4a4:delay_args.append(c.e)
                    c.step(p)
                assert c.phase==1 and c.polls==polls,(n,c.polls,polls)
                assert calls[wait]==2 and calls[wait+26]==sum(timeout) and delay_args==[30,80]
                assert len(returns)==2
                for phase,a,z,flags in returns:
                    assert a==(0 if timeout[phase] else 256-polls[phase]) and z==int(timeout[phase]),(n,delays,returns)
                    assert flags==(seed|2 if any(timeout[:phase+1]) else seed)
                assert c.io_writes==expected,(n,mode,c.io_writes,expected)
                assert [a for a,v in c.io_reads]==read_expected,(n,mode,len(c.io_reads),len(read_expected))
                assert c.mem[B:END-32]==exp[:-32],(n,'RAM')
                assert c.mem[:len(r)]==r and c.sp==0x8ffe and c.ccr()&0xe0==0xe0
                total.update(cases=1,steps=c.steps,polls=sum(c.polls),timeout_calls=sum(timeout),success_calls=2-sum(timeout),last_poll_success=sum(d==254 for d in delays),fault_latch_new=int(any(timeout) and not seed&2))
                print('PASS',n,seed,index,mode,clock,*c.polls,*map(int,timeout),c.steps)
    return total

def main():
    print('Python',sys.version.split()[0]);print('MODE offline shadow polling boundary')
    for n,h in {**PINS,'b04_e2_qspi_shadow.py':BASE_PIN}.items():
        b=Path(__file__).with_name(n).read_bytes();assert sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==h;print('PIN',n,h)
    total=Counter()
    for n,h in ROMS.items():
        r=(Path(sys.argv[1])/(n+'.bin')).read_bytes();assert len(r)==262144 and sha256(r).hexdigest()==h;print('SHA256',n,h)
        x=run(n,r);total.update(x);print('ROM TOTAL',n,json.dumps(dict(x),sort_keys=True))
    print('TOTAL',json.dumps(dict(total),sort_keys=True))
if __name__=='__main__':main()

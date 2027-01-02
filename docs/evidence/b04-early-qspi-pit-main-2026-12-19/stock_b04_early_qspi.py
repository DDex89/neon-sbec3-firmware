#!/usr/bin/env python3
"""Early Reset QSPI poll-window matrix. Usage: python script stock_repo g05_extract ROM.
Baseline runner must be alongside this file (pinned hash). No ROM/RAM/register patches
after initial warm/cold seed; every case is a fresh Reset execution.
"""
import collections,hashlib,json,pathlib,sys
HERE=pathlib.Path(__file__).resolve().parent
base=HERE/'stock_b04_sibling_g05_reset.py'
assert hashlib.sha256(base.read_bytes()).hexdigest()=='bff99206123c143f445f3970a65ef2e89daabfad94cc9920dc86939c0146f3f0'
from stock_b04_sibling_g05_reset import Boot,ROMS,repo,RAM_BASE,decode,pc,sha,data,emit
EXTRA={
'05269833AH':(0x3828c,0x3867e,0x386f6,0xad0,0xdf26),
'05269833AI':(0x38292,0x3868c,0x38704,0xad0,0xde96),
'05293190AC':(0x38292,0x38698,0x38710,0xad0,0xdeb8),
'05032017AA':(0x3829a,0x38698,0x38710,0xad4,0xdede)}
class Early(Boot):
    def __init__(self,image,wait,entry,ordinal,delay):
        super().__init__(image)
        self.wait=wait;self.entry=entry;self.ordinal=ordinal;self.delay=delay
        self.early=True;self.expc=None;self.tx=[];self.current=None
        self.early_hw=[];self.rx_latch={}
    def step(self,p):
        self.expc=p
        if p==self.wait+0x1a and self.current is not None:
            self.current['timeout']=True
        if p==self.wait+0x20 and self.current is not None:
            t=self.current
            assert t['polls']==(255 if t['delay']>=255 else t['delay']+1)
            assert t['timeout']==(t['delay']>=255)
            assert self.a==(0 if t['timeout'] else 0xff-t['delay'])
            if t['timeout']:assert self.ram_byte(0x6b6)&2
            t['return_a']=self.a;t['hwerror']=self.ram_byte(0x6b6)
            t['return_step']=self.steps
            self.current=None
        super().step(p)
    def wb(self,a,v):
        prior=len(self.frames)
        super().wb(a,v)
        if len(self.frames)!=prior and self.early:
            assert self.expc==self.wait+4 and self.current is None
            n=len(self.tx);_,sel,cmd,lo=self.frames[-1]
            d=self.delay if self.ordinal=='all' or self.ordinal==n else 0
            self.current=dict(index=n,step=self.steps,pc=self.expc,sel=sel,cmd=cmd,lo=lo,delay=d,polls=0,timeout=False)
            self.tx.append(self.current)
    def rb(self,a):
        if self.early and a==0xffc1f:
            self.reads.add(a);self.overrides[a]+=1
            if self.expc==self.wait+0xe:
                t=self.current;assert t is not None;t['polls']+=1
                if t['polls']>t['delay']:
                    # Latch only successful RX bytes; failed transfer retains old data.
                    q=t['sel'];cmd=t['cmd'];lo=t['lo']
                    if q in (0x201,0x301) and cmd&7==3:
                        addr=((cmd>>3)&1)*256+lo
                        if q==0x201:self.rx_latch.update({0xffd04:data(addr),0xffd05:0x5a})
                        else:self.rx_latch.update({0xffd04+i:data(addr+i) for i in range(4)})
                    return 0x80
                return 0
            # Pre/post poll flag reads have no control significance; no fake completions.
            return 0
        if self.early and 0xffd00<=a<0xffd20:
            self.reads.add(a);self.overrides[a]+=1
            return self.rx_latch.get(a,self.mem[a])
        return super().rb(a)
def run(name,cold,ordinal,delay):
    family,h,reset,mark,entry,a,b,flag,cursor,busy,lock,main=ROMS[name]
    wait,startup,startup_rts,base,_=EXTRA[name]
    image=(repo/'build'/f'{name}.bin').read_bytes()
    assert len(image)==262144 and sha(image)==h and int.from_bytes(image[2:4],'big')==reset
    assert decode(image,wait+0x20).mn=='RTS' and decode(image,startup_rts).mn=='RTS'
    assert decode(image,wait+0xe).mn=='BRCLR'
    table=[(int.from_bytes(image[i:i+2],'big'),int.from_bytes(image[i+2:i+4],'big')) for i in range(a,b,4)]
    c=Early(image,wait,entry,ordinal,delay);c.ram_word(6,int(cold));c.jump(reset)
    startup_bytes=None;startup_fs=None;entry_steps=None;restore=None;prefix_error=None;before=None
    n=len(table);expected=[(y,data(x)) for x,y in table]
    for _ in range(250000):
        p=pc(c)
        if p==startup:
            assert cold and before is None;before=bytes(c.mem[RAM_BASE+base:RAM_BASE+base+8])
        if p==startup_rts:
            assert cold and startup_bytes is None and before==bytes(8)
            startup_bytes=bytes(c.mem[RAM_BASE+base:RAM_BASE+base+8])
            startup_fs=[dict(t) for t in c.tx if t['sel']==0x301]
            # Firmware's early-exit leaves the unreturned four-byte block unchanged.
            want=bytearray(8)
            for t in startup_fs:
                assert t['lo'] in (0,4)
                if not t['timeout']:want[t['lo']:t['lo']+4]=bytes(data(t['lo']+i) for i in range(4))
            assert startup_bytes==want
        if p==entry:
            assert entry_steps is None and c.current is None and (c.sk,c.sp)==(15,0x8ffa)
            assert c.ram_word(6)==(0x4ab6 if cold else 0x4ab5)
            assert bool(startup_bytes is not None)==cold
            entry_steps=c.steps;prefix_error=c.ram_byte(0x6b6);c.early=False
            c.active=True;c.dest={RAM_BASE+y for x,y in table}
        if p==entry+0x22:
            assert c.requests==[x for x,y in table] and c.mapped==expected
            assert all(c.ram_byte(y)==v for y,v in expected)
            assert c.ram_byte(cursor)==255 and c.ram_byte(flag)==0
            restore=sha(bytes(v for y,v in expected));c.active=False
        if p==main:
            assert entry_steps is not None and restore and c.mem[:len(image)]==image
            assert (c.sk,c.sp)==(15,0x8ffe)
            assert c.ram_word(6)==(0x4ab6 if cold else 0x4ab5)
            break
        c.step(p)
    else:raise AssertionError((name,cold,ordinal,delay,'limit',hex(pc(c))))
    return dict(rom=name,family=family,mode='cold' if cold else 'warm',ordinal=ordinal,delay=delay,
                steps=c.steps,entry_steps=entry_steps,early_frames=c.tx,early_timeouts=sum(t['timeout'] for t in c.tx),
                startup_bytes=None if startup_bytes is None else startup_bytes.hex(),startup_frames=startup_fs,
                prefix_hwerror=prefix_error,main_hwerror=c.ram_byte(0x6b6),main_busy=c.ram_byte(busy),
                first_main=main,marker=c.ram_word(6),stack=[c.sk,c.sp],restore_rows=n,restore_digest=restore,
                main_ram_sha256=sha(c.mem[RAM_BASE:RAM_BASE+0x1000]))
def audit(name):
    for cold in (False,True):
        nominal=run(name,cold,-1,0);emit(kind='case',**nominal)
        n=len(nominal['early_frames']);assert n==(7 if cold else 4)
        case_count=1;sum_steps=nominal['steps']
        for ix in range(n):
            for delay in (1,254,255):
                res=run(name,cold,ix,delay)
                frames=res['early_frames']
                expected=nominal['early_frames']
                assert [x['sel'] for x in frames[:ix+1]]==[x['sel'] for x in expected[:ix+1]]
                assert [(x['cmd'],x['lo']) for x in frames[:ix+1]]==[(x['cmd'],x['lo']) for x in expected[:ix+1]]
                assert res['early_timeouts']==int(delay==255)
                assert frames[ix]['polls']==min(delay+1,255)
                assert res['restore_digest']==nominal['restore_digest']
                if delay<255:
                    assert len(frames)==n and res['main_ram_sha256']==nominal['main_ram_sha256']
                    assert res['steps']==nominal['steps']+3*delay
                emit(kind='case',**res);case_count+=1;sum_steps+=res['steps']
        res=run(name,cold,'all',255)
        assert res['early_timeouts']==len(res['early_frames'])
        assert res['restore_digest']==nominal['restore_digest']
        emit(kind='case',**res);case_count+=1;sum_steps+=res['steps']
        emit(kind='summary',rom=name,mode=nominal['mode'],cases=case_count,nominal_early_frames=n,steps=sum_steps,status='SCOPED_PASS')
if __name__=='__main__':audit(sys.argv[3])

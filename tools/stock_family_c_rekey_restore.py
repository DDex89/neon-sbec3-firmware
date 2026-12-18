#!/usr/bin/env python3
"""Native Family C rekey-to-restore composition with synthetic QSPI.
Every restore timeout index is explored from actual warm RESET entry.
Cold-marker path is an explicit blocked observation, not a PASS/closure.
"""
import copy, hashlib, json, pathlib, sys
if not __debug__: raise RuntimeError('Assertions required')
sys.path.insert(0,str(pathlib.Path.cwd()/'tools'))
from stock_family_c_rekey_audit import Boot,HASHES,checksum
from cpu16sim import RAM_BASE
from stock_family_c_rekey_windows import PINS
ENTRY=0x1ec78; OK=0x1ec9c; FAIL=0x1ecc0; MAIN=0x739a
PATTERN=bytes((a*37+0x29)&255 for a in range(512))
def pc(c):return c.pk*65536+c.pc
def emit(**r):print(json.dumps(r,sort_keys=True),flush=True)

class RestoreBoot(Boot):
    def __init__(self,image):
        super().__init__(image)
        self.ee[:]=PATTERN
        self.active=False
        self.fail_at=-1
        self.requests=[]
        self.destinations=set()
        self.dest_writes=[]
    def wb(self,a,v):
        super().wb(a,v)
        if not self.active:return
        if a==0xffc1d and self.selector==0x908:
            cmd=self.mem[0xffd30];lo=self.mem[0xffd31]
            assert cmd&7==3
            self.requests.append(((cmd>>3)&1)*256+lo)
            if len(self.requests)-1==self.fail_at:self.fail=0x908
        if a in self.destinations:
            self.dest_writes.append((a-RAM_BASE,v&255))

def initialize(image):
    c=RestoreBoot(image)
    c.ram_byte(0x602,1);c.ram_byte(0x800,8);c.jump(0x75fc)
    return c

def advance_prefix(image):
    c=initialize(image);fired=False;events={};cold_anchor=None
    for _ in range(600000):
        p=pc(c)
        if p==0xa38c and not fired:c.ram_byte(0x800,0);fired=True
        if p==0x775e and cold_anchor is None:cold_anchor=copy.deepcopy(c)
        if p in (0x7736,0x6a00):
            assert c.ram_word(6)==checksum(c)
        if p==0x6a60:assert c.iy==0x4ab5
        if p in (0x7736,0x775e,0x6a00,0x6a60,ENTRY):events[f'{p:05x}']=c.steps
        if p==ENTRY:
            assert cold_anchor is not None and c.ram_word(6)==0x4ab5
            assert c.ee==PATTERN and not c.programs
            return c,cold_anchor,events
        c.step(p)
    raise AssertionError(f'prefix limit {pc(c):05X}')

def cold_observation(name,image,snap):
    c=copy.deepcopy(snap);start=c.steps
    # Explicit post-checksum bit flip at native instruction preceding Reset.
    assert c.ram_word(6)==checksum(c)
    c.ram_word(6,c.ram_word(6)^1)
    seen={}
    for _ in range(100000):
        p=pc(c)
        if p in (0x6a00,0x6a60):
            seen[f'{p:05x}']=c.steps
            if p==0x6a00:assert c.ram_word(6)!=checksum(c)
            else:assert c.iy==0x4ab6
        if p==MAIN:raise AssertionError('cold path changed: review expectations')
        try:c.step(p)
        except NotImplementedError as e:
            assert p==0x6df2 and 'LDED (EXT)' in str(e)
            assert c.ram_word(6)==0x4ab6 and set(seen)=={'06a00','06a60'}
            assert c.mem[:len(image)]==image and c.ee==PATTERN and not c.programs
            emit(kind='cold_blocked',rom=name,status='BLOCKED',pc=p,
                 instruction_bytes=image[p:p+6].hex(),error=str(e),
                 accepted_marker=c.ram_word(6),milestones=seen,steps=c.steps-start,
                 note='step counter includes attempted unsupported instruction')
            return c.steps-start
    raise AssertionError(f'cold limit {pc(c):05X}')

def audit(name,image):
    rows=[(int.from_bytes(image[i:i+2],'big'),int.from_bytes(image[i+2:i+4],'big')) for i in range(0x1ea80,0x1ebe0,4)]
    assert len(rows)==88 and len({a for a,b in rows})==len({b for a,b in rows})==88
    snap,cold,events=advance_prefix(image)
    emit(kind='prefix',rom=name,steps=snap.steps,milestones=events,table=rows)
    actual_steps=0
    for fail_at in range(-1,88):
        c=copy.deepcopy(snap);start=c.steps
        c.active=True;c.fail_at=fail_at;c.destinations={RAM_BASE+b for a,b in rows}
        before={b:c.ram_byte(b) for a,b in rows}
        expected_n=88 if fail_at==-1 else fail_at
        stop=OK if fail_at==-1 else FAIL
        for _ in range(20000):
            p=pc(c)
            if p in (OK,FAIL):
                assert p==stop,(fail_at,hex(p))
                break
            c.step(p)
        else:raise AssertionError(f'restore limit fail_at={fail_at}')
        assert c.requests==[a for a,b in rows[:88 if fail_at==-1 else fail_at+1]]
        assert c.dest_writes==[(b,PATTERN[a]) for a,b in rows[:expected_n]],(fail_at,c.dest_writes)
        for i,(a,b) in enumerate(rows):
            assert c.ram_byte(b)==(PATTERN[a] if i<expected_n else before[b]),(fail_at,i)
        assert c.ram_byte(0x5ff)==255 and c.ram_word(6)==0x4ab5
        restore_steps=c.steps-start
        c.active=False;c.fail=None
        for _ in range(20000):
            p=pc(c)
            if p==MAIN:break
            c.step(p)
        else:raise AssertionError(f'post restore limit fail_at={fail_at}')
        assert c.ram_word(6)==0x4ab5 and (c.sk,c.sp)==(0xf,0x87fe)
        assert c.mem[:len(image)]==image and c.ee==PATTERN and not c.programs
        delta=c.steps-start;actual_steps+=delta
        emit(kind='case',rom=name,fail_at=fail_at,restore_stop=stop,
             attempted=c.requests,committed=c.dest_writes,restore_steps=restore_steps,
             suffix_steps=delta,first_main=MAIN,marker=c.ram_word(6))
    cold_steps=cold_observation(name,image,cold)
    emit(kind='summary',rom=name,status='SCOPED_PASS',warm_cases=89,
         warm_success=1,warm_timeouts=88,first_main=89,shared_prefix_steps=snap.steps,
         warm_suffix_steps=actual_steps,cold_status='BLOCKED',cold_steps=cold_steps)

def main():
    for f,want in PINS.items():
        b=pathlib.Path('tools',f).read_bytes()
        assert hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==want
    for name,h in HASHES.items():
        image=pathlib.Path('build',name+'.bin').read_bytes()
        assert len(image)==131072 and hashlib.sha256(image).hexdigest()==h
        audit(name,image)
if __name__=='__main__':main()

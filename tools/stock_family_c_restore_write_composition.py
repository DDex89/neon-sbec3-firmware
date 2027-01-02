#!/usr/bin/env python3
"""Opt-in pinned G05 core, Family C post-boot producer/service/queue composition.
Run from stock repo root with <verified G05 AUTO_IACK01 extract>. Uses prior
candidate helper and does not modify original ROM, CPU or EEPROM fixture model.
"""
import copy, hashlib, itertools, pathlib, sys
if not __debug__:raise RuntimeError('Assertions required')
from stock_family_c_g05_restore_candidate import (HASHES,PINS,PATTERN,RAM_BASE,
    ENTRY,OK,FAIL,MAIN,prefix,pc,emit)
from stock_family_c_eeprom_write_audit import ADDR,DATA,FLAGS,CURSOR,SERVICE,QUEUE
RESTORE_FAILURES=(-1,0,2,44,87)
VALUES=(0x1234,0x9c3f,0x9c40,0xffff)
MODES=('ok','enable','program','busy_retry','busy_stuck','mismatch','read_timeout')
GOOD={'ok','busy_retry'}
PRODUCER=0x7df8
def gate():
    for f,want in PINS.items():
        b=pathlib.Path('tools',f).read_bytes()
        assert hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==want
def snapshot(s,table,fail,cold,image):
    c=copy.deepcopy(s);c.active=True;c.fail_at=fail;c.destinations={RAM_BASE+b for a,b in table}
    n=88 if fail==-1 else fail
    before={b:c.ram_byte(b) for a,b in table}
    for _ in range(20000):
        p=pc(c)
        if p in (OK,FAIL):
            assert p==(OK if fail==-1 else FAIL)
            break
        c.step(p)
    else:raise AssertionError('restore limit')
    assert c.requests==[a for a,b in table[:88 if fail==-1 else fail+1]]
    assert c.dest_writes==[(b,PATTERN[a]) for a,b in table[:n]]
    assert all(c.ram_byte(b)==(PATTERN[a] if i<n else before[b]) for i,(a,b) in enumerate(table))
    c.active=False;c.fail=None
    for _ in range(20000):
        if pc(c)==MAIN:break
        c.step(pc(c))
    else:raise AssertionError('main limit')
    assert c.ram_word(6)==(0x4ab6 if cold else 0x4ab5)
    assert (c.sk,c.sp)==(0xf,0x87fe)
    assert c.ram_byte(FLAGS)==0 and c.ram_byte(CURSOR)==255
    assert c.ram_word(0x238)==c.ram_word(0x23a)==0 and not c.ram_byte(0x223)&2
    assert c.ee==PATTERN and not c.programs and c.mem[:len(image)]==image
    return c

def execute(s,table,image,slot,value,mode):
    c=copy.deepcopy(s);start_steps=0
    trace=[]
    def call(entry):
        nonlocal start_steps
        steps=c.call(entry);start_steps+=steps
        trace.append([entry,c.ram_word(ADDR),c.ram_word(DATA),c.ram_byte(FLAGS),c.ram_byte(CURSOR),c.ram_word(0x238),c.ram_word(0x23a),steps])
        assert (c.sk,c.sp)==(0xf,0x87fe)
    def seed(k,v):
        c.ram_word(0x11c,v); c.ram_byte(0x11f,(c.ram_byte(0x11f)&0xdc)|0x20|k)
    def queue(a,expected_flags):
        i=[p for p,q in table].index(a)
        assert table[i+1][0]==a+1 and c.ram_byte(CURSOR)==(i-1)&255
        for j in (i,i+1):
            call(QUEUE)
            assert c.ram_byte(CURSOR)==j and c.ram_byte(FLAGS)==expected_flags
            assert c.ram_byte(table[j][1])==c.ee[table[j][0]]
    a=0xc4+slot*2; data=value.to_bytes(2,'big'); other=(slot+1)%4;b=0xc4+other*2;v2=value^0xffff; data2=v2.to_bytes(2,'big')
    seed(slot,value); prior=c.ram_byte(0x11f);call(PRODUCER)
    assert c.ram_word(ADDR)==a and c.ram_word(DATA)==value and c.ram_byte(FLAGS)==0xc0
    assert c.ram_byte(0x11f)==((prior&~0x20)|(0x40 if value>=0x9c40 else 0))
    # Competing producer request while bit 7 is set must not replace the in-flight transaction.
    seed(other,v2);pending=c.ram_byte(0x11f);call(PRODUCER)
    assert c.ram_byte(0x11f)==pending
    assert (c.ram_word(ADDR),c.ram_word(DATA),c.ram_byte(FLAGS))==(a,value,0xc0)
    if mode=='enable':c.fail=0x404
    if mode=='program':c.fail=0x705
    call(SERVICE)
    programmed=mode not in ('enable','program')
    if programmed:
        assert c.programs==[(a,data)] and c.ram_byte(FLAGS)==0xe0 and c.ram_word(ADDR)==a
        if mode in ('busy_retry','busy_stuck'):c.status=1
        if mode=='mismatch':c.corrupt=True
        if mode=='read_timeout':c.fail=0x908
        call(SERVICE)
        if mode in ('busy_retry','busy_stuck'):
            assert c.ram_byte(FLAGS)==0xe1 and c.ram_word(ADDR)==a
            if mode=='busy_retry':c.status=0
            call(SERVICE)
    failed=mode not in GOOD
    assert c.ram_word(ADDR)==0xffff and c.ram_byte(FLAGS)==(0x42 if failed else 2)
    assert c.ram_word(0x238)==(0x3100 if failed else 0)
    assert c.ram_word(0x23a)==(0x0100 if failed else 0)
    assert not c.ram_byte(0x223)&2
    expected=bytearray(PATTERN)
    if programmed:expected[a:a+2]=data
    assert c.ee==expected and c.programs==([(a,data)] if programmed else [])
    # Fault-free QSPI now resumes; ordered table queue must reflect simulated device bytes,
    # even if the prior verify/status failed after program side effect.
    c.fail=None;c.corrupt=False;c.status=0
    queue(a,0x40 if failed else 0)
    assert c.ram_byte(0x11f)==pending
    call(PRODUCER)
    assert c.ram_word(ADDR)==b and c.ram_word(DATA)==v2 and c.ram_byte(FLAGS)==0xc0
    assert c.ram_byte(0x11f)==((pending&~0x20)|(0x40 if v2>=0x9c40 else 0))
    call(SERVICE);assert c.ram_byte(FLAGS)==0xe0
    call(SERVICE);assert c.ram_byte(FLAGS)==2 and c.ram_word(ADDR)==0xffff
    queue(b,0)
    expected[b:b+2]=data2
    assert c.ee==expected and c.programs==([(a,data)] if programmed else [])+[(b,data2)]
    assert c.ram_word(0x238)==(0x3100 if failed else 0) and c.ram_word(0x23a)==(0x100 if failed else 0)
    assert c.mem[:len(image)]==image and c.ram_word(6)==s.ram_word(6)
    return dict(slot=slot,value=value,mode=mode,next_slot=other,next_value=v2,first_programmed=programmed,
        first_failed=failed,programs=[[a,d.hex()] for a,d in c.programs],trace=trace,steps=start_steps,
        eeprom_sha256=hashlib.sha256(c.ee).hexdigest())

def audit(name,image):
    table=[(int.from_bytes(image[i:i+2],'big'),int.from_bytes(image[i+2:i+4],'big')) for i in range(0x1ea80,0x1ebe0,4)]
    assert len(table)==88
    for cold in (False,True):
        s,events,_=prefix(image,cold)
        for fail in RESTORE_FAILURES:
            snap=snapshot(s,table,fail,cold,image)
            emit(kind='snapshot',rom=name,cold=cold,restore_fail=fail,steps=snap.steps,marker=snap.ram_word(6))
            n=steps=failed=0
            for slot,value,mode in itertools.product(range(4),VALUES,MODES):
                r=execute(snap,table,image,slot,value,mode)
                emit(kind='case',rom=name,cold=cold,restore_fail=fail,**r)
                n+=1;steps+=r['steps'];failed+=r['first_failed']
            assert n==112 and failed==80
            emit(kind='summary',rom=name,cold=cold,restore_fail=fail,cases=n,first_failed=failed,
                 second_success=n,native_suffix_steps=steps,status='CANDIDATE_PASS')
def main():
    gate()
    for name,h in HASHES.items():
        image=pathlib.Path('build',name+'.bin').read_bytes()
        assert len(image)==131072 and hashlib.sha256(image).hexdigest()==h
        audit(name,image)
if __name__=='__main__':main()

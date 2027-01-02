#!/usr/bin/env python3
"""Supplementary post-boot composition on same pinned G05 candidate:
repeated native producer failures, fault pending/aging and split-flag carryover.
"""
import copy,hashlib,pathlib
from stock_family_c_restore_write_composition import gate,snapshot,RESTORE_FAILURES
from stock_family_c_g05_restore_candidate import HASHES,PATTERN,prefix,emit
from stock_family_c_eeprom_write_audit import ADDR,DATA,FLAGS,CURSOR,SERVICE,QUEUE
def call(c,entry):
    n=c.call(entry);assert(c.sk,c.sp)==(0xf,0x87fe);return n
def mature(s,image,mode):
    c=copy.deepcopy(s);steps=0;trace=[]
    if mode in ('second','full'):
        c.ram_byte(0x238,0x20);c.ram_byte(0x23a,50)
    if mode=='full':
        c.ram_byte(0x239,0x21);c.ram_byte(0x23b,50)
    for i in range(12):
        c.ram_word(0x11c,0x1234);c.ram_byte(0x11f,0xa0)
        steps+=call(c,0x7df8);assert c.ram_word(ADDR)==0xc4 and c.ram_word(DATA)==0x1234
        c.fail=0x404;steps+=call(c,SERVICE)
        assert c.ram_word(ADDR)==0xffff and not(c.ram_byte(FLAGS)&0xa1)
        expected=mode in ('free','second') and i>=8
        assert bool(c.ram_byte(0x223)&2)==expected,(mode,i)
        assert bool(c.ram_byte(0x154)&2)==expected,(mode,i)
        if mode=='age':
            steps+=call(c,0x19b34);assert c.ram_byte(0x238)==c.ram_byte(0x23a)==0
        if mode=='full':assert(c.ram_byte(0x238),c.ram_byte(0x239))==(0x20,0x21)
        if mode=='second' and i<8:assert c.ram_byte(0x23b)==i+1
        trace.append([i+1,c.ram_word(0x238),c.ram_word(0x23a),bool(c.ram_byte(0x223)&2)])
        assert c.ee==PATTERN and not c.programs
    # Successful next request does not itself clear the fault.
    c.fail=None;c.ram_word(0x11c,0xa73c);c.ram_byte(0x11f,0xa0)
    steps+=call(c,0x7df8);steps+=call(c,SERVICE);steps+=call(c,SERVICE)
    assert c.programs==[(0xc4,b'\xa7\x3c')] and c.ee[0xc4:0xc6]==b'\xa7\x3c'
    assert bool(c.ram_byte(0x223)&2)==(mode in ('free','second'))
    assert c.mem[:len(image)]==image
    return dict(mode=mode,trace=trace,steps=steps,recovered=True)
def split(s,image,clear):
    c=copy.deepcopy(s);steps=0
    c.ram_byte(0x5b3,4)
    steps+=call(c,0x10158);assert c.ram_word(ADDR)==0x97 and c.ram_word(DATA)==0x4ab5
    steps+=call(c,SERVICE);steps+=call(c,SERVICE)
    assert c.ee[0x97:0x99]==bytes([0x4a,PATTERN[0x98]]) and c.ram_byte(FLAGS)==0x12
    steps+=call(c,QUEUE);assert c.ram_byte(FLAGS)==0x10 and c.ram_byte(0x5b7)==0x4a
    if clear:
        c.d=0x97;steps+=call(c,0x1ea48);assert c.ram_byte(FLAGS)==0
    c.ram_word(0x11c,0x1234);c.ram_byte(0x11f,0xa0)
    steps+=call(c,0x7df8)
    assert c.ram_word(ADDR)==0xc4 and c.ram_byte(FLAGS)==(0xc0 if clear else 0xd0)
    steps+=call(c,SERVICE);steps+=call(c,SERVICE)
    want=[(0x97,b'\x4a'),(0xc4,b'\x12\x34') if clear else (0xc5,b'\x34\x34')]
    assert c.programs==want and c.mem[:len(image)]==image
    expected=bytearray(PATTERN)
    for a,d in want:expected[a:a+len(d)]=d
    assert c.ee==expected
    return dict(clear=clear,programs=[[a,d.hex()] for a,d in c.programs],steps=steps)
def main():
    gate()
    for name,h in HASHES.items():
        image=pathlib.Path('build',name+'.bin').read_bytes()
        assert len(image)==131072 and hashlib.sha256(image).hexdigest()==h
        table=[(int.from_bytes(image[i:i+2],'big'),int.from_bytes(image[i+2:i+4],'big')) for i in range(0x1ea80,0x1ebe0,4)]
        for cold in (False,True):
            s,_,_=prefix(image,cold)
            for fail in RESTORE_FAILURES:
                snap=snapshot(s,table,fail,cold,image)
                for mode in ('free','second','full','age'):
                    emit(rom=name,cold=cold,restore_fail=fail,kind='pending',**mature(snap,image,mode))
                for clear in (False,True):
                    emit(rom=name,cold=cold,restore_fail=fail,kind='split',**split(snap,image,clear))
                emit(rom=name,cold=cold,restore_fail=fail,kind='summary',pending_cases=4,split_cases=2,status='CANDIDATE_PASS')
if __name__=='__main__':main()

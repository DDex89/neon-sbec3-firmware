#!/usr/bin/env python3
"""Opt-in G05 core candidate: actual warm/cold rekey -> restore -> first Main.
Run from pinned Family C repo root; pass extracted, independently verified G05
AUTO_IACK01 directory. No replacement or edits to the stock interpreter.
"""
import copy, hashlib, json, pathlib, sys
if not __debug__:raise RuntimeError('Assertions required')
if len(sys.argv)!=2:raise SystemExit('usage: stock_family_c_g05_restore_candidate.py <G05_Archive_Extract>')
root=pathlib.Path(sys.argv[1]).resolve()
core=root/'core'
CORE={
 'cpu16sim.py':'e25e892c6c3335bcdff2a11519dc8727e1ea3d53041223c1eaa7be21f888f479',
 'cpu16.py':'b4f2055a5c6beb8e3e8428bfd698806967778ee0251c32931803bf4dd173554b',
 'cpu16_isa.json':'21282fd2a52d9b0154bedbe3c6099a89894c5b79b00e6c7f53bca81b8a39d96f',
 'cpu16frames.py':'ffd8ab86932565e82c53d6a0ee9687afcf5d64515006efd54a158621c511701a',
}
for f,h in CORE.items():assert hashlib.sha256((core/f).read_bytes()).hexdigest()==h
sys.path.insert(0,str(core))
import cpu16sim,cpu16
assert pathlib.Path(cpu16sim.__file__).resolve()==core/'cpu16sim.py'
assert pathlib.Path(cpu16.__file__).resolve()==core/'cpu16.py'
sys.path.insert(0,str(pathlib.Path.cwd()/'tools'))
from stock_family_c_rekey_restore import (RestoreBoot,HASHES,PINS,PATTERN,RAM_BASE,
                                           ENTRY,OK,FAIL,MAIN,initialize,pc,emit)
from stock_family_c_rekey_audit import checksum
assert RestoreBoot.__mro__[-2] is cpu16sim.CPU
def prefix(image,cold):
    c=initialize(image);events={};fired=False;lded=None
    marker=0x4ab6 if cold else 0x4ab5
    for _ in range(650000):
        p=pc(c)
        if p==0xa38c and not fired:c.ram_byte(0x800,0);fired=True
        if p==0x775e:
            assert c.ram_word(6)==checksum(c)
            if cold:c.ram_word(6,c.ram_word(6)^1)
        if p==0x7736:assert c.ram_word(6)==checksum(c)
        if p==0x6a00:assert (c.ram_word(6)==checksum(c)) is not cold
        if p==0x6a60:assert c.iy==marker
        if p in (0x7736,0x775e,0x6a00,0x6a60,0x6df2,ENTRY):
            events[f'{p:05x}']=c.steps
        if p==ENTRY:
            assert c.ram_word(6)==marker and c.ee==PATTERN and not c.programs
            assert (lded is not None)==cold
            return c,events,lded
        if p==0x6df2:
            ins=cpu16.decode(c.mem,p)
            assert ins.mn=='LDED' and ins.mode=='EXT' and ins.raw.hex()=='277128e9'
            addr=(c.ek<<16)|0x28e9
            want=bytes(c.mem[addr:addr+4]);before=c.ccr()
            c.step(p)
            assert (c.e<<16)|c.d==int.from_bytes(want,'big')
            assert pc(c)==p+4 and c.ccr()==before
            lded=dict(pc=p,opcode=ins.raw.hex(),address=addr,ed=want.hex(),ccr=before)
        else:c.step(p)
    raise AssertionError(f'prefix limit {pc(c):05X}')
def audit(name,image,cold):
    marker=0x4ab6 if cold else 0x4ab5
    mode='cold' if cold else 'warm'
    snap,events,lded=prefix(image,cold)
    table=[(int.from_bytes(image[i:i+2],'big'),int.from_bytes(image[i+2:i+4],'big')) for i in range(0x1ea80,0x1ebe0,4)]
    assert len(table)==88 and len({a for a,b in table})==len({b for a,b in table})==88
    emit(kind='prefix',rom=name,mode=mode,steps=snap.steps,milestones=events,lded=lded,table=table)
    total=0
    for fail in range(-1,88):
        c=copy.deepcopy(snap); start=c.steps
        c.active=True;c.fail_at=fail;c.destinations={RAM_BASE+b for a,b in table}
        before={b:c.ram_byte(b) for a,b in table}
        n=88 if fail==-1 else fail
        stop=OK if fail==-1 else FAIL
        for _ in range(20000):
            p=pc(c)
            if p in (OK,FAIL):
                assert p==stop,(name,mode,fail,hex(p))
                break
            c.step(p)
        else:raise AssertionError(f'candidate restore limit {mode}/{fail}')
        assert c.requests==[a for a,b in table[:88 if fail==-1 else fail+1]]
        assert c.dest_writes==[(b,PATTERN[a]) for a,b in table[:n]]
        for i,(a,b) in enumerate(table):assert c.ram_byte(b)==(PATTERN[a] if i<n else before[b])
        assert c.ram_byte(0x5ff)==255 and c.ram_word(6)==marker
        restore_steps=c.steps-start
        c.active=False;c.fail=None
        for _ in range(20000):
            p=pc(c)
            if p==MAIN:break
            c.step(p)
        else:raise AssertionError(f'candidate post-restore limit {mode}/{fail}')
        assert c.ram_word(6)==marker and (c.sk,c.sp)==(0xf,0x87fe)
        assert c.mem[:len(image)]==image and c.ee==PATTERN and not c.programs
        delta=c.steps-start;total+=delta
        emit(kind='case',rom=name,mode=mode,fail_at=fail,restore_stop=stop,
             attempted=c.requests,committed=c.dest_writes,restore_steps=restore_steps,
             suffix_steps=delta,first_main=MAIN,marker=marker)
    emit(kind='summary',rom=name,mode=mode,status='CANDIDATE_PASS',cases=89,
         success=1,timeouts=88,first_main=89,prefix_steps=snap.steps,suffix_steps=total)
def main():
    # Pinned stock fixture bytes only; original interpreter is not replaced.
    for f,want in PINS.items():
        b=pathlib.Path('tools',f).read_bytes()
        assert hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==want
    for name,h in HASHES.items():
        image=pathlib.Path('build',name+'.bin').read_bytes()
        assert len(image)==131072 and hashlib.sha256(image).hexdigest()==h
        for cold in (False,True):audit(name,image,cold)
if __name__=='__main__':main()

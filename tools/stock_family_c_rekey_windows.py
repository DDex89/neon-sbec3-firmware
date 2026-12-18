#!/usr/bin/env python3
"""Family C selected native rekey window matrix with explicit synthetic key changes.

Only the pinned stock interpreter and Boot fixture are used. Prefix states are native
snapshots; each branch deep-copies a snapshot and continues via the real instruction
stepper. Report actual executed suffix counts separately from shared prefix counts.
"""
import collections, copy, hashlib, json, pathlib, sys, time

if not __debug__:
    raise RuntimeError('Assertions must be enabled')
sys.path.insert(0,str(pathlib.Path.cwd()/'tools'))
from stock_family_c_rekey_audit import Boot, HASHES, checksum
from cpu16sim import RAM_BASE

PINS={
    'cpu16sim.py':'6d3b53e241085d4f686af59a06cb5a3c05315d37',
    'cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085',
    'cpu16_isa.json':'7cc7427ae08bd042e4ec007aab8f3458257d5742',
    'stock_family_c_eeprom_write_audit.py':'7a8db53eaa39202cf6501fe21785d539beeed6c1',
    'stock_family_c_rekey_audit.py':'12583d900a9b233c1f3411f0bce9babeacd88395',
}
EARLY=0x7646; HOLD=0xa390; WAIT=0x773a; DEBOUNCE=0x7746
RETURN=0x7762; MAIN=0x739a; RESET=0x6a00; MARK=0x6a60
TRACK={EARLY,0xa38c,HOLD,0x76f6,0x7728,0x772c,0x7736,WAIT,DEBOUNCE,0x7750,0x7758,0x775c,0x775e,RESET,MARK,RETURN,MAIN}
def emit(**row): print(json.dumps(row,sort_keys=True),flush=True)
def pc(c): return c.pk*65536+c.pc
def key(c,off): c.ram_byte(0x800,(c.ram_byte(0x800)&~8)|(8 if off else 0))
def intact(c,image):
    assert c.mem[:len(image)]==image
    assert c.ee==bytearray([0x5a]*512) and not c.programs

def prefix(image):
    c=Boot(image); c.ram_byte(0x602,1);key(c,True);c.jump(0x75fc)
    snaps={}; marks={}
    for i in range(600000):
        p=pc(c)
        if p in {EARLY,0xa38c,0x7736,DEBOUNCE} and p not in snaps:
            snaps[p]=copy.deepcopy(c)
        if p==0xa38c and p not in marks: key(c,False);marks[p]=i
        if p in (0x7728,0x7736,RESET,MARK,MAIN) and p not in marks:
            marks[p]=i
            if p in (0x7736,RESET): assert c.ram_word(6)==checksum(c)
            if p==MARK: assert c.iy==0x4ab5
        if p==MAIN:
            assert set(snaps)=={EARLY,0xa38c,0x7736,DEBOUNCE}
            assert c.ram_word(6)==0x4ab5 and (c.sk,c.sp)==(0xf,0x87fe)
            intact(c,image)
            return snaps,marks,c.steps
        c.step(p)
    raise AssertionError(f'prefix limit {pc(c):05X}')

def continue_from(image,snap,events,end,max_steps=100000,initial_off=None):
    # Events: (actual PC, occurrence within this suffix, key-off boolean).
    c=copy.deepcopy(snap); initial=c.steps
    if initial_off is not None: key(c,initial_off)
    commands={(a,n):off for a,n,off in events}
    assert len(commands)==len(events)
    visits=collections.Counter(); hits=[]; checks=[]
    for _ in range(max_steps+1):
        p=pc(c)
        if p in TRACK: visits[p]+=1
        if (p,visits[p]) in commands:
            off=commands.pop((p,visits[p]));key(c,off)
            hits.append([p,visits[p],off,c.steps-initial])
        if p in (0x7736,RESET):
            val=c.ram_word(6);want=checksum(c)
            assert val==want,(hex(p),val,want)
            checks.append([p,val])
        if p==MARK:
            assert c.iy==0x4ab5
        if p==end:
            assert not commands,commands
            intact(c,image)
            if end==MAIN:
                assert c.ram_word(6)==0x4ab5 and (c.sk,c.sp)==(0xf,0x87fe)
                assert visits[RESET]==visits[MARK]==1 and c.ram_byte(0x602)==0
            elif end==RETURN:
                assert visits[RESET]==visits[MARK]==0 and c.ram_byte(0x602)==0
            return c,dict(steps=c.steps-initial,end=p,hits=hits,
                           visits={f'{a:05x}':n for a,n in sorted(visits.items())},
                           checksum_checks=checks,marker=c.ram_word(6))
        c.step(p)
    raise AssertionError(f'limit at {pc(c):05X}, remaining {commands}')

def audit(name,image):
    snaps,marks,prefix_steps=prefix(image);rows=[]
    emit(rom=name,kind='prefix',steps=prefix_steps,
         snapshots={f'{a:05x}':v.steps for a,v in snaps.items()},
         milestones={f'{a:05x}':n for a,n in marks.items()})
    def run(label,at,events,end,initial_off=None):
        c,r=continue_from(image,snaps[at],events,end,initial_off=initial_off)
        r.update(rom=name,kind='case',case=label,checkpoint=at)
        rows.append(r);return c,r
    # Every actual poll in the initial 32-sample cancellation window.
    for n in range(1,33):
        c,r=run(f'early-cancel-{n:02d}',EARLY,[(EARLY,n,False)],RETURN)
        assert r['visits'][f'{EARLY:05x}']==n and '07728' not in r['visits']
        assert c.ram_word(6)==snaps[EARLY].ram_word(6)
    # Representative early/middle hold samples. Prefix at first actual hold entry.
    for n in (1,2,3,8,16,32,64,128,256):
        _,r=run(f'power-hold-{n:03d}',0xa38c,[(HOLD,n,False)],MAIN)
        assert r['visits'][f'{HOLD:05x}']==n and r['visits'][f'{DEBOUNCE:05x}']==64
        assert r['visits']['07728']==1
    # Explicit synthetic rebound after the first hold release: key off at
    # watchdog-wait entry, rekey on a selected subsequent actual input poll.
    for n in (1,2,3,8,16,32,64,128,256):
        _,r=run(f'wait-rekey-{n:03d}',0x7736,[(WAIT,n,False)],MAIN,True)
        assert r['visits'][f'{WAIT:05x}']==n and r['visits'][f'{DEBOUNCE:05x}']==64
    # Every final debounce poll: reassert OFF, wait for 3 watchdog polls,
    # then release. The full 64-sample window must restart, no double reset.
    for n in range(1,65):
        _,r=run(f'debounce-bounce-{n:02d}',DEBOUNCE,[(DEBOUNCE,n,True),(WAIT,3,False)],MAIN)
        assert r['visits'][f'{DEBOUNCE:05x}']==n+64 and r['visits'][f'{WAIT:05x}']==3
    # Key-off transition just after the last successful sample: this native
    # slice has committed to reset, no further key check in this window.
    _,r=run('after-final-poll',DEBOUNCE,[(0x7750,1,True)],MAIN)
    assert r['visits'][f'{DEBOUNCE:05x}']==64 and f'{WAIT:05x}' not in r['visits']
    # Persistent OFF: execute 256 real watchdog polls without reset, then stop
    # at the next wait-entry. This is bounded observation, not an infinite proof.
    c=copy.deepcopy(snaps[0x7736]); key(c,True); start=c.steps; count=0
    while True:
        p=pc(c)
        if p==0x7736:
            assert c.ram_word(6)==checksum(c)
            if count==256:break
            count+=1
        assert p not in (RESET,MARK,MAIN,RETURN,DEBOUNCE)
        assert c.steps-start<10000
        c.step(p)
    intact(c,image)
    rows.append(dict(rom=name,kind='case',case='persistent-off-256',checkpoint=0x7736,
                     steps=c.steps-start,end=0x7736,polls=count,marker=c.ram_word(6),visits={}))
    assert len(rows)==116,len(rows)
    for r in rows:emit(**r)
    emit(rom=name,kind='summary',status='PASS',cases=len(rows),
         cancellation=32,hold=9,wait=9,bounce=64,late=1,persistent_off=1,
         native_prefix_steps=prefix_steps,native_suffix_steps=sum(r['steps'] for r in rows),
         first_main=sum(r['end']==MAIN for r in rows),returns=sum(r['end']==RETURN for r in rows))

def main():
    for f,want in PINS.items():
        b=pathlib.Path('tools',f).read_bytes()
        assert hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==want
    for name,h in HASHES.items():
        image=pathlib.Path('build',name+'.bin').read_bytes()
        assert len(image)==131072 and hashlib.sha256(image).hexdigest()==h
        audit(name,image)
if __name__=='__main__': main()

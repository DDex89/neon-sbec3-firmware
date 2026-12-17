#!/usr/bin/env python3
"""Group 04: run from pinned source repo root with byte-identical build images.
Remaining admission ref high bytes; selected NV checksum wrap/bit/boundary cases.
Synthetic entry in original CPU16 interpreter, not physical ECU execution.
"""
import collections, hashlib, itertools, json, pathlib, sys, time
if not __debug__:
    raise RuntimeError("Assertions must be enabled")
sys.path.insert(0, str(pathlib.Path.cwd() / "tools"))
from cpu16sim import CPU, RAM_BASE
from stock_family_c_s01_audit import HASHES, until

USED_REFS = {0, 1, 2, 3, 4, 5, 254, 255}
REFS = sorted(set(range(256)) - USED_REFS)
PINS = {
    'cpu16sim.py':'6d3b53e241085d4f686af59a06cb5a3c05315d37',
    'cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085',
    'cpu16_isa.json':'7cc7427ae08bd042e4ec007aab8f3458257d5742',
    'stock_family_c_s01_audit.py':'04cdabcd8b1c40b7765ace4279574729c20e5235',
}
def emit(**row):
    print(json.dumps(row, sort_keys=True), flush=True)

def marker(image, ram, mask):
    c = CPU(image, ram_size=0x800)
    c.mem[RAM_BASE:RAM_BASE+len(ram)] = ram
    total = sum(ram[0x2a:0xf0]) + sum(ram[0x100:0x174])
    want = total & 0xffff
    c.ram_word(6, want ^ mask)
    c.writes.clear()
    assert until(c, 0x6a00, {0x6a60}) == 0x6a60
    mark = 0x4ab6 if mask else 0x4ab5
    assert c.ram_word(0x627) == want and c.iy == mark
    assert c.ram_byte(0x2a) == (0x80 if mask else ram[0x2a] | 2)
    assert not any(c.mem[RAM_BASE+0xf0:RAM_BASE+0x100])
    c.step(0x6a60)
    assert c.ram_word(6) == mark and c.mem[:len(image)] == image
    return total, want, c.steps

def run_marker(name, image):
    patterns = {
        'zero': bytes(0x800),
        'ones': bytes([255])*0x800,
        'aa': bytes([170])*0x800,
        '55': bytes([85])*0x800,
        'alternating': bytes([0, 255])*0x400,
        'overflow-exact': bytes([0])*0x800,
    }
    # 257*255+1=65536: exactly zero modulo 16 bits.
    exact = bytearray(0x800)
    offsets = list(range(0x2a,0xf0)) + list(range(0x100,0x174))
    for off in offsets[:257]: exact[off]=255
    exact[offsets[257]]=1
    patterns['overflow-exact']=bytes(exact)
    for off in (0x29,0x2a,0xef,0xf0,0xff,0x100,0x173,0x174):
        ram=bytearray(0x800); ram[off]=255
        patterns[f'boundary-{off:03x}']=bytes(ram)
    # Backgrounds distinct from historical affine seeds; cover every one-bit mismatch.
    n=steps=wrap=0
    for label, ram in patterns.items():
        for mask in (0, *(1<<bit for bit in range(16))):
            total, checksum, ticks = marker(image, ram, mask)
            n+=1; steps+=ticks; wrap+=total>65535
            emit(rom=name, kind='marker', pattern=label, mask=mask,
                 sum=total, checksum=checksum, steps=ticks)
    return n, steps, wrap

def run_admission(name, image):
    cases=steps=admitted=0
    for ref in REFS:
        h=hashlib.sha256()
        hist=collections.Counter()
        for delay, key_off in itertools.product(range(256),(False,True)):
            c=CPU(image,ram_size=0x800)
            c.ram_byte(0x602,delay); c.ram_byte(0x585,ref)
            c.ram_byte(0x800,8 if key_off else 0)
            count=delay or (20 if ref<4 else 8)
            admit=key_off and count==1
            want=0 if not key_off else delay if admit else count-1
            stop=until(c,0x75fc,{0x762c,0x7762},limit=20)
            expected_steps=4 if not key_off else 5 if admit else (11 if ref<4 else 12) if delay==0 else 7
            assert stop==(0x762c if admit else 0x7762)
            result=c.ram_byte(0x602)
            assert result==want and c.steps==expected_steps and c.mem[:len(image)]==image
            h.update(f'{delay},{ref},{int(key_off)},{stop},{result},{c.steps}\n'.encode())
            hist[c.steps]+=1;cases+=1;steps+=c.steps;admitted+=admit
        emit(rom=name, kind='admission-ref', ref=ref, cases=512,
             step_hist=dict(hist), steps=sum(k*v for k,v in hist.items()), admitted=1, row_sha256=h.hexdigest())
    return cases,steps,admitted

def main():
    for f,want in PINS.items():
        b=pathlib.Path('tools',f).read_bytes()
        assert hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==want
    assert len(REFS)==248
    for name, expected in HASHES.items():
        image=pathlib.Path('build',name+'.bin').read_bytes()
        assert len(image)==131072 and hashlib.sha256(image).hexdigest()==expected
        start=time.monotonic()
        m,ms,w=run_marker(name,image)
        a,as_,admit=run_admission(name,image)
        assert m==238 and a==126976 and admit==248
        emit(kind='summary',rom=name,marker_cases=m,marker_steps=ms,marker_overflow_cases=w,
             admission_cases=a,admission_steps=as_,admitted=admit,seconds=round(time.monotonic()-start,3),status='PASS')
if __name__=='__main__':
    main()

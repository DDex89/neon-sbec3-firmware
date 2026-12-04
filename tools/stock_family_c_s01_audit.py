from hashlib import sha256
from itertools import product
from pathlib import Path
import sys
sys.path.insert(0, str(Path.cwd()/'tools'))
from cpu16sim import CPU, RAM_BASE

HASHES = {
    '05007038': '82581758ea9cfbe3f45e01e27b425a1569caa99b6170c1f88fd6cdab9694f651',
    '05293148AA': '1c39aaef1f4702d2c4aeb1c35612083495a25a243705c62e99df11ba4ecb3951',
}

def until(cpu, entry, stops, limit=20000):
    cpu.jump(entry)
    for _ in range(limit):
        pc = (cpu.pk << 16) | cpu.pc
        if pc in stops:
            return pc
        cpu.step(pc)
    raise AssertionError(f'step limit {pc:05X}')

def marker(image):
    cpu=CPU(image,ram_size=0x800)
    for seed, valid in product(range(0,256,17), (False,True)):
        cpu.reset_regs()
        ram=bytes((seed + i*13) & 255 for i in range(0x800))
        cpu.mem[RAM_BASE:RAM_BASE+0x800]=ram
        want=(sum(ram[0x2a:0xf0])+sum(ram[0x100:0x174]))&0xffff
        cpu.ram_word(6,want if valid else want^1)
        cpu.writes.clear()
        until(cpu,0x6a00,{0x6a60})
        assert cpu.ram_word(0x627)==want,(seed,valid,hex(cpu.ram_word(0x627)),hex(want))
        assert cpu.iy==(0x4ab5 if valid else 0x4ab6)
        assert not any(cpu.mem[RAM_BASE+0xf0:RAM_BASE+0x100])
        cpu.step(0x6a60)
        assert cpu.ram_word(6)==(0x4ab5 if valid else 0x4ab6)
    return 32

class QspiReadFixture(CPU):
    # Synthetic read-ready/status and data, native QSPI command instructions.
    def __init__(self,image,fail):
        super().__init__(image,ram_size=0x800)
        self.fail=fail;self.requests=[]
    def wb(self,a,v):
        super().wb(a,v)
        if a==0xffc1d and self.mem[0xffc1c:0xffc1e]==b'\x09\x08':
            cmd=self.mem[0xffd30]; lo=self.mem[0xffd31]
            assert cmd&7==3
            self.requests.append(((cmd>>3)&1)*256+lo)
    def rb(self,a):
        if a==0xffc1f:
            self.reads.add(a)
            return 0 if self.requests and len(self.requests)-1==self.fail else 0x80
        if a==0xffd12 and self.requests:
            self.reads.add(a)
            return value(self.requests[-1])
        return super().rb(a)

def value(addr): return (addr*37+0x29)&255

def restore(image):
    rows=[(int.from_bytes(image[i:i+2],'big'),int.from_bytes(image[i+2:i+4],'big')) for i in range(0x1ea80,0x1ebe0,4)]
    assert len(rows)==88 and len(set(a for a,b in rows))==88 and len(set(b for a,b in rows))==88
    for fail in range(-1,88):
        cpu=QspiReadFixture(image,fail)
        for a,b in rows: cpu.ram_byte(b,value(a)^0xff)
        stop=until(cpu,0x1ec78,{0x1ec9c,0x1ecc0})
        n=88 if fail==-1 else fail
        assert stop==(0x1ec9c if fail==-1 else 0x1ecc0),(fail,hex(stop))
        assert cpu.requests==[a for a,b in rows[:88 if fail==-1 else fail+1]],(fail,cpu.requests)
        for i,(a,b) in enumerate(rows):
            assert cpu.ram_byte(b)==(value(a) if i<n else value(a)^0xff),(fail,i,hex(b),cpu.ram_byte(b))
        assert cpu.ram_byte(0x5ff)==255
    return 89

def admission(image):
    cpu=CPU(image,ram_size=0x800)
    for delay, ref, key in product(range(256),(0,3,4,255),(False,True)):
        cpu.reset_regs()
        cpu.ram_byte(0x602,delay);cpu.ram_byte(0x585,ref);cpu.ram_byte(0x800,8 if key else 0)
        stop=until(cpu,0x75fc,{0x762c,0x7762},limit=20)
        count=delay or (20 if ref<4 else 8)
        admit=key and count==1
        expected=0 if not key else delay if admit else count-1
        assert stop==(0x762c if admit else 0x7762)
        assert cpu.ram_byte(0x602)==expected
    return 2048

if __name__=='__main__':
    for name,h in HASHES.items():
        image=Path('build',name+'.bin').read_bytes()
        assert sha256(image).hexdigest()==h
        print(name, 'reset-marker',marker(image),'restore',restore(image),'admission',admission(image),flush=True)

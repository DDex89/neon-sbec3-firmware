"""Native selected early rekey from shutdown admission through first Main."""
from hashlib import sha256
from pathlib import Path
from stock_family_c_eeprom_write_audit import Fixture, HASHES
from cpu16sim import RAM_BASE

class Boot(Fixture):
    def rb(self,a):
        # Immediate peripheral readiness, no physical latency or IRQ model.
        if a==0xffa05: return super().rb(a)|8
        if a==0xff90b: return 1
        if a==0xff70e: return 0xff
        if 0xff711<=a<=0xff71f and a&1: return 128
        return super().rb(a)

def checksum(c):
    return (sum(c.mem[RAM_BASE+0x2a:RAM_BASE+0xf0])+sum(c.mem[RAM_BASE+0x100:RAM_BASE+0x174]))&0xffff

def audit(image):
    c=Boot(image);c.ram_byte(0x602,1);c.ram_byte(0x800,8)
    c.jump(0x75fc);seen={};rekey=False
    for i in range(600000):
        pc=c.pk*65536+c.pc
        if pc==0xa38c and not rekey:
            c.ram_byte(0x800,0);rekey=True
        if pc in (0x7728,0x7736,0x6a00,0x6a60,0x739a) and pc not in seen:
            seen[pc]=(i,c.ram_word(6))
        if pc in (0x7736,0x6a00): assert c.ram_word(6)==checksum(c)
        if pc==0x6a60: assert c.iy==0x4ab5
        if pc==0x739a:
            assert rekey and len(seen)==5 and c.ram_word(6)==0x4ab5
            assert c.sk==0xf and c.sp==0x87fe
            return seen
        c.step(pc)
    raise AssertionError(f'limit at {pc:05X}')

if __name__=='__main__':
    for name,h in HASHES.items():
        image=Path('build',name+'.bin').read_bytes();assert sha256(image).hexdigest()==h
        print(name,audit(image),flush=True)

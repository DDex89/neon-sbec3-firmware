"""Read-only original-ROM E1 branch audit; not a CPU16 execution."""
from hashlib import sha256
from pathlib import Path
import sys

PINS = {
    '91cb7e264c3cc657153ccab9c8137ef2ae12d96ce5dae670ed29a4a3ed6af9da': ('AH',0xd5d8,0x40,False),
    '37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd': ('AI',0xd538,0x40,False),
    '936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3': ('AJ',0xd538,0x20,False),
    'f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea': ('F',0xd538,0x40,False),
    '0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4': ('G',0xd54c,0x3e,True),
}

def main(paths):
    seen=set(); counts={'skip':0,'call':0}
    print('Python',sys.version.split()[0])
    for path in sorted(map(Path,paths),key=lambda p:p.name):
        r=path.read_bytes(); h=sha256(r).hexdigest()
        if h not in PINS: continue
        n,pc,opt,call=PINS[h]
        assert n not in seen and len(r)==262144
        seen.add(n)
        # CPU16 ISA 3A = BRCLR EXT [mm,hhll,rrrr], size 6.
        ins=r[pc:pc+6]
        assert ins[:4]==bytes.fromhex('3a04032e')
        off=int.from_bytes(ins[4:6],'big',signed=True)
        taken=(pc+6+off)&0xfffff
        assert taken==pc+10 and r[pc+6]==0xfa
        assert r[0x32e]==opt
        # Stock reset entry uses EK=0. No synthetic option mutation.
        next_pc=pc+6 if (r[0x32e]&4) else taken
        assert (next_pc==pc+6)==call
        outcome='call' if call else 'skip';counts[outcome]+=1
        print(f'PASS {n} SHA256={h} PC={pc:05X} gate={ins.hex()} option={opt:02X} next={next_pc:05X} outcome={outcome}')
    assert seen=={'AH','AI','AJ','F','G'}
    print(f'TOTAL {len(seen)}/5 skip={counts["skip"]} call={counts["call"]} NATIVE_NOT_RUN')
if __name__=='__main__':main(sys.argv[1:])

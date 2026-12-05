"""Source inventory, decoder consistency and dispatch for the CPU16 opcode table.
Handler presence is not a semantic, cycle, or hardware qualification.
"""
import ast
from collections import Counter
from pathlib import Path
from cpu16 import decode, opcode_entries
from cpu16frames import RawFrameCPU
from cpu16sim import CPU

ROOT = Path(__file__).resolve().parent
WIDTH = {'ff':1,'ii':1,'rr':1,'mm':1,'xoyo':1,'gggg':2,'hhll':2,
         'hhll2':2,'jjkk':2,'rrrr':2,'mmmm':2,'zggggg':3,'zbhhll':3}
GENERIC = set(('BRA BRN BCC BCS BEQ BNE BMI BPL BVC BVS BHI BLS BGE BLT BGT BLE '
               'LDAA LDAB STAA STAB LDD LDE LDX LDY LDZ LDS STD STE STX STY STZ STS '
               'ADDA ADDB ADCA ADCB SUBA SUBB SBCA SBCB CMPA CMPB ANDA ANDB ORAA ORAB '
               'EORA EORB BITA BITB ADDD ADDE ADCD ADCE SUBD SUBE SBCD SBCE CPD CPE CPX '
               'CPY CPZ CPS ANDD ANDE ORD ORE EORD EORE AIX AIY AIZ AIS').split())
GENERIC |= {'LB'+s for s in 'RA RN CC CS EQ NE MI PL VC VS HI LS GE LT GT LE'.split()}
GENERIC |= {a+b for a in 'CLR COM NEG INC DEC TST ASL ASR LSR ROL ROR'.split()
            for b in ('','W','A','B','D','E')}


def methods(filename, classname):
    node = next(n for n in ast.parse((ROOT/filename).read_text()).body
                if isinstance(n,ast.ClassDef) and n.name==classname)
    names = {n.name[3:] for n in node.body if isinstance(n,ast.FunctionDef)
             and n.name.startswith('op_')}
    names |= {t.id[3:] for n in node.body if isinstance(n,ast.Assign)
              for t in n.targets if isinstance(t,ast.Name) and t.id.startswith('op_')}
    return names


def check_dispatch(table):
    """Execute each form once per frame mode with benign synthetic operands."""
    entry = 0x2000
    for cpu_type in (CPU, RawFrameCPU):
        for opcode, spec in table.items():
            cpu = cpu_type(b"")
            cpu.ix, cpu.iy = 0x4000, 0x5000
            cpu.set_ccr(0x8000)
            raw = bytes.fromhex(opcode).ljust(spec["size"], b"\0")
            cpu.mem[entry:entry + len(raw)] = raw
            try:
                cpu.step(entry)
            except Exception as exc:
                raise AssertionError((cpu_type.__name__, opcode, spec["mn"])) from exc
            assert cpu.steps == 1 and cpu.ins.key == opcode
    print(2 * len(table), "single-step dispatch cases PASS")


def check_word_bit_masks():
    """CPU16RM glossary: a 16-bit offset/address precedes a 16-bit mask."""
    entries = ((0x2708, 0x2709, "X"), (0x2718, 0x2719, "Y"),
               (0x2728, 0x2729, "Z"), (0x2738, 0x2739, None))
    cases = ((0xA550, 0x0F0F), (0x8000, 0x8000),
             (0x0000, 0x0000), (0x0055, 0xFF00))
    count = 0
    for cpu_type in (CPU, RawFrameCPU):
        for clear, set_, index in entries:
            for opcode in (clear, set_):
                for value, mask in cases:
                    cpu = cpu_type(b"")
                    target = 0x13FFE
                    if index is None:
                        cpu.ek = 1
                        operand = 0x3FFE
                    else:
                        cpu.set20(index, 0x14000)
                        operand = 0xFFFE
                    raw = b"".join(word.to_bytes(2, "big") for word in (opcode, operand, mask))
                    assert decode(raw[:4], 0) is None
                    cpu.mem[0x2000:0x2006] = raw
                    cpu.mem[target:target + 2] = value.to_bytes(2, "big")
                    cpu.set_ccr(0xFFF0)
                    cpu.step(0x2000)
                    expected = value & ~mask if opcode == clear else value | mask
                    assert cpu.pc == 0x2006
                    assert cpu.mem[target:target + 2] == expected.to_bytes(2, "big")
                    assert cpu.reads == cpu.writes == {target, target + 1}
                    flags = (expected >> 15) << 11 | (expected == 0) << 10
                    assert cpu.ccr() == 0xF1F0 | flags
                    count += 1
    print(count, "word bit-mask cases PASS")


def main():
    base = methods('cpu16sim.py','CPU') | GENERIC
    raw = methods('cpu16frames.py','RawFrameCPU')
    table = opcode_entries()
    counts = Counter(); missing = []; checks = 0
    for opcode,spec in sorted(table.items()):
        page = opcode[:2] if len(opcode)==4 else '00'
        mn = spec['mn']
        status = 'base' if mn in base else 'raw-only' if mn in raw else 'absent'
        counts[page,status]+=1
        if status!='base': missing.append((opcode,mn,spec['mode'],status))
        for pattern in (0,0xff,0x55,0xaa,0x80):
            code=bytes.fromhex(opcode)
            expected=[]
            for name in spec['fields']:
                n=WIDTH[name]
                data=bytes([pattern])*n
                v=int.from_bytes(data,'big')
                if n==3:v &= 0xfffff
                code+=data; expected.append((name,v))
            assert len(code)<=spec['size']
            code=code.ljust(spec['size'],b'\0')
            ins=decode(code,0x2000,base=0x2000)
            assert ins is not None
            assert (ins.key,ins.mn,ins.mode,ins.size,ins.vals,ins.raw)==(
                opcode,mn,spec['mode'],spec['size'],expected,code)
            checks+=1
    for page in ('00','17','27','37'):
        print(page,dict((s,counts[page,s]) for s in ('base','raw-only','absent')))
    for m in missing:print(*m)
    print('TOTAL',len(table),'forms',len({v['mn'] for v in table.values()}),'mnemonics',checks,'decoder comparisons PASS')
    check_dispatch(table)
    check_word_bit_masks()

if __name__=='__main__':main()

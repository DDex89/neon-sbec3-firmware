"""Source inventory and decoder consistency for the bundled CPU16 opcode table.
Handler presence is not a semantic, cycle, or hardware qualification.
"""
import ast
from collections import Counter
from pathlib import Path
from cpu16 import decode, opcode_entries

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

if __name__=='__main__':main()

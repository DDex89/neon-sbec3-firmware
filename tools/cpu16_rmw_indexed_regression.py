#!/usr/bin/env python3
"""QUALIFICATION-02 draft: ordinary synthetic memory, 99 missing indexed RMW forms.
Run against the pinned QUALIFICATION-01 tools directory. --plan does not run CPU.
Reuses the published arithmetic oracle and address fixtures; no ROM or hardware.
"""
import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

BASELINE = 'aa1984f1721dd60c5e3ed302baf710b3c7124658'
BLOBS = {
    'cpu16sim.py': 'f5c4cfb51094d65720a95ce361888025dac3b65c',
    'cpu16frames.py': 'eb61ab99665496de6c06d94efd42b32c1cb49e58',
    'cpu16.py': '9da4a5068bda97cd35f7b0f7556c166edeee2085',
    'cpu16_isa.json': '63f0b9ba88564ec65ea8768e58d8545180a14047',
    'cpu16_rmw_halfcarry_regression.py': '358388032087cf4cf1b9f9e4230a852634038a7c',
    'cpu16_memory_regression.py': 'dcb7be8b64589e401dcf19a9725eb3d89d525b84',
}
OPS = dict(zip((0,1,2,3,4,5,6,12,13,14,15),
               ('COM','DEC','NEG','INC','ASL','CLR','TST','ROL','ASR','ROR','LSR')))
BYTE_SAMPLE = (0,1,2,0x3f,0x40,0x7f,0x80,0x81,0xfe,0xff)

def targets():
    out = {}
    for index, reg in enumerate('XYZ'):
        for low, op in OPS.items():
            for prefix, mode, suffix, size in (
                (0, 'IND8', '', 2), (0x1700, 'IND16', '', 4),
                (0x2700, 'IND16', 'W', 4)):
                key = f'{prefix+index*16+low:0{2 if not prefix else 4}X}'
                out[key] = (op+suffix, f'{mode}, {reg}', size)
    if len(out) != 99:
        raise RuntimeError('target count mismatch')
    return out

def expected_per_form(mn, mode):
    # Published memory fixture: 3 bases x (5 unsigned byte or 7 signed word offsets).
    n = 15 if mode.startswith('IND8') else 21
    values = n*16 if mn.endswith('W') else 256+(n-1)*len(BYTE_SAMPLE)
    return values*2*2*2  # frame modes, incoming C, initial NZV patterns

def plan():
    groups = Counter()
    cases = Counter()
    for mn, mode, _ in targets().values():
        groups[mode] += 1
        cases[mode] += expected_per_form(mn, mode)
    return {'baseline':BASELINE, 'forms':sum(groups.values()),
            'forms_by_mode':dict(groups), 'planned_steps_by_mode':dict(cases),
            'planned_steps':sum(cases.values())}

def git_blob(data):
    return hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()

def verify_inputs(root):
    for name, expected in BLOBS.items():
        data = (root/name).read_bytes()
        raw, lf = git_blob(data), git_blob(data.replace(b'\r\n', b'\n'))
        if expected not in (raw, lf):
            raise RuntimeError(f'{name}: unexpected Git blob {raw} / LF {lf}; baseline required')
        print(f'INPUT {name} {expected} '+('exact' if raw==expected else 'LF-normalized'))

def run(root):
    if not __debug__:
        raise RuntimeError('assertions disabled; run without -O')
    verify_inputs(root)
    sys.path.insert(0,str(root.resolve()))
    from cpu16_rmw_halfcarry_regression import oracle, WORDS, MODES
    from cpu16_memory_regression import operands
    isa = json.loads((root/'cpu16_isa.json').read_text())
    target = targets()
    actual = {k.upper():(v['mn'],v['mode'],v['size']) for k,v in isa.items()
              if v['mode'].startswith(('IND8, ', 'IND16, '))
              and (v['mn'] in OPS.values() or v['mn'].endswith('W') and v['mn'][:-1] in OPS.values())}
    assert target == actual, 'ISA selection differs from published 99-form domain'
    assert len(WORDS)==16 and len(MODES)==2
    counts = Counter()
    for opcode,(mn,mode,size) in sorted(target.items()):
        word = mn.endswith('W'); width = 2 if word else 1
        op = mn[:-1] if word else mn
        fixtures = list(operands(mode))
        assert len(fixtures)==(15 if mode.startswith('IND8') else 21)
        for i,(arg,setup,addr,literal) in enumerate(fixtures):
            image = bytes.fromhex(opcode)+arg
            assert len(image)==size and addr is not None and literal is None
            assert 0x10000 < addr < 0xa0000, 'ordinary synthetic data only'
            values = WORDS if word else range(256) if i==0 else BYTE_SAMPLE
            for cls in MODES:
                cpu=cls(image)
                for value in values:
                    for carry in (0,1):
                        for old in (0,1):
                            cpu.reset_regs()
                            for reg,val in setup.items(): setattr(cpu,reg,val)
                            cpu.c=carry; cpu.n=cpu.z=cpu.v=old
                            cpu.mem[addr-1:addr+width+1]=b'\xa5'+value.to_bytes(width,'big')+b'\x5a'
                            cpu.reads.clear(); cpu.writes.clear()
                            cpu.step(0)
                            got=(int.from_bytes(cpu.mem[addr:addr+width],'big'),cpu.n,cpu.z,cpu.v,cpu.c)
                            expected=oracle(op,value,width*8,carry)
                            ctx=(opcode,mn,mode,cls.__name__,addr,value,carry,old)
                            assert got==expected,(ctx,'result/NZVC',got,expected)
                            assert (cpu.pk<<16|cpu.pc)==size,(ctx,'PC')
                            assert cpu.reads==set(range(addr,addr+width)),(ctx,'reads')
                            assert cpu.writes==(set() if op=='TST' else set(range(addr,addr+width))),(ctx,'writes')
                            assert all(getattr(cpu,k)==v for k,v in setup.items()),(ctx,'index registers')
                            assert cpu.mem[addr-1]==0xa5 and cpu.mem[addr+width]==0x5a,(ctx,'adjacent memory')
                            assert bytes(cpu.mem[:size])==image,(ctx,'instruction bytes')
                            counts[opcode]+=1
        assert counts[opcode]==expected_per_form(mn,mode),(opcode,'count',counts[opcode])
        print(opcode,mn,mode,counts[opcode],'PASS')
    assert len(counts)==99 and sum(counts.values())==plan()['planned_steps']
    print(json.dumps({'status':'PASS','forms':len(counts),'executed_steps':sum(counts.values()),'per_opcode':dict(counts),'scope':'result/NZVC, address, access, PC, index preservation; not full CCR or timing'},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--tools',type=Path,default=Path(__file__).resolve().parent)
    p.add_argument('--plan',action='store_true')
    args=p.parse_args()
    if args.plan:
        print(json.dumps(plan(),indent=2))
    else:
        run(args.tools)

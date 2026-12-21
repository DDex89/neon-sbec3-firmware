"""Nominal ALU report adapter for synthetic arithmetic qualification only."""
import hashlib,json,sys
from pathlib import Path
from itertools import product
from collections import Counter

PINS = {
 'source/cpu16sim.py':'f5c4cfb51094d65720a95ce361888025dac3b65c',
 'source/cpu16frames.py':'eb61ab99665496de6c06d94efd42b32c1cb49e58',
 'source/cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085',
 'source/cpu16_isa.json':'63f0b9ba88564ec65ea8768e58d8545180a14047',
 'reference.json':'5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14',
 'cpu16_nominal_completion.py':'6026464906b99af6c99742e3bafe23f0bf87aa55',
}
BASE='c76bef9451c173f0a8c8cb91d18f6ae664bba1b8'
PREV='fafcb05b2edd20f60e4d36fb0fd8ed999992211e'
GROUP_DIGEST='9af84cefaeda0d5f61a51e1a18f93525f9d9a341f1a65b85e7b7982ea581b22e'
Q={'runId': 'division-conversion-20261207', 'evidenceId': 'sha256:df8f613eaba1d63ee897871071241685f861eae3b4c2ff427a68221dc1857436', 'referenceId': '5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14', 'status': 'PASS', 'exitCode': 0, 'forms': ['27B4', '27B5', '3728', '3729', '372A', '372B'], 'completed': 15600, 'nominalClt': 258240, 'observedClt': None}

def blob(b):
    return hashlib.sha1(('blob '+str(len(b))+chr(0)).encode()+b).hexdigest()

def require(ok,msg):
    if not ok: raise RuntimeError(msg)

def canonical(j):
    return (json.dumps(j,ensure_ascii=False,indent=2)+chr(10)).encode()

def save(p,j):
    p.write_bytes(canonical(j))

def find_cache(temp):
    for c in sorted((p for p in temp.iterdir() if p.is_dir() and p.name.lower().startswith('cpu16_numeric_offline_')),key=lambda p:p.stat().st_mtime,reverse=True):
        try:
            root=c/'exact'
            require(all(blob((root/n).read_bytes())==pin for n,pin in PINS.items()),'input pins')
            j=json.loads((c/'report'/'combined.json').read_bytes())
            require(blob(canonical(j))==PREV,'previous baseline')
            j['reports'].append(Q)
            require(blob(canonical(j))==BASE,'current baseline')
            return root,j
        except (OSError,ValueError,KeyError,RuntimeError) as exc:
            print('cache rejected:',c,exc,file=sys.stderr)
    raise RuntimeError('no matching numeric cache')

def signed(x, bits):
    return x if x < 1 << (bits-1) else x - (1 << bits)

def expected(op, x, y, bits, carry):
    mod = 1 << bits
    if op in ('ADD', 'ADC', 'SUB', 'SBC', 'CMP'):
        plus = op in ('ADD', 'ADC')
        c = carry if op in ('ADC', 'SBC') else 0
        u = x+y+c if plus else x-y-c
        s = signed(x,bits)+signed(y,bits)+c if plus else signed(x,bits)-signed(y,bits)-c
        r = u % mod
        return (x if op=='CMP' else r, r>>(bits-1), int(r==0), int(not -mod//2<=s<mod//2), int(not 0<=u<mod))
    r = {'AND':x&y, 'OR':x|y, 'EOR':x^y, 'BIT':x&y}[op]
    return (x if op=='BIT' else r,r>>(bits-1),int(r==0),0,carry)

REGISTER = {
    "A": "a", "B": "b", "D": "d", "E": "e",
    "S": "sp", "X": "ix", "Y": "iy", "Z": "iz",
}
OPS = {
    **{prefix + reg: ("OR" if prefix == "ORA" else prefix, reg, 8)
       for reg in "AB" for prefix in ("ADD", "ADC", "SUB", "SBC", "CMP", "AND", "ORA", "EOR", "BIT")},
    **{prefix + reg: (prefix, reg, 16) for reg in "DE"
       for prefix in ("ADD", "ADC", "SUB", "SBC", "AND", "OR", "EOR")},
    **{"CP" + reg: ("CMP", reg, 16) for reg in "DEXYZS"},
}


def operand(cpu, mode, value):
    if mode.startswith("IMM"):
        encoded_bits = int(mode[3:])
        return value.to_bytes(encoded_bits // 8, "big"), None
    if mode == "EXT":
        return b"\x51\x37", (cpu.ek * 65536) + 0x5137
    kind, index = mode.split(", ")
    base = getattr(cpu, index.lower() + "k") * 65536 + getattr(cpu, REGISTER[index])
    if kind == "E":
        return b"", base + signed(cpu.e, 16)
    if kind == "IND8":
        return b"\x93", base + 0x93
    assert kind == "IND16"
    return b"\xff\x6d", base - 0x93


def machine(cpu, x, reg, flags):
    cpu.reset_regs()
    cpu.d, cpu.e = 0xA57C, 0xFF37
    cpu.ix, cpu.iy, cpu.iz, cpu.sp = 0x0082, 0xFF73, 0x8124, 0x8FFC
    cpu.xk, cpu.yk, cpu.zk, cpu.ek, cpu.sk = 3, 5, 7, 9, 11
    setattr(cpu, reg, x)
    cpu.set_ccr(flags)
    cpu.reads.clear()
    cpu.writes.clear()


def check_alu(ISA, CPUS, selected, reference, collector, report):
    count = forms = 0
    names = set()
    for opcode, spec in ISA.items():
        mnemonic, mode = spec["mn"], spec["mode"]
        if opcode not in selected:
            continue
        op, r, bits = OPS[mnemonic]
        reg = REGISTER[r]
        width = bits // 8
        max_word = (1 << bits) - 1
        sign = 1 << (bits - 1)
        values = (0, 1, 15, 16, sign - 1, sign, sign + 1, max_word - 1, max_word)
        inputs = (0, 1, 15, 16, 0x7F, 0x80, 0x81, 0xFE, 0xFF) if mode == "IMM8" else values
        for cls in CPUS:
            cpu = cls(b"")
            for x, raw_y, c, h in product(values, inputs, (0, 1), (0, 1)):
                flags = 0xDEF0 | (h << 13) | (c << 8)
                machine(cpu, x, reg, flags)
                arg, address = operand(cpu, mode, raw_y)
                image = bytes.fromhex(opcode) + arg
                entry = 0x22000
                assert len(image) == spec["size"]
                cpu.mem[entry:entry + len(image)] = image
                y = raw_y
                if mode == "IMM8" and bits == 16:
                    y = signed(raw_y, 8) & max_word
                accesses = set()
                if address is not None:
                    cpu.mem[address:address + width] = y.to_bytes(width, "big")
                    accesses = set(range(address, address + width))
                before = {n: getattr(cpu, n) for n in
                          ("a", "b", "e", "ix", "iy", "iz", "sp", "ek", "xk", "yk", "zk", "sk")}
                result, n, z, v, out_c = expected(op, x, y, bits, c)
                if bits == 8 and op in ("ADD", "ADC"):
                    h = int((x % 16) + (y % 16) + (c if op == "ADC" else 0) >= 16)
                want_ccr = (flags & ~0x2F00) | (h << 13) | (n << 11) | (z << 10) | (v << 9) | (out_c << 8) | 2
                if reg == "d":
                    before.update(a=result >> 8, b=result & 255)
                else:
                    before[reg] = result
                cpu.step(entry)
                assert cpu.ccr() == want_ccr, (mnemonic, mode, x, y, cpu.ccr(), want_ccr)
                assert all(getattr(cpu, n) == value for n, value in before.items()), (mnemonic, mode, x, y)
                assert cpu.reads == accesses and not cpu.writes, (mnemonic, mode, address)
                assert (cpu.pk << 16 | cpu.pc) == entry + len(image)
                collector.record(opcode, reference[opcode]["fixed_clt"])
                count += 1
        forms += 1
        names.add(mnemonic)
        if forms % 16 == 0 or forms == len(selected):
            save(report/"progress.json",dict(completedForms=forms,completed=count,status="RUNNING"))
            print("completed forms",forms,"of",len(selected),flush=True)
    assert forms == len(selected) == 324 and count == 209952
    return collector.finish(count,1254528)



def main(temp,report):
    require(__debug__,'assertions disabled')
    report.mkdir(parents=True,exist_ok=True)
    root,base=find_cache(temp)
    save(report/'previous_combined.json',base)
    sys.path.insert(0,str(root))
    sys.path.insert(0,str(root/'source'))
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    from cpu16_nominal_completion import CompletionCollector
    ref=json.loads((root/'reference.json').read_bytes())['forms']
    isa=json.loads((root/'source'/'cpu16_isa.json').read_bytes())
    covered={k for r in base['reports'] for k in r['forms']}
    selected={k for k,v in ref.items() if v['kind']=='fixed' and k not in covered and v['mnemonic'] in OPS and v['mode'] in ('IMM16','EXT','IND8, X','IND8, Y','IND8, Z','IND16, X','IND16, Y','IND16, Z','E, X','E, Y','E, Z')}
    require(len(covered)==130 and len(selected)==324,'form counts')
    require(hashlib.sha256(' '.join(sorted(selected)).encode()).hexdigest()==GROUP_DIGEST,'manifest membership')
    require(sum(ref[k]['fixed_clt'] for k in selected)==1936,'reference sum')
    for k in selected:
        require((isa[k]['mn'],isa[k]['mode'],isa[k]['size'])==(ref[k]['mnemonic'],ref[k]['mode'],ref[k]['bytes']),'isa identity '+k)
    rows=check_alu(isa,(CPU,RawFrameCPU),selected,ref,CompletionCollector(ref),report)
    require({r['formId'] for r in rows}==selected and all(r['completed']==648 and r['nominalClt']==648*ref[r['formId']]['fixed_clt'] for r in rows),'completion rows')
    result=dict(status='PASS',referenceBlob=PINS['reference.json'],runnerBlob=blob(Path(__file__).read_bytes()),collectorBlob=PINS['cpu16_nominal_completion.py'],baselineBlob=BASE,groupDigest=GROUP_DIGEST,forms=324,instructionSteps=209952,nominalClt=1254528,completedByForm=rows,observedClt=None,physicalClt=None,newUniqueSemanticCoverage=0)
    save(report/'alu.json',result)
    save(report/'progress.json',dict(completedForms=324,completed=209952,status='PASS'))
    print('ALU PASS',324,209952,1254528,flush=True)

if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))

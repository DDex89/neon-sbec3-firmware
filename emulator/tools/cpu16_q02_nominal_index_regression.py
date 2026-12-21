"""Scoped Q02 ordinary register arithmetic regression: index-register numeric state only.
Derived from pinned neon-sbec3-firmware tools/cpu16_register_arithmetic_regression.py
blob b03bf353c8dd5acee03c46520af9690eb66f6817; omits already admitted accumulator cases.
No operand memory access, target firmware or measured timing.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path
import cpu16_nominal_completion as completion

REFERENCE='5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14'
COLLECTOR='6026464906b99af6c99742e3bafe23f0bf87aa55'

BLOBS = {
    'cpu16sim.py':'f5c4cfb51094d65720a95ce361888025dac3b65c',
    'cpu16frames.py':'eb61ab99665496de6c06d94efd42b32c1cb49e58',
    'cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085',
    'cpu16_isa.json':'63f0b9ba88564ec65ea8768e58d8545180a14047',
}
INDEX={'373C':'AIX','373D':'AIY','373E':'AIZ','373F':'AIS',
       '3C':'AIX','3D':'AIY','3E':'AIZ','3F':'AIS',
       '374D':'AEX','375D':'AEY','376D':'AEZ',
       '374F':'ABX','375F':'ABY','376F':'ABZ',
       '37CD':'ADX','37DD':'ADY','37ED':'ADZ'}
CCR=(0,0xfff0,0x5550,0xaaa0)
WORDS=(0,1,2,0x7f,0x80,0xff,0x100,0x3fff,0x4000,0x7ffe,0x7fff,0x8000,0x8001,0xff00,0xfffe,0xffff)
BYTE_OFF=(0,1,2,0x7f,0x80,0x81,0xfe,0xff)
WORD_OFF=(0,1,2,0x7fff,0x8000,0x8001,0xfffe,0xffff)
BASES=(0x20000,0x20001,0x27fff,0x28000,0x2fffe,0x2ffff,0x30000,0x38000)

def blob(data):
    return hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()

def signed(value,bits):
    return value-(1<<bits) if value&(1<<(bits-1)) else value

def indexes(cpu):
    return dict(X=(cpu.xk<<16)|cpu.ix,Y=(cpu.yk<<16)|cpu.iy,
                Z=(cpu.zk<<16)|cpu.iz,S=(cpu.sk<<16)|cpu.sp)

def set_index(cpu,reg,value):
    if reg=='S':
        cpu.sk,cpu.sp=value>>16,value&0xffff
    else:
        setattr(cpu,reg.lower()+'k',value>>16)
        setattr(cpu,'i'+reg.lower(),value&0xffff)

def step(cpu,raw):
    cpu.reads.clear()
    cpu.writes.clear()
    cpu.step(0)
    assert (cpu.pk<<16|cpu.pc)==len(raw)
    assert not cpu.reads and not cpu.writes
    assert bytes(cpu.mem[:len(raw)])==raw

def run(root, reference):
    if not __debug__:
        raise RuntimeError('assertions disabled')
    for name,expected in BLOBS.items():
        data=(root/name).read_bytes()
        if blob(data)!=expected:
            raise RuntimeError(f'{name}: baseline mismatch')
        print('INPUT',name,expected,file=sys.stderr)
    sys.path.insert(0,str(root.resolve()))
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    isa=json.loads((root/'cpu16_isa.json').read_text())
    modes=(CPU,RawFrameCPU)
    raw_reference=reference.read_bytes()
    if blob(raw_reference)!=REFERENCE:
        raise RuntimeError('reference identity')
    collector_blob=blob(Path(completion.__file__).read_bytes())
    if collector_blob!=COLLECTOR:
        raise RuntimeError('collector identity')
    forms=json.loads(raw_reference)['forms']
    collector=completion.CompletionCollector(forms)
    counts={}
    for opcode,mn in INDEX.items():
        spec=isa[opcode]
        assert spec['mn']==mn
        row=forms[opcode]
        assert (row['mnemonic'],row['mode'],row['bytes'],row['kind'])==(mn,spec['mode'],spec['size'],'fixed')
        expected_clt=4 if spec['mode']=='IMM16' else 2
        assert row['fixed_clt']==expected_clt
        reg=mn[-1]
        immediate=mn.startswith('AI')
        width=1 if spec['mode']=='IMM8' else 2 if spec['mode']=='IMM16' else 0
        source=mn[1].lower()
        values=BYTE_OFF if width==1 or source=='b' else WORD_OFF
        count=0
        for value in values:
            raw=bytes.fromhex(opcode)+(value.to_bytes(width,'big') if immediate else b'')
            assert len(raw)==spec['size']
            delta=value if source=='b' else signed(value,8 if width==1 else 16)
            for cls in modes:
                cpu=cls(raw)
                for base in BASES:
                    # SP arithmetic only; no stack memory or target execution.
                    for status in CCR:
                        cpu.reset_regs()
                        cpu.set_ccr(status)
                        cpu.d,cpu.e=0xa55a,0x5aa5
                        if not immediate:
                            setattr(cpu,source,value)
                        d,e=cpu.d,cpu.e
                        set_index(cpu,reg,base)
                        expected=indexes(cpu)
                        expected[reg]=(base+delta)&0xfffff
                        expected_ccr=status
                        if immediate and reg!='S':
                            expected_ccr=(status&~0x0400)|(((expected[reg]&0xffff)==0)<<10)
                        step(cpu,raw)
                        ctx=(opcode,mn,base,value,status,cls.__name__)
                        assert indexes(cpu)==expected,(ctx,'index result',indexes(cpu),expected)
                        assert (cpu.d,cpu.e)==(d,e),(ctx,'accumulator preservation')
                        assert cpu.ccr()==expected_ccr,(ctx,'CCR',cpu.ccr(),expected_ccr)
                        collector.record(opcode,expected_clt)
                        count+=1
        assert count==512
        counts[opcode]=count
        print(opcode,mn,count,'PASS',file=sys.stderr)
    assert len(counts)==17 and sum(counts.values())==8704
    rows = collector.finish(sum(counts.values()), 21504)
    print(json.dumps({'status':'PASS','forms':len(counts),
                      'instructionSteps':sum(counts.values()),
                      'nominalClt':sum(r['nominalClt'] for r in rows),
                      'referenceBlob':REFERENCE,'runnerBlob':blob(Path(__file__).read_bytes()),
                      'collectorBlob':collector_blob,'completedByForm':rows,
                      'observedClt':None,'physicalClt':None,'newUniqueSemanticCoverage':0,
                      'scope':'Q02 selected ordinary register arithmetic; nominal reference only'},sort_keys=True))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',required=True,type=Path)
    p.add_argument('--reference',required=True,type=Path)
    args=p.parse_args()
    run(args.source,args.reference)

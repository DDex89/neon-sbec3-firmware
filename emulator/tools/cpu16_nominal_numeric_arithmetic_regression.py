"""Synthetic numeric arithmetic replay only; no operand memory or target firmware execution.
Selected multiplication and DSP arithmetic blocks from pinned historical suites.
Original blobs ab35125206d46dcf79b1fc484d8c3cd5f7ec3132 and b90d55ec76cf0f8550c37e227c802276298c2f11.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path
from collections import Counter
import cpu16_nominal_completion as completion

PINS={
 'cpu16sim.py':'f5c4cfb51094d65720a95ce361888025dac3b65c',
 'cpu16frames.py':'eb61ab99665496de6c06d94efd42b32c1cb49e58',
 'cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085',
 'cpu16_isa.json':'63f0b9ba88564ec65ea8768e58d8545180a14047',
}
REFERENCE='5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14'
COLLECTOR='6026464906b99af6c99742e3bafe23f0bf87aa55'
EXPECTED={'3724':10,'3725':10,'3726':8,'3727':8,'3722':2,'3723':4,'27B6':4,'27BA':4}
EXPECTED_COUNTS={'MUL':131072,'EMUL':512,'EMULS':512,'FMULS':512,'ACE':23520,'ACED':23520,'ASLM':480,'ASRM':480}
WORD = (0,1,2,127,128,255,256,0x3fff,0x4000,0x7ffe,0x7fff,0x8000,0x8001,0xff00,0xfffe,0xffff)
WORDS = (0,1,0x7fff,0x8000,0xffff,0x5555,0xaaaa)
AM_VALUES = sorted({v for edge in (-2**35,-2**34,-2**32,-2**31,-2**30,0,2**30,2**31,2**32,2**34,2**35) for v in (edge-1,edge,edge+1) if -2**35<=v<2**35})
FLAGS = (0,0x1000,0x4000,0x5000,0x2f00,0xfff0,0x00e0,0x8400)
MOD = 2**36

def blob(data):
    return hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()

def signed_word(x, bits):
    return x if x < 2**(bits-1) else x-2**bits

def main(root,reference):
    if not __debug__: raise RuntimeError('assertions disabled')
    for name,pin in PINS.items():
        if blob((root/name).read_bytes())!=pin: raise RuntimeError(name+' identity')
    raw=reference.read_bytes()
    if blob(raw)!=REFERENCE: raise RuntimeError('reference identity')
    collector_blob=blob(Path(completion.__file__).read_bytes())
    if collector_blob!=COLLECTOR: raise RuntimeError('collector identity')
    forms=json.loads(raw)['forms']
    ISA=json.loads((root/'cpu16_isa.json').read_bytes())
    for key,clt in EXPECTED.items():
        row=forms[key]; spec=ISA[key]
        assert (row['kind'],row['fixed_clt'],row['mode'],row['bytes'],row['mnemonic'])==('fixed',clt,'INH',2,spec['mn'])
    collector=completion.CompletionCollector(forms)
    sys.path.insert(0,str(root.resolve()))
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    MODES=(CPU,RawFrameCPU)
    counts=Counter(); conflicts=Counter()
    for mn in ('MUL','EMUL','EMULS','FMULS'):
        key=next(k for k,v in ISA.items() if v['mn']==mn and v['mode']=='INH')
        code=bytes.fromhex(key)
        for cls in MODES:
            cpu=cls(code)
            if mn=='MUL':
                for a in range(256):
                    for b in range(256):
                        cpu.reset_regs();cpu.a=a;cpu.b=b;cpu.step(0)
                        p=a*b;assert (cpu.d,cpu.c)==(p,(p//128)%2)
                        assert cpu.pc==len(code) and not cpu.reads and not cpu.writes
                        collector.record(key,EXPECTED[key])
                        counts[mn]+=1
            elif mn in ('EMUL','EMULS','FMULS'):
                for a in WORD:
                    for b in WORD:
                        cpu.reset_regs();cpu.e=a;cpu.d=b;cpu.step(0)
                        p=(a*b if mn=='EMUL' else signed_word(a,16)*signed_word(b,16)*(2 if mn=='FMULS' else 1))%2**32
                        assert (cpu.e*65536+cpu.d,cpu.n,cpu.z,cpu.c)==(p,int(p>=2**31),int(p==0),(p//32768)%2)
                        if mn=='FMULS': assert cpu.v==int(a==b==32768)
                        assert cpu.pc==len(code) and not cpu.reads and not cpu.writes
                        collector.record(key,EXPECTED[key])
                        counts[mn]+=1
    for cls in (CPU,RawFrameCPU):
        for mn,opcode in [('ACE','3722'),('ACED','3723'),('ASLM','27b6'),('ASRM','27ba')]:
            code = bytes.fromhex(opcode); cpu = cls(code)
            operands = [(e,d) for e in WORDS for d in WORDS] if mn in ('ACE','ACED') else [(0x5555,0xaaaa)]
            for am in AM_VALUES:
                for e,d in operands:
                    for flags in FLAGS:
                        cpu.reset_regs();cpu.reads.clear();cpu.writes.clear()
                        cpu.am=am%MOD;cpu.e=e;cpu.d=d;cpu.sl=1
                        cpu.set_ccr(flags)
                        if mn=='ACE': result=am+(e if e<32768 else e-65536)*65536
                        elif mn=='ACED': result=am+((e if e<32768 else e-65536)*65536+d)
                        elif mn=='ASLM': result=am+am
                        else: result=am//2
                        wrapped=result%MOD
                        signed=wrapped if wrapped<MOD//2 else wrapped-MOD
                        overflow=result!=signed
                        mv=bool(flags&0x4000) or overflow
                        ev=overflow or not -2**31<=signed<2**31
                        sl=int(signed<0) if overflow and not flags&0x4000 else 1
                        expected_flags=(flags&~0x5000)|(int(mv)<<14)|(int(ev)<<12)
                        if mn in ('ASLM','ASRM'):
                            carry=int(am<0) if mn=='ASLM' else am%2
                            expected_flags=(expected_flags&~0x0900)|(int(signed<0)<<11)|(carry<<8)
                            glossary_ev=(wrapped//2**31)%16 not in (0,15)
                            if glossary_ev!=ev: conflicts[mn]+=1
                        elif mn=='ACED' and bool(overflow)!=mv:
                            conflicts[mn]+=1
                        cpu.step(0)
                        assert (cpu.am,cpu.e,cpu.d,cpu.sl,cpu.ccr(),cpu.pc)==(wrapped,e,d,sl,expected_flags,2),(mn,am,e,d,flags)
                        assert not cpu.reads and not cpu.writes and bytes(cpu.mem[:2])==code
                        collector.record(opcode.upper(),EXPECTED[opcode.upper()])
                        counts[mn]+=1
    assert dict(counts)==EXPECTED_COUNTS,counts
    rows=collector.finish(sum(counts.values()),1468992)
    assert set(r['formId'] for r in rows)==set(EXPECTED)
    print(json.dumps(dict(status='PASS',referenceBlob=REFERENCE,runnerBlob=blob(Path(__file__).read_bytes()),collectorBlob=collector_blob,forms=len(rows),instructionSteps=sum(counts.values()),nominalClt=1468992,completedByForm=rows,observedClt=None,physicalClt=None,counts=dict(counts),manualConflictPolicyCases=dict(conflicts),newUniqueSemanticCoverage=0),sort_keys=True))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',required=True,type=Path)
    p.add_argument('--reference',required=True,type=Path)
    a=p.parse_args()
    main(a.source,a.reference)

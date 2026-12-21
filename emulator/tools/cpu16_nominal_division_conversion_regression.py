"""Selected nominal arithmetic and conversion cases; synthetic numerical state only.
Normal division cases from ab35125206d46dcf79b1fc484d8c3cd5f7ec3132.
DSP boundary cases from fc8831965423a8a1caa169e2a8f82233fe6dfe30.
No exceptional division replay or measurement of execution time.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path
from collections import Counter
from fractions import Fraction
import cpu16_nominal_completion as completion

PINS={
 'cpu16sim.py':'f5c4cfb51094d65720a95ce361888025dac3b65c',
 'cpu16frames.py':'eb61ab99665496de6c06d94efd42b32c1cb49e58',
 'cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085',
 'cpu16_isa.json':'63f0b9ba88564ec65ea8768e58d8545180a14047',
}
REFERENCE='5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14'
COLLECTOR='6026464906b99af6c99742e3bafe23f0bf87aa55'
EXPECTED={'3728':24,'3729':38,'372A':22,'372B':22,'27B4':6,'27B5':2}
EXPECTED_COUNTS={'EDIV':3840,'EDIVS':3120,'IDIV':480,'FDIV':240,'TMER':3960,'TMET':3960}
WORD = (0,1,2,127,128,255,256,0x3fff,0x4000,0x7ffe,0x7fff,0x8000,0x8001,0xff00,0xfffe,0xffff)
LIMIT = 2**35
HIGH = (-524288, -524287, -32769, -32768, -32767, -2, -1, 0, 1, 2,
        32766, 32767, 32768, 524286, 524287)
LOW = (0, 1, 32767, 32768, 32769, 65535)
FLAGS = (0, 0x10, 0x1000, 0x1010, 0x5000, 0x5010, 0x4000, 0x4010,
         0x2f00, 0xfff0, 0x00e0)


def blob(data):
    return hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()

def signed(x, bits):
    return x if x < 2**(bits-1) else x-2**bits
def check(cpu, mn, raw, flags, sl, counts):
    cpu.reset_regs(); cpu.reads.clear(); cpu.writes.clear()
    cpu.am = raw % (2*LIMIT); cpu.sl = sl
    cpu.d, cpu.e, cpu.hr, cpu.ir = 0x1234, 0x5678, 0x9abc, 0xdef0
    cpu.set_ccr(flags)
    expected_flags = flags
    rounded = round(Fraction(raw, 65536)) if mn == 'TMER' else raw // 65536
    want_sl = sl
    if mn == 'TMER':
        if rounded >= 524288:
            if not flags & 0x4000: want_sl = 1
            expected_flags |= 0x5000
        if rounded < -32768 or rounded > 32767: expected_flags |= 0x1000
    saturated = bool(expected_flags & 0x10 and expected_flags & 0x5000)
    defined = saturated or not expected_flags & 0x5000
    if saturated:
        if expected_flags & 0x4000: want = 32767 if want_sl else 32768
        else: want = 32768 if rounded < 0 else 32767
    else: want = rounded % 65536
    cpu.step(0)
    assert cpu.am == raw % (2*LIMIT) and cpu.sl == want_sl
    assert (cpu.d,cpu.hr,cpu.ir,cpu.pc)==(0x1234,0x9abc,0xdef0,2)
    assert not cpu.reads and not cpu.writes
    assert cpu.ccr() & ~0x0c00 == expected_flags & ~0x0c00
    if defined:
        assert (cpu.e,cpu.n,cpu.z)==(want,want>>15,int(want==0)),(mn,raw,flags,sl)
        counts[mn,'defined']+=1
        if mn=='TMET' and saturated and cpu.n != ((raw>>31)&1):
            counts[mn,'NZ glossary policy subset']+=1
    else:
        # Result is unspecified; only preserved state and non-NZ flags checked.
        counts[mn,'undefined E excluded']+=1


def main(root,reference):
    if not __debug__: raise RuntimeError('assertions disabled')
    for name,pin in PINS.items():
        if blob((root/name).read_bytes())!=pin: raise RuntimeError(name+' identity')
    raw=reference.read_bytes()
    if blob(raw)!=REFERENCE: raise RuntimeError('reference identity')
    collector_blob=blob(Path(completion.__file__).read_bytes())
    if collector_blob!=COLLECTOR: raise RuntimeError('collector identity')
    forms=json.loads(raw)['forms']
    isa=json.loads((root/'cpu16_isa.json').read_bytes())
    for key,clt in EXPECTED.items():
        row=forms[key]; spec=isa[key]
        assert (row['kind'],row['fixed_clt'],row['mode'],row['bytes'],row['mnemonic'])==('fixed',clt,'INH',2,spec['mn'])
    collector=completion.CompletionCollector(forms)
    sys.path.insert(0,str(root.resolve()))
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    counts=Counter(); policies=Counter()
    for mn in ('IDIV','FDIV','EDIV','EDIVS'):
        key=next(k for k,v in isa.items() if v['mn']==mn and v['mode']=='INH')
        code=bytes.fromhex(key)
        for cls in (CPU,RawFrameCPU):
            cpu=cls(code)
            for hi in ((0,) if mn in ('IDIV','FDIV') else WORD):
                for lo in WORD:
                    for divisor in WORD[1:]:
                        num=hi*65536+lo
                        if mn=='FDIV': num=lo*65536
                        den=divisor
                        if mn=='EDIVS': num=signed(num,32);den=signed(den,16)
                        q=abs(num)//abs(den)*(1 if (num>=0)==(den>=0) else -1)
                        r=num-q*den
                        if not ((-32768<=q<=32767) if mn=='EDIVS' else (0<=q<=65535)):
                            continue
                        cpu.reset_regs();cpu.e=hi;cpu.d=lo;cpu.ix=divisor;cpu.step(0)
                        assert (cpu.ix,cpu.d)==(q%65536,r%65536),(mn,hi,lo,divisor,q,r)
                        assert cpu.z==int(q==0) and cpu.v==0
                        if mn in ('EDIV','EDIVS'): assert cpu.n==((q&65535)>>15) and cpu.c==int(2*abs(r)>=abs(den))
                        else: assert cpu.c==0
                        assert cpu.pc==len(code) and not cpu.reads and not cpu.writes
                        collector.record(key,EXPECTED[key])
                        counts[mn]+=1
    for cls in (CPU,RawFrameCPU):
        for mn,key in [('TMER','27B4'),('TMET','27B5')]:
            cpu=cls(bytes.fromhex(key))
            for high in HIGH:
                for low in LOW:
                    for flags in FLAGS:
                        for sl in (0,1):
                            check(cpu,mn,high*65536+low,flags,sl,policies)
                            collector.record(key,EXPECTED[key])
                            counts[mn]+=1
    assert dict(counts)==EXPECTED_COUNTS,counts
    rows=collector.finish(sum(counts.values()),258240)
    assert set(r['formId'] for r in rows)==set(EXPECTED)
    print(json.dumps(dict(status='PASS',referenceBlob=REFERENCE,runnerBlob=blob(Path(__file__).read_bytes()),collectorBlob=collector_blob,forms=len(rows),instructionSteps=sum(counts.values()),nominalClt=258240,completedByForm=rows,observedClt=None,physicalClt=None,counts=dict(counts),conversionPolicyCases={mn+': '+kind:n for (mn,kind),n in sorted(policies.items())},newUniqueSemanticCoverage=0),sort_keys=True))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',required=True,type=Path)
    p.add_argument('--reference',required=True,type=Path)
    a=p.parse_args()
    main(a.source,a.reference)

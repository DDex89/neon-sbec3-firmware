#!/usr/bin/env python3
"""Q03: full modeled CCR preservation for ordinary RMW and unary arithmetic.
Reuse the pinned Q01 result/NZVC oracle; specifically add checks on the
other modeled CCR bits. Selected inputs, not hardware conformance.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

BLOBS={
    'cpu16sim.py':'f5c4cfb51094d65720a95ce361888025dac3b65c',
    'cpu16frames.py':'eb61ab99665496de6c06d94efd42b32c1cb49e58',
    'cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085',
    'cpu16_isa.json':'63f0b9ba88564ec65ea8768e58d8545180a14047',
    'cpu16_rmw_halfcarry_regression.py':'358388032087cf4cf1b9f9e4230a852634038a7c',
    'cpu16_memory_regression.py':'dcb7be8b64589e401dcf19a9725eb3d89d525b84',
}
TARGET=["00","01","02","03","04","05","06","0C","0D","0E","0F","10","11","12","13","14","15","16","1700","1701","1702","1703","1704","1705","1706","170C","170D","170E","170F","1710","1711","1712","1713","1714","1715","1716","171C","171D","171E","171F","1720","1721","1722","1723","1724","1725","1726","172C","172D","172E","172F","1730","1731","1732","1733","1734","1735","1736","173C","173D","173E","173F","1C","1D","1E","1F","20","21","22","23","24","25","26","2700","2701","2702","2703","2704","2705","2706","270C","270D","270E","270F","2710","2711","2712","2713","2714","2715","2716","271C","271D","271E","271F","2720","2721","2722","2723","2724","2725","2726","272C","272D","272E","272F","2730","2731","2732","2733","2734","2735","2736","273C","273D","273E","273F","2770","2772","2775","2776","27F0","27F2","27F5","27F6","2C","2D","2E","2F","3700","3701","3702","3703","3705","3706","3710","3711","3712","3713","3715","3716"]
OPS=('CLR','COM','NEG','INC','DEC','TST','ASL','ASR','LSR','ROL','ROR')
BYTES=(0,1,2,15,16,63,64,126,127,128,129,191,192,253,254,255)
STATES=tuple(base|carry for base in (0,0xfef0,0x5450,0xaaa0) for carry in (0,0x100))
ENTRY=0x14000

def blob(data):
    return hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()

def run(root):
    if not __debug__:
        raise RuntimeError('assertions disabled')
    for name,expected in BLOBS.items():
        data=(root/name).read_bytes()
        if expected not in (blob(data),blob(data.replace(b'\r\n',b'\n'))):
            raise RuntimeError(f'{name}: baseline mismatch')
        print('INPUT',name,expected)
    sys.path.insert(0,str(root.resolve()))
    from cpu16_rmw_halfcarry_regression import oracle, WORDS, MODES
    from cpu16_memory_regression import operands
    isa=json.loads((root/'cpu16_isa.json').read_text())
    assert len(TARGET)==len(set(TARGET))==141
    counts={}
    for key in TARGET:
        spec=isa[key]
        mn,mode=spec['mn'],spec['mode']
        reg=mn[-1].lower() if mode=='INH' else None
        if reg:
            assert reg in 'abde'
            op=mn[:-1]
            width=1 if reg in 'ab' else 2
            arg,setup,addr=b'',{},None
        else:
            assert mode=='EXT' or mode.startswith(('IND8, ','IND16, '))
            width=2 if mn.endswith('W') else 1
            op=mn[:-1] if width==2 else mn
            arg,setup,addr,literal=next(iter(operands(mode)))
            assert literal is None and 0x20000<=addr<0xa0000
        assert op in OPS
        raw=bytes.fromhex(key)+arg
        assert len(raw)==spec['size']
        count=0
        for cls in MODES:
            cpu=cls(b'')
            cpu.mem[ENTRY:ENTRY+len(raw)]=raw
            for value in BYTES if width==1 else WORDS:
                for status in STATES:
                    cpu.reset_regs()
                    cpu.d,cpu.e=0xa55a,0x5aa5
                    cpu.set_ccr(status|(ENTRY>>16))
                    for k,v in setup.items():
                        setattr(cpu,k,v)
                    if reg:
                        setattr(cpu,reg,value)
                    else:
                        cpu.mem[addr-1:addr+width+1]=b'\xa5'+value.to_bytes(width,'big')+b'\x5a'
                    before=cpu.ccr()
                    result,n,z,v,c=oracle(op,value,width*8,(before>>8)&1)
                    expected=(before&0xf0ff)|(n<<11)|(z<<10)|(v<<9)|(c<<8)
                    cpu.step(ENTRY)
                    ctx=(key,mn,mode,cls.__name__,value,status)
                    assert cpu.ccr()==expected,(ctx,'whole CCR',cpu.ccr(),expected)
                    assert (cpu.pk<<16|cpu.pc)==ENTRY+len(raw),(ctx,'PC')
                    got=getattr(cpu,reg) if reg else int.from_bytes(cpu.mem[addr:addr+width],'big')
                    assert got==result,(ctx,'result')
                    count+=1
        assert count==256
        counts[key]=count
        print(key,mn,mode,count,'PASS')
    assert sum(counts.values())==36096
    print(json.dumps({'status':'PASS','forms':len(counts),'executed_steps':sum(counts.values()),
                      'per_opcode':counts,'scope':'selected whole modeled CCR for ordinary RMW/unary, result and PC; no timing or interrupt recognition'},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--tools',type=Path,default=Path(__file__).resolve().parent)
    run(p.parse_args().tools)

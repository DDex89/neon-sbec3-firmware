"""Synthetic flat-RAM loop only. No stock firmware, peripherals, or timing."""
from first_main_contract import Boundary, assess
from reset_handler import address, expected_trace, run_to_marker
from cpu16_reset_ingress import reset_ingress

LOOPS = 4
FORMS = ('37F5', '37B1', '37FA', 'B0')

def require(ok, message):
    if not ok: raise AssertionError(message)

def loop_bytes(scratch):
    if type(scratch) is not int or not 8 <= scratch <= 0xfffe: raise ValueError('scratch')
    a = scratch.to_bytes(2,'big')
    # CPU16 REL8 target = opcode address + 6 + signed offset.
    return b'\x37\xf5'+a+b'\x37\xb1\x00\x01'+b'\x37\xfa'+a+b'\xb0\xee'

def flags(status, value, *, addition=False, previous=None):
    result = (status & ~0x0e00) | (0x800 if value & 0x8000 else 0) | (0x400 if value == 0 else 0)
    if addition:
        require(previous is not None,'missing operand')
        result = (result & ~0x100) | (0x100 if previous==0xffff else 0) | (0x200 if previous==0x7fff else 0)
    return result

def oracle(f, ccr, value, loops=LOOPS):
    if type(loops) is not int or not 1 <= loops <= 64: raise ValueError('loop budget')
    rows=[]
    for iteration in range(loops):
        old=value
        for index,opcode in enumerate(FORMS):
            pc=f.main+index*4
            nxt=f.main if index==3 else pc+4
            if index==0: ccr=flags(ccr,value)
            if index==1:
                value=(value+1)&0xffff
                ccr=flags(ccr,value,addition=True,previous=old)
            if index==2: ccr=flags(ccr,value)
            ccr=(ccr&0xfff0)|(nxt>>16)
            rows.append(dict(iteration=iteration,opcode=opcode,pc=pc,nextPc=nxt,ccr=ccr,d=value,
                         reads=[f.scratch,f.scratch+1] if index==0 else [],
                         writes=[f.scratch,f.scratch+1] if index==2 else []))
    return rows

def execute_loop(cpu,f,*,known_mask,epoch,loops=LOOPS):
    # Admission is explicitly CPU-only. No peripheral readiness is inferred.
    gate=assess(Boundary(address(cpu),f.main,cpu.ccr(),known_mask,cpu.suspended,cpu.steps,6,False,epoch),
        required_ccr_mask=0x80ff,required_peripherals=(),receipts=(),peripheral_requirements_declared=True)
    require(gate['mainAdmitted'],('admission',gate))
    require(cpu.ek==0,'scratch bank')
    expected=oracle(f,cpu.ccr(),int.from_bytes(cpu.mem[f.scratch:f.scratch+2],'big'),loops)
    wanted=bytearray(cpu.mem)
    preserved={n:getattr(cpu,n) for n in ('e','ix','iy','iz','sp','sk','zk','xk','yk','ek','am','hr','ir','xmsk','ymsk','sl','bdm_enabled')}
    rows=[]
    for i,w in enumerate(expected):
        require(cpu.suspended is None and address(cpu)==w['pc'],'prestep boundary')
        cpu.reads.clear(); cpu.writes.clear(); cpu.step(w['pc'])
        row=dict(iteration=w['iteration'],opcode=cpu.ins.key,pc=w['pc'],nextPc=address(cpu),ccr=cpu.ccr(),d=cpu.d,reads=sorted(cpu.reads),writes=sorted(cpu.writes))
        require(row==w,('trace mismatch',i,row,w))
        require(cpu.steps==7+i and cpu.suspended is None,'step count/lifecycle')
        require(all(getattr(cpu,n)==v for n,v in preserved.items()),'register changed')
        if w['opcode']=='37FA': wanted[f.scratch:f.scratch+2]=w['d'].to_bytes(2,'big')
        require(cpu.mem==wanted,('memory changed',i))
        rows.append(row)
    require(address(cpu)==f.main,'cycle boundary')
    return {'gate':gate,'loopCount':loops,'mainSteps':len(rows),'trace':rows,'finalScratch':int.from_bytes(cpu.mem[f.scratch:f.scratch+2],'big')}

def scenario(cls,f,kind,flags_value):
    cpu=cls(f.vector()); cpu.set_ccr(flags_value|5)
    cpu.d,cpu.e,cpu.ix=0xaaaa,0xbbbb,0xcccc
    cpu.iy,cpu.am,cpu.hr,cpu.ir=0xdddd,0x12345,0x2345,0x3456
    cpu.suspended='WAI';cpu.steps=12
    code=b''.join(raw for _,raw in f.instructions())
    cpu.mem[f.entry:f.entry+len(code)]=code
    body=loop_bytes(f.scratch)
    cpu.mem[f.main:f.main+len(body)]=body
    cpu.mem[f.scratch-1:f.scratch+3]=bytes.fromhex('a5dead5a')
    for sp in (f.initial_sp,f.final_sp):
        a=(f.sk<<16)|sp;cpu.mem[a-4:a+4]=b'\x93'*8
    before=bytearray(cpu.mem)
    kw={'prior_known_mask':0xffff} if kind=='warm' else {'unknown_ccr':flags_value}
    receipt=reset_ingress(cpu,kind=kind,bkpt=(1,1),**kw)
    require(receipt.first_fetch==f.entry and cpu.steps==0 and cpu.reads==set(range(8)) and not cpu.writes,'reset ingress')
    require(cpu.mem==before,'reset memory')
    expected=expected_trace(f,0x80e0|(flags_value&0x7f00)|(f.entry>>16)); rows=[]
    def observe(i,pc,c):
        row={'opcode':c.ins.key,'pc':pc,'nextPc':address(c),'ccr':c.ccr(),'writes':sorted(c.writes),'reads':sorted(c.reads)}
        require(row==expected[i],('startup',i,row,expected[i]))
        if i==1:before[f.scratch:f.scratch+2]=f.d.to_bytes(2,'big')
        require(c.mem==before,'startup memory')
        rows.append(row)
    require(run_to_marker(cpu,marker=f.main,max_steps=6,observe=observe)==6,'startup count')
    require((cpu.d,cpu.e,cpu.ix,cpu.sp,cpu.sk,cpu.zk,cpu.iz,cpu.ek)==(f.d,f.e,f.x,f.final_sp,f.sk,f.zk,f.iz,0),'startup register state')
    result=execute_loop(cpu,f,known_mask=receipt.ccr_known_mask|0x0e00,epoch=f'{cls.__name__}:{f.entry:x}:{kind}:{flags_value:x}')
    return dict(cpu=cls.__name__,entry=f.entry,main=f.main,kind=kind,flags=flags_value,startupSteps=len(rows),startupTrace=rows,**result)

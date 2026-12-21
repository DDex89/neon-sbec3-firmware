"""Bounded synthetic startup fixture. No stock image or hardware access."""
from dataclasses import dataclass

MASK20 = 0xfffff

@dataclass(frozen=True)
class Fixture:
    entry: int
    main: int
    sk: int
    zk: int
    initial_sp: int
    iz: int
    d: int
    e: int
    x: int
    final_sp: int
    scratch: int

    def vector(self):
        return b''.join(w.to_bytes(2, 'big') for w in (
            self.zk << 8 | self.sk << 4 | self.entry >> 16,
            self.entry & 0xffff, self.initial_sp, self.iz))

    def instructions(self):
        return (('37B5', bytes.fromhex('37b5')+self.d.to_bytes(2,'big')),
                ('37FA', bytes.fromhex('37fa')+self.scratch.to_bytes(2,'big')),
                ('3735', bytes.fromhex('3735')+self.e.to_bytes(2,'big')),
                ('37BC', bytes.fromhex('37bc')+self.x.to_bytes(2,'big')),
                ('37BF', bytes.fromhex('37bf')+self.final_sp.to_bytes(2,'big')),
                ('7A', bytes.fromhex('7a')+self.main.to_bytes(3,'big')))

FIXTURES = (
    Fixture(0x22000,0x34000,0xe,0xf,0x8000,0x1234,0,0x8001,0x5555,0x7ffc,0x9000),
    Fixture(0x2fffa,0x14000,0xa,0x9,0x9000,0x2468,0x8001,0,0xffff,0x8ffc,0x9100),
    Fixture(0x8fffc,0x61000,0xd,0x5,0x4000,0xabcd,0x7fff,0xffff,0,0x3ffc,0x9200),
    Fixture(0xe1000,0x12000,0xc,0x0,0x6000,0,0xffff,0x7fff,0x8000,0x5ffc,0x9300),
)

def address(cpu):
    return cpu.pk << 16 | cpu.pc

def run_to_marker(cpu, *, marker, max_steps, observe):
    """Stop before marker; no call(), no implicit stack, no target execution.

    Callback is executed only after a completed step. Bound applies to this
    invocation, not the lifetime count. It does not model hardware time.
    """
    if type(marker) is not int or not 0 <= marker <= MASK20 or marker & 1:
        raise ValueError('invalid marker')
    if type(max_steps) is not int or max_steps <= 0:
        raise ValueError('invalid step budget')
    for count in range(max_steps+1):
        if cpu.suspended is not None:
            raise RuntimeError('suspended before marker')
        current=address(cpu)
        if current==marker:
            return count
        if count==max_steps:
            raise RuntimeError('marker not reached within budget')
        before=cpu.steps
        cpu.reads.clear(); cpu.writes.clear()
        cpu.step(current)
        if cpu.steps!=before+1:
            raise RuntimeError('unexpected step counter delta')
        observe(count,current,cpu)
    raise AssertionError('unreachable')

def expected_trace(f, initial_ccr):
    """Independent expected state of this six-instruction fixture.

    N,Z,V are modified by loads/stores. Carry and other status bits persist;
    PK follows the resulting address. This is a concrete fixture oracle, not
    propagation of unknown bits through arbitrary instructions.
    """
    status=initial_ccr
    pc=f.entry
    out=[]
    values=(f.d,f.d,f.e,f.x,f.final_sp,None)
    for i,(opcode,raw) in enumerate(f.instructions()):
        nxt=f.main if i==5 else (pc+len(raw))&MASK20
        value=values[i]
        if value is not None:
            status=(status&~0x0e00)|(0x0800 if value&0x8000 else 0)|(0x0400 if value==0 else 0)
        status=(status&0xfff0)|(nxt>>16)
        out.append({'opcode':opcode,'pc':pc,'nextPc':nxt,'ccr':status,'writes':[f.scratch,f.scratch+1] if i==1 else [],'reads':[]})
        pc=nxt
    return out

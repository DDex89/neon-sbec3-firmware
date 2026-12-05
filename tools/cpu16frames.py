"""Opt-in raw CPU16 return-frame model, CPU16RM Rev 1 tables 5-24/25.

Inherits the instruction interpreter, but keeps actual stacked return
addresses. Explicit accepted-IRQ injection is NOT interrupt recognition,
peripheral simulation, exception arbitration or a timing model.
Ordinary call/return frames differ from those in the base CPU class.
"""
from cpu16sim import CPU, Halt, M20


class RawFrameCPU(CPU):
    def call(self, entry, max_steps=200000):
        self._require_running()
        self.reads, self.writes = set(), set()
        self.steps = 0
        sentinel = 0xFFFFE
        self._push_return(sentinel + 2)
        self.jump(entry)
        while True:
            self._require_running()
            pc = (self.pk << 16) | self.pc
            if pc == sentinel:
                return self.steps
            if self.steps >= max_steps:
                raise Halt("step limit at $%05X" % pc)
            self.step(pc)

    def op_JSR(self, ins, f, nxt):
        target = f["zbhhll"] if ins.mode == "EXT20" else self.ea(ins)
        self._push_return(nxt + 2)
        self.jump(target)

    def op_BSR(self, ins, f, nxt):
        self._push_return(nxt + 2)
        self.jump(ins.target())

    op_LBSR = op_BSR

    def op_RTS(self, ins, f, nxt):
        pk = self.pull() & 15
        pc = self.pull()
        self.jump(((pk << 16) | pc) - 2)

    def enter_accepted_irq(self, handler, level):
        """Inject an already accepted maskable IRQ at the current next opcode.

        Caller selects a legitimate instruction boundary, vector target and
        interrupt level. No sampling, post-mask delay, IRQ7 edge, or
        exception bus cycles are simulated. WAI and LPSTOP can wake on a
        higher maskable level; LPSTOP uses the IP copied at entry.
        """
        if not 1 <= level <= 6 or not 0 <= handler <= 0xFFFF or handler & 1:
            raise ValueError("only even bank-0 handler and maskable levels 1..6")
        if self.suspended == "BGND":
            raise ValueError("maskable IRQ cannot resume background debug mode")
        mask = (self.ccr() >> 5) & 7
        if self.suspended == "LPSTOP":
            mask = self._lpstop_ip
        if level <= mask:
            raise ValueError("maskable IRQ not above current IPL")
        self._push_return(((self.pk << 16) | self.pc) + 6)
        self.set_ccr((self.ccr() & 0xFF1F) | (level << 5), pk=False)
        self.jump(handler)
        self.suspended = None
        self._lpstop_ip = None


def raw_frame_selftest():
    c = RawFrameCPU(b"", 0x800)
    calls = irq = 0
    for bank in range(16):
        for off in (0,0xFFFA,0xFFFC,0xFFFE):
            p = bank*0x10000+off
            for op in (bytes.fromhex("36 10"), bytes.fromhex("27 F9 00 10"),
                       bytes.fromhex("FA 00 20 00")):
                c.reset_regs()
                c.set_ccr(0xAB50 | bank)
                for j,b in enumerate(op):
                    c.mem[(p+j)&M20] = b
                # Decoder itself does not fetch instructions across the
                # top of its 1 MB memory. Do not count such fetches.
                if p + len(op) > len(c.mem):
                    continue
                s = 0xF0000+c.sp
                nxt = (p+len(op))&M20
                raw = (nxt+2)&M20
                c.step(p)
                target = (p+6+0x10)&M20 if op[0]!=0xFA else 0x2000
                assert (c.pk<<16)|c.pc == target
                assert c.rw(s)==(raw&0xFFFF)
                assert c.rw(s-2)==(0xAB50|(raw>>16))
                assert c.sp==((s-4)&0xFFFF)
                c.mem[target:target+2]=bytes.fromhex("27 F7")
                c.set_ccr(0xD780|c.pk)
                c.step(target)
                assert (c.pk<<16)|c.pc == nxt
                assert c.ccr()==(0xD780|(nxt>>16))
                assert 0xF0000+c.sp==s
                calls+=1
            for level in range(1,7):
                c.reset_regs()
                old=0xAB10|((level-1)<<5)|bank
                c.set_ccr(old)
                c.jump(p)
                s=0xF0000+c.sp
                raw=(p+6)&M20
                c.enter_accepted_irq(0x3000,level)
                assert c.rw(s)==(raw&0xFFFF)
                assert c.rw(s-2)==((old&0xFFF0)|(raw>>16))
                assert ((c.ccr()>>5)&7)==level and c.pk==0
                c.mem[0x3000:0x3002]=bytes.fromhex("27 77")
                c.set_ccr(0xD7E0)
                c.step(0x3000)
                assert (c.pk<<16)|c.pc==p and c.ccr()==old
                assert 0xF0000+c.sp==s
                irq+=1
    assert (calls,irq)==(190,384)
    # Nested IRQ3 -> IRQ4 and rejected same/lower requests.
    c.reset_regs()
    c.set_ccr(0xAB10)
    c.jump(0x1FFFC)
    s=c.sp
    c.enter_accepted_irq(0x3000,3)
    first=c.ccr()
    for level in (1,2,3):
        try:
            c.enter_accepted_irq(0x4000,level)
        except ValueError:
            pass
        else:
            raise AssertionError("masked IRQ admitted")
    assert c.sp==s-4 and c.ccr()==first
    c.enter_accepted_irq(0x4000,4)
    assert c.sp==s-8
    c.mem[0x4000:0x4002]=bytes.fromhex("27 77")
    c.step(0x4000)
    assert c.sp==s-4 and c.ccr()==first and c.pc==0x3000
    c.step(0x3000)
    assert c.sp==s and ((c.pk<<16)|c.pc)==0x1FFFC
    assert c.ccr()==0xAB11
    c.mem[0x2000:0x2002]=bytes.fromhex("27 F7")
    assert c.call(0x2000)==1 and c.sp==s
    print("Raw CPU16 frames: 190 call/RTS, 384 accepted IRQ/RTI, nested and masked controls; no automatic recognition.")


if __name__=="__main__":
    raw_frame_selftest()

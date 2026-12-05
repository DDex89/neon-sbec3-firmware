"""Synthetic functional checks against CPU16RM §§3, 6, 9 and 10."""
from cpu16frames import RawFrameCPU
from cpu16sim import CPU, Halt


MASK = 0xFFFFF
NOP = bytes.fromhex("274C")
RTI = bytes.fromhex("2777")


def check_rejected(error_type, operation):
    try:
        operation()
    except error_type:
        return
    raise AssertionError("operation unexpectedly succeeded")


def pc(cpu):
    return cpu.pk << 16 | cpu.pc


def check_exceptions(cpu_type):
    count = 0
    for opcode, vector, other_vector in (("3720", 0xC, 0xE), ("37A6", 0xE, 0xC)):
        for bank in range(16):
            for offset in (0x200, 0xFFF6, 0xFFF8, 0xFFFC, 0xFFFE):
                cpu = cpu_type(b"")
                entry = bank << 16 | offset
                after = (entry + 2) & MASK
                raw = (entry + 8) & MASK
                status = 0xDB70 ^ (0x0180 if offset & 4 else 0)
                cpu.set_ccr(status | bank)
                stack = 0xE0000
                cpu.set20("S", stack)
                cpu.mem[entry:entry + 2] = bytes.fromhex(opcode)
                cpu.mem[vector:vector + 2] = bytes.fromhex("3000")
                cpu.mem[other_vector:other_vector + 2] = bytes.fromhex("4000")
                cpu.mem[0x3000:0x3002] = RTI

                cpu.step(entry)
                assert pc(cpu) == 0x3000 and cpu.ccr() == status
                assert (cpu.sk, cpu.sp) == (0xD, 0xFFFC)
                assert cpu.reads == {vector, vector + 1}
                assert cpu.writes == set(range(stack - 2, stack + 2))
                assert cpu.mem[stack - 2:stack + 2] == bytes((
                    status >> 8, (status & 0xF0) | (raw >> 16),
                    (raw >> 8) & 0xFF, raw & 0xFF,
                ))

                cpu.set_ccr(0x2460)
                cpu.step(0x3000)
                assert pc(cpu) == after and cpu.ccr() == status | (after >> 16)
                assert (cpu.sk, cpu.sp) == (0xE, 0)
                count += 1
    return count


def check_suspend(cpu_type):
    count = 0
    for opcode, mode, status in (
        ("27F1", None, 0xD760),
        ("27F1", "LPSTOP", 0x5760),
        ("27F3", "WAI", 0xD760),
        ("27F3", "WAI", 0x5760),
        ("37A6", "BGND", 0xD760),
    ):
        cpu = cpu_type(b"", bdm_enabled=(mode == "BGND"))
        entry = 0x1FFFE
        cpu.mem[entry:entry + 2] = bytes.fromhex(opcode)
        cpu.mem[0x20000:0x20002] = NOP
        cpu.set_ccr(status | 1)
        stack = cpu.sk, cpu.sp
        cpu.step(entry)
        assert cpu.suspended == mode and pc(cpu) == 0x20000
        assert cpu.ccr() == status | 2 and (cpu.sk, cpu.sp) == stack
        assert not cpu.reads and not cpu.writes

        if mode is None:
            cpu.step(0x20000)
            assert cpu.steps == 2 and pc(cpu) == 0x20002
        else:
            check_rejected(Halt, lambda: cpu.step(0x20000))
            check_rejected(Halt, lambda: cpu.call(0x20000))
            assert cpu.steps == 1 and (cpu.sk, cpu.sp) == stack
            assert not cpu.reads and not cpu.writes
        cpu.reset_regs()
        assert cpu.suspended is None and cpu.bdm_enabled == (mode == "BGND")
        count += 1
    return count


def check_wake():
    count = 0
    for opcode in ("27F1", "27F3"):
        for ipl in range(8):
            cpu = RawFrameCPU(b"")
            cpu.set_ccr(0x0010 | (ipl << 5))
            cpu.mem[0x4FFFE:0x50000] = bytes.fromhex(opcode)
            cpu.mem[0x3000:0x3002] = RTI
            cpu.step(0x4FFFE)
            status = cpu.ccr()
            mode = cpu.suspended
            stack = cpu.sk, cpu.sp
            if opcode == "27F1":
                # A host-side CCR edit does not change the simulated EBI copy.
                cpu.set_ccr(status & ~0xE0)
            for level in range(1, min(ipl, 6) + 1):
                check_rejected(ValueError, lambda: cpu.enter_accepted_irq(0x3000, level))
            assert cpu.suspended == mode and pc(cpu) == 0x50000
            assert (cpu.sk, cpu.sp) == stack and not cpu.reads and not cpu.writes
            if ipl < 6:
                before = cpu.ccr()
                cpu.enter_accepted_irq(0x3000, ipl + 1)
                assert cpu.suspended is None and pc(cpu) == 0x3000
                assert (cpu.ccr() >> 5) & 7 == ipl + 1
                cpu.step(0x3000)
                assert pc(cpu) == 0x50000 and cpu.ccr() == before
                assert (cpu.sk, cpu.sp) == stack
            count += 1

    cpu = RawFrameCPU(b"", bdm_enabled=True)
    cpu.set_ccr(0)
    cpu.mem[0x2000:0x2002] = bytes.fromhex("37A6")
    cpu.step(0x2000)
    check_rejected(ValueError, lambda: cpu.enter_accepted_irq(0x3000, 1))
    assert cpu.suspended == "BGND" and pc(cpu) == 0x2002
    assert not cpu.reads and not cpu.writes
    return count + 1


def check_call(cpu_type):
    cpu = cpu_type(b"")
    cpu.mem[0xC:0xE] = bytes.fromhex("3000")
    cpu.mem[0x2000:0x2004] = bytes.fromhex("372027F7")
    cpu.mem[0x3000:0x3002] = RTI
    stack = cpu.sk, cpu.sp
    assert cpu.call(0x2000) == 3 and (cpu.sk, cpu.sp) == stack
    cpu.mem[0x2000:0x2002] = bytes.fromhex("27F3")
    check_rejected(Halt, lambda: cpu.call(0x2000))
    assert cpu.suspended == "WAI" and cpu.steps == 1 and pc(cpu) == 0x2002
    return 2


if __name__ == "__main__":
    cpus = CPU, RawFrameCPU
    frames = sum(check_exceptions(cpu) for cpu in cpus)
    suspend = sum(check_suspend(cpu) for cpu in cpus)
    wake = check_wake()
    calls = sum(check_call(cpu) for cpu in cpus)
    assert (frames, suspend, wake, calls) == (320, 10, 17, 4)
    print(f"PASS: {frames} exception/RTI, {suspend} suspension, "
          f"{wake} IRQ wake/masking, {calls} routine cases")

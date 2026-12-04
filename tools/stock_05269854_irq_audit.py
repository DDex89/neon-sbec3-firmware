"""Exact SOHC stock counter and PIT calibration regression."""

from hashlib import sha256
from itertools import product
from pathlib import Path
import sys

from cpu16frames import RawFrameCPU

COUNT, RUNTIME = 0x010B, 0x03A0
START, END = 0x0E6A4, 0x0E6BA
WINDOW = (START, 0x0E6A8, 0x0E6AA, 0x0E6AC, 0x0E6B0, 0x0E6B6)
TFLG2, SPSR = 0xFF923, 0xFFC1F


class StackTrace(RawFrameCPU):
    def __init__(self, image):
        super().__init__(image, 0x800)
        self.minimum_sp = self.sp

    def step(self, address):
        super().step(address)
        self.minimum_sp = min(self.minimum_sp, self.sp)

    def enter_accepted_irq(self, handler, level):
        super().enter_accepted_irq(handler, level)
        self.minimum_sp = min(self.minimum_sp, self.sp)


def pc(cpu):
    return (cpu.pk << 16) | cpu.pc


def state(cpu):
    return cpu.d, cpu.e, cpu.ix, cpu.iy, cpu.iz, cpu.k(), cpu.sk, cpu.sp, cpu.ccr(), pc(cpu)


def advance(cpu, stop):
    for _ in range(1500):
        address = pc(cpu)
        if address == stop:
            return True
        if address == END:
            return False
        if address == 0x13E70:
            cpu.wb(SPSR, 0x80)  # Synthetic QSPI completion.
        cpu.step(address)
    raise AssertionError(f"did not reach ${stop:05X}")


def check_pai(image):
    vector = int.from_bytes(image[0x80:0x82], "big")
    assert vector == 0x05108
    cases = accepted = stale = 0
    for seed, running, pending, injection in product((7, 0xFF), (False, True), (False, True), WINDOW):
        cpu = RawFrameCPU(image, 0x800)
        cpu.set_ccr(0)
        cpu.ram_word(COUNT, seed << 8 | 0x9A)
        cpu.ram_byte(RUNTIME, 0x33)
        cpu.ram_byte(0x0588, 0x80 if running else 0)
        cpu.wb(TFLG2, 0x20 if pending else 0)
        cpu.jump(START)
        hit = advance(cpu, injection)
        if hit:
            before = state(cpu)
            cpu.enter_accepted_irq(vector, 3)
            assert advance(cpu, injection)
            assert state(cpu) == before
            assert cpu.ram_byte(RUNTIME) == 0x33
            if pending:
                assert cpu.ram_word(COUNT) == 0
            accepted += 1
        assert advance(cpu, END)
        want = seed if seed == 0xFF else seed + 1
        runtime = want if running and seed != 0xFF else 0x33
        if hit and pending:
            if injection == START:
                want, runtime = 1, 1 if running else 0x33
            elif seed == 0xFF or injection >= 0x0E6B0:
                want = 0
            else:
                stale += 1
        assert (cpu.ram_byte(COUNT), cpu.ram_byte(RUNTIME)) == (want, runtime),             (seed, running, pending, hex(injection), cpu.ram_byte(COUNT), cpu.ram_byte(RUNTIME))
        cases += 1

    cpu = RawFrameCPU(image, 0x800)
    cpu.set_ccr(3 << 5)
    cpu.jump(START)
    before = state(cpu)
    try:
        cpu.enter_accepted_irq(vector, 3)
    except ValueError:
        assert state(cpu) == before
    else:
        raise AssertionError("same-priority IRQ accepted")
    print(f"05269854 PAI: {cases} cases, {accepted} returns, {stale} stale Count3s writes, one IPL control")



def supply_capture(cpu, index):
    polarity = cpu.ram_byte(0x03A1) & 0x20
    cpu.wb(0xFF90C, (cpu.rb(0xFF90C) & 0x7F) | (0 if polarity else 0x80))
    cpu.ram_byte(0x032B, 0x91 if index % 4 == 2 else 0x92)
    capture = (0x8000 + 0x800 * index) & 0xFFFF
    cpu.ww(0xFF90E, capture)
    cpu.ww(0xFF90A, capture + 0x100)
    cpu.ww(0xFF910, capture - 0x20)


def check_ic1(image, nested_site=None):
    vector = int.from_bytes(image[0x82:0x84], "big")
    assert vector == 0x0482A
    cases = stale_count = stale_runtime = nested_cases = 0
    minimum_sp = 0x87FE
    irq4 = int.from_bytes(image[0x28:0x2A], "big")
    assert irq4 == 0x05E00
    for seed, running, injection in product((7, 0xFF), (False, True), WINDOW):
        cpu = StackTrace(image)
        cpu.set_ccr(0xA820)
        # Provide a synthetic synchronized predecessor and the stock ADC/capture
        # input samples. Dispatch and all later instructions execute natively.
        for offset, value in ((0x0161,0xF4),(0x0162,0xE1),(0x0163,2),(0x0311,0xC6),
                              (0x0323,0x4A),(0x0333,0x9B),(0x036E,0x92),(0x036F,0x80),
                              (0x0370,0xC0),(0x0371,0x10),(0x0372,0x22),(0x0374,0x7F),
                              (0x037D,0x20),(0x0394,1),(0x03A1,0xC4)):
            cpu.ram_byte(offset,value)
        for offset, value in ((0x0306,0x2000),(0x0363,0x3BFF),(0x0368,0x4401)):
            cpu.ram_word(offset,value)
        for address, value in ((0xFF70E,0x80),(0xFF70F,0x1F),(0xFF711,0x93),
                               (0xFF713,0x4A),(0xFF715,0xA5)):
            cpu.wb(address,value)
        for index in range(3):
            cpu.jump(START)
            supply_capture(cpu,index)
            before=state(cpu)
            cpu.enter_accepted_irq(vector,3)
            if nested_site is not None and index == 0:
                assert advance(cpu, nested_site)
                assert (cpu.ccr() >> 5) & 7 == 3
                nested_context = state(cpu)
                cpu.ram_byte(0x0422, 0x80)
                cpu.ram_word(0x0816, 0x007E)
                cpu.enter_accepted_irq(irq4, 4)
                assert advance(cpu, nested_site) and state(cpu) == nested_context
                nested_cases += 1
            assert advance(cpu,START) and state(cpu)==before

        cpu.ram_word(COUNT,seed<<8|0x9A)
        cpu.ram_byte(RUNTIME,0x33)
        # The fourth capture starts from engine-not-turning when requested.
        cpu.ram_byte(0x0588,0x80 if running else 0)
        cpu.jump(START)
        hit=advance(cpu,injection)
        if hit:
            before=state(cpu)
            supply_capture(cpu,3)
            cpu.enter_accepted_irq(vector,3)
            assert advance(cpu,injection) and state(cpu)==before
            if not running:
                assert cpu.ram_word(COUNT)==cpu.ram_byte(RUNTIME)==0
        assert advance(cpu,END)
        count=seed if seed==0xFF else seed+1
        runtime=count if running and seed!=0xFF else 0x33
        if hit and not running:
            if injection==START:
                count=runtime=1
            elif seed==0xFF:
                count=runtime=0
            else:
                runtime=seed+1
                stale_runtime+=1
                if injection>=0x0E6B0:
                    count=0
                else:
                    stale_count+=1
        assert (cpu.ram_byte(COUNT),cpu.ram_byte(RUNTIME))==(count,runtime), (
            seed,running,hex(injection),cpu.ram_byte(COUNT),cpu.ram_byte(RUNTIME))
        cases += 1
        minimum_sp = min(minimum_sp, cpu.minimum_sp)
        candidate = set(range(0xF85F2, 0xF8600))
        assert candidate.isdisjoint(cpu.reads | cpu.writes)
    if nested_site is not None:
        assert nested_cases == cases
        print(f"05269854 IRQ4 inside IC1 ${nested_site:05X}: {nested_cases} returns, "
              f"SP low ${minimum_sp | 0xF0000:05X}, depth {0x87FE - minimum_sp} bytes")
        return
    print(f"05269854 IC1: {cases} cases, {stale_count} stale Count3s and {stale_runtime} stale RunTime writes")


def check_iac(image):
    cpu = RawFrameCPU(image, 0x800)
    for baro, voltage in product((146, 203, 235), range(256)):
        cpu.reset_regs()
        cpu.set_ccr(3 << 5)
        cpu.ram_byte(0x0D, baro)
        cpu.ram_byte(0x041E, voltage)
        cpu.jump(0x0B540)
        assert advance(cpu, 0x0B560)
        assert cpu.a == 0
        cpu.step(pc(cpu))
        assert pc(cpu) == 0x0B5A6 and ((cpu.ccr() >> 5) & 7) == 3
    print("05269854 IAC: 768 native lookup and gate cases")


if __name__ == "__main__":
    image = Path(sys.argv[1]).read_bytes()
    assert sha256(image).hexdigest() == "aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38"
    check_pai(image)
    check_ic1(image)
    for site in (0x0482E, 0x04830, 0x0490E, 0x049A2, 0x049A6):
        check_ic1(image, site)
    check_iac(image)

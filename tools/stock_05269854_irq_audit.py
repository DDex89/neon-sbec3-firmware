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


# SYNC-MONITOR-01: CamCrankSyncMonitor ($1B700, foreground) against the IC1
# mismatch path ($048C6). RAM offsets in bank F.
SYNC_COUNT, SYNC_FLAGS2, SYNC_BUCKET = 0x0010, 0x03A2, 0x0167
MON_START, MON_END = 0x1B700, 0x1B7C8          # entry and RTS
MON_LOAD, MON_STORE, MON_SET = 0x1B78A, 0x1B796, 0x1B79A
MON_BOUNDARIES = (0x1B786, 0x1B78A, 0x1B78C, 0x1B78E, 0x1B790, 0x1B794, 0x1B796,
                  0x1B798, 0x1B79A, 0x1B79E, 0x1B7A2)
BUCKET_BOUNDARIES = (0x1B70C, 0x1B710, 0x1B714, 0x1B716, 0x1B71E, 0x1B72C, 0x1B730, 0x1B734)


def mismatch_ic1_state(cpu, guard):
    """Synchronised predecessor whose next IC1 edge sees the cam pin against the expected
    phase (CrankSyncFlags $80, bit 5 clear, PACTL bit 7 clear) and takes $048C6. guard selects
    whether the count clear runs: SparkFlags bit 5 set and RefPeriod $0080 < $00EA."""
    cpu.ram_byte(0x03A1, 0x80)                     # CrankSyncFlags: synchronised, bit 5 clear
    cpu.wb(0xFF90C, cpu.rb(0xFF90C) & 0x7F)        # PACTL bit 7 (cam pin) clear
    cpu.ram_byte(0x0394, 1)                        # MonStartDelay running: skip first-edge bits
    cpu.ram_byte(0x0600, 0x20 if guard else 0)     # SparkFlags bit 5
    cpu.ram_word(0x0363, 0x0080)                   # RefPeriod
    cpu.ww(0xFF90E, 0x8000)                        # TIC1
    cpu.ww(0xFF910, 0x7F00)                        # TIC2: TIC1 - TIC2 >= $10, not noise
    cpu.ww(0xFF90A, 0x8100)                        # TCNT past TIC1 + $30


def monitor_state(cpu, count, flag, bucket):
    cpu.ram_byte(0x06D6, 0xFF)                     # INC -> 0: bucket test and publication pass
    cpu.ram_byte(0x06D8, 1)
    cpu.ram_byte(0x06D7, 0)
    cpu.ram_byte(0x0177, 5)
    cpu.ram_byte(0x0588, 0x80)                     # EngineStateFlags bit 7: engine turning
    cpu.ram_byte(0x017B, 0)                        # CamCrankFlags bit 4 clear: monitor not done
    cpu.ram_byte(0x0109, 3)
    cpu.ram_byte(SYNC_COUNT, count)
    cpu.ram_byte(SYNC_FLAGS2, 0x01 if flag else 0)
    cpu.ram_byte(SYNC_BUCKET, bucket)


def monitor_alone(count, flag):
    """Stock monitor publication on its own: (count, flag bit 0)."""
    if count < 0x32:
        return count + 1, 0
    return count, 1


def check_sync_monitor(image):
    vector = int.from_bytes(image[0x82:0x84], "big")
    assert vector == 0x0482A
    # The monitor reaches its publication with the seeded predecessor.
    tally = dict(cases=0, returns=0, stale_count=0, stale_flag=0, clean=0, guard=0, bucket=0,
                 coalesced=0, pending=0)
    minimum_sp = 0x87FE
    seeds = (0, 1, 0x30, 0x31, 0x32, 0x33, 0xFE, 0xFF)
    for count, flag, guard, cut in product(seeds, (False, True), (True, False), MON_BOUNDARIES + (None,)):
        cpu = StackTrace(image)
        cpu.set_ccr(0)
        monitor_state(cpu, count, flag, 0)
        mismatch_ic1_state(cpu, guard)
        cpu.jump(MON_START)
        executed_load = False
        if cut is not None:
            reached = advance_to(cpu, cut, MON_END)
            if not reached:
                continue                           # boundary not on this branch
            executed_load = cut > MON_LOAD
            before = state(cpu)
            cpu.enter_accepted_irq(vector, 3)
            assert advance_to(cpu, cut, None, 4000) and state(cpu) == before, (count, hex(cut))
            assert cpu.ram_byte(0x03A1) == 0           # IC1 left via the unsynchronised path
            tally["returns"] += 1
            if guard:
                assert (cpu.ram_byte(SYNC_COUNT), cpu.ram_byte(SYNC_FLAGS2) & 1) == (0, 0)
        assert advance_to(cpu, MON_END, None)
        got = (cpu.ram_byte(SYNC_COUNT), cpu.ram_byte(SYNC_FLAGS2) & 1)
        if cut is None or not guard:
            want = monitor_alone(count, flag)
            tally["guard" if cut is not None else "clean"] += 1
        elif not executed_load:
            want = monitor_alone(0, 0)             # IC1 first: monitor reads the cleared count
            tally["clean"] += 1
        else:
            published = cut > (MON_STORE if count < 0x32 else MON_SET)
            if published:
                want = (0, 0)                      # IC1 after the publication: its clear stands
                tally["clean"] += 1
            else:
                # publication from the value loaded before IC1: <50 stores count+1 over the
                # cleared count; >=50 writes no count, so IC1's zero stays and bit 0 is set again
                want = (count + 1, 0) if count < 0x32 else (0, 1)
                tally["stale_count" if count < 0x32 else "stale_flag"] += 1
        assert got == want, (count, flag, guard, hex(cut) if cut else cut, got, want)
        tally["cases"] += 1
        minimum_sp = min(minimum_sp, cpu.minimum_sp)
        assert set(range(0xF85F2, 0xF8600)).isdisjoint(cpu.reads | cpu.writes)
    # Bucket sampling: $0167 test at $1B710, clear at $1B730; IC1 increments it (saturating).
    for bucket, cut in product((0, 1, 0xFE, 0xFF), BUCKET_BOUNDARIES):
        cpu = StackTrace(image)
        cpu.set_ccr(0)
        monitor_state(cpu, 5, False, bucket)
        mismatch_ic1_state(cpu, True)
        cpu.jump(MON_START)
        if not advance_to(cpu, cut, MON_END):
            continue
        before = state(cpu)
        cpu.enter_accepted_irq(vector, 3)
        assert advance_to(cpu, cut, None, 4000) and state(cpu) == before
        assert advance_to(cpu, MON_END, None)
        inc = min(bucket + 1, 0xFF)                # IC1: INCB; BEQ keeps $FF
        tested = inc if cut <= 0x1B710 else bucket # value seen by TST at $1B710
        if cut <= 0x1B730 and tested:
            want = 0                               # CLR at $1B730 after the IC1 increment
            if cut > 0x1B710:
                tally["coalesced"] += 1            # increment after the test is discarded
        else:
            want = 1 if cut > 0x1B730 else inc     # after the clear, or test saw zero
            if not tested:
                tally["pending"] += 1
        got = (cpu.ram_byte(SYNC_BUCKET), cpu.ram_byte(0x06D7))
        assert got == (want, 1 if tested else 0), (bucket, hex(cut), got, want)
        tally["bucket"] += 1
    # Same-priority control: IC1 is not accepted at IPL 3.
    cpu = StackTrace(image)
    cpu.set_ccr(3 << 5)
    monitor_state(cpu, 0x10, False, 0)
    cpu.jump(MON_START)
    assert advance_to(cpu, MON_STORE, MON_END)
    try:
        cpu.enter_accepted_irq(vector, 3)
    except ValueError:
        pass
    else:
        raise AssertionError("same-priority IC1 accepted inside the monitor")
    print("05269854 SYNC-MONITOR-01: %d publication cases, %d IC1 returns, %d stale counts, %d stale "
          "flags, %d clean, %d guard-off; %d bucket cases (%d coalesced, %d pending); SP low $%05X; "
          "one IPL control" % (tally["cases"], tally["returns"], tally["stale_count"], tally["stale_flag"],
                               tally["clean"], tally["guard"], tally["bucket"], tally["coalesced"],
                               tally["pending"], minimum_sp | 0xF0000))


def advance_to(cpu, stop, end, limit=3000):
    for _ in range(limit):
        address = pc(cpu)
        if address == stop:
            return True
        if end is not None and address == end:
            return False
        cpu.step(address)
    raise AssertionError(f"did not reach ${stop:05X} from ${pc(cpu):05X}")


if __name__ == "__main__":
    image = Path(sys.argv[1]).read_bytes()
    assert sha256(image).hexdigest() == "aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38"
    check_pai(image)
    check_ic1(image)
    for site in (0x0482E, 0x04830, 0x0490E, 0x049A2, 0x049A6):
        check_ic1(image, site)
    check_iac(image)
    check_sync_monitor(image)

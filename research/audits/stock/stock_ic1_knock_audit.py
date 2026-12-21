#!/usr/bin/env python3
"""Track byte and word writes from the stock IC1 knock routines on both 128 KiB ROMs."""

from copy import deepcopy
from dataclasses import dataclass
import hashlib
import json
import re

from stock_obd_reset_retention_audit import CPU, RAM_BASE, ROOT, decode
from cpu16 import sext
from cpu16frames import RawFrameCPU


@dataclass(frozen=True)
class Layout:
    sample: int
    learn: int
    cylinder_count: int
    rpm_table: int
    noise: int
    retard: int
    learn_fault: int
    learn_fault_mask: int


LAYOUTS = {
    "04887050": Layout(0x1D48A, 0x1D5FC, 0x51D3, 0x1C75, 0x11, 0x376, 0x144, 0x80),
    "05293013AC": Layout(0x155EC, 0x1575E, 0x51DF, 0x1C8D, 0x13, 0x390, 0x169, 0x10),
}
CANDIDATE = set(range(0xF85F2, 0xF8600))
SELECTOR = (1, 0, 2, 3)
IC1_DISPATCH = (0x0481A, 0x0481E, 0x04822, 0x04826)
FOREGROUND_RESUME = {"04887050": 0x11D54, "05293013AC": 0x11C72}
IC1_SIGNED_DIVISION_SITES = {
    "04887050": (0x09908, 0x09966, 0x09A42),
    "05293013AC": (0x09A04, 0x09A62, 0x09B3E),
}
# Captured as dividend, divisor, quotient, remainder and rounding carry.
IC1_SIGNED_DIVISIONS = ((-29760, 1898, -15, -1290, 1),
                        (-384000, 1186, -323, -922, 1),
                        (0, 1898, 0, 0, 0))
IRQ4_LAYOUTS = {
    "04887050": (0x05E00, 0x14F9A, 0x044C, 0x0E83A),
    "05293013AC": (0x05E0C, 0x198E2, 0x0466, 0x0E93A),
}
CCD_BODY_STATUS = 0x7E
STACK_START = 0xF8700
STACK_END = 0xF8800


class Trace(RawFrameCPU):
    """Distinguish frame stores from routine writes and preserve instruction width."""

    def __init__(self, image):
        super().__init__(image, ram_size=0x800)
        self.stores = []

    def wb(self, address, value):
        super().wb(address, value)
        self.stores.append((address, 1))

    def ww(self, address, value):
        CPU.wb(self, address, value >> 8)
        CPU.wb(self, address + 1, value)
        self.stores.append((address, 2))

    def push(self, value):
        super().push(value)
        self.stores.pop()


def context(cpu):
    return (cpu.d, cpu.e, cpu.reg20("X"), cpu.reg20("Y"), cpu.reg20("Z"),
            cpu.sp, cpu.sk, cpu.k(), cpu.ccr(), cpu.pk, cpu.pc)


def equates(pn):
    source = (ROOT / "src" / pn / "00_equates.asm").read_text(encoding="utf-8")
    return {name: int(value, 16) for name, value in
            re.findall(r"^(\w+)\s+equ\s+\$([0-9A-Fa-f]+)", source, flags=re.M)}


def check_writes(cpu, entry, byte_offsets, word_offsets):
    assert CANDIDATE.isdisjoint(cpu.writes), (entry, CANDIDATE & cpu.writes)
    expected = {(RAM_BASE + offset, 1) for offset in byte_offsets}
    expected.update((RAM_BASE + offset, 2) for offset in word_offsets)
    actual = set(cpu.stores)
    assert actual == expected, (
        f"${entry:05X}",
        [(hex(address), width) for address, width in sorted(actual ^ expected)],
    )


def execute(cpu, entry, byte_offsets, word_offsets=()):
    sp = cpu.sp
    stack_bank = cpu.sk
    z_base = cpu.reg20("Z")
    cpu.call(entry, max_steps=1000)
    assert cpu.reg20("Z") == z_base == RAM_BASE
    assert (cpu.sk, cpu.sp) == (stack_bank, sp)
    check_writes(cpu, entry, byte_offsets, word_offsets)


def sample_cpu(image, layout, addresses, *, cpu_type=Trace, **overrides):
    cpu = cpu_type(image)
    cpu.xk, cpu.yk = 7, 9
    values = {
        "ADCSTAT_L": 0x04, "RJURR1_L": 0x4A, "RJURR2_L": 0xA5,
        "Map": 0x92, "KnockMapThreshold": 0x92, "CoolantTemp": 0x6E,
        "KnockThresholdNow": 0x4A, "KnockRetardMax": 0x7F,
        "KnockSensorCheckCounter": 2, "KnockChannel1Filtered": 0xF4, "KnockChannel2Filtered": 0xE1,
        "KnockSensorSignalMin": 0x20, "KnockEventCount": 0x22,
    }
    values.update(overrides)
    for name, value in values.items():
        cpu.ram_byte(addresses[name], value)
    for index in range(6):
        cpu.ram_byte(layout.retard + index, 0x10 + index)
    return cpu


def check_samples(image, layout, addresses):
    count = 0
    raw_writes = [addresses[name] for name in
                  ("KnockChannel1Raw", "KnockChannel2Raw", "KnockSignal")]
    countdown = addresses["KnockSensorCheckCounter"]
    for cylinder, selected in enumerate(SELECTOR):
        for logged, step in ((0x00, 2), (0x80, 6)):
            cpu = sample_cpu(image, layout, addresses,
                             CylinderIndex=cylinder, SciLogFlags=logged)
            expected = raw_writes + [countdown, addresses["LookupResult"],
                                     addresses["Temp4FE"]]
            if not logged:
                expected.extend((addresses["SciLogFlags"], addresses["KnockEventCount"]))
            execute(cpu, layout.sample, expected + list(range(layout.retard, layout.retard + 4)))
            stores = [address - RAM_BASE for address, _ in cpu.stores
                      if layout.retard <= address - RAM_BASE < layout.retard + 6]
            assert stores == [layout.retard + selected,
                              *(layout.retard + index for index in range(3, -1, -1))]
            assert bytes(cpu.mem[RAM_BASE + layout.retard:RAM_BASE + layout.retard + 6]) == (
                bytes([0x10 + selected + step] * 4) + b"\x14\x15"
            )
            assert cpu.ram_byte(addresses["KnockEventCount"]) == (0x22 if logged else 0)
            assert cpu.ram_byte(addresses["Temp4FE"]) == step
            assert [cpu.ram_byte(offset) for offset in raw_writes] == [0x4A, 0xA5, 0x4A]
            count += 1

    for settings in ({"CoolantTemp": 0x6D}, {"Map": 0x91}, {"KnockThresholdNow": 0x4B}):
        cpu = sample_cpu(image, layout, addresses, **settings)
        execute(cpu, layout.sample, raw_writes + [countdown])
        assert cpu.ram_byte(countdown) == (1 if "Map" in settings else 0xFF)
        count += 1
    for fault in ("FaultSet06", "FaultSet0B"):
        cpu = sample_cpu(image, layout, addresses, **{fault: 0x08})
        execute(cpu, layout.sample, raw_writes + [countdown, *range(layout.retard, layout.retard + 6)])
        assert all(cpu.ram_byte(layout.retard + index) == 0 for index in range(6))
        count += 1
    first_filter = addresses["KnockChannel1Filtered"]
    error = addresses["HwErrorFlags"]
    for minimum, expected in ((0x9F, []), (0xA0, [error])):
        cpu = sample_cpu(image, layout, addresses, Map=0x91,
                         KnockSensorCheckCounter=1, KnockSensorSignalMin=minimum)
        execute(cpu, layout.sample, raw_writes + [first_filter, *expected])
        assert cpu.ram_byte(first_filter) == 0x9F
        assert cpu.ram_byte(countdown) == 1
        assert cpu.ram_byte(error) == (0x40 if expected else 0)
        count += 1
    return count


def learn_cpu(image, layout, addresses, rpm):
    cpu = Trace(image)
    cpu.xk, cpu.yk = 7, 9
    for name, value in {
        "CoolantTemp": 0x9B, "Map": 0x91, "KnockMapThreshold": 0x92,
        "AirTemp": 0xC6, "Count3s": 0x13, "KnockNoiseFilterWeight": 0x80,
        "KnockNoiseUpperBound": 0xC0, "KnockNoiseLowerBound": 0x10,
        "KnockSignal": 0x50, "SparkAdvanceD11": 0x40,
    }.items():
        cpu.ram_byte(addresses[name], value)
    for name, value in {"RefPeriod": 0x3C00, "EngineRpm": rpm, "TCNT": 0x8000,
                        "TIC1": 0x8000, "CrankPeriodPrev": 0x8000}.items():
        cpu.ram_word(addresses[name], value)
    for index in range(5):
        cpu.ram_byte(layout.noise + index, 0x20 + index)
    return cpu


def check_learning(image, layout, addresses):
    count = 0
    table = image[layout.rpm_table:layout.rpm_table + 10]
    assert table == bytes.fromhex("20 00 37 00 37 00 37 00 37 00")
    assert image[layout.rpm_table - 4:layout.rpm_table] == bytes.fromhex("03 20 13 C7")
    centers = [int.from_bytes(table[index:index + 2], "big") for index in range(0, 10, 2)]
    half_width = 0x0320
    rpm_values = {0, 0xFFFF}
    for center in centers:
        rpm_values.add(center)
        for edge in (center - half_width, center + half_width):
            rpm_values.update(range(edge - 1, edge + 2))
    selected_cells = set()
    for rpm in sorted(rpm_values):
        selected = next((index for index, center in enumerate(centers)
                         if center - half_width < rpm <= center + half_width), None)
        cpu = learn_cpu(image, layout, addresses, rpm)
        expected = [] if selected is None else [addresses["Temp4F6"], layout.noise + selected]
        execute(cpu, layout.learn, expected)
        if selected is not None:
            selected_cells.add(selected)
            assert cpu.ram_byte(layout.noise + selected) == 0x38 + selected
        count += 1
    assert selected_cells == {0, 1}

    for offset, value in (
        (addresses["CoolantTemp"], 0x9A),
        (addresses["Map"], 0x92),
        (addresses["AirTemp"], 0xC7),
        (addresses["Count3s"], 0x12),
        (addresses["FaultSet05"], 0x10),
        (layout.learn_fault, layout.learn_fault_mask),
    ):
        cpu = learn_cpu(image, layout, addresses, 0x2000)
        cpu.ram_byte(offset, value)
        execute(cpu, layout.learn, [])
        count += 1
    for signal, expected in ((0, 0x10), (0xFF, 0xC0)):
        cpu = learn_cpu(image, layout, addresses, 0x2000)
        cpu.ram_byte(addresses["KnockSignal"], signal)
        cpu.ram_byte(addresses["KnockNoiseFilterWeight"], 0)
        execute(cpu, layout.learn, [addresses["Temp4F6"], layout.noise])
        assert cpu.ram_byte(layout.noise) == expected
        count += 1
    for rpm in (0, 0x2000):
        cpu = learn_cpu(image, layout, addresses, rpm)
        cpu.ram_word(addresses["RefPeriod"], 0x3BFF)
        expected = [addresses["Temp4F2"]]
        if rpm:
            expected.extend((addresses["Temp4F6"], layout.noise))
        timer_words = [addresses[name] for name in ("Temp4F0", "IoTimer4A", "IoTimer4C")]
        execute(cpu, layout.learn, expected, timer_words)
        assert cpu.ram_word(addresses["IoTimer4A"]) == 0x000A
        assert cpu.ram_word(addresses["IoTimer4C"]) == 0x0078
        count += 1
    return count


def call_site_trace(cpu, call_site, irq_trigger, irq_vector=None):
    """Run the real JSR to its continuation, optionally injecting one accepted IRQ5."""
    instruction = decode(cpu.mem, call_site)
    continuation = call_site + instruction.size
    cpu.set_ccr(0x0060)
    cpu.jump(call_site)
    start_sp = cpu.sp
    irq_stores = []
    for _ in range(1000):
        pc = (cpu.pk << 16) | cpu.pc
        if pc == continuation:
            break
        if irq_vector and not irq_stores and cpu.stores and cpu.stores[-1] == irq_trigger:
            before = context(cpu)
            start = len(cpu.stores)
            cpu.enter_accepted_irq(irq_vector, 5)
            for _ in range(100):
                if ((cpu.pk << 16) | cpu.pc) == pc:
                    break
                cpu.step((cpu.pk << 16) | cpu.pc)
            assert context(cpu) == before
            irq_stores = cpu.stores[start:]
        cpu.step(pc)
    else:
        raise AssertionError(f"IC1 call site ${call_site:05X} did not return")
    assert cpu.sp == start_sp and cpu.sk == 0xF and cpu.reg20("Z") == RAM_BASE
    assert CANDIDATE.isdisjoint(cpu.writes)
    return irq_stores


def check_irq5(image, layout, addresses):
    irq_vector = int.from_bytes(image[0x2A:0x2C], "big")
    assert irq_vector in (0xC62C, 0xC72C)
    irq_ram_words = [addresses[name] for name in
                     ("UnexpectedIrqFlags", "UnexpectedEventContextWord1",
                      "UnexpectedEventContextWord0")]
    irq_writes = [(RAM_BASE + addresses[name], 1) for name in ("PFPAR", "DDRF")]
    irq_writes.extend((RAM_BASE + offset, 2) for offset in irq_ram_words)
    for call_site, make_cpu, trigger in (
        (0x0496E, lambda: sample_cpu(image, layout, addresses), layout.retard + 1),
        (0x04EE2, lambda: learn_cpu(image, layout, addresses, 0x2000), addresses["Temp4F6"]),
    ):
        trigger = (RAM_BASE + trigger, 1)
        baseline = make_cpu()
        assert call_site_trace(baseline, call_site, trigger) == []
        assert trigger in baseline.stores
        interrupted = make_cpu()
        assert call_site_trace(interrupted, call_site, trigger, irq_vector) == irq_writes
        assert interrupted.ram_word(addresses["UnexpectedIrqFlags"]) == 0x2000
        split = baseline.stores.index(trigger) + 1
        assert interrupted.stores == baseline.stores[:split] + irq_writes + baseline.stores[split:]
        assert context(interrupted) == context(baseline)
        for address, width in baseline.stores:
            assert interrupted.mem[address:address + width] == baseline.mem[address:address + width]
    return 4


def ic1_cpu(image, layout, addresses, resume, cylinder, cam_phase, *, cpu_type=Trace):
    cpu = sample_cpu(image, layout, addresses, cpu_type=cpu_type)
    for name, value in {
        "CrankSyncFlags": 0xC4 | cam_phase,
        "MonStartDelay": 1,
        "ADCSTAT": 0x80, "ADCSTAT_L": 0x1F, "RJURR0_L": 0x93,
        "Count3s": 0x13, "AirTemp": 0xC6, "CoolantTemp": 0x9B,
        "KnockNoiseUpperBound": 0xC0, "KnockNoiseLowerBound": 0x10,
        "KnockNoiseFilterWeight": 0x80, "CylinderIndex": cylinder,
    }.items():
        cpu.ram_byte(addresses[name], value)
    for name, value in {
        "RefPeriod": 0x3BFF, "EngineRpm": 0x2000, "TCNT": 0x8100,
        "TIC1": 0x8000, "CrankPeriodPrev": 0x4401,
    }.items():
        cpu.ram_word(addresses[name], value)
    for index in range(5):
        cpu.ram_byte(layout.noise + index, 0x20 + index)
    cpu.d, cpu.e, cpu.ix, cpu.iy = 0x1234, 0x2345, 0x3456, 0x4567
    cpu.set_ccr(0xA820)
    cpu.jump(resume)
    return cpu


def run_ic1(cpu, vector, layout, dispatch, helper, divide_sites, before_step=None):
    """Execute a supplied accepted capture through the real vector and RTI."""
    before = context(cpu)
    caller_sp = cpu.sp
    resume = (cpu.pk << 16) | cpu.pc
    cpu.writes.clear()
    cpu.stores.clear()
    cpu.enter_accepted_irq(vector, 3)
    minimum_sp = cpu.sp
    slots, calls, divisions = [], [], []
    for _ in range(1500):
        pc = (cpu.pk << 16) | cpu.pc
        # IC1 can call the same ROM helper as the interrupted foreground.
        if pc == resume and cpu.sp == caller_sp:
            break
        if pc in IC1_DISPATCH:
            slots.append(pc)
        if pc in (layout.sample, layout.learn):
            calls.append(pc)
            assert (cpu.ccr() >> 5) & 7 == 3
        if before_step is not None:
            nested_sp = before_step(cpu, pc)
            if nested_sp is not None:
                minimum_sp = min(minimum_sp, nested_sp)
        signed_divide = pc in divide_sites
        if signed_divide:
            dividend = sext((cpu.e << 16) | cpu.d, 32)
            divisor = sext(cpu.ix, 16)
        cpu.step(pc)
        if signed_divide:
            divisions.append((pc, dividend, divisor, sext(cpu.ix, 16),
                              sext(cpu.d, 16), cpu.c))
        minimum_sp = min(minimum_sp, cpu.sp)
    else:
        raise AssertionError("stock IC1 handler did not return")

    assert slots == ([dispatch] if dispatch else [])
    assert calls == ([helper] if helper else [])
    assert context(cpu) == before, (hex(resume), before, context(cpu))
    assert CANDIDATE.isdisjoint(cpu.writes)
    return minimum_sp, divisions


def supply_ic1_capture(cpu, addresses, index):
    polarity = cpu.ram_byte(addresses["CrankSyncFlags"]) & 0x20
    pactl = cpu.ram_byte(addresses["PACTL"]) & 0x7F
    cpu.ram_byte(addresses["PACTL"], pactl | (0 if polarity else 0x80))
    cpu.ram_byte(addresses["Map"], 0x91 if index % 4 == 2 else 0x92)
    capture = (0x8000 + 0x800 * index) & 0xFFFF
    cpu.ram_word(addresses["TIC1"], capture)
    cpu.ram_word(addresses["TCNT"], capture + 0x100)
    # The IC2 capture precedes IC1 on the same wrapping timebase.
    cpu.ram_word(addresses["TIC2"], capture - 0x20)


def check_ic1_vector(image, layout, addresses, resume, divide_sites):
    vector = int.from_bytes(image[0x82:0x84], "big")
    assert vector == 0x0482A
    assert [decode(image, slot).target() for slot in IC1_DISPATCH] == [
        0x04930, 0x04B1E, 0x04D72, 0x04EFE,
    ]
    assert all(decode(image, site).mn == "EDIVS" for site in divide_sites)
    expected_divisions = [(site, *values) for site, values in
                          zip(divide_sites, IC1_SIGNED_DIVISIONS)]
    positive, repeats = [], []
    division_count = 0
    for cam_phase in (0, 0x20):
        for cylinder in range(4):
            cpu = ic1_cpu(image, layout, addresses, resume, cylinder, cam_phase)
            helpers = (layout.sample, None, layout.learn, None)
            # Supply the pin level and captures. RAM, flags and scratch from
            # each return are left intact for the next accepted IC1.
            for index in range(32):
                cycle, phase = divmod(index, len(IC1_DISPATCH))
                supply_ic1_capture(cpu, addresses, index)
                minimum_sp, divisions = run_ic1(
                    cpu, vector, layout, IC1_DISPATCH[phase], helpers[phase], divide_sites
                )
                assert divisions == (expected_divisions if cycle and phase == 3 else [])
                division_count += len(divisions)
                (repeats if cycle else positive).append(minimum_sp)
                completed = (index + 1) // len(IC1_DISPATCH)
                expected_phase = cam_phase ^ ((completed & 1) << 5)
                assert cpu.ram_byte(addresses["CrankSyncFlags"]) == (
                    0xC0 | expected_phase | (phase + 1)
                )
                assert cpu.ram_byte(addresses["CrankSyncFlags2"]) & 0x10
                assert cpu.ram_byte(addresses["KnockSignal"]) == 0x4A
                assert cpu.ram_byte(addresses["CylinderIndex"]) == (
                    (cylinder + completed) % 4
                )
                retard = RAM_BASE + layout.retard
                assert cpu.mem[retard + 4:retard + 6] == b"\x14\x15"
                if not cycle:
                    assert cpu.mem[retard:retard + 4] == bytes(
                        [0x12 + SELECTOR[cylinder]] * 4
                    )
                noise = RAM_BASE + layout.noise
                expected_noise = 0x35 if index >= 2 else 0x20
                assert cpu.mem[noise:noise + 5] == bytes(
                    [expected_noise, 0x21, 0x22, 0x23, 0x24]
                )

    controls = []
    # Compare mismatched cam levels, lost synchronization and the
    # capture-spacing guard just below and at $0010.
    for flags, pin, gap, expected_flags in (
        (0xC4, 0, None, 0),
        (0xE4, 0x80, None, 0),
        (0x44, 0x80, None, 0),
        (0xC4, 0x80, 0x000F, 0xC4),
        (0xC4, 0x80, 0x0010, 0xC1),
    ):
        cpu = ic1_cpu(image, layout, addresses, resume, 2, flags & 0x20)
        cpu.ram_byte(addresses["CrankSyncFlags"], flags)
        cpu.ram_byte(addresses["PACTL"], pin)
        if gap is not None:
            cpu.ram_word(addresses["RefPeriod"], 0x0070)
            cpu.ram_word(addresses["TIC2"], 0x8000 - gap)
        advances = gap == 0x0010
        minimum_sp, divisions = run_ic1(
            cpu, vector, layout, IC1_DISPATCH[0] if advances else None,
            layout.sample if advances else None, divide_sites
        )
        assert not divisions
        controls.append(minimum_sp)
        assert cpu.ram_byte(addresses["CrankSyncFlags"]) == expected_flags
        assert bool(cpu.ram_byte(addresses["CrankSyncFlags2"]) & 0x10) == advances
    return len(positive), len(controls), len(repeats), division_count, min(
        positive + controls + repeats
    )


def seed_ccd_receive(cpu, addresses, receive_base, buffer, continuation):
    """Supply one byte of an ordinary $7E body-status message."""
    flags = addresses["CcdBusFlags"]
    index = addresses["CcdByteIndex"]
    start = receive_base + 6 * buffer
    # A completed first buffer makes the stock handler choose buffer two.
    cpu.ram_byte(addresses["CcdRxFlags"], 2 if buffer else 0)
    if buffer:
        first_buffer = RAM_BASE + receive_base
        cpu.mem[first_buffer:first_buffer + 3] = bytes((CCD_BODY_STATUS, 0, CCD_BODY_STATUS))
    cpu.ram_byte(flags, (0x20 | buffer) if continuation else 0x80)
    cpu.ram_byte(index, int(continuation))
    cpu.ram_word(addresses["IoBusStatus"], 0)
    data = 0 if continuation else CCD_BODY_STATUS
    cpu.ram_word(addresses["IoBusData"], data)
    if continuation:
        cpu.ram_byte(start, CCD_BODY_STATUS)
    destination = start + int(continuation)
    cpu.ram_byte(destination, 0xFF)
    expected = {RAM_BASE + index: 1 + int(continuation), RAM_BASE + destination: data}
    if not continuation:
        expected[RAM_BASE + flags] = 0x20 | buffer
    return expected


def receive_irq4(cpu, vector, expected, *, before_step=None):
    before = context(cpu)
    resume = (cpu.pk << 16) | cpu.pc
    sp, ccr = cpu.sp, cpu.ccr()
    assert (ccr >> 5) & 7 == 3
    assert cpu.reg20("Z") == RAM_BASE and cpu.sk == 0xF
    stack = (cpu.sk << 16) | sp
    active_stack = bytes(cpu.mem[stack + 2:STACK_END])
    first_store = len(cpu.stores)
    outer_writes = cpu.writes.copy()
    cpu.writes.clear()
    cpu.enter_accepted_irq(vector, 4)
    raw_pc = (resume + 6) & 0xFFFFF
    assert cpu.rw(stack) == raw_pc & 0xFFFF
    assert cpu.rw(stack - 2) == ((ccr & 0xFFF0) | (raw_pc >> 16))
    assert (cpu.ccr() >> 5) & 7 == 4
    if before_step is not None:
        before_step(cpu, vector)
    cpu.step(vector)
    assert (cpu.ccr() >> 5) & 7 == 7
    minimum_sp = cpu.sp
    for _ in range(100):
        pc = (cpu.pk << 16) | cpu.pc
        if pc == resume:
            break
        if before_step is not None:
            before_step(cpu, pc)
        cpu.step(pc)
        minimum_sp = min(minimum_sp, cpu.sp)
    else:
        raise AssertionError("stock CCD IRQ4 handler did not return")
    assert context(cpu) == before
    assert cpu.mem[stack + 2:STACK_END] == active_stack
    frame = set(range(0xF0000 + minimum_sp + 2, stack + 2))
    assert minimum_sp == sp - 18 and min(frame) >= STACK_START
    assert cpu.writes == frame | expected.keys()
    assert set(cpu.stores[first_store:]) == {(address, 1) for address in expected}
    assert {address: cpu.mem[address] for address in expected} == expected
    cpu.writes.update(outer_writes)
    return minimum_sp


def check_nested_irq4(pn, image, layout, addresses, *, before_irq4_step=None):
    vector, rx_table, rx_buffer, deep_site = IRQ4_LAYOUTS[pn]
    assert int.from_bytes(image[0x28:0x2A], "big") == vector
    assert bytes((CCD_BODY_STATUS, 0x83)) in [
        image[offset:offset + 2] for offset in range(rx_table + 2, rx_table + 28, 2)
    ]
    ic1 = int.from_bytes(image[0x82:0x84], "big")
    divide_sites = IC1_SIGNED_DIVISION_SITES[pn]
    first, second, _ = divide_sites
    body = decode(image, IC1_DISPATCH[3]).target()
    assert body == 0x04EFE and decode(image, deep_site).mn == "CLRE"
    ad_start = decode(image, body).target()
    assert ad_start >> 16 == 1
    boundaries = (
        body, ad_start, first, first + decode(image, first).size,
        second + decode(image, second).size, deep_site,
    )
    controls, nested = 0, 0
    lowest_sp = 0x87FE
    for cam, cylinder in ((0, 2), (0x20, 3)):
        cpu = ic1_cpu(image, layout, addresses, FOREGROUND_RESUME[pn], cylinder, cam)
        helpers = (layout.sample, None, layout.learn, None)
        for index in range(7):
            phase = index % 4
            supply_ic1_capture(cpu, addresses, index)
            run_ic1(cpu, ic1, layout, IC1_DISPATCH[phase], helpers[phase], divide_sites)
        supply_ic1_capture(cpu, addresses, 7)
        for buffer in (0, 1):
            for continuation in (False, True):
                ready = deepcopy(cpu)
                expected = seed_ccd_receive(ready, addresses, rx_buffer, buffer, continuation)
                control = deepcopy(ready)
                _, control_divisions = run_ic1(
                    control, ic1, layout, IC1_DISPATCH[3], None, divide_sites
                )
                assert len(control_divisions) == 3
                assert expected.keys().isdisjoint(control.writes)
                controls += 1
                for boundary in boundaries:
                    interrupted = deepcopy(ready)
                    injected = False

                    def nest_once(active, pc):
                        nonlocal injected
                        if pc == boundary and not injected:
                            injected = True
                            return receive_irq4(active, vector, expected, before_step=before_irq4_step)
                        return None

                    minimum_sp, divisions = run_ic1(
                        interrupted, ic1, layout, IC1_DISPATCH[3], None, divide_sites, nest_once
                    )
                    assert injected and divisions == control_divisions
                    assert context(interrupted) == context(control)
                    assert [store for store in interrupted.stores if store[0] not in expected] == (
                        control.stores
                    )
                    assert all(interrupted.mem[address:address + width] ==
                               control.mem[address:address + width]
                               for address, width in control.stores)
                    assert {address: interrupted.mem[address] for address in expected} == expected
                    assert all(address in expected or
                               interrupted.mem[address] == control.mem[address]
                               for address in interrupted.writes | control.writes
                               if not STACK_START <= address < STACK_END)
                    lowest_sp = min(lowest_sp, minimum_sp)
                    nested += 1
    assert lowest_sp == 0x87BE
    return controls, nested, lowest_sp


def main():
    variants = json.loads((ROOT / "tools" / "variants.json").read_text(encoding="utf-8"))
    for pn, layout in LAYOUTS.items():
        image = (ROOT / "roms" / f"{pn}.bin").read_bytes()
        assert len(image) == 0x20000
        assert hashlib.sha256(image).hexdigest() == variants[pn]["sha256"], pn
        assert image[0x031D] == 0x02 and image[0x031F] == 0xB0
        assert not image[0x0325] & 0x10 and image[layout.cylinder_count] == 4
        assert image[layout.sample - 14:layout.sample - 10] == bytes(SELECTOR)
        for call, target in ((0x0496E, layout.sample), (0x04EE2, layout.learn)):
            instruction = decode(image, call)
            assert instruction.mn == "JSR" and instruction.target() == target
        addresses = equates(pn)
        assert addresses["KnockRetardSlot0"] == layout.retard
        assert addresses["IoTimer4A"] == 0x084A and addresses["IoTimer4C"] == 0x084C
        samples = check_samples(image, layout, addresses)
        learning = check_learning(image, layout, addresses)
        irq_checks = check_irq5(image, layout, addresses)
        print(f"{pn}: {samples} sampling, {learning} noise/timer, "
              f"and {irq_checks} IC1 continuation/IRQ5 controls passed")
        events, controls, repeats, divisions, minimum_sp = check_ic1_vector(
            image, layout, addresses, FOREGROUND_RESUME[pn], IC1_SIGNED_DIVISION_SITES[pn]
        )
        print(f"{pn}: {events} full IC1 phase events and {controls} guards passed, "
              f"lowest observed SP=${minimum_sp:04X}")
        print(f"{pn}: {repeats} further IC1 phase events passed through timer wrap, "
              f"{divisions} signed divides checked")
        controls, nested, minimum_sp = check_nested_irq4(pn, image, layout, addresses)
        print(f"{pn}: {nested} nested CCD IRQ4 phase-4 cases and {controls} controls passed, "
              f"lowest observed SP=${minimum_sp:04X}")


if __name__ == "__main__":
    main()

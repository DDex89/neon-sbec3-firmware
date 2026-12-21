#!/usr/bin/env python3
"""Check remaining stock 256 KiB OBD monitor paths on the archived images."""

from dataclasses import dataclass, replace

from stock_obd_caller_audit import CallerProbe, PHASE, bit, check_call, decode
from stock_obd_reset_retention_audit import HISTORY, boot, fault_rows, ram, stock_images


# TccMonitor entry, SwitchMonitors phase branch and EquipmentInit entry.
TCC_ENTRIES = {
    "05293190AC": (0x2352A, 0x231B4, 0x0DBCA),
    "05269833AH": (0x23364, 0x22FEE, 0x0DC40),
    "05269833AI": (0x23518, 0x231A2, 0x0DBB2),
    "05269834AJ": (0x23518, 0x231A2, 0x0DBB2),
    "05032017AA": (0x23530, 0x231BA, 0x0DBEA),
}


def read_calibration(image, pc, opcode):
    ins = decode(image, pc)
    assert (ins.mn, ins.mode) == (opcode, "EXT")
    address = dict(ins.vals)["hhll"]
    width = 2 if opcode == "CPE" else 1
    return address, int.from_bytes(image[address:address + width], "big")


@dataclass(frozen=True)
class TccState:
    ratio: int = 0x20
    drop: int = 0
    speed: int = 0x60
    throttle: int = 0x40
    stable: int = 0x80
    delay: int = 0x98
    failures: int = 2
    ac: int = 0x10
    complete: int = 0
    inhibit: int = 0


def seed_tcc(image, layout, pn, state):
    cpu = CallerProbe(image, layout)
    sensor_offset = 4 if pn == "05032017AA" else 0
    equipment = 0x0056 if sensor_offset else 0x0055
    for offset, value in {
        equipment: state.ac, 0x065C: state.complete, 0x0A75 + sensor_offset: state.throttle,
        0x0AA6 + sensor_offset: state.ratio, 0x0A9A + sensor_offset: state.speed,
        0x0676: state.stable, 0x0677: state.delay, 0x0678: state.failures, 0x0513: state.inhibit,
    }.items():
        cpu.ram_byte(offset, value)
    for offset, value in {
        0x066E: state.ratio << 8, 0x0670: (state.ratio << 8) + state.drop,
        0x0672: state.throttle << 8, 0x0674: state.throttle << 8,
    }.items():
        cpu.ram_word(offset, value)
    return cpu


def check_tcc_phase(image, layout, entry, gate_address):
    gate = decode(image, gate_address)
    call = decode(image, gate_address + gate.size)
    assert (gate.mn, gate.mode) == ("BRCLR", "IND16, Z")
    assert dict(gate.vals)["gggg"] == PHASE and dict(gate.vals)["mm"] == 1
    assert call.mn == "JSR" and call.target() == entry
    cpu = CallerProbe(image, layout)
    for phase in range(256):
        cpu.ram_byte(0x0C3D, (phase - 1) & 0xFF)
        cpu.call(0x0C000, max_steps=200)  # MainLoopCounters
        assert cpu.ram_byte(0x0C3D) == phase
        cpu.jump(gate_address)
        cpu.step(gate_address)
        assert ((cpu.pk << 16) | cpu.pc) == (call.addr if phase & 1 else gate.target())


def check_tcc(image, layout, fault, pn):
    entry, gate, equipment_init = TCC_ENTRIES[pn]
    check_tcc_phase(image, layout, entry, gate)
    assert fault.attrs == 0x03 and fault.prior_mask == fault.result_mask == 0x80

    equipment = 0x0056 if pn == "05032017AA" else 0x0055
    cpu = CallerProbe(image, layout)
    cpu.call(equipment_init, max_steps=500)
    equipped = cpu.ram_byte(equipment)
    assert bool(equipped & 0x20) == bool(image[0x032E] & 0x20)
    assert equipped & 0x20 or image[0x032E] & 0x40
    cpu.ram_byte(equipment, equipped | 0x10)
    cpu.call(0x2F010, max_steps=500)  # TccEnableUpdate (named AcRequestUpdate before 2026-11-29)
    assert cpu.ram_byte(equipment) == equipped & 0xEF
    assert cpu.sp == 0x8FFE

    first = decode(image, entry)
    initial = dict(first.vals)
    if pn == "05269833AH":
        assert first.mn == "BRSET" and (initial["gggg"], initial["mm"]) == (0x065C, 0x80)
    else:
        assert first.mn == "BRCLR" and initial["mm"] == 0x10
        assert initial["gggg"] == equipment

    delta = 6 if pn == "05269833AH" else 0
    limits = []
    for offset, mnemonic in ((0x7C, "CMPA"), (0xB8, "CMPA"), (0xC4, "CMPB"),
                             (0xD0, "CMPB"), (0xE4, "CMPA"), (0x104, "CPE"),
                             (0x10E, "CMPB"), (0x120, "CMPA")):
        _, limit = read_calibration(image, entry + offset - delta, mnemonic)
        limits.append(limit)

    state = TccState()
    if pn != "05032017AA":
        assert limits == [0xFF, 0, 0, 0xFF, 0, 0xFF06, 0xFF, 6]
        for ratio in range(256):
            cpu = seed_tcc(image, layout, pn, replace(state, ratio=ratio))
            check_call(cpu, layout, entry, fault)
            assert cpu.ram_byte(0x066E) == ratio
            assert cpu.ram_word(0x0676) == 0 and cpu.ram_byte(0x0678) == state.failures
        return 256

    assert limits == [0x78, 0x48, 0x80, 0x1F, 4, 0x0403, 0x98, 3]
    for label, change, qualifies, complete, stable, delay, failures in (
        ("failure limit", {}, True, 0, 0, 0x98, 3),
        ("stability below limit", {"stable": 0x7F}, False, 0, 0, 0, 2),
        ("ratio at limit", {"ratio": 0x48}, False, 0, 0, 0, 2),
        ("ratio below limit", {"ratio": 0x47}, True, 0, 0, 0x98, 3),
        ("throttle at limit", {"throttle": 0x1F}, False, 0, 0, 0, 2),
        ("throttle above limit", {"throttle": 0x20}, True, 0, 0, 0x98, 3),
        ("one tick of delay left", {"delay": 0x97}, False, 0, 0x80, 0x98, 2),
        ("one failure short", {"failures": 1}, False, 0, 0, 0x98, 2),
        ("drop below pass limit", {"drop": 0x0402}, True, 0, 0, 0x98, 3),
        ("drop at pass limit", {"drop": 0x0403}, True, 0x80, 0, 0x98, 0),
        ("lock-up enable gate clear", {"ac": 0}, False, 0, 0x80, 0x98, 2),
        ("test already complete", {"complete": 0x80}, False, 0x80, 0x80, 0x98, 2),
        ("speed at limit", {"speed": 0x78}, True, 0, 0, 0x98, 3),
        ("speed above limit", {"speed": 0x79}, False, 0, 0, 0, 2),
        ("fault inhibit", {"inhibit": 0x10}, False, 0, 0, 0, 0),
        ("saturating counter", {"failures": 0xFF}, True, 0, 0, 0x98, 0xFF),
    ):
        cpu = seed_tcc(image, layout, pn, replace(state, **change))
        cpu.ram_byte(fault.prior, fault.prior_mask)
        check_call(cpu, layout, entry, fault, qualifies=qualifies)
        assert tuple(cpu.ram_byte(i) for i in (0x065C, 0x0676, 0x0677, 0x0678)) == (
            complete, stable, delay, failures
        ), label
        assert not bit(cpu, fault.result, fault.result_mask), label
        assert bit(cpu, fault.prior, fault.prior_mask) != qualifies, label
    return 16


# Caller entry, end, high CMPB, low CMPB, target-min and target-max CMPA.
EGR_ENTRIES = {
    "05293190AC": (0x22808, 0x22B16, 0x22832, 0x2283C, 0x229D0, 0x229D8),
    "05269833AH": (0x227F4, 0x22956, 0x22812, 0x2281C, 0x22864, 0x2286C),
    "05269833AI": (0x227F6, 0x22B04, 0x22820, 0x2282A, 0x229BE, 0x229C6),
    "05269834AJ": (0x227F6, 0x22B04, 0x22820, 0x2282A, 0x229BE, 0x229C6),
    "05032017AA": (0x22814, 0x22B22, 0x2283E, 0x22848, 0x229DC, 0x229E4),
}


class EgrProbe(CallerProbe):
    def __init__(self, image, layout):
        super().__init__(image, layout)
        self.report_entry = layout.report
        self.report_ptrs = []
        self.results = []

    def step(self, pc):
        if pc == self.report_entry:
            self.report_ptrs.append(self.iy)
        if pc == self.qualify_entry:
            self.results.append(self.ram_byte(0x065A) & 8)  # P0404 result, before qualification
        super().step(pc)


def call_offsets(image, start, end, target):
    offsets = []
    p = start
    while p < end:
        ins = decode(image, p)
        assert ins, hex(p)
        if ins.mn == "JSR" and ins.target() == target:
            offsets.append(p)
        p += ins.size
    assert p == end
    return offsets


def check_egr_dispatch(image, layout, entry, pn):
    dispatch = 0x397DE if pn == "05032017AA" else 0x39686
    gate = decode(image, dispatch)
    assert (gate.mn, gate.mode) == ("BRSET", "EXT")
    fields = dict(gate.vals)
    assert (fields["mm"], fields["hhll"]) == (4, 0x0335)
    assert not image[0x0335] & 4
    call = decode(image, gate.target())
    assert call.mn == "JSR"
    control = call.target()
    for target in (control, entry):
        pattern = b"\xFA" + target.to_bytes(3, "big")
        assert sum(image[i:i + 4] == pattern for i in range(0, len(image) - 3, 2)) == 1
    if pn == "05269833AH":
        # Pin the two AH entry points to their distinct stock callers.
        main_call = decode(image, 0x0DE3C)
        assert main_call.mn == "JSR" and main_call.target() == dispatch
        irq_gate = decode(image, 0x088AA)
        irq_call = decode(image, irq_gate.addr + irq_gate.size)
        assert (irq_gate.mn, irq_gate.mode) == ("BRCLR", "IND16, Z")
        assert (dict(irq_gate.vals)["mm"], dict(irq_gate.vals)["gggg"]) == (8, 0x100F)
        assert irq_call.mn == "JSR" and irq_call.target() == 0x0890C
    cpu = EgrProbe(image, layout)
    cpu.entries[control] = cpu.entries[entry] = 0
    cpu.call(dispatch, max_steps=2000)
    assert cpu.sp == 0x8FFE
    assert (cpu.entries[control], cpu.entries[entry]) == (0, 0)


def check_egr(image, layout, rows, pn):
    entry, end, high_pc, low_pc, min_pc, max_pc = EGR_ENTRIES[pn]
    ah = pn == "05269833AH"
    aa = pn == "05032017AA"
    _, high = read_calibration(image, high_pc, "CMPB")
    _, low = read_calibration(image, low_pc, "CMPB")
    min_address, target_min = read_calibration(image, min_pc, "CMPA")
    max_address, target_max = read_calibration(image, max_pc, "CMPA")
    assert (high, low) == (0xF0 if ah else 0xFA, 8)
    assert (target_min, target_max) == (0x26 if aa else 0x66, 0)
    assert len(call_offsets(image, entry, end, layout.qualification)) == (1 if ah else 4)
    fault = rows["P0404"]
    assert fault.attrs == 3 and fault.prior_mask == fault.result_mask == 8
    low_ptr = layout.fault_table + 10 * 0xD4
    high_ptr = layout.fault_table + 10 * 0xD5
    for ptr, code in ((low_ptr, 0x0405), (high_ptr, 0x0406)):
        assert int.from_bytes(image[ptr + 6:ptr + 8], "big") == code and image[ptr + 3] == 3

    position = 0x0A91 if aa else 0x0A8D
    target = 0x0B3E if pn == "05293190AC" else 0x0B3A
    zero_flags = 0x0B50 if pn == "05293190AC" else 0x0B4C
    fault_status = 0x051B  # FaultSet1B
    ram_history = HISTORY + 0x1B
    check_egr_dispatch(image, layout, entry, pn)
    examined = 1

    def run(*, pos=0x40, phase=4, extra=(), pc=entry):
        nonlocal examined
        cpu = EgrProbe(image, layout)
        cpu.ram_byte(position, pos)
        cpu.ram_byte(PHASE, phase)
        for offset, value in extra:
            cpu.ram_byte(offset, value)
        cpu.call(pc, max_steps=2600)
        assert cpu.sp == 0x8FFE
        assert not cpu.ram_byte(fault_status) & 0xB0
        assert not cpu.ram_byte(ram_history) & 0xB0
        examined += 1
        return cpu

    sensor_calls = 0
    for p in range(256):
        for phase in (0, 4):
            cpu = run(pos=p, phase=phase)
            expected = []
            if phase and p < low:
                expected = [low_ptr]
            elif phase and p > high:
                expected = [high_ptr]
            assert cpu.report_ptrs == expected and not cpu.fault_ids, (pn, p, phase)
            sensor_calls += len(cpu.report_ptrs)
    assert sensor_calls == 8 + 255 - high

    for commanded in range(256):
        # Open throttle, learned zero and an in-range sensor reading.
        cpu = run(extra=((zero_flags, 1), (0x0C30, 0x80), (target, commanded)))
        assert min_address in cpu.reads
        assert (max_address in cpu.reads) == (commanded >= target_min), (pn, commanded)
        assert not cpu.report_ptrs and not cpu.fault_ids

    if ah:
        # Isolate the retained-result portion after the closed stock target gate.
        # These controls supply an artificial prior bit for a disabled P0404.
        for prior, completion, hold, expected in (
            (0, 0x40, 0, []),
            (8, 0, 0, []),
            (8, 0x40, 0x40, []),
            (8, 0x40, 0, [0]),
        ):
            cpu = run(pc=0x2290A, extra=((fault.prior, prior), (0x0101, completion), (0x0686, hold)))
            assert cpu.results == expected and not cpu.report_ptrs
            assert bit(cpu, fault.prior, 8) == (bool(prior) and not expected)
            if prior and not completion and not hold:
                assert bit(cpu, 0x0101, 0x40) and bit(cpu, 0x0686, 0x40)
            if expected:
                assert not bit(cpu, 0x0101, 0x40)
    else:
        # Exercise both cleanup branches with the corresponding incomplete
        # prior result. ObdFaultReport sees the clear result and drops the pair.
        for lane in (1, 2):
            cpu = run(extra=((0x01EF, lane), (0x01EE, lane), (fault.prior, 8), (fault.result, 8)))
            assert cpu.fault_ids == [fault.index] and cpu.results == [0] and not cpu.report_ptrs
            assert not bit(cpu, fault.prior, 8) and not bit(cpu, fault.result, 8)
            assert not bit(cpu, 0x01EF, lane)
        # Learned zero, sample available and a qualifying zero-result
        # counter at the next eligible phase. P0404 receives a set result here.
        for phase, result in ((0, []), (4, [8])):
            cpu = run(phase=phase, extra=((zero_flags, 0x85), (0x01EF, 2)))
            assert cpu.results == result and not cpu.report_ptrs, (pn, phase)
            assert not bit(cpu, fault.prior, 8) and not bit(cpu, fault.result, 8)
            assert bit(cpu, 0x0E04, 2) == bool(result)

    return examined, sensor_calls


FUEL_SENDER = {
    "05293190AC": 0x22EA6,
    "05269833AH": 0x22CE6,
    "05269833AI": 0x22E94,
    "05269834AJ": 0x22E94,
    "05032017AA": 0x22EB2,
}
# MainLoop counter load and call to FuelSenderMonitor.
FUEL_PHASE = {
    "05293190AC": (0x0DCBA, 0x0DD0A),
    "05269833AH": (0x0DD2A, 0x0DD7A),
    "05269833AI": (0x0DC9C, 0x0DCEC),
    "05269834AJ": (0x0DC9C, 0x0DCEC),
    "05032017AA": (0x0DCDC, 0x0DD2C),
}
FUEL_FLAGS = 0x06C1
RECOVERY_DONE = 0x0101
RECOVERY_HOLD = 0x0686
SENSOR_FAULTS = 0x06B5


def check_fuel_sender(image, layout, rows, pn):
    entry = FUEL_SENDER[pn]
    aa = pn == "05032017AA"
    filtered = 0x0A98 if aa else 0x0A94
    battery = 0x0A56 if aa else 0x0A51
    guard_delta = 6 if aa else 0  # AA has one entry guard instead of two.

    def calibration(delta, mnemonic):
        _, value = read_calibration(image, entry + delta - guard_delta, mnemonic)
        return value

    high = calibration(0x06A, "CMPA")
    low = calibration(0x0C4, "CMPA")
    fail_count = calibration(0x07A, "CMPA")
    pass_count = calibration(0x0A6, "CMPA")
    assert (high, low, fail_count, pass_count) == (0xE6, 5, 8 if aa else 7, 4 if aa else 7)
    assert fail_count == calibration(0x0D4, "CMPA")
    assert pass_count == calibration(0x100, "CMPA")
    assert bool(image[0x0340] & 2) != aa
    assert all(rows[code].attrs == (0x03 if aa else 0x83)
               for code in ("P0460", "P0462", "P0463"))

    calls = resets = 0

    def sample(cpu, value):
        cpu.ram_byte(FUEL_FLAGS, 0x02)
        cpu.ram_byte(filtered, value)
        cpu.ram_byte(battery, 0xF1)

    def run(cpu, fault, qualifies=False, reports=False):
        nonlocal calls
        check_call(cpu, layout, entry, fault, qualifies, reports)
        calls += 1

    blocked_inputs = [(FUEL_FLAGS, 0), (layout.prior - 1, 4), (battery, 0xF2), (0x0513, 0x80)]
    if aa:
        blocked_inputs.append((0x0A27, 0x20))  # PciRxFlags
    for offset, value in blocked_inputs:
        cpu = CallerProbe(image, layout)
        sample(cpu, high + 1)
        cpu.ram_byte(0x06C5, fail_count)
        cpu.ram_byte(offset, value)
        run(cpu, rows["P0463"])
        assert cpu.ram_byte(0x06C5) == fail_count

    for code, bad, edge_good, fail_counter, pass_counter, mark in (
        ("P0463", high + 1, high, 0x06C5, 0x06C4, 0x20),
        ("P0462", low, low + 1, 0x06C3, 0x06C2, 0x10),
    ):
        fault = rows[code]
        cpu = CallerProbe(image, layout)
        sample(cpu, edge_good)
        cpu.ram_byte(fail_counter, fail_count)
        run(cpu, fault)
        assert cpu.ram_byte(fail_counter) == 0

        sample(cpu, bad)
        cpu.ram_byte(fail_counter, fail_count - 1)
        run(cpu, fault)
        assert cpu.ram_byte(fail_counter) == fail_count
        run(cpu, fault, qualifies=True)
        assert bit(cpu, fault.prior, fault.prior_mask) != aa
        assert bit(cpu, fault.result, fault.result_mask) != aa
        assert bit(cpu, SENSOR_FAULTS, 0x80) != aa
        run(cpu, fault, qualifies=aa)

        if aa:
            continue

        after_first = boot(image, layout, ram(cpu), retained=True)
        resets += 1
        repeat = CallerProbe(image, layout, after_first)
        sample(repeat, bad)
        repeat.ram_byte(fail_counter, fail_count)
        run(repeat, fault, qualifies=True, reports=True)

        passing = CallerProbe(image, layout, after_first)
        sample(passing, 0x80)
        passing.ram_byte(pass_counter, pass_count - 1)
        run(passing, fault)
        assert not bit(passing, RECOVERY_HOLD, mark)
        assert not bit(passing, RECOVERY_DONE, mark)
        run(passing, fault)
        assert bit(passing, RECOVERY_HOLD, mark) and bit(passing, RECOVERY_DONE, mark)
        run(passing, fault)
        assert bit(passing, fault.prior, fault.prior_mask)

        after_pass = boot(image, layout, ram(passing), retained=True)
        resets += 1
        assert after_pass[RECOVERY_DONE] & mark and not after_pass[RECOVERY_HOLD] & mark
        cleared = CallerProbe(image, layout, after_pass)
        sample(cleared, 0x80)
        run(cleared, fault, qualifies=True)
        assert not bit(cleared, fault.prior, fault.prior_mask)
        assert not bit(cleared, fault.result, fault.result_mask)
        assert not bit(cleared, RECOVERY_DONE, mark)
        assert not bit(cleared, SENSOR_FAULTS, 0x80)

    test_min = calibration(0x13C, "CMPB")
    low_level = calibration(0x17C, "CMPB")
    low_move = calibration(0x198, "CMPA")
    low_used = calibration(0x1A2, "CMPB")
    standard_move = calibration(0x1B6, "CMPA")
    standard_used = calibration(0x1C0, "CMPB")
    assert (test_min, low_level, low_move, low_used, standard_move, standard_used) == (
        (0x1D, 0x8C, 0x10, 0x0C, 0x0C, 0x25) if aa else (0x6D, 0x6D, 0x0C, 0x7A, 9, 0x0C)
    )
    fault = rows["P0460"]

    def stuck_inputs(cpu, band, delta, used, value=0x80):
        sample(cpu, value)
        cpu.ram_byte(FUEL_FLAGS, 0x12)
        cpu.ram_byte(0x0D00, 0x20)  # SparkFlags
        cpu.ram_byte(0x0A, 0x08 | band)  # Captured baseline and low-band state.
        cpu.ram_byte(0x011E, value - delta)
        cpu.ram_byte(0x011F, used)

    cpu = CallerProbe(image, layout)
    stuck_inputs(cpu, 0, 0, standard_used, value=test_min - 1)
    run(cpu, fault)
    assert not bit(cpu, FUEL_FLAGS, 0x80)

    for band, movement, fuel in ((0, standard_move, standard_used), (1, low_move, low_used)):
        cpu = CallerProbe(image, layout)
        stuck_inputs(cpu, band, movement - 1, fuel - 1)
        run(cpu, fault)
        assert not bit(cpu, FUEL_FLAGS, 0x80)
        cpu.ram_byte(0x011F, fuel)
        run(cpu, fault, qualifies=not aa)
        assert bit(cpu, fault.prior, fault.prior_mask) != aa
        assert bit(cpu, FUEL_FLAGS, 0x80) != aa
        run(cpu, fault)
        if aa:
            continue

        after_stuck = boot(image, layout, ram(cpu), retained=True)
        resets += 1
        repeat = CallerProbe(image, layout, after_stuck)
        stuck_inputs(repeat, band, movement - 1, fuel)
        run(repeat, fault, qualifies=True, reports=True)

        passing = CallerProbe(image, layout, after_stuck)
        stuck_inputs(passing, band, movement, fuel - 1)
        run(passing, fault, qualifies=True)
        assert not bit(passing, fault.prior, fault.prior_mask)
        assert bit(passing, FUEL_FLAGS, 0x80)
        assert passing.ram_byte(0x011F) == 0

    return calls, resets


def check_fuel_phase(image, layout, pn):
    start, call_address = FUEL_PHASE[pn]
    load = decode(image, start)
    assert (load.mn, load.mode) == ("LDAA", "IND16, Z")
    assert dict(load.vals)["gggg"] == 0x0C3D
    call = decode(image, call_address)
    assert call.mn == "JSR" and call.target() == FUEL_SENDER[pn]
    group = call_address - 4
    assert decode(image, group).mn == "JSR"
    dispatch_end = start + load.size
    for _ in range(8):
        shift = decode(image, dispatch_end)
        branch = decode(image, dispatch_end + shift.size)
        assert shift.mn == "LSRA" and branch.mn in ("BCS", "LBCS", "LBCC")
        dispatch_end += shift.size + branch.size

    selected = []
    cpu = CallerProbe(image, layout)
    for count in range(256):
        cpu.ram_byte(0x0C3D, (count - 1) & 0xFF)
        cpu.call(0x0C000, max_steps=200)
        assert cpu.ram_byte(0x0C3D) == count
        cpu.jump(start)
        for _ in range(17):
            if not start <= cpu.pc < dispatch_end:
                break
            cpu.step(cpu.pc)
        assert not start <= cpu.pc < dispatch_end
        if cpu.pc == group:
            selected.append(count)
    assert selected == [0x20, 0x60, 0xA0, 0xE0]


def check_fuel_baseline(image, layout, pn):
    aa = pn == "05032017AA"
    filtered = 0x0A98 if aa else 0x0A94
    battery = 0x0A56 if aa else 0x0A51
    captured = []
    for value in range(256):
        cpu = CallerProbe(image, layout)
        cpu.ram_byte(FUEL_FLAGS, 0x12)
        cpu.ram_byte(filtered, value)
        cpu.ram_byte(battery, 0xF1)
        cpu.ram_byte(0x0D00, 0x20)  # SparkFlags
        cpu.call(FUEL_SENDER[pn], max_steps=2500)
        assert cpu.sp == 0x8FFE and not cpu.fault_ids
        assert not bit(cpu, 0x0A, 1)
        if bit(cpu, 0x0A, 8):
            assert cpu.ram_byte(0x011E) == value
            captured.append(value)
    assert captured == ([] if aa else list(range(0x6D, 256)))


def main():
    for pn, layout, image in stock_images():
        by_code = {row.pcode: row for row in fault_rows(image, layout)}
        tcc_cases = check_tcc(image, layout, by_code["P0740"], pn)
        egr_cases, raw_egr_calls = check_egr(image, layout, by_code, pn)
        fuel_cases, resets = check_fuel_sender(image, layout, by_code, pn)
        check_fuel_phase(image, layout, pn)
        check_fuel_baseline(image, layout, pn)
        print(f"{pn}: {tcc_cases} TCC, 256 TCC phases, one lock-up enable gate check, "
              f"{egr_cases} EGR ({raw_egr_calls} P0405/P0406 attempts), "
              f"{fuel_cases} fuel sender, 256 fuel phases, 256 baseline samples, "
              f"{resets} modeled warm resets")


if __name__ == "__main__":
    main()

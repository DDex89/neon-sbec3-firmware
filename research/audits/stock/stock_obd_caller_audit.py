#!/usr/bin/env python3
"""Exercise stock OBD callers with the exact 256 KiB ROMs."""

from dataclasses import dataclass

from stock_obd_reset_retention_audit import (
    HISTORY, Fault, Probe, RAM_BASE, bit, boot, decode, fault_rows, ram, stock_images,
)

O2_TEST = 0x0679
O2_RESULT = 0x0659
DOWN_COUNT = 0x0684
DOWN_STATE = 0x0685
DOWN_FLAGS = 0x0686
RETAINED_RESULT = 0x0101  # MonFlags101
PHASE = 0x0C3B

# O2DownCircuitCheck, O2DownResult, O2ActivityWarm.
O2_ENTRIES = {
    "05293190AC": (0x223CC, 0x22604, 0x220AE),
    "05269833AH": (0x223BA, 0x225F2, 0x2209C),
    "05269833AI": (0x223BA, 0x225F2, 0x2209C),
    "05269834AJ": (0x223BA, 0x225F2, 0x2209C),
    "05032017AA": (0x223D8, 0x22610, 0x220BA),
}

# BodyBusTimeout, BrakeSwitchMonitor, PnSwitchMonitor.
SWITCH_ENTRIES = {
    "05293190AC": (0x22D90, 0x23280, 0x233FE),
    "05269833AH": (0x22BD0, 0x230BA, 0x23238),
    "05269833AI": (0x22D7E, 0x2326E, 0x233EC),
    "05269834AJ": (0x22D7E, 0x2326E, 0x233EC),
    "05032017AA": (0x22D9C, 0x23286, 0x23404),
}


class CallerProbe(Probe):
    def __init__(self, image, layout, snapshot=None):
        super().__init__(image, layout)
        self.qualify_entry = layout.qualification
        self.fault_ids = []
        if snapshot is not None:
            self.mem[RAM_BASE:RAM_BASE + 0x1000] = snapshot

    def step(self, pc):
        if pc == self.qualify_entry:
            self.fault_ids.append(self.a)
        super().step(pc)


@dataclass(frozen=True)
class CircuitTest:
    fault: Fault
    raw_offset: int
    counter: int
    enable: int
    hold: int
    completion: int
    pass_state: int
    fail_state: int
    phase: int
    raw_limit: int
    fail_count: int
    pass_count: int
    fail_raw: int


def o2_circuits(image, rows, circuit):
    def word(address):
        return int.from_bytes(image[address:address + 2], "big")

    def calibration(delta, operation):
        ins = decode(image, circuit + delta)
        assert (ins.mn, ins.mode) == (operation, "EXT")
        return image[dict(ins.vals)["hhll"]]

    lo = calibration(0x32, "CMPA")
    hi = calibration(0x38, "CMPA")
    high_pass = calibration(0x72, "CMPB")
    high_fail = calibration(0x96, "CMPB")
    low_pass = calibration(0xEA, "CMPB")
    low_fail = calibration(0x10C, "CMPB")
    assert (lo, hi, high_pass, high_fail, low_pass) == (4, 0x42, 0x4B, 0x96, 0x0A)
    assert low_fail in (0x1C, 0x13)
    healthy_raw = (lo + hi) // 2

    table = decode(image, circuit + 8)
    assert table.mn == "LDX" and dict(table.vals)["jjkk"] == (circuit & 0xFFFF) - 0x30
    by_id = {row.index: row for row in rows}
    for base in (circuit - 0x30, circuit - 0x18):
        raw = word(base)
        for fields, phase, limit, fail_count, pass_count, fail_raw in (
            ((2, 8, 10, 11, 12, 13, 14, 20, 22), 0x08, hi, high_fail, high_pass, hi + 1),
            ((4, 6, 15, 16, 17, 18, 19, 21, 23), 0x80, lo, low_fail, low_pass, lo - 1),
        ):
            count, pointer, enable, prior, result, hold, done, passing, failing = fields
            row = by_id[image[word(base + pointer)]]
            assert row.result == O2_RESULT
            assert (row.prior_mask, row.result_mask) == (image[base + prior], image[base + result])
            yield CircuitTest(
                row, raw, word(base + count), image[base + enable], image[base + hold],
                image[base + done], image[base + passing], image[base + failing],
                phase, limit, fail_count, pass_count, fail_raw,
            ), healthy_raw


def sample(cpu, cfg, raw_value, counter, phase, enabled=True, passing=False):
    cpu.ram_byte(DOWN_COUNT, cfg.enable if enabled else 0)
    cpu.ram_byte(DOWN_STATE, cfg.pass_state if passing else cfg.fail_state)
    cpu.ram_byte(cfg.raw_offset, raw_value)
    cpu.ram_byte(cfg.counter, counter)
    cpu.ram_byte(PHASE, phase)


def check_downstream(image, layout, rows, circuit, result):
    calls = resets = 0
    for cfg, healthy in o2_circuits(image, rows, circuit):
        fault = cfg.fault
        enabled = bool(fault.attrs & 0x80)
        count = cfg.fail_count - 1
        for raw_value, seed, phase, counter_enabled in (
            (cfg.raw_limit, count, cfg.phase, True),
            (cfg.fail_raw, count, cfg.phase ^ 0x88, True),
            (cfg.fail_raw, count, cfg.phase, False),
            (cfg.fail_raw, count - 1, cfg.phase, True),
        ):
            cpu = CallerProbe(image, layout)
            sample(cpu, cfg, raw_value, seed, phase, counter_enabled)
            cpu.call(circuit, max_steps=2000)
            assert cpu.sp == 0x8FFE and not cpu.fault_ids, fault
            assert not bit(cpu, fault.prior, fault.prior_mask)
            calls += 1

        cpu = CallerProbe(image, layout)
        sample(cpu, cfg, cfg.fail_raw, count, cfg.phase)
        cpu.call(circuit, max_steps=2000)
        assert cpu.sp == 0x8FFE and cpu.fault_ids == [fault.index]
        assert cpu.entries[layout.report] == 0
        assert bit(cpu, fault.prior, fault.prior_mask) == enabled
        assert bit(cpu, fault.result, fault.result_mask) == enabled
        initial = ram(cpu)

        sample(cpu, cfg, cfg.fail_raw, count, cfg.phase)
        cpu.call(circuit, max_steps=2000)
        assert cpu.fault_ids == [fault.index] * (1 if enabled else 2)
        assert cpu.entries[layout.report] == 0
        calls += 2

        if not enabled:
            continue

        restarted = boot(image, layout, initial, retained=True)
        assert restarted[fault.prior] & fault.prior_mask
        assert not restarted[fault.result] & fault.result_mask
        resets += 1

        same_fault = CallerProbe(image, layout, restarted)
        sample(same_fault, cfg, cfg.fail_raw, count, cfg.phase)
        same_fault.call(circuit, max_steps=2000)
        assert same_fault.fault_ids == [fault.index] and same_fault.entries[layout.report] == 1
        assert bit(same_fault, HISTORY + fault.bitmap, fault.bitmap_mask)

        recovered = CallerProbe(image, layout, restarted)
        sample(recovered, cfg, healthy, cfg.pass_count - 1, cfg.phase, passing=True)
        recovered.call(circuit, max_steps=2000)
        assert not recovered.fault_ids
        assert bit(recovered, DOWN_FLAGS, cfg.hold)
        assert bit(recovered, RETAINED_RESULT, cfg.completion)
        recovered.call(result, max_steps=2000)
        assert not recovered.fault_ids and bit(recovered, fault.prior, fault.prior_mask)

        completed = ram(recovered)
        restarted = boot(image, layout, completed, retained=True)
        assert not restarted[DOWN_FLAGS] & cfg.hold
        assert restarted[RETAINED_RESULT] & cfg.completion
        passed = CallerProbe(image, layout, restarted)
        passed.call(result, max_steps=2000)
        assert passed.fault_ids == [fault.index] and passed.entries[layout.report] == 0
        assert not bit(passed, fault.prior, fault.prior_mask)
        assert not bit(passed, RETAINED_RESULT, cfg.completion)
        assert not bit(passed, HISTORY + fault.bitmap, fault.bitmap_mask)

        cold = boot(image, layout, completed, retained=False)
        assert not cold[RETAINED_RESULT] & cfg.completion
        assert not cold[fault.prior] & fault.prior_mask
        calls += 4
        resets += 2
    return calls, resets


def check_warm_activity(image, layout, rows, entry, pn):
    fault, = (row for row in rows if row.pcode == "P0140")
    assert (fault.result, fault.result_mask) == (O2_RESULT, 0x20)
    shift = 4 if layout.prior == 0x009E else 0
    cases = (
        (0x4F, 0x4D, pn == "05269833AH"),
        (0x4F, 0x4C, pn == "05269833AH"),
        (0x50, 0x4C, True),
    )
    for speed, raw_value, clears in cases:
        cpu = CallerProbe(image, layout)
        for offset, value in (
            (0x0C3C, 0x2C),  # Count3s
            (0x0A6A + shift, 0xCD),  # CoolantTemp
            (0x0774, 0x80),  # EngineStateFlags
            (O2_TEST, 0x14), (0x06CB, 0x6E), (0x067D, 0x2A),
            (0x070B, raw_value), (0x0A9A + shift, speed),
            (fault.prior, fault.prior_mask), (fault.result, fault.result_mask),
        ):
            cpu.ram_byte(offset, value)
        cpu.call(entry, max_steps=2000)
        assert cpu.sp == 0x8FFE
        assert cpu.fault_ids == ([fault.index] if clears else []), (pn, speed, raw_value)
        assert bit(cpu, fault.prior, fault.prior_mask) != clears
        assert bit(cpu, fault.result, fault.result_mask) != clears
        assert cpu.entries[layout.report] == 0
    return len(cases)


def check_o2_phases(image, layout):
    cpu = CallerProbe(image, layout)
    high = []
    low = []
    for count in range(256):
        cpu.ram_byte(0x0C3D, (count - 1) & 0xFF)
        cpu.call(0x0C000, max_steps=200)  # MainLoopCounters
        assert cpu.ram_byte(0x0C3D) == count
        if bit(cpu, PHASE, 0x08):
            high.append(count)
        if bit(cpu, PHASE, 0x80):
            low.append(count)
    assert high == list(range(0x0F, 256, 0x10))
    assert low == [0xFF]


def check_call(cpu, layout, entry, fault, qualifies=False, reports=False):
    first = len(cpu.fault_ids)
    before_report = cpu.entries[layout.report]
    cpu.call(entry, max_steps=2500)
    assert cpu.sp == 0x8FFE
    assert cpu.fault_ids[first:] == ([fault.index] if qualifies else []), fault
    assert cpu.entries[layout.report] - before_report == int(reports), fault
    assert bit(cpu, HISTORY + fault.bitmap, fault.bitmap_mask) == reports, fault


def check_body_timeout(image, layout, entry, fault, pn):
    timeout = 0x09C9 if pn == "05032017AA" else 0x09C7
    enabled = pn in ("05269834AJ", "05032017AA")
    assert bool(fault.attrs & 0x80) == enabled
    assert fault.result_mask == fault.prior_mask == 4
    first = CallerProbe(image, layout)
    first.ram_byte(timeout, 0xC7)
    check_call(first, layout, entry, fault)
    first.ram_byte(timeout, 0xC8)
    check_call(first, layout, entry, fault, qualifies=True)
    assert bit(first, fault.result, 4) == bit(first, fault.prior, 4) == enabled
    assert bit(first, 0x06BE, 2)  # BusModuleFlags
    check_call(first, layout, entry, fault, qualifies=not enabled)

    # After an enabled initial timeout, a warm reset retains only the prior bit.
    reset_count = 0
    snapshot = None
    if enabled:
        snapshot = boot(image, layout, ram(first), retained=True)
        reset_count += 1
    repeat = CallerProbe(image, layout, snapshot)
    repeat.ram_byte(timeout, 0xC8)
    check_call(repeat, layout, entry, fault, qualifies=True, reports=enabled)

    good = CallerProbe(image, layout, snapshot)
    good.ram_byte(timeout, 0xC7)
    good.ram_byte(0x06BE, 0x80)  # Transmission module message seen.
    good.ram_byte(0x0C3C, 0x2C)  # Count3s
    check_call(good, layout, entry, fault)
    assert bit(good, DOWN_FLAGS, 0x80) and bit(good, RETAINED_RESULT, 0x80)
    calls = 5
    if enabled:
        check_call(good, layout, entry, fault)
        assert bit(good, fault.prior, 4)
        restarted = boot(image, layout, ram(good), retained=True)
        assert not restarted[DOWN_FLAGS] & 0x80 and restarted[RETAINED_RESULT] & 0x80
        recovered = CallerProbe(image, layout, restarted)
        check_call(recovered, layout, entry, fault, qualifies=True)
        assert not bit(recovered, fault.prior, 4)
        assert not bit(recovered, RETAINED_RESULT, 0x80)
        calls += 2
        reset_count += 1
    return calls, reset_count


def check_brake(image, layout, entry, fault, pn):
    enabled = bool(fault.attrs & 0x80)
    monitor_enabled = bool(image[0x0340] & 0x20)
    assert (monitor_enabled, enabled) == (pn == "05032017AA", pn == "05269834AJ")
    assert fault.result_mask == fault.prior_mask == 0x20
    for reached in (0x00, 0x10, 0x20):
        cpu = CallerProbe(image, layout)
        cpu.ram_byte(0x0774, 0x80)  # EngineStateFlags
        cpu.ram_byte(0x0C31, 0x20)  # DriveFlags
        cpu.ram_byte(0x0669, reached)  # BrakeSwMonFlags
        check_call(cpu, layout, entry, fault, qualifies=bool(reached) and monitor_enabled)
        assert not bit(cpu, fault.prior, 0x20) and not bit(cpu, fault.result, 0x20)

    # Both brake-seen flags select a pass before checking the fault option.
    cpu = CallerProbe(image, layout)
    cpu.ram_byte(0x0669, 0x0C)
    if enabled:
        cpu.ram_byte(fault.prior, 0x20)
        cpu.ram_byte(fault.result, 0x20)
    check_call(cpu, layout, entry, fault, qualifies=True)
    assert not bit(cpu, fault.prior, 0x20) and not bit(cpu, fault.result, 0x20)
    return 4


def check_park_neutral(image, layout, entry, fault, pn):
    enabled = bool(fault.attrs & 0x80)
    start_enabled = bool(image[0x0340] & 0x40 and not image[0x0333] & 4
                         and not image[0x032E] & 0x40)
    assert (start_enabled, enabled) == (pn == "05269834AJ", pn in ("05269834AJ", "05032017AA"))
    assert fault.result_mask == fault.prior_mask == 0x40
    cases = 0
    for captured, previous in ((False, False), (True, False), (True, True)):
        cpu = CallerProbe(image, layout)
        cpu.ram_byte(0x0C35, 0x80)  # CrankSyncFlags
        cpu.ram_byte(0x06BC, 0x20 if captured else 0)  # PnSwitchMonFlags
        if start_enabled and previous:
            cpu.ram_byte(fault.prior, 0x40)
        qualifies = start_enabled and captured
        check_call(cpu, layout, entry, fault, qualifies=qualifies, reports=qualifies and previous)
        assert bit(cpu, fault.prior, 0x40) == qualifies
        assert bit(cpu, fault.result, 0x40) == qualifies
        cases += 1
        if qualifies and not previous:
            check_call(cpu, layout, entry, fault)
            cases += 1
    return cases


def main():
    for pn, layout, image in stock_images():
        instruction = b"\xFA" + layout.qualification.to_bytes(3, "big")  # JSR EXT20
        sites = [address for address in range(0, len(image) - 3, 2)
                 if image[address:address + 4] == instruction]
        assert len(sites) == (34 if pn == "05269833AH" else 37)
        assert all(0x20000 <= address < 0x30000 for address in sites)
        rows = fault_rows(image, layout)
        by_code = {row.pcode: row for row in rows}
        circuit, result, activity = O2_ENTRIES[pn]
        calls, resets = check_downstream(image, layout, rows, circuit, result)
        activity_cases = check_warm_activity(image, layout, rows, activity, pn)
        check_o2_phases(image, layout)
        bus, brake, park = SWITCH_ENTRIES[pn]
        bus_cases, bus_resets = check_body_timeout(image, layout, bus, by_code["P1698"], pn)
        brake_cases = check_brake(image, layout, brake, by_code["P0703"], pn)
        park_cases = check_park_neutral(image, layout, park, by_code["P1899"], pn)
        print(f"{pn}: {calls} downstream, {activity_cases} warm-activity, {bus_cases} body bus, "
              f"{brake_cases} brake, {park_cases} park/neutral calls, {resets + bus_resets} resets, "
              f"256 schedule phases, {len(sites)} direct call sites")


if __name__ == "__main__":
    main()

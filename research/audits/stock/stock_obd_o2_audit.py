#!/usr/bin/env python3
"""Trace cold O2 sampling and catalyst switch-analysis DTCs on stock ROMs."""

from dataclasses import dataclass
from itertools import product

from stock_obd_caller_audit import CallerProbe
from stock_obd_reset_retention_audit import (
    CURRENT, HISTORY, bit, boot, decode, fault_rows, ram, stock_images,
)

COLD_ENTRIES = {
    "05293190AC": 0x21F82,
    "05269833AH": 0x21F70,
    "05269833AI": 0x21F70,
    "05269834AJ": 0x21F70,
    "05032017AA": 0x21F8E,
}
COUNT_191MS = 0x0C3E
MON_START_DELAY = 0x0C40
SHUTDOWN_FLAGS = 0x0100
COLD_FLAGS = 0x067F
CAT_FLAGS = 0x056A
ACTIVE_O2 = 0x075D
O2_DELAYS = (0x0757, 0x0758)
PHASE_MASK = 0x0C3B
CAT_DESCRIPTORS = (0x28162, 0x281AA)
RESPONSE_ENTRIES = (0x28772, 0x2877A)
RESPONSE_UPDATE = 0x28C08
RESPONSE_TIMEOUT = 0x28CB6


class OxygenProbe(CallerProbe):
    def __init__(self, image, layout, snapshot=None):
        super().__init__(image, layout, snapshot)
        self.report_entry = layout.report
        self.report_pointers = []
        self.entries.update(dict.fromkeys((*RESPONSE_ENTRIES, RESPONSE_UPDATE, RESPONSE_TIMEOUT), 0))

    def step(self, pc):
        if pc == self.report_entry:
            self.report_pointers.append(self.iy)
        super().step(pc)


@dataclass(frozen=True)
class ColdChannel:
    raw: int
    counter: int
    pointer: int
    option: int
    sampled: int
    retained: int
    pcode: str


def word(image, address):
    return int.from_bytes(image[address:address + 2], "big")


def operand(image, address, mnemonic, field):
    ins = decode(image, address)
    assert ins.mn == mnemonic, (hex(address), ins)
    return dict(ins.vals)[field]


def calibration(image, address, mnemonic, width=1):
    offset = operand(image, address, mnemonic, "hhll")
    return int.from_bytes(image[offset:offset + width], "big")


def call(cpu, entry):
    cpu.call(entry, max_steps=5000)
    assert cpu.sp == 0x8FFE


def cold_channels(image, layout, entry):
    table = operand(image, entry + 8, "LDX", "jjkk") | 0x20000
    assert table + 4 * 9 == entry
    channels = []
    for address in range(table, entry, 9):
        pointer = word(image, address + 4)
        index, remainder = divmod(pointer - layout.fault_table, 10)
        assert not remainder and image[pointer] == index and image[pointer + 1] == 1
        pcode = "P" + image[pointer + 6:pointer + 8].hex().upper()
        channels.append(ColdChannel(
            word(image, address), word(image, address + 2), pointer,
            *image[address + 6:address + 9], pcode,
        ))
    assert [channel.pcode for channel in channels] == ["P0131", "P0151", "P0137", "P0157"]
    assert [channel.option for channel in channels] == [0x80, 0x40, 0x20, 0x10]
    return channels


def has_dtc(cpu, image, pointer, base):
    return bit(cpu, base + image[pointer + 5], image[pointer + 4])


def check_warm_descriptors(image, layout, pn):
    warm_entry = COLD_ENTRIES[pn] + 0x12C
    assert decode(image, warm_entry).mn == "BRSET"
    pointers = [word(image, address + 6) for address in range(warm_entry - 88, warm_entry, 22)]
    for pointer in pointers:
        index, remainder = divmod(pointer - layout.fault_table, 10)
        assert not remainder and image[pointer] == index and image[pointer + 1] == 1
    assert [image[pointer + 6:pointer + 8].hex() for pointer in pointers] == [
        "0134", "0154", "0140", "0160",
    ]
    assert tuple(image[pointer + 3] for pointer in pointers) == (
        (0x83, 3, 3, 3) if pn == "05032017AA" else (0xC3, 3, 0xC3, 3)
    )


def check_cold(image, layout, pn):
    entry = COLD_ENTRIES[pn]
    channels = cold_channels(image, layout, entry)
    master = bool(image[0x0340] & 1)
    armed_coolant = calibration(image, entry + 0xBE, "CMPA")
    report_tick = calibration(image, entry + 0x22, "CMPA")
    coolant_max = calibration(image, entry + 0x2E, "CMPA")
    soak_max = calibration(image, entry + 0x3E, "CMPA")
    raw_low = calibration(image, entry + 0x5A, "CMPB")
    sample_limit = operand(image, entry + 0x62, "CMPA", "ii")
    coolant = operand(image, entry + 0xBA, "LDAA", "gggg")
    coolant_start = operand(image, entry + 0x2A, "LDAA", "gggg")
    battery = operand(image, entry + 0x36, "SUBA", "gggg")
    assert (armed_coolant, report_tick, coolant_max, soak_max, raw_low, sample_limit) == (
        (0xC0, 0x19, 0xA6, 4, 4, 0x28) if pn == "05032017AA"
        else (0xC7, 0x19, 0xA6, 7, 8, 0x28)
    )
    live = [channel for channel in channels if master and image[0x032F] & channel.option]
    assert [channel.pcode for channel in live] == (
        ["P0131", "P0137"] if pn != "05032017AA" else []
    )
    calls = 0

    for temperature, delay in product(range(armed_coolant - 1, armed_coolant + 2), (0, 1)):
        cpu = OxygenProbe(image, layout)
        cpu.ram_byte(SHUTDOWN_FLAGS, 0x0F)
        cpu.ram_byte(coolant, temperature)
        cpu.ram_byte(MON_START_DELAY, delay)
        call(cpu, entry)
        assert cpu.ram_byte(COLD_FLAGS) == (0x80 if master else 0)
        assert cpu.ram_byte(SHUTDOWN_FLAGS) == (
            (0x80 if temperature >= armed_coolant else 0) if master and delay else 0x0F
        )
        assert not cpu.report_pointers and not cpu.fault_ids
        calls += 1

    def sampling_probe(start, ambient, raw, count, snapshot=None):
        cpu = OxygenProbe(image, layout, snapshot)
        cpu.ram_byte(coolant_start, start)
        cpu.ram_byte(battery, ambient)
        cpu.ram_byte(COUNT_191MS, report_tick - 1)
        for channel in channels:
            cpu.ram_byte(channel.raw, raw)
            cpu.ram_byte(channel.counter, count)
        return cpu

    for start, difference in product(range(coolant_max - 1, coolant_max + 2),
                                     range(-soak_max - 1, soak_max + 2)):
        cpu = sampling_probe(start, start + difference, raw_low - 1, 0)
        cpu.ram_byte(SHUTDOWN_FLAGS, 0x80)
        call(cpu, entry)
        for channel in channels:
            counts = channel in live and start < coolant_max and abs(difference) < soak_max
            assert cpu.ram_byte(channel.counter) == int(counts)
        assert cpu.ram_byte(COLD_FLAGS) == (0x80 if master and start >= coolant_max else 0)
        assert not cpu.report_pointers and not cpu.fault_ids
        calls += 1

    for value, count in product(range(raw_low - 1, raw_low + 2),
                                (0, sample_limit - 1, sample_limit, 0xFF)):
        cpu = sampling_probe(coolant_max - 1, coolant_max - 1, value, count)
        cpu.ram_byte(SHUTDOWN_FLAGS, 0x80)
        call(cpu, entry)
        marked = 0
        for channel in channels:
            expected = count
            if channel in live:
                if value >= raw_low:
                    expected = 0
                elif count < sample_limit:
                    expected += 1
                else:
                    marked |= channel.sampled
            assert cpu.ram_byte(channel.counter) == expected
        assert cpu.ram_byte(COLD_FLAGS) == marked
        assert not cpu.report_pointers and not cpu.fault_ids
        calls += 1

    armed = OxygenProbe(image, layout)
    armed.ram_byte(SHUTDOWN_FLAGS, 0x8F)
    for retained, tick in product((False, True), (report_tick - 1, report_tick, report_tick + 1)):
        snapshot = boot(image, layout, ram(armed), retained=retained)
        assert snapshot[SHUTDOWN_FLAGS] == (0x8F if retained else 0)
        cpu = sampling_probe(coolant_max - 1, coolant_max - 1, raw_low - 1, 0, snapshot)
        for count in range(sample_limit + 1):
            call(cpu, entry)
            assert not cpu.report_pointers and not cpu.fault_ids
            expected = sum(channel.sampled for channel in live) if count == sample_limit else 0
            if retained and master:
                assert cpu.ram_byte(COLD_FLAGS) == expected
            calls += 1
        cpu.ram_byte(COUNT_191MS, tick)
        call(cpu, entry)
        reported = live if retained and tick >= report_tick else []
        assert cpu.report_pointers == [channel.pointer for channel in reported]
        assert not cpu.fault_ids
        for channel in channels:
            expected = channel in reported and bool(image[channel.pointer + 3] & 0x80)
            assert has_dtc(cpu, image, channel.pointer, HISTORY) == expected
            assert has_dtc(cpu, image, channel.pointer, CURRENT) == expected
        calls += 1

    # A set sampled flag alone is insufficient. The matching shutdown flag is required.
    for previous, sampled in product(range(16), repeat=2):
        cpu = OxygenProbe(image, layout)
        cpu.ram_byte(SHUTDOWN_FLAGS, 0x80 | previous)
        cpu.ram_byte(COLD_FLAGS, sampled)
        cpu.ram_byte(COUNT_191MS, report_tick)
        reported = [
            channel.pointer
            for channel in live
            if previous & channel.retained and sampled & channel.sampled
        ]
        call(cpu, entry)
        assert cpu.report_pointers == reported
        assert not cpu.fault_ids
        calls += 1
    return calls, 6


@dataclass(frozen=True)
class Catalyst:
    ratio: int
    retry: int
    upstream: int
    downstream: int
    delay: int
    timer: int
    status: int
    switch_flags: int
    retry_limit: int
    option: int
    ready: int
    upstream_active: int
    downstream_active: int


def catalyst(image, layout, descriptor, fault):
    pointer = word(image, descriptor + 0x30)
    assert pointer == layout.fault_table + 10 * fault.index
    assert image[descriptor + 0x36] == fault.result_mask
    return Catalyst(
        *(word(image, descriptor + field)
          for field in (0x00, 0x08, 0x0C, 0x0E, 0x12, 0x14, 0x20, 0x22)),
        image[word(image, descriptor + 0x2A)],
        *image[descriptor + 0x32:descriptor + 0x36],
    )


def check_slow(image, layout, pn):
    dispatch = 0x20284 if pn == "05293190AC" else 0x20272
    for selector, entry in ((0, 0x2819A), (6, 0x281E2), (12, 0x28772), (18, 0x2877A)):
        target = decode(image, dispatch + 8 + selector)
        assert target.mn == "JSR" and target.target() == entry
        assert word(image, 0x20000 + (selector // 6) * 20) == selector
    delay = calibration(image, 0x28296, "CMPA")
    length = calibration(image, 0x282BC, "CPD", width=2)
    upstream_min = calibration(image, 0x283D4, "CMPA")
    assert (delay, length, upstream_min) == (
        (0x38, 0x063B, 0x12) if pn == "05032017AA" else (0x50, 0x055F, 8)
    )
    auto = bool(image[0x032E] & 0x20)
    equipment = operand(image, 0x286A2, "BRCLR", "gggg")
    map_offset = operand(image, 0x286B8, "LDAA", "gggg")
    rpm_offset = operand(image, 0x286C4, "LDAA", "gggg")
    window = operand(image, 0x286A8 if auto else 0x28698, "LDY", "jjkk")
    map_min, map_max, rpm_min, rpm_max = image[window:window + 4]
    rows = {row.pcode: row for row in fault_rows(image, layout)}
    calls = resets = 0
    for bank, descriptor in enumerate(CAT_DESCRIPTORS):
        fault = rows[("P0133", "P0153")[bank]]
        cfg = catalyst(image, layout, descriptor, fault)
        enabled = pn != "05032017AA" and bank == 0
        assert bool(image[0x033E] & cfg.option) == bool(fault.attrs & 0x80) == enabled

        def test_cpu(up, down, *, retry=cfg.retry_limit, sample_delay=delay,
                     ticks=length, active=cfg.upstream_active | cfg.downstream_active,
                     status=0x84, snapshot=None):
            cpu = OxygenProbe(image, layout, snapshot)
            for offset, value in (
                (equipment, 0x20 if auto else 0), (map_offset, (map_min + map_max) // 2),
                (rpm_offset, (rpm_min + rpm_max) // 2), (0x0774, 0x80),
                (0x0C30, 0x80), (0x057A, 1), (CAT_FLAGS, 0x03),
                (PHASE_MASK, 1), (ACTIVE_O2, active), (0x00D8, 0),
                (cfg.status, status), (cfg.switch_flags, 0), (cfg.delay, sample_delay),
                (cfg.retry, retry), (cfg.upstream, up), (cfg.downstream, down),
            ):
                cpu.ram_byte(offset, value)
            for offset in O2_DELAYS:
                cpu.ram_byte(offset, 0)
            cpu.ram_word(cfg.timer, ticks)
            return cpu

        def run(cpu, qualifies=False, reports=False):
            cpu.ix, cpu.xk = bank * 20, 2
            qualification_count = len(cpu.fault_ids)
            report_count = len(cpu.report_pointers)
            call(cpu, dispatch)
            assert cpu.fault_ids[qualification_count:] == ([fault.index] if qualifies else []), (
                pn, fault.pcode, cpu.ram_byte(CAT_FLAGS), cpu.ram_byte(cfg.status),
                cpu.ram_byte(cfg.ratio), cpu.fault_ids, qualifies,
            )
            assert len(cpu.report_pointers) - report_count == int(reports)
            assert bit(cpu, HISTORY + fault.bitmap, fault.bitmap_mask) == reports
            assert bit(cpu, CURRENT + fault.bitmap, fault.bitmap_mask) == reports

        for cpu in (
            test_cpu(upstream_min - 1, upstream_min, active=0),
            test_cpu(upstream_min - 1, upstream_min, status=0x02),
            test_cpu(upstream_min - 1, upstream_min, sample_delay=delay - 1),
            test_cpu(upstream_min - 1, upstream_min, ticks=length - 1),
            test_cpu(upstream_min, 0),
            test_cpu(upstream_min - 1, upstream_min, retry=cfg.retry_limit - 1),
        ):
            run(cpu)
            assert not bit(cpu, fault.prior, fault.prior_mask)
            calls += 1

        first = test_cpu(upstream_min - 1, upstream_min)
        run(first, qualifies=enabled)
        assert bit(first, fault.prior, fault.prior_mask) == enabled
        assert bit(first, fault.result, fault.result_mask) == enabled
        first_trip = ram(first)
        run(first)
        assert bit(first, fault.prior, fault.prior_mask) == enabled
        calls += 2
        if not enabled:
            continue

        warm = boot(image, layout, first_trip, retained=True)
        cold = boot(image, layout, first_trip, retained=False)
        resets += 2
        for snapshot, retained in ((warm, True), (cold, False)):
            assert bool(snapshot[fault.prior] & fault.prior_mask) == retained
            assert not snapshot[fault.result] & fault.result_mask
            assert any(snapshot[offset] for offset in O2_DELAYS)
            before_delays = test_cpu(upstream_min - 1, upstream_min, snapshot=snapshot)
            for offset in O2_DELAYS:
                before_delays.ram_byte(offset, snapshot[offset])
            run(before_delays)
            recovered = test_cpu(upstream_min, upstream_min, snapshot=snapshot)
            run(recovered, qualifies=True)
            assert not bit(recovered, fault.prior, fault.prior_mask)
            assert not bit(recovered, fault.result, fault.result_mask)
            repeats = test_cpu(upstream_min - 1, upstream_min, snapshot=snapshot)
            run(repeats, qualifies=True, reports=retained)
            calls += 3
    return calls, resets


def check_response_scheduler(image, layout, pn):
    rearm = {
        "05293190AC": 0x20CFE, "05269833AH": 0x20CD4, "05269833AI": 0x20CD4,
        "05269834AJ": 0x20CD4, "05032017AA": 0x20CD6,
    }[pn]
    statuses = [word(image, 0x20000 + row * 20 + 2) for row in range(16)]
    response_status = statuses[2]
    window_max = calibration(image, 0x28A32, "CMPA")
    pointer = word(image, 0x20000 + 2 * 20 + 6)
    desc = 0x286F2
    enabled = pn != "05032017AA"
    assert word(image, desc) == response_status
    assert image[pointer + 6:pointer + 8].hex() == "0133"

    for elapsed, active, ready in (
        (window_max - 1, True, True), (window_max, True, True),
        (window_max + 1, True, True), (window_max + 1, False, True),
        (window_max + 1, True, False),
    ):
        cpu = OxygenProbe(image, layout)
        call(cpu, rearm)
        assert bit(cpu, response_status, 0x80) == enabled
        assert not bit(cpu, statuses[3], 0x80)
        for row, offset in enumerate(statuses):
            if row not in (2, 3):
                cpu.ram_byte(offset, 0)
        for offset, value in (
            (0x0642, 0x80), (0x0774, 0x80), (0x0C31, 1),  # Monitor enabled, turning, idle.
            (ACTIVE_O2, image[desc + 0x38] if active else 0),
            (0x057A, 0x02),
            (0x0C3C, calibration(image, 0x28856, "CMPA")),
            (0x053F, calibration(image, 0x28874, "CMPA")),
            (operand(image, 0x2888C, "LDAA", "gggg"), calibration(image, 0x28890, "CMPA")),
            (operand(image, 0x28898, "LDAA", "gggg"), calibration(image, 0x2889C, "CMPA") - int(not ready)),
            (0x0542, calibration(image, 0x2893C, "CMPA")),
            (word(image, desc + 0x0A), 0xFF), (word(image, desc + 0x0C), elapsed),
        ):
            cpu.ram_byte(offset, value)
        call(cpu, 0x20190)  # ObdMonitorMain
        expired = enabled and active and ready and elapsed > window_max
        assert [cpu.entries[entry] for entry in RESPONSE_ENTRIES] == [int(enabled), 0]
        assert cpu.entries[RESPONSE_TIMEOUT] == int(expired)
        assert cpu.entries[RESPONSE_UPDATE] == int(expired)
        assert not cpu.fault_ids
        assert cpu.report_pointers == ([pointer] if expired else [])
        assert has_dtc(cpu, image, pointer, HISTORY) == expired
        assert has_dtc(cpu, image, pointer, CURRENT) == expired
    return 5


def main():
    for pn, layout, image in stock_images():
        check_warm_descriptors(image, layout, pn)
        cold_calls, cold_resets = check_cold(image, layout, pn)
        slow_calls, slow_resets = check_slow(image, layout, pn)
        response_calls = check_response_scheduler(image, layout, pn)
        print(f"{pn}: {cold_calls} cold, {slow_calls} catalyst and {response_calls} idle response O2 cases, "
              f"{cold_resets + slow_resets} modeled resets")


if __name__ == "__main__":
    main()

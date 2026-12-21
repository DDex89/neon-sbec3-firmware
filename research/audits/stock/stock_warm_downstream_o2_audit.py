#!/usr/bin/env python3
"""Trace warm downstream O2 qualification on the exact five stock 256 KiB ROMs."""

from dataclasses import dataclass
from itertools import product

from stock_obd_caller_audit import O2_ENTRIES
from stock_obd_o2_audit import call, has_dtc, word
from stock_obd_reset_retention_audit import CURRENT, HISTORY, RAM_BASE, Fault, bit, boot, fault_rows, ram, stock_images
from stock_warm_o2_audit import (
    ACTIVE_FLAGS, BIAS, CONTROL_WORD, FAULT_LIST_LAST, FINISH_COUNT,
    HEATER_TIME, MAIN_LOOP_COUNTER, MIL_COUNT, PHASE_MASK, RUNNING_TEST,
    START_COUNT, START_HIGH, START_LOW, TEST_FLAGS, TEST_TIMER,
    prepared, verify_heater, verify_without_report,
)

MIN_SPEED = 0x50
FRAME_PRIORITY = 0x00C8
MAIN_LOOP_COUNTER_ROUTINE = 0x0C000


@dataclass(frozen=True)
class Channel:
    fault: Fault
    pointer: int
    raw: int
    counter: int
    sensor_state: int
    test_bit: int

    @property
    def enabled(self):
        return bool(self.fault.attrs & 0x80)


def downstream_channels(image, layout, entry):
    rows = {row.pcode: row for row in fault_rows(image, layout)}
    for descriptor, code, phase in ((entry - 44, "P0140", 4), (entry - 22, "P0160", 8)):
        row = rows[code]
        pointer = word(image, descriptor + 6)
        assert pointer == layout.fault_table + 10 * row.index
        assert (word(image, descriptor), image[descriptor + 17]) == (
            CURRENT + row.bitmap, row.bitmap_mask,
        )
        assert tuple(image[word(image, descriptor + offset)] for offset in (8, 10, 12)) == (
            START_COUNT, START_HIGH, START_LOW,
        )
        assert image[descriptor + 18:descriptor + 22] == bytes(
            (0, phase, row.prior_mask, row.result_mask)
        )
        yield Channel(
            row, pointer, word(image, descriptor + 2), word(image, descriptor + 4),
            word(image, descriptor + 14), phase,
        )


def setup(image, layout, cfg, snapshot=None):
    aa = layout.prior == 0x009E
    coolant = 0x0A6E if aa else 0x0A6A
    speed = 0x0A9E if aa else 0x0A9A
    cpu = prepared(image, layout, coolant, cfg.raw, cfg.counter, snapshot)
    cpu.ram_byte(speed, MIN_SPEED)
    cpu.ram_byte(cfg.sensor_state, 0)
    return cpu, speed


def verify_state(cpu, image, cfg, *, prior=False, result=False, history=False, current=False):
    row = cfg.fault
    assert bit(cpu, row.prior, row.prior_mask) == prior
    assert bit(cpu, row.result, row.result_mask) == result
    assert has_dtc(cpu, image, cfg.pointer, HISTORY) == history
    assert has_dtc(cpu, image, cfg.pointer, CURRENT) == current


def check_start(image, layout, entry, cfg):
    calls = 0
    for raw, speed, counter, phase in product(
        (START_LOW, START_LOW + 1, START_HIGH - 1, START_HIGH),
        (MIN_SPEED - 1, MIN_SPEED, MIN_SPEED + 1),
        (START_COUNT, START_COUNT + 1), (0, 0x40),
    ):
        cpu, speed_offset = setup(image, layout, cfg)
        cpu.ram_byte(cfg.raw, raw)
        cpu.ram_byte(speed_offset, speed)
        cpu.ram_byte(cfg.counter, counter)
        cpu.ram_byte(PHASE_MASK, phase)
        call(cpu, entry)
        admitted = cfg.enabled and speed >= MIN_SPEED and START_LOW < raw < START_HIGH
        heater = admitted and counter > START_COUNT
        verify_heater(cpu, heater)
        assert cpu.ram_byte(TEST_FLAGS) == ((RUNNING_TEST | cfg.test_bit) if heater else 0)
        assert cpu.ram_byte(cfg.counter) == (counter + bool(phase) if admitted and not heater else 0)
        assert cpu.ram_byte(ACTIVE_FLAGS) == 0xAF
        verify_without_report(cpu)
        verify_state(cpu, image, cfg)
        calls += 1

    if not cfg.enabled:
        # A supplied active state bypasses the initial descriptor check. The
        # actual qualifier must still clear its disabled report and prior bits.
        for prior, raw in product((False, True), (BIAS - 1, BIAS)):
            cpu, _ = setup(image, layout, cfg)
            cpu.ram_byte(cfg.fault.prior, cfg.fault.prior_mask if prior else 0)
            cpu.ram_byte(TEST_FLAGS, RUNNING_TEST | cfg.test_bit)
            cpu.ram_byte(TEST_TIMER, HEATER_TIME)
            cpu.ram_byte(cfg.counter, FINISH_COUNT)
            cpu.ram_byte(cfg.raw, raw)
            cpu.ram_word(CONTROL_WORD, 0x4800)
            call(cpu, entry)
            assert cpu.fault_ids == ([cfg.fault.index] if prior or raw >= BIAS else [])
            assert not cpu.report_pointers and not cpu.entries[layout.freeze]
            verify_state(cpu, image, cfg)
            verify_heater(cpu, False)
            calls += 1
    return calls


def enter_heater(cpu, entry, cfg, sample, sweep=False):
    """Start at counter zero and follow the qualified phases and actual heater wait."""
    cpu.ram_byte(cfg.counter, 0)
    n = calls = 0
    if sweep:
        for phase in range(256):
            cpu.ram_byte(MAIN_LOOP_COUNTER, (phase - 1) & 0xFF)
            call(cpu, MAIN_LOOP_COUNTER_ROUTINE)
            assert bool(cpu.ram_byte(PHASE_MASK) & 0x40) == (phase in (0x7F, 0xFF))
            call(cpu, entry)
            n = (phase + 1) // 128
            assert cpu.ram_byte(cfg.counter) == n
            calls += 1
    cpu.ram_byte(PHASE_MASK, 0x40)
    for count in range(n + 1, START_COUNT + 2):
        call(cpu, entry)
        verify_heater(cpu, False)
        assert cpu.ram_byte(cfg.counter) == count
        calls += 1
    call(cpu, entry)
    assert cpu.ram_byte(cfg.counter) == cpu.ram_byte(TEST_TIMER) == 0
    assert cpu.ram_byte(TEST_FLAGS) == (RUNNING_TEST | cfg.test_bit)
    cpu.ram_byte(cfg.raw, sample)
    for timer in range(1, HEATER_TIME + 1):
        call(cpu, entry)
        verify_heater(cpu, True)
        assert cpu.ram_byte(TEST_TIMER) == timer and cpu.ram_byte(cfg.counter) == 0
    verify_without_report(cpu)
    return calls + HEATER_TIME + 1


def fail_test(cpu, entry, cfg, sweep=False):
    calls = enter_heater(cpu, entry, cfg, BIAS, sweep)
    n = 0
    if sweep:
        for phase in range(256):
            cpu.ram_byte(MAIN_LOOP_COUNTER, (phase - 1) & 0xFF)
            call(cpu, MAIN_LOOP_COUNTER_ROUTINE)
            assert cpu.ram_byte(MAIN_LOOP_COUNTER) == phase
            call(cpu, entry)
            n = 1 + (phase >= 0x80)
            assert cpu.ram_byte(cfg.counter) == n
            calls += 1
    cpu.ram_byte(MAIN_LOOP_COUNTER, 0)
    for count in range(n + 1, FINISH_COUNT + 1):
        call(cpu, entry)
        assert cpu.ram_byte(cfg.counter) == count
    verify_without_report(cpu)
    call(cpu, entry)
    assert cpu.fault_ids == [cfg.fault.index]
    verify_heater(cpu, False)
    return calls + FINISH_COUNT - n + 1


def pass_test(cpu, image, entry, cfg, *, reported=False):
    calls = enter_heater(cpu, entry, cfg, BIAS - 1)
    call(cpu, entry)
    assert cpu.fault_ids == [cfg.fault.index] and not cpu.report_pointers
    verify_heater(cpu, False)
    verify_state(cpu, image, cfg, history=reported)
    assert cpu.ram_byte(TEST_FLAGS) == cpu.ram_byte(cfg.counter) == 0
    assert cpu.ram_word(FRAME_PRIORITY) == ((3 << 8) | cfg.fault.index if reported else 0)
    return calls + 1


def check_warm_up_sequence(image, layout, pn, entry, cfg):
    cpu, _ = setup(image, layout, cfg)
    calls = fail_test(cpu, entry, cfg, sweep=True)
    first_frame = (1 << 8) | cfg.fault.index
    verify_state(cpu, image, cfg, prior=True, result=True)
    assert not cpu.report_pointers and cpu.entries[layout.freeze] == 1
    assert cpu.ram_word(FRAME_PRIORITY) == first_frame
    assert cpu.ram_byte(MIL_COUNT) == 0
    delayed = pn == "05269833AH"
    assert cpu.ram_byte(TEST_FLAGS) == (cfg.test_bit if delayed else 0)
    assert cpu.ram_byte(cfg.counter) == (FINISH_COUNT if delayed else 0)
    for sample in (START_LOW + 1, BIAS - 1):
        cpu.ram_byte(cfg.raw, sample)
        cpu.ram_byte(cfg.counter, START_COUNT + 1)
        call(cpu, entry)
        verify_heater(cpu, False)
        assert cpu.ram_byte(TEST_FLAGS) == cpu.ram_byte(cfg.counter) == 0
        assert cpu.fault_ids == [cfg.fault.index] and not cpu.report_pointers
        verify_state(cpu, image, cfg, prior=True, result=True)
        calls += 1

    warm = boot(image, layout, ram(cpu), retained=True)
    cold = boot(image, layout, ram(cpu), retained=False)
    for snapshot, retained in ((warm, True), (cold, False)):
        restarted = prepared(
            image, layout, 0x0A6A, cfg.raw, cfg.counter, snapshot
        )
        verify_state(restarted, image, cfg, prior=retained)
        assert snapshot[cfg.counter] == snapshot[TEST_FLAGS] == snapshot[TEST_TIMER] == 0
        assert restarted.ram_word(FRAME_PRIORITY) == (first_frame if retained else 0)

    # Exercise the distinct healthy path before the output was switched.
    for sensor_state, blocked in ((0, False), (0x10, True), (0x20, True), (0x30, True)):
        recovered, _ = setup(image, layout, cfg, warm)
        recovered.ram_byte(cfg.sensor_state, sensor_state)
        recovered.ram_byte(cfg.raw, START_HIGH)
        call(recovered, entry)
        assert recovered.fault_ids == ([] if blocked else [cfg.fault.index])
        assert not recovered.report_pointers
        verify_state(recovered, image, cfg, prior=blocked)
        assert recovered.ram_word(FRAME_PRIORITY) == (first_frame if blocked else 0)
        calls += 1

    recovered, _ = setup(image, layout, cfg, warm)
    calls += pass_test(recovered, image, entry, cfg)

    second, _ = setup(image, layout, cfg, warm)
    calls += fail_test(second, entry, cfg)
    verify_state(second, image, cfg, prior=True, result=True, history=True, current=True)
    assert second.report_pointers == [cfg.pointer] and second.entries[layout.freeze] == 1
    assert second.ram_byte(FAULT_LIST_LAST) == cfg.fault.index and second.ram_byte(MIL_COUNT) == 1
    assert second.ram_word(FRAME_PRIORITY) == (3 << 8) | cfg.fault.index
    assert {RAM_BASE + bank + cfg.fault.bitmap for bank in (HISTORY, CURRENT)} <= second.writes
    logged = boot(image, layout, ram(second), retained=True)
    recovered, _ = setup(image, layout, cfg, logged)
    calls += pass_test(recovered, image, entry, cfg, reported=True)

    again, _ = setup(image, layout, cfg, cold)
    calls += fail_test(again, entry, cfg)
    verify_state(again, image, cfg, prior=True, result=True)
    assert not again.report_pointers and again.ram_word(FRAME_PRIORITY) == first_frame
    return calls


def main():
    for pn, layout, image in stock_images():
        entry = O2_ENTRIES[pn][2]
        bank1, bank2 = downstream_channels(image, layout, entry)
        assert (bank1.raw, bank1.counter, bank1.fault.index) == (0x070B, 0x067D, 0x81)
        assert (bank2.raw, bank2.counter, bank2.fault.index) == (0x0733, 0x067E, 0x82)
        assert bank1.fault.attrs == (0x03 if pn == "05032017AA" else 0xC3)
        assert bank2.fault.attrs == 0x03
        starts = sum(check_start(image, layout, entry, cfg) for cfg in (bank1, bank2))
        calls = check_warm_up_sequence(image, layout, pn, entry, bank1) if bank1.enabled else 0
        lifecycle = " with 512 real phase ticks and three modeled resets" if bank1.enabled else ""
        print(f"{pn}: {starts} start/disabled controls, {calls} P0140 lifecycle calls{lifecycle}", flush=True)


if __name__ == "__main__":
    main()

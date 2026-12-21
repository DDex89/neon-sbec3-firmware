#!/usr/bin/env python3
"""Trace the stock warm upstream O2 test and its direct P0134 report."""

from itertools import product

from stock_obd_caller_audit import O2_ENTRIES
from stock_obd_o2_audit import OxygenProbe, call, has_dtc, word
from stock_obd_reset_retention_audit import CURRENT, HISTORY, boot, ram, stock_images

COUNT_3S = 0x0C3C
MAIN_LOOP_COUNTER = 0x0C3D
PHASE_MASK = 0x0C3B
ENGINE_STATE = 0x0774
DECEL_LEAN_FLAGS = 0x07BB
TEST_FLAGS = 0x0679
TEST_TIMER = 0x06CB
ACTIVE_FLAGS = 0x075D
KEY_STATE = 0x1000
CONTROL_WORD = 0x1012
FAULT_LIST_LAST = 0x0149
MIL_COUNT = 0x014D
HEATER_TIME = 0x6E
FINISH_COUNT = 0x2A
BIAS = 0x4D
START_COUNT = 0x13
START_LOW = 0x12
START_HIGH = 0x1E
FIRST_CHANNEL = 0x01
RUNNING_TEST = 0x10
HEATER_SWITCH = 0x4000


def prepared(image, layout, coolant, raw, counter, snapshot=None):
    cpu = OxygenProbe(image, layout, snapshot)
    for offset, value in (
        (COUNT_3S, 0x2C), (coolant, 0xCD), (ENGINE_STATE, 0x80),
        (DECEL_LEAN_FLAGS, 0), (raw, START_LOW + 1), (counter, START_COUNT + 1),
        (ACTIVE_FLAGS, 0xAF), (TEST_FLAGS, 0), (TEST_TIMER, 0), (KEY_STATE, 0),
    ):
        cpu.ram_byte(offset, value)
    cpu.ram_word(CONTROL_WORD, 0x0800)
    return cpu


def verify_without_report(cpu):
    assert not cpu.report_pointers and not cpu.fault_ids


def verify_heater(cpu, running):
    assert bool(cpu.ram_byte(TEST_FLAGS) & RUNNING_TEST) == running
    assert cpu.ram_word(CONTROL_WORD) == (0x0800 | (HEATER_SWITCH if running else 0))


def check_start(image, layout, entry, coolant, raw, counter, pointer):
    calls = 0
    for sample, seed, phase in product(
        (START_LOW, START_LOW + 1, START_HIGH - 1, START_HIGH),
        (0, 4, 5, START_COUNT, START_COUNT + 1),
        (0, 0x40),
    ):
        cpu = prepared(image, layout, coolant, raw, counter)
        cpu.ram_byte(raw, sample)
        cpu.ram_byte(counter, seed)
        cpu.ram_byte(PHASE_MASK, phase)
        call(cpu, entry)
        admitted = START_LOW < sample < START_HIGH
        running = admitted and seed > START_COUNT
        verify_heater(cpu, running)
        assert cpu.ram_byte(TEST_FLAGS) == (0x11 if running else 0)
        assert cpu.ram_byte(counter) == (seed + bool(phase) if admitted and not running else 0)
        assert cpu.ram_byte(ACTIVE_FLAGS) == (0xA7 if admitted and seed >= 5 else 0xAF)
        verify_without_report(cpu)
        calls += 1

    gate_bitmap, gate_mask = image[pointer + 5], image[pointer + 4]
    for offset, value in (
        (KEY_STATE, 0x08), (ENGINE_STATE, 0), (DECEL_LEAN_FLAGS, 0x80),
        (COUNT_3S, 0x2B), (coolant, 0xCC), (CURRENT + gate_bitmap, gate_mask),
    ):
        cpu = prepared(image, layout, coolant, raw, counter)
        cpu.ram_byte(offset, value)
        call(cpu, entry)
        verify_heater(cpu, False)
        verify_without_report(cpu)
        calls += 1

    cpu = prepared(image, layout, coolant, raw, counter)
    cpu.ram_byte(raw, START_LOW)
    cpu.ram_byte(0x0729, START_LOW + 1)
    cpu.ram_byte(0x067C, START_COUNT + 1)
    call(cpu, entry)
    assert cpu.ram_byte(0x067C) == 0
    verify_heater(cpu, False)
    verify_without_report(cpu)
    return calls + 1


def start_and_wait(cpu, entry, raw, sample):
    call(cpu, entry)
    verify_heater(cpu, True)
    assert cpu.ram_byte(TEST_FLAGS) == 0x11
    cpu.ram_byte(raw, sample)
    for timer in range(1, HEATER_TIME + 1):
        call(cpu, entry)
        verify_heater(cpu, True)
        assert cpu.ram_byte(TEST_TIMER) == timer
        verify_without_report(cpu)
    return HEATER_TIME + 1


def check_failure_and_recovery(image, layout, pn, entry, coolant, raw, counter, pointer):
    cpu = prepared(image, layout, coolant, raw, counter)
    calls = start_and_wait(cpu, entry, raw, BIAS)
    # Observe all 256 phases of the real main-loop counter, followed by the
    # remainder of the terminal count with qualified phases supplied.
    for phase in range(256):
        cpu.ram_byte(MAIN_LOOP_COUNTER, (phase - 1) & 0xFF)
        call(cpu, 0x0C000)
        assert cpu.ram_byte(MAIN_LOOP_COUNTER) == phase
        call(cpu, entry)
        verify_without_report(cpu)
        assert cpu.ram_byte(counter) == 1 + (phase >= 0x80)
        calls += 1
    cpu.ram_byte(MAIN_LOOP_COUNTER, 0)
    for count in range(3, FINISH_COUNT + 1):
        call(cpu, entry)
        assert cpu.ram_byte(counter) == count
        verify_without_report(cpu)
        calls += 1

    call(cpu, entry)
    calls += 1
    assert cpu.report_pointers == [pointer] and not cpu.fault_ids
    assert cpu.ram_byte(FAULT_LIST_LAST) == image[pointer]
    assert has_dtc(cpu, image, pointer, HISTORY) and has_dtc(cpu, image, pointer, CURRENT)
    expects_mil = bool(image[pointer + 3] & 0x40)
    assert cpu.ram_byte(MIL_COUNT) == expects_mil
    assert cpu.entries[layout.freeze] == expects_mil
    assert cpu.ram_byte(TEST_TIMER) == HEATER_TIME - 1
    verify_heater(cpu, False)
    # AH tears down only the running bit at the reporting boundary.
    assert cpu.ram_byte(TEST_FLAGS) == (FIRST_CHANNEL if pn == "05269833AH" else 0)
    assert cpu.ram_byte(counter) == (FINISH_COUNT if pn == "05269833AH" else 0)
    failed_ram = ram(cpu)

    cpu.ram_byte(raw, BIAS - 1)
    call(cpu, entry)
    calls += 1
    assert cpu.ram_byte(TEST_FLAGS) == cpu.ram_byte(counter) == 0
    assert cpu.report_pointers == [pointer] and not cpu.fault_ids
    assert has_dtc(cpu, image, pointer, HISTORY) and has_dtc(cpu, image, pointer, CURRENT)

    for retained in (False, True):
        restarted = boot(image, layout, failed_ram, retained=retained)
        bitmap, mask = image[pointer + 5], image[pointer + 4]
        assert bool(restarted[HISTORY + bitmap] & mask) == retained
        assert not restarted[CURRENT + bitmap] & mask
        assert restarted[MIL_COUNT] == (retained and expects_mil)
        assert restarted[TEST_FLAGS] == restarted[TEST_TIMER] == restarted[counter] == 0
        cpu = prepared(image, layout, coolant, raw, counter, restarted)
        calls += start_and_wait(cpu, entry, raw, BIAS - 1)
        call(cpu, entry)
        calls += 1
        verify_heater(cpu, False)
        verify_without_report(cpu)
        assert cpu.ram_byte(TEST_FLAGS) == cpu.ram_byte(counter) == 0
        assert has_dtc(cpu, image, pointer, HISTORY) == retained
        assert not has_dtc(cpu, image, pointer, CURRENT)
    return calls


def main():
    for pn, layout, image in stock_images():
        entry = O2_ENTRIES[pn][2]
        coolant = 0x0A6E if pn == "05032017AA" else 0x0A6A
        descriptor = entry - 4 * 22
        raw, counter, pointer = (
            word(image, descriptor + offset) for offset in (2, 4, 6)
        )
        second = word(image, descriptor + 22 + 6)
        assert (raw, counter) == (0x0701, 0x067B)
        assert image[pointer:pointer + 2] == bytes((0x20, 1))
        assert image[pointer + 6:pointer + 8] == bytes.fromhex("01 34")
        assert image[pointer + 3] == (0x83 if pn == "05032017AA" else 0xC3)
        assert image[second + 6:second + 8] == bytes.fromhex("01 54") and image[second + 3] == 3
        assert tuple(image[word(image, descriptor + offset)] for offset in (8, 10, 12)) == (
            START_COUNT, START_HIGH, START_LOW,
        )
        starts = check_start(image, layout, entry, coolant, raw, counter, pointer)
        lifecycle = check_failure_and_recovery(
            image, layout, pn, entry, coolant, raw, counter, pointer
        )
        print(f"{pn}: {starts} start controls, {lifecycle} lifecycle calls, "
              f"256 real phase ticks and two modeled resets")


if __name__ == "__main__":
    main()

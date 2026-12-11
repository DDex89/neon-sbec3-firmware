"""Audit stock cam correction learning and EEPROM submission on 05269854."""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from stock_05269854_eeprom_boundary_audit import BoundaryBench, device
from stock_05269854_eeprom_fault_audit import call
from stock_05269854_shutdown_audit import (
    DEFAULT_PROFILE, FSYS, PN, PROFILE_SHA256, SHA256, Timeline, edges_from_profile,
)
from stock_05269854_sri_audit import ADDRESS, DATA, FLAGS


RELATION, MEASURE, SAMPLE, QUEUE_GATE, MEASURE_RETURN = (
    0x1B250, 0x18D1E, 0x18DB0, 0x18E00, 0x18E16
)
PERMISSION, LAST_SAMPLE, STABLE_COUNT, CAM_CORRECTION = 0x17B, 0x175, 0x176, 0x490
CAM_EEPROM, REPORT_FAULT, CAM_FAULT_ROW = 0x0F, 0x1BD48, 0x3A37


class CaptureBoundary(Exception):
    """Stop at an instruction boundary while preserving the accepted IRQ frame."""


class CamBench(BoundaryBench):
    def __init__(self, image):
        contents = device()
        contents[CAM_EEPROM] = 0
        self.supply_permission = False
        self.stop_before_third = False
        self.samples = []
        self.cam_reports = 0
        self.request_changes = []
        self.cancel_reads = []
        super().__init__(image, contents)
        assert self.ram_byte(CAM_CORRECTION) == 0

    def step(self, pc):
        if pc == 0x13F4C and self.ram_byte(FLAGS) & 0x80:
            frame = self.rw(0xF0000 + self.sp + 2)
            low = self.rw(0xF0000 + self.sp + 4)
            self.cancel_reads.append((((frame & 15) << 16 | low) - 2, self.d, len(self.programs)))
        if pc == MEASURE and self.supply_permission:
            self.ram_byte(PERMISSION, self.ram_byte(PERMISSION) | 2)
        elif pc == SAMPLE:
            if self.stop_before_third and len(self.samples) == 2:
                self.stop_before_third = False
                raise CaptureBoundary
            self.samples.append((self.d & 0xFF, self.ram_byte(STABLE_COUNT)))
        elif pc == REPORT_FAULT and self.iy == CAM_FAULT_ROW:
            self.cam_reports += 1
        super().step(pc)

    def wb(self, address, value):
        if address == 0xF8000 + FLAGS and (self.mem[address] ^ value) & 0x80:
            self.request_changes.append((self.current_pc, value))
        super().wb(address, value)


def check_foreground_permission(image):
    for coolant, age, map_delta, allowed in [
        (0xCE, 0x13, 1, True), (0xCD, 0x13, 1, False),
        (0xCE, 0x12, 1, False), (0xCE, 0x13, 2, False),
    ]:
        cpu = CamBench(image)
        cpu.ram_byte(0x588, 0x80)
        cpu.ram_word(0x306, 0x1900)
        cpu.ram_byte(0x363, 0)
        cpu.ram_byte(0x333, coolant)
        cpu.ram_byte(0x10B, age)
        cpu.ram_word(0x34C, 0)
        cpu.ram_byte(0x32B, 0x60)
        cpu.ram_byte(0x329, 0x60 + map_delta)
        call(cpu, RELATION)
        assert bool(cpu.ram_byte(PERMISSION) & 2) == allowed, (coolant, age, map_delta)
        assert not cpu.ram_byte(FLAGS) & 0x80 and not cpu.programs
    print("CamCrankRelation: four selected native predecessor controls", flush=True)


def check_measurement_limits(image):
    for value in (0x10, 0x11, 0x6F, 0x70):
        cpu = CamBench(image)
        cpu.d = value
        cpu.ram_byte(LAST_SAMPLE, value)
        cpu.ram_byte(STABLE_COUNT, 105)
        call(cpu, SAMPLE)
        accepted = 0x10 < value < 0x70
        assert bool(cpu.ram_byte(FLAGS) & 0x80) == accepted
        assert cpu.cam_reports == int(not accepted)
        if accepted:
            assert (cpu.ram_word(ADDRESS), cpu.ram_byte(DATA)) == (CAM_EEPROM, value)
    for change, count in [(2, 105), (3, 0)]:
        cpu = CamBench(image)
        cpu.d = 0x3E
        cpu.ram_byte(LAST_SAMPLE, 0x3E - change)
        cpu.ram_byte(STABLE_COUNT, 104)
        call(cpu, SAMPLE)
        assert cpu.ram_byte(STABLE_COUNT) == count
        assert not cpu.ram_byte(FLAGS) & 0x80 and not cpu.cam_reports
    print("Selected sample controls: open interval 10..70; delta 2 counts, delta 3 resets",
          flush=True)


def check_accepted_ic1(image, profile, delay=0):
    cpu = CamBench(image)
    cpu.timeline = Timeline([(0, 800), (2160, 800)], FSYS)
    pins, edges = edges_from_profile(profile, 1, 1, 0, cpu.timeline, 0, 3)
    cpu.pin.update(pins)
    cpu.edges = [(clock + cpu.t0 + delay, pin, level, angle) for clock, pin, level, angle in edges]
    cpu.supply_permission = cpu.stop_before_third = True
    end = cpu.t0 + delay + int(cpu.timeline.clk(2160)) + FSYS // 20
    try:
        cpu.run(end)
    except CaptureBoundary:
        pass
    else:
        raise AssertionError("third measurement did not reach the native sample instruction")
    assert cpu.isr_stack[-1][0] == 0x41
    value = cpu.d & 0xFF
    assert 0x10 < value < 0x70 and abs(value - cpu.ram_byte(LAST_SAMPLE)) < 3, (
        cpu.samples, value, cpu.ram_byte(LAST_SAMPLE)
    )
    assert not cpu.programs

    if not delay:
        assert cpu.samples == [(0x3E, 0), (0x3E, 0)]
        assert value == 0x3E and cpu.ram_byte(STABLE_COUNT) == 1
        unseeded = deepcopy(cpu)
        assert not unseeded.run(end)
        assert unseeded.ram_byte(STABLE_COUNT) == 2 and not unseeded.programs
        occupied = deepcopy(cpu)
        occupied.ram_byte(STABLE_COUNT, 105)
        occupied.ram_word(ADDRESS, 6)
        occupied.ram_word(DATA, 0x0300)
        occupied.ram_byte(FLAGS, 0xC0)
        assert occupied.run(end, stop_pc=QUEUE_GATE)
        assert occupied.ram_byte(STABLE_COUNT) == 106
        assert occupied.run(end, stop_pc=MEASURE_RETURN)
        assert (occupied.ram_word(ADDRESS), occupied.ram_word(DATA),
                occupied.ram_byte(FLAGS)) == (6, 0x0300, 0xC0)

    # Shorten the qualifying history at the native sample boundary.
    cpu.ram_byte(STABLE_COUNT, 105)
    assert not cpu.run(end)
    assert sum(vector == 0x41 for vector, _, _ in cpu.isr_log) == 48
    assert cpu.samples[2] == (value, 105) and not cpu.isr_stack and not cpu.div_overflows
    if not delay:
        assert not cpu.programs and not cpu.requests_in_service and not cpu.cam_reports
        assert cpu.request_changes == [(0x18E06, 0x80), (0x13F4C, 0)]
        assert cpu.cancel_reads == [(0x12006, 0x99, 0)]
        assert cpu.ram_byte(CAM_CORRECTION) == cpu.eeprom[CAM_EEPROM] == 0
        print("Accepted IC1 queues 000F=3E; BatteryTempInputs read 0099 cancels it before service",
              flush=True)
        return
    assert cpu.programs == [(CAM_EEPROM, bytes([value]))] * 2 and cpu.verify_returns == [(value << 8 | 0x5A, 0)], (
        cpu.programs, cpu.verify_returns, cpu.requests_in_service, cpu.request_changes, cpu.cancel_reads
    )
    assert cpu.ram_byte(CAM_CORRECTION) == cpu.eeprom[CAM_EEPROM] == value
    assert not cpu.cam_reports
    assert cpu.cancel_reads == [(0x12006, 0x99, 1)]
    assert cpu.requests_in_service == [(phase, CAM_EEPROM, value << 8, 0x80) for phase in (0x13, 0x1F)]
    print(f"Delayed waveform: sample {value:02X} programs twice; read 0099 cancels first verification; "
          "second program verifies and refreshes the correction", flush=True)


def main():
    image = (Path(__file__).resolve().parents[1] / "build" / f"{PN}.bin").read_bytes()
    raw = Path(DEFAULT_PROFILE).read_bytes()
    assert sha256(image).hexdigest() == SHA256 and sha256(raw).hexdigest() in PROFILE_SHA256
    assert image[0x2454:0x2458] == bytes((0x10, 0x70, 3, 106))
    check_foreground_permission(image)
    check_measurement_limits(image)
    profile = json.loads(raw)
    check_accepted_ic1(image, profile)
    check_accepted_ic1(image, profile, delay=FSYS // 200)


if __name__ == "__main__":
    main()

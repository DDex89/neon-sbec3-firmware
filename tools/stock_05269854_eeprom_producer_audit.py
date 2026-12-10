"""Trace the stock cam correction reset producer across modeled key cycles."""

from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import re

from stock_05269854_eeprom_boundary_audit import (
    AFTER_PROGRAM, PROGRAM_DISPATCH, VERIFY_SERVICE, BoundaryBench, device, request_sri, until,
)
from stock_05269854_eeprom_fault_audit import OUTPUT_FLAGS, PHASE, schedule_vss, until_sri
from stock_05269854_shutdown_audit import FSYS, MAIN, PN, RESET, SHA256
from stock_05269854_sri_audit import ADDRESS, FLAGS, QUEUE


TALLY, WOT_LATCH, THROTTLE_STATE, ENGINE_RPM = 0x35, 0x17B, 0x31F, 0x306
CAM_EEPROM, CAM_RAM = 0x0F, 0x490
THROTTLE_LOW, THROTTLE_HIGH = 40, 192
CAM_RELATION, CAM_CLEAR_GATE = 0x1B250, 0x1B36C
OUTPUT_TEST_MODE, OUTPUT_TEST_STATE, OUTPUT_TEST_ENABLE = 0x472, 0x473, 0x4BD
STORED_FLEX = 0x344
SCI_STATUS = 0xFFC0C


def check_direct_sites(image):
    sites = [(match.start(), match.group()[1])
             for match in re.finditer(rb"\x29[\x80\xc0]\x04\x8a", image)]
    assert sites == [
        (0x12248, 0xC0), (0x12C3E, 0x80), (0x132A0, 0x80), (0x1340E, 0x80),
        (0x148E0, 0x80), (0x149AA, 0x80), (0x14A56, 0x80), (0x152B0, 0x80),
        (0x153A6, 0x80), (0x153E0, 0x80), (0x153FE, 0xC0), (0x15440, 0xC0),
        (0x18E06, 0x80), (0x1B372, 0x80),
    ]
    print("14 direct EEPROM request-set sites match the exact image", flush=True)


class ProducerBench(BoundaryBench):
    def __init__(self, image, eeprom):
        self.cam_clear_checks = []
        self.sci_ready = False
        super().__init__(image, eeprom)

    def rb(self, address):
        value = super().rb(address)
        return value | 1 if address == SCI_STATUS and self.sci_ready else value

    def step(self, pc):
        if pc == CAM_CLEAR_GATE:
            self.cam_clear_checks.append((self.ram_byte(PHASE), self.ram_byte(FLAGS),
                                          self.ram_word(ADDRESS)))
        super().step(pc)


def preserve_key_cycle(cpu, tally):
    first_checksum = len(cpu.checksums)
    reset_count = len(cpu.marker)
    cpu.adc_in["ThrottleRaw"] = THROTTLE_LOW
    cpu.scenario, cpu.off = "early", True
    cpu.counts.clear()
    cpu.shutdown_started = False
    assert cpu.run(cpu.clk + FSYS // 2, stop_pc=RESET)
    assert cpu.counts["main calls"] == 8 and cpu.counts["qualified"] == 1
    assert cpu.counts["rekey polls"] == 64 and len(cpu.checksums) == first_checksum + 2
    assert cpu.ram_byte(TALLY) & 3 == tally and not cpu.off
    assert cpu.run(cpu.clk + FSYS // 2, stop_pc=MAIN)
    assert len(cpu.marker) == reset_count + 1 and cpu.marker[-1] == 0x4AB5
    assert not cpu.ram_byte(WOT_LATCH) & 4 and cpu.ram_byte(TALLY) & 3 == tally
    cpu.scenario = ""
    cpu.shutdown_started = False


def throttle(cpu, high):
    cpu.adc_in["ThrottleRaw"] = THROTTLE_HIGH if high else THROTTLE_LOW
    assert not cpu.run(cpu.clk + FSYS // 20)
    assert bool(cpu.ram_byte(THROTTLE_STATE) & 0x40) == high
    assert cpu.ram_word(ENGINE_RPM) < 0x0320 and not cpu.div_overflows


def first_two_votes(cpu):
    programs = len(cpu.programs)
    for expected in (1, 3):
        throttle(cpu, True)
        assert cpu.ram_byte(WOT_LATCH) & 4 and cpu.ram_byte(TALLY) & 3 == expected
        assert len(cpu.programs) == programs
        throttle(cpu, False)
        throttle(cpu, True)
        assert cpu.ram_byte(TALLY) & 3 == expected and len(cpu.programs) == programs
        preserve_key_cycle(cpu, expected)


def check_scheduled_sri(cpu):
    # Start near the scheduler boundary and let an accepted VSS edge create the SRI request.
    cpu.adc_in["ThrottleRaw"] = THROTTLE_LOW
    cpu.ram_byte(PHASE, 0x7E)
    schedule_vss(cpu)
    until_sri(cpu)
    until(cpu, MAIN)
    assert cpu.ram_word(ADDRESS) == 6 and cpu.ram_byte(FLAGS) == 0xE0
    assert cpu.ram_byte(TALLY) & 3 == 3 and not cpu.ram_byte(WOT_LATCH) & 4
    throttle(cpu, True)
    assert cpu.cam_clear_checks == [(0x84, 0, 0xFFFF)]
    assert cpu.requests_in_service == [(0x80, 6, 0x0300, 0xC0), (0x84, CAM_EEPROM, 0, 0x80)]
    assert cpu.programs == [(6, b"\x03\x00"), (CAM_EEPROM, b"\x00")]
    assert cpu.ram_byte(TALLY) & 3 == 0
    print("Scheduled SRI verifies before the next eligible cam clear at phase 84", flush=True)


def check_busy_third_vote(cpu):
    cpu.adc_in["ThrottleRaw"] = THROTTLE_HIGH
    until(cpu, CAM_RELATION)
    assert cpu.ram_byte(PHASE) == 4 and cpu.ram_byte(THROTTLE_STATE) & 0x40
    # Insert a stock SRI request at the already reached foreground boundary.
    assert request_sri(cpu) == (6, 0x0300)
    cpu.jump(CAM_RELATION)
    throttle(cpu, True)
    assert cpu.cam_clear_checks == [(4, 0xC0, 6)]
    assert cpu.ram_byte(WOT_LATCH) & 4 and cpu.ram_byte(TALLY) & 3 == 3, (
        cpu.cam_clear_checks, cpu.requests_in_service, cpu.programs, cpu.verify_returns,
        hex(cpu.ram_byte(WOT_LATCH)), hex(cpu.ram_byte(TALLY))
    )
    assert cpu.programs == [(6, b"\x03\x00")] and cpu.verify_returns == [(0x0300, 0)]
    assert cpu.eeprom[CAM_EEPROM] == cpu.ram_byte(CAM_RAM) == 0x70
    throttle(cpu, False)
    throttle(cpu, True)
    assert len(cpu.programs) == 1 and cpu.ram_byte(TALLY) & 3 == 3

    preserve_key_cycle(cpu, 3)
    throttle(cpu, True)
    assert cpu.programs == [(6, b"\x03\x00"), (CAM_EEPROM, b"\x00")]
    assert cpu.ram_byte(TALLY) & 3 == 0
    assert cpu.eeprom[CAM_EEPROM] == cpu.ram_byte(CAM_RAM) == 0


def check_cam_clear(image):
    eeprom = device()
    eeprom[CAM_EEPROM] = 0x70
    cpu = ProducerBench(image, eeprom)
    assert cpu.ram_byte(CAM_RAM) == 0x70
    first_two_votes(cpu)
    assert cpu.marker == [0x4AB6, 0x4AB5, 0x4AB5]
    busy = deepcopy(cpu)
    scheduled = deepcopy(cpu)

    throttle(cpu, True)
    assert cpu.programs == [(CAM_EEPROM, b"\x00")]
    assert cpu.ram_byte(TALLY) & 3 == 0
    assert cpu.verify_returns == [(0x005A, 0)]
    assert cpu.eeprom[CAM_EEPROM] == cpu.ram_byte(CAM_RAM) == 0
    print("Native throttle votes 01 -> 03 -> clear across warm rekeys; third writes 000F=00",
          flush=True)

    restarted = ProducerBench(image, eeprom)
    throttle(restarted, True)
    assert restarted.ram_byte(TALLY) & 3 == 1 and not restarted.programs
    assert restarted.ram_byte(CAM_RAM) == 0x70

    check_scheduled_sri(scheduled)
    check_busy_third_vote(busy)
    print("Selected occupied queue suppresses the third cam-clear vote until a fresh warm key cycle",
          flush=True)


def check_cam_clear_faults(image):
    contents = device()
    contents[CAM_EEPROM] = 0x70
    ready = ProducerBench(image, contents)
    first_two_votes(ready)

    lost = deepcopy(ready)
    lost.discard_program = True
    throttle(lost, True)
    assert lost.programs == [(CAM_EEPROM, b"\x00")]
    assert lost.verify_returns == [(0x705A, 0)] and lost.write_faults == 1
    assert lost.ram_byte(TALLY) & 3 == 0 and lost.ram_byte(WOT_LATCH) & 4
    assert lost.ram_byte(CAM_RAM) == lost.eeprom[CAM_EEPROM] == 0x70
    lost.discard_program = False
    throttle(lost, False)
    throttle(lost, True)
    assert len(lost.programs) == 1 and lost.ram_byte(TALLY) & 3 == 0
    preserve_key_cycle(lost, 0)
    assert lost.ram_byte(CAM_RAM) == 0x70
    first_two_votes(lost)
    throttle(lost, True)
    assert lost.programs == [(CAM_EEPROM, b"\x00")] * 2
    assert lost.verify_returns[-1] == (0x005A, 0) and lost.ram_byte(CAM_RAM) == 0

    for discard in (False, True):
        timeout = deepcopy(ready)
        timeout.discard_program = discard
        timeout.adc_in["ThrottleRaw"] = THROTTLE_HIGH
        until(timeout, AFTER_PROGRAM)
        assert timeout.programs == [(CAM_EEPROM, b"\x00")]
        expected = 0x70 if discard else 0
        assert timeout.eeprom[CAM_EEPROM] == expected
        assert timeout.ram_byte(TALLY) & 3 == 0
        until(timeout, VERIFY_SERVICE)
        timeout.timeout_verify = True
        until(timeout, QUEUE)
        assert timeout.verify_returns == [(0x0008, 1)]
        assert not timeout.write_faults
        assert timeout.ram_byte(CAM_RAM) == 0x70
        assert BoundaryBench(image, timeout.eeprom).ram_byte(CAM_RAM) == expected
        timeout.timeout_verify = False
        until(timeout, MAIN)
        assert timeout.ram_byte(CAM_RAM) == expected and len(timeout.programs) == 1
    print("Discarded cam clear: one write fault, consumed tally and no same-cycle retry; "
          "three fresh warm-key votes complete the clear.")
    print("Cam-clear verify timeout: modeled retained and discarded program outcomes "
          "have different stored bytes; later descriptor refresh sees the actual byte.")


def check_output_admission(image):
    for enabled in (False, True):
        cpu = ProducerBench(image, device())
        assert cpu.ram_byte(STORED_FLEX) == 0x5A and not cpu.ram_byte(OUTPUT_FLAGS) & 4
        # Supply a post-dispatch diagnostic state; leave the EEPROM request and output flag native.
        cpu.ram_byte(OUTPUT_TEST_MODE, 0x18)
        cpu.ram_byte(OUTPUT_TEST_STATE, 0x0F)
        cpu.ram_byte(0x476, 0)
        cpu.ram_byte(OUTPUT_TEST_ENABLE, int(enabled))
        cpu.sci_ready = True
        if not enabled:
            assert not cpu.run(cpu.clk + FSYS // 20)
            assert cpu.ram_byte(PHASE) >= 4
            assert not cpu.ram_byte(OUTPUT_TEST_MODE) and not cpu.ram_byte(OUTPUT_FLAGS) & 4
            assert not cpu.programs and cpu.ram_byte(STORED_FLEX) == 0x5A
        else:
            until(cpu, PROGRAM_DISPATCH)
            assert cpu.ram_byte(OUTPUT_FLAGS) & 4 and cpu.ram_word(ADDRESS) == 0x0C
            until(cpu, AFTER_PROGRAM)
            assert cpu.programs == [(0x0C, b"\x00")]
            until(cpu, PROGRAM_DISPATCH)
            assert cpu.ram_byte(STORED_FLEX) == 0 and cpu.ram_word(ADDRESS) == 0x97
            until(cpu, AFTER_PROGRAM)
            assert cpu.programs == [(0x0C, b"\x00"), (0x97, b"\x4A")]
            assert cpu.requests_in_service == [(1, 0x0C, 0, 0x80), (3, 0x97, 0x4AB5, 0xC0)]
    print("Native output-test admission: disabled state clears mode; enabled ASD path "
          "queues 000C before OutputTestEeprom can queue 0097", flush=True)


def main():
    image = (Path(__file__).resolve().parents[1] / "build" / f"{PN}.bin").read_bytes()
    assert sha256(image).hexdigest() == SHA256
    check_direct_sites(image)
    check_cam_clear(image)
    check_output_admission(image)
    check_cam_clear_faults(image)


if __name__ == "__main__":
    main()

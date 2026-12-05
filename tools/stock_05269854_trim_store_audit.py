"""Replay stock fuel-trim signature repair with a modeled EEPROM."""

from copy import deepcopy
from hashlib import sha256
from pathlib import Path

from stock_05269854_eeprom_boundary_audit import (
    AFTER_PROGRAM, PROGRAM_DISPATCH, READ_BYTE, VERIFY_SERVICE, BoundaryBench, device,
    request_sri, until,
)
from stock_05269854_shutdown_audit import ENTRY, MAIN, PN, SHA256
from stock_05269854_sri_audit import ADDRESS, FLAGS, QUEUE


SIGNATURE = 0x90
SIGNATURE_RAM = 0x4B5
MODE, TRIM, TRIM_FLAGS = 0x47B, 0x347, 0x10F
EXPECTED = bytes((0x19, 0x87, 0x2A, 0xD5))


class TrimBench(BoundaryBench):
    def __init__(self, image, eeprom):
        self.pending_reads = []
        super().__init__(image, eeprom)

    def step(self, pc):
        if pc == READ_BYTE and self.ram_byte(FLAGS) & 0x80:
            frame = self.rw(0xF0000 + self.sp + 2)
            low = self.rw(0xF0000 + self.sp + 4)
            caller = (((frame & 15) << 16) | low) - 2
            self.pending_reads.append((caller, self.d, self.ram_word(ADDRESS), len(self.programs)))
        super().step(pc)


def trim_block(cpu):
    return bytes(cpu.ram_byte(SIGNATURE_RAM + i) for i in range(len(EXPECTED)))


def main_steps(cpu, count):
    for _ in range(count):
        assert (cpu.pk << 16 | cpu.pc) == MAIN
        until(cpu, ENTRY)
        until(cpu, MAIN)


def check_repair(image):
    initial = device()
    initial[SIGNATURE:SIGNATURE + len(EXPECTED)] = bytes((0, 0, 0x2A, 0xD5))
    start = TrimBench(image, initial)
    assert trim_block(start) == bytes((0, 0, 0x2A, 0xD5))
    assert image[0x0323] == 0x0D
    assert start.ram_byte(TRIM) == 0 and not start.ram_byte(TRIM_FLAGS) & 0x10

    for wrong_mode in (True, False):
        blocked = deepcopy(start)
        blocked.ram_byte(MODE, 0x0F if wrong_mode else 0x10)
        if not wrong_mode:
            blocked.ram_byte(SIGNATURE_RAM + 3, 0xD4)
        main_steps(blocked, 4)
        assert not blocked.programs and not blocked.requests_in_service

    occupied = deepcopy(start)
    occupied.ram_byte(MODE, 0x10)
    assert request_sri(occupied) == (6, 0x0300)
    occupied.jump(MAIN)
    main_steps(occupied, 1)
    assert occupied.programs == [(6, b"\x03\x00")]
    assert occupied.ram_word(ADDRESS) == 6 and occupied.ram_byte(FLAGS) & 0xA0 == 0xA0

    repair = deepcopy(start)
    repair.ram_byte(MODE, 0x10)
    until(repair, AFTER_PROGRAM)
    assert repair.programs == [(0x90, b"\x19")] and not repair.verify_returns
    partial_restart = BoundaryBench(image, repair.eeprom)
    assert trim_block(partial_restart) == bytes((0x19, 0, 0x2A, 0xD5))
    assert partial_restart.ram_byte(TRIM) == 0
    partial_restart.ram_byte(MODE, 0x10)
    main_steps(partial_restart, 8)
    assert partial_restart.programs == [(0x91, b"\x87")]
    assert partial_restart.verify_returns == [(0x872A, 0)]
    assert trim_block(partial_restart) == EXPECTED

    until(repair, MAIN)
    main_steps(repair, 8)
    assert repair.programs == [(0x90, b"\x19"), (0x91, b"\x87"), (0x91, b"\x87")]
    assert repair.pending_reads == [(0x12006, 0x99, 0x91, 2)]
    assert repair.verify_returns == [(0x1900, 0), (0x872A, 0)]
    assert trim_block(repair) == EXPECTED
    assert repair.ram_byte(TRIM) == 0x2A and not repair.ram_byte(TRIM_FLAGS) & 0x10
    assert repair.eeprom[SIGNATURE:SIGNATURE + len(EXPECTED)] == EXPECTED
    restored = BoundaryBench(image, repair.eeprom)
    assert trim_block(restored) == EXPECTED
    assert restored.ram_byte(TRIM) == 0 and not restored.ram_byte(TRIM_FLAGS) & 0x10
    main_steps(restored, 4)
    assert not restored.programs
    shifted = deepcopy(start)
    shifted.ram_byte(MODE, 0x10)
    shifted.ram_byte(0x10C, 3)
    main_steps(shifted, 8)
    assert shifted.programs == [(0x90, b"\x19"), (0x91, b"\x87")]
    assert shifted.verify_returns == [(0x1900, 0), (0x872A, 0)]
    assert not shifted.pending_reads and shifted.ram_byte(TRIM) == 0x2A
    assert trim_block(shifted) == EXPECTED
    print("Trim repair: wrong mode and bad complement block writes; active SRI retains the slot.")
    print("Cold restart after the first program retains only $19; reasserted mode repairs $87.")
    print("BatteryTempInputs cancels the first $0091 verification after program; the repair retries.")
    print("Shifted phase verifies both addresses with one program apiece and applies $2A.")
    print("Cold Reset restores the EEPROM descriptor bytes; ROM $0323=$0D skips startup trim apply.")


def check_second_byte_boundaries(image):
    initial = device()
    partial = bytes((0x19, 0, 0x2A, 0xD5))
    initial[SIGNATURE:SIGNATURE + len(EXPECTED)] = partial
    accepted = TrimBench(image, initial)
    accepted.ram_byte(MODE, 0x10)
    accepted.ram_byte(0x10C, 3)
    until(accepted, PROGRAM_DISPATCH)
    assert accepted.ram_word(ADDRESS) == 0x91 and not accepted.programs
    assert trim_block(BoundaryBench(image, accepted.eeprom)) == partial
    lost = deepcopy(accepted)

    until(accepted, AFTER_PROGRAM)
    assert accepted.programs == [(0x91, b"\x87")] and not accepted.verify_returns
    assert trim_block(accepted) == partial
    assert trim_block(BoundaryBench(image, accepted.eeprom)) == EXPECTED
    late = deepcopy(accepted)
    until(accepted, VERIFY_SERVICE)
    until(accepted, QUEUE)
    assert accepted.verify_returns == [(0x872A, 0)] and not accepted.write_faults
    assert trim_block(accepted) == partial
    assert trim_block(BoundaryBench(image, accepted.eeprom)) == EXPECTED
    until(accepted, MAIN)
    assert trim_block(accepted) == EXPECTED

    lost.discard_program = True
    until(lost, AFTER_PROGRAM)
    assert lost.programs == [(0x91, b"\x87")] and lost.eeprom == initial
    until(lost, VERIFY_SERVICE)
    until(lost, QUEUE)
    assert lost.verify_returns == [(0x002A, 0)] and lost.write_faults == 1
    assert trim_block(lost) == partial
    until(lost, MAIN)
    assert trim_block(BoundaryBench(image, lost.eeprom)) == partial
    lost.discard_program = False
    main_steps(lost, 5)
    assert lost.programs == [(0x91, b"\x87")] * 2
    assert lost.verify_returns == [(0x002A, 0), (0x872A, 0)]
    assert lost.eeprom[SIGNATURE:SIGNATURE + len(EXPECTED)] == trim_block(lost) == EXPECTED

    late.timeout_verify = True
    until(late, VERIFY_SERVICE)
    until(late, QUEUE)
    assert late.verify_returns == [(0x0008, 1)] and late.write_faults == 1
    assert trim_block(late) == partial
    assert trim_block(BoundaryBench(image, late.eeprom)) == EXPECTED
    late.timeout_verify = False
    until(late, MAIN)
    assert trim_block(late) == EXPECTED
    main_steps(late, 5)
    assert late.programs == [(0x91, b"\x87")] and late.verify_returns == [(0x0008, 1)]
    assert late.write_faults == 1 and late.ram_byte(TRIM) == 0x2A

    print("Second trim byte: cold snapshots before program, after program and after verify "
          "separate persistent bytes from live RAM refresh.")
    print("Ignored program returns the old byte, reports P1696 and preserves the partial "
          "signature through Reset; re-enabled storage accepts the next native attempt.")
    print("Verify timeout reports P1696 while the new byte survives Reset. When the device "
          "responds again, the queued refresh reloads it without a second program command.")


if __name__ == "__main__":
    image = (Path(__file__).resolve().parents[1] / "build" / f"{PN}.bin").read_bytes()
    assert sha256(image).hexdigest() == SHA256
    check_repair(image)
    check_second_byte_boundaries(image)

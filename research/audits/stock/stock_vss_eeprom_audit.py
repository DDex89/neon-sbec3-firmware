#!/usr/bin/env python3
"""Exercise the stock service-mileage ring and EEPROM handshake on A/B."""

from dataclasses import dataclass
from hashlib import sha256
from itertools import product
import json

from stock_bus_reference_audit import PIT_LAYOUTS
from stock_ccd_receive_audit import accepted_irq
from stock_ic1_knock_audit import equates
from stock_obd_reset_retention_audit import RAM_BASE, ROOT, decode

from cpu16frames import RawFrameCPU


@dataclass(frozen=True)
class Layout:
    mileage_store: int
    write_service: int
    write_queue: int
    qspi_init: int
    qspi_startup: int
    report_fault: int
    write_fault_row: int
    mileage: int
    mileage_flags: int
    address: int
    data: int
    flags: int
    cursor_limit: int
    fault_flags: int
    readback_table: int
    power_down_write: int


LAYOUTS = {
    "04887050": Layout(
        0x121B8, 0x14188, 0x14050, 0x13E42, 0x14110, 0x1BD48, 0x36EF,
        0x001E, 0x030E, 0x0486, 0x0488, 0x048A, 0x66, 0x013A, 0x13F84, 0x13ED4,
    ),
    "05293013AC": Layout(
        0x120DC, 0x1741E, 0x172E6, 0x17064, 0x173A6, 0x1E68C, 0x371A,
        0x0020, 0x0325, 0x04A2, 0x04A4, 0x04A6, 0xA0, 0x016A, 0x171A6, 0x170F6,
    ),
}

# MainLoop service call, reset mode comparison, cold QSPI caller.
RESTART_SITES = {
    "04887050": (0x0D2EA, 0x0CA5C, 0x0CA90),
    "05293013AC": (0x0D42E, 0x0CB5C, 0x0CB90),
}
# Actual foreground caller, then four live-index boundaries in the ring scan.
SRI_IRQ_SITES = {
    "04887050": (0x0D16C, (0x121F0, 0x1220E, 0x1221A, 0x12250)),
    "05293013AC": (0x0D2AC, (0x12114, 0x12132, 0x1213E, 0x12174)),
}
SIBLINGS = {"04887051": "04887050", "05293014AC": "05293013AC"}

SPCR1, SPCR2, SPSR = 0x7C1A, 0x7C1C, 0x7C1F
RX_STATUS, RX_VERIFY, RX_RING = 0x7D02, 0x7D12, 0x7D18
TX_STATUS, TX_ENABLE, TX_WRITE = 0x7D22, 0x7D28, 0x7D2A
TX_VERIFY, TX_RING = 0x7D30, 0x7D36
WRITE_CONTINUE = 0x7D46
STATUS, ENABLE, PROGRAM_BYTE, PROGRAM, VERIFY, REFRESH = (
    0x0101, 0x0404, 0x0605, 0x0705, 0x0908, 0x0F0B
)
WATCHED = range(0x05F2, 0x0600)


@dataclass(frozen=True)
class DeviceReplies:
    """Supplied QSPI completion and status values, independent of the CPU."""

    slow_command: int = 0
    polls: int | None = 3
    status: int = 0
    verify_xor: int = 0


class MileageCpu(RawFrameCPU):
    def __init__(self, image, layout, ring, replies):
        super().__init__(image, ram_size=0x800)
        self.layout = layout
        self.replies = replies
        self.eeprom = bytearray([0xAB] * 0x200)
        self.eeprom[:8] = ring
        self.pending = None
        self.polls = 0
        self.write_enabled = False
        self.transfers = []
        self.programs = []
        self.reports = []
        self.lowest_sp = self.sp

    def step(self, pc):
        if pc == self.layout.report_fault:
            self.reports.append(self.iy)
        super().step(pc)
        self.lowest_sp = min(self.lowest_sp, self.sp)

    def wb(self, addr, value):
        super().wb(addr, value)
        if addr == RAM_BASE + SPCR1 and value & 0x80:
            command = self.ram_word(SPCR2)
            assert command in (ENABLE, PROGRAM_BYTE, PROGRAM, STATUS, VERIFY, REFRESH), hex(command)
            self.pending = command
            self.polls = self.replies.polls if command == self.replies.slow_command else 3
            self.transfers.append(command)

    def rb(self, addr):
        if addr == RAM_BASE + SPSR and self.pending is not None and self.polls is not None:
            self.polls -= 1
            if self.polls == 0:
                self.complete_transfer(self.pending)
                self.pending = None
                self.ram_byte(SPSR, self.ram_byte(SPSR) | 0x80)
                self.ram_byte(SPCR1, self.ram_byte(SPCR1) & 0x7F)
        return super().rb(addr)

    def complete_transfer(self, command):
        if command == ENABLE:
            assert self.ram_word(TX_ENABLE) == 0x0006
            self.write_enabled = True
        elif command in (PROGRAM_BYTE, PROGRAM):
            assert self.write_enabled
            assert bool(self.ram_byte(WRITE_CONTINUE) & 0x80) == (command == PROGRAM)
            tx = self.ram_word(TX_WRITE)
            assert tx >> 8 in (0x02, 0x0A)
            addr = ((tx & 0x0800) >> 3) | (tx & 0xFF)
            word_count = 2 if command == PROGRAM else 1
            data = bytes(self.ram_word(TX_WRITE + 2 + 2 * index) for index in range(word_count))
            assert addr + len(data) <= len(self.eeprom)
            self.programs.append((addr, int.from_bytes(data, "big")))
            self.eeprom[addr:addr + len(data)] = data
            self.write_enabled = False
        elif command == STATUS:
            assert self.ram_word(TX_STATUS) == 0x0500
            self.ram_word(RX_STATUS, self.replies.status)
        elif command == VERIFY:
            tx = self.ram_word(TX_VERIFY)
            assert tx >> 8 in (0x03, 0x0B)
            addr = ((tx & 0x0800) >> 3) | (tx & 0xFF)
            # Supply a second mock byte at the upper boundary. The split
            # and power-down firmware only require its first readback byte.
            value = ((self.eeprom[addr] << 8) | self.eeprom[(addr + 1) & 0x1FF])
            value ^= self.replies.verify_xor
            self.ram_word(RX_VERIFY, value)
        else:
            assert command == REFRESH and self.ram_word(TX_RING) == 0x0300
            for offset in range(0, 8, 2):
                word = int.from_bytes(self.eeprom[offset:offset + 2], "big")
                self.ram_word(RX_RING + offset, word)


def prepare(image, layout, newest, slot, replies=DeviceReplies()):
    words = [0] * 4
    for index in range(4):
        words[(slot - index) % 4] = newest - index
    ring = b"".join(word.to_bytes(2, "big") for word in words)
    cpu = MileageCpu(image, layout, ring, replies)
    cpu.ram_word(layout.mileage, 0x1234)
    cpu.ram_word(layout.address, 0xFFFF)
    cpu.ram_byte(layout.mileage_flags, 0x10)
    for offset in (*WATCHED, layout.mileage - 1, layout.mileage + 2, layout.address - 1,
                   layout.flags + 2):
        cpu.ram_byte(offset, 0xA5)
    checked_call(cpu, layout.qspi_init)
    cpu.ram_byte(layout.flags + 1, 0xFE)
    checked_call(cpu, layout.qspi_startup)
    assert cpu.transfers == [REFRESH] and read_ring(cpu) == ring, cpu.transfers
    cpu.transfers.clear()
    return cpu


def checked_call(cpu, entry, *, max_steps=5000):
    layout = cpu.layout
    watched = {*WATCHED, layout.mileage - 1, layout.mileage + 2, layout.address - 1,
               layout.flags + 2}
    sp = cpu.sp
    cpu.call(entry, max_steps=max_steps)
    assert cpu.sp == sp
    assert not ({RAM_BASE + offset for offset in watched} & cpu.writes)
    assert all(cpu.ram_byte(offset) == 0xA5 for offset in watched)


def read_ring(cpu):
    return b"".join(cpu.ram_word(RX_RING + offset).to_bytes(2, "big") for offset in range(0, 8, 2))


def latch(cpu):
    flags = cpu.layout.mileage_flags
    cpu.ram_byte(flags, cpu.ram_byte(flags) | 0x04)


def request(cpu, addr, value):
    layout = cpu.layout
    latch(cpu)
    checked_call(cpu, layout.mileage_store)
    assert cpu.ram_word(layout.mileage) == value
    assert (cpu.ram_word(layout.address), cpu.ram_word(layout.data)) == (addr, value)
    assert cpu.ram_byte(layout.flags) == 0xC0 and cpu.ram_byte(layout.mileage_flags) == 0x10


def checked_finish(cpu, flags, reports=0, recorded=False):
    layout = cpu.layout
    assert cpu.ram_byte(layout.flags) == flags
    assert cpu.ram_word(layout.address) == 0xFFFF
    assert cpu.ram_byte(layout.flags + 1) == layout.cursor_limit
    assert cpu.reports == [layout.write_fault_row] * reports
    assert bool(cpu.ram_byte(layout.fault_flags) & 2) == recorded
    original_ring = read_ring(cpu)
    checked_call(cpu, layout.write_queue)
    assert cpu.transfers[-1] == REFRESH
    assert cpu.ram_byte(layout.flags) == flags & ~2
    assert cpu.ram_byte(layout.flags + 1) == 0xFE
    assert read_ring(cpu) == bytes(cpu.eeprom[:8]), (original_ring, read_ring(cpu))


def check_acceptance(image, layout):
    count = 0
    for latest in (0x032F, 0xFFFE, 0xFFFF):
        for slot in range(4):
            cpu = prepare(image, layout, latest, slot)
            next_addr, value = (2 * (slot + 1)) % 8, (latest + 1) & 0xFFFF
            request(cpu, next_addr, value)
            old_ring = read_ring(cpu)
            checked_call(cpu, layout.write_queue)
            assert not cpu.transfers
            checked_call(cpu, layout.write_service)
            assert cpu.transfers == [ENABLE, PROGRAM]
            assert cpu.programs == [(next_addr, value)]
            assert cpu.ram_byte(layout.flags) == 0xE0 and read_ring(cpu) == old_ring

            latch(cpu)
            checked_call(cpu, layout.mileage_store)
            checked_call(cpu, layout.write_queue)
            assert cpu.ram_byte(layout.mileage_flags) == 0x14
            assert cpu.transfers == [ENABLE, PROGRAM]
            assert (cpu.ram_word(layout.address), cpu.ram_word(layout.data)) == (next_addr, value)

            checked_call(cpu, layout.write_service)
            assert cpu.transfers == [ENABLE, PROGRAM, STATUS, VERIFY]
            assert read_ring(cpu) == old_ring
            checked_finish(cpu, 0x02)
            assert cpu.ram_word(layout.mileage) == value
            assert cpu.eeprom[:next_addr] == old_ring[:next_addr]
            assert cpu.eeprom[next_addr + 2:8] == old_ring[next_addr + 2:]
            assert cpu.eeprom[8:] == bytes([0xAB] * 0x1F8)

            # Below wrap, a fresh ring advances the slot and value.
            # After a write of zero, the older valid $FFFF remains numerically
            # greatest and the next request repeats the same slot and payload.
            following_addr = next_addr if latest == 0xFFFF else (next_addr + 2) % 8
            following_value = 0 if latest == 0xFFFF else (value + 1) & 0xFFFF
            request(cpu, following_addr, following_value)
            checked_call(cpu, layout.write_service)
            checked_call(cpu, layout.write_service)
            checked_finish(cpu, 0x02)
            assert cpu.programs == [(next_addr, value), (following_addr, following_value)]
            assert cpu.transfers == [ENABLE, PROGRAM, STATUS, VERIFY, REFRESH] * 2
            count += 1
    return count


def run_until(cpu, entry, stop):
    cpu.jump(entry)
    for _ in range(500):
        pc = cpu.pk << 16 | cpu.pc
        if stop(pc):
            return
        cpu.step(pc)
    raise AssertionError(("mileage boundary not reached", hex(entry), hex(pc)))


def persistent_snapshot(cpu, service, stage, address, value):
    if stage == "enable":
        run_until(cpu, service, lambda pc: cpu.pending == ENABLE)
    elif stage in ("program", "high-byte", "low-byte"):
        run_until(cpu, service, lambda pc: cpu.pending == PROGRAM)
    elif stage in ("program-complete", "verified", "refreshed"):
        checked_call(cpu, cpu.layout.write_service)
        assert cpu.transfers == [ENABLE, PROGRAM]
        assert cpu.programs == [(address, value)]
        if stage != "program-complete":
            checked_call(cpu, cpu.layout.write_service)
            assert cpu.transfers[-2:] == [STATUS, VERIFY]
            assert cpu.ram_byte(cpu.layout.flags) == 2
        if stage == "refreshed":
            checked_finish(cpu, 2)
    snapshot = bytearray(cpu.eeprom)
    # Byte cuts are supplied device outcomes. The QSPI model completes a
    # command as a unit and does not model EEPROM programming physics.
    if stage == "high-byte":
        snapshot[address] = value >> 8
    elif stage == "low-byte":
        snapshot[address + 1] = value & 0xFF
    return bytes(snapshot)


def check_restart(image, layout, sites):
    service, mode, cold = sites
    assert decode(image, service).target() == layout.write_service
    assert decode(image, service + 4).target() == layout.write_queue
    assert decode(image, cold).target() == layout.qspi_startup
    assert decode(image, cold + 4).mn == "LDD" and image[cold + 6:cold + 8] == b"\x7D\x18"
    assert decode(image, cold + 8).mn == "STD" and image[cold + 9] == layout.mileage
    assert decode(image, mode).mn == "CPY" and image[mode + 2:mode + 4] == b"\x4A\xB5"
    warm = decode(image, mode + 4)
    assert warm.mn == "LBEQ" and warm.target() > cold + 10

    stages = ("requested", "enable", "program", "high-byte", "low-byte",
              "program-complete", "verified", "refreshed")
    cases, startup_differs = 0, 0
    for newest, slot, stage in product((0x02FF, 0xFFFF), range(4), stages):
        cpu = prepare(image, layout, newest, slot)
        address, value = 2 * ((slot + 1) % 4), (newest + 1) & 0xFFFF
        request(cpu, address, value)
        before = bytes(cpu.eeprom)
        snapshot = persistent_snapshot(cpu, service, stage, address, value)
        assert snapshot[:address] == before[:address]
        assert snapshot[address + 2:] == before[address + 2:]
        old_high, old_low = before[address:address + 2]
        fully_programmed = stage in ("program-complete", "verified", "refreshed")
        high = value >> 8 if fully_programmed or stage == "high-byte" else old_high
        low = value & 0xFF if fully_programmed or stage == "low-byte" else old_low
        assert snapshot[address:address + 2] == bytes((high, low))

        # Start with fresh volatile state. Run the actual cold-reset JSR
        # and the following load/store that publishes the boot value.
        reboot = MileageCpu(image, layout, snapshot[:8], DeviceReplies())
        reboot.ram_word(layout.mileage, 0x1234)
        run_until(reboot, cold, lambda pc: pc == cold + 10)
        boot_value = int.from_bytes(snapshot[:2], "big")
        assert reboot.ram_word(layout.mileage) == boot_value
        assert reboot.transfers == [REFRESH] and read_ring(reboot) == snapshot[:8]
        assert reboot.sp == 0x87FE

        # The next foreground request applies the stock predecessor rule.
        advance = fully_programmed and newest != 0xFFFF
        following = (value + 1) & 0xFFFF if advance else value
        latch(reboot)
        reboot.call(layout.mileage_store, max_steps=500)
        assert reboot.ram_word(layout.mileage) == following
        assert reboot.ram_word(layout.data) == following
        assert reboot.ram_word(layout.address) == ((address + 2) % 8 if advance else address)
        assert reboot.transfers == [REFRESH] and bytes(reboot.eeprom) == snapshot
        assert not reboot.reports and reboot.sp == 0x87FE
        assert not any(RAM_BASE + offset in reboot.writes for offset in WATCHED)
        startup_differs += boot_value != (value if advance else newest)

        # The matching-marker reset branch bypasses the cold copy.
        mileage = cpu.ram_word(layout.mileage)
        retained = MileageCpu(image, layout, snapshot[:8], DeviceReplies())
        retained.ram_word(layout.mileage, mileage)
        retained.iy = 0x4AB5
        run_until(retained, mode, lambda pc: pc == warm.target())
        assert retained.ram_word(layout.mileage) == mileage and not retained.transfers
        cases += 1
    return cases, startup_differs


def check_pit_while_selecting(image, layout, family):
    caller, sites = SRI_IRQ_SITES[family]
    irq, countdown, heater = PIT_LAYOUTS[family]
    offsets = equates(family)
    scratch = offsets["Scratch0"]
    assert (scratch, offsets["Scratch1"]) == (0x01F0, 0x01F1)
    assert int.from_bytes(image[0x70:0x72], "big") == irq
    call = decode(image, caller)
    assert call.mn == "JSR" and call.size == 4 and call.target() == layout.mileage_store
    for cut, mnemonic in zip(sites, ("LDD", "CPX", "CPY", "LDAB")):
        assert decode(image, cut).mn == mnemonic
    watch = {RAM_BASE + offset for offset in (
        *WATCHED, scratch, scratch + 1, layout.mileage, layout.mileage + 1,
        *range(layout.address, layout.flags + 1), *range(RX_RING, RX_RING + 8),
    )}
    scenarios = ((0, 2, 1), (0, 2, 0), (0, 1, 0), (1, 1, 0), (2, 1, 0), (3, 1, 0))
    count = 0
    lowest = 0x87FE
    for newest, slot, cut, (tick, tx_countdown, heater_sample) in product(
        (0x02FF, 0xFFFF), range(4), sites, scenarios,
    ):
        cpu = prepare(image, layout, newest, slot)
        latch(cpu)
        cpu.set_ccr(0xA820)
        for offset, value in (
            (offsets["PitTickCounter"], tick), (countdown, tx_countdown), (heater, heater_sample),
            (offsets["ADCSTAT"], 0x80), (offsets["BatteryVolts2"], 0x9F),
            (offsets["CcdBusFlags"], 0x80),
        ):
            cpu.ram_byte(offset, value)
        before = read_ring(cpu)
        run_until(cpu, caller, lambda pc: pc == cut)
        pair = cpu.ram_word(scratch)
        live_start = (cpu.sk << 16) | (cpu.sp + 2)
        live = bytes(cpu.mem[live_start:0xF8800])
        writes = cpu.writes.copy()
        cpu.writes.clear()
        lowest = min(lowest, accepted_irq(cpu, irq, 3))
        assert cpu.mem[live_start:0xF8800] == live
        assert cpu.ram_word(scratch) == pair and watch.isdisjoint(cpu.writes)
        assert read_ring(cpu) == before and not cpu.transfers
        cpu.writes.update(writes)
        assert cpu.ram_byte(countdown) == (tx_countdown if heater_sample else
                                          24 if tx_countdown == 1 else tx_countdown - 1)
        run_until(cpu, cut, lambda pc: pc == caller + call.size)
        expected = (newest + 1) & 0xFFFF
        assert cpu.ram_word(layout.address) == (2 * (slot + 1)) % 8
        assert cpu.ram_word(layout.data) == cpu.ram_word(layout.mileage) == expected
        assert cpu.ram_byte(layout.flags) == 0xC0 and not cpu.reports
        assert cpu.sp == 0x87FE
        count += 1
    return count, lowest


def check_invalid_ring(image, layout):
    fault = layout.write_fault_row - 10
    row = image[fault:fault + 10]
    assert row[:2] == b"\x30\x01" and row[6:8] == b"\x16\x97"
    invalid = [(0xFFFF,) * 4, (0,) * 4, (0x200, 0x202, 0x204, 0x206)]
    zero_successor = (0, 0x2222, 0x3333, 0xFFFF)
    valid_pair = (0x0100, 0x0101, 0x0300, 0x0400)
    invalid.extend(zero_successor[slot:] + zero_successor[:slot] for slot in range(4))
    valid = [valid_pair[slot:] + valid_pair[:slot] for slot in range(4)]
    for words in (*invalid, *valid):
        ring = b"".join(word.to_bytes(2, "big") for word in words)
        cpu = MileageCpu(image, layout, ring, DeviceReplies())
        cpu.ram_word(layout.address, 0xFFFF)
        cpu.ram_word(layout.mileage, 0x1234)
        cpu.ram_byte(layout.mileage_flags, 0x10)
        cpu.call(layout.qspi_init)
        cpu.call(layout.qspi_startup)
        assert read_ring(cpu) == ring and cpu.transfers == [REFRESH]
        found = words in valid
        expected_addr = 2 * ((words.index(0x0101) + 1) % 4) if found else 0xFFFF
        for attempt in (1, 2):
            latch(cpu)
            cpu.call(layout.mileage_store, max_steps=500)
            assert cpu.ram_word(layout.mileage) == cpu.ram_word(layout.data) == (0x0102 if found else 0)
            assert cpu.ram_word(layout.address) == expected_addr
            assert cpu.ram_byte(layout.flags) == (0xC0 if found else 0)
            assert cpu.ram_byte(layout.mileage_flags) == (0x14 if found and attempt == 2 else 0x10)
            assert bool(cpu.ram_byte(layout.fault_flags) & 1) == (not found)
            assert cpu.reports == ([] if found else [fault])
            assert cpu.transfers == [REFRESH] and not cpu.programs
            assert cpu.sp == 0x87FE
    return len(invalid), len(valid)


def check_failures(image, layout):
    cases = (
        (DeviceReplies(slow_command=ENABLE, polls=None), (ENABLE,), 0x42, False),
        (DeviceReplies(slow_command=PROGRAM, polls=None), (ENABLE, PROGRAM), 0x42, False),
        (DeviceReplies(slow_command=VERIFY, polls=None), (ENABLE, PROGRAM, STATUS, VERIFY), 0x42, True),
        (DeviceReplies(status=1), (ENABLE, PROGRAM, STATUS), 0x42, True),
        (DeviceReplies(verify_xor=0x0100), (ENABLE, PROGRAM, STATUS, VERIFY), 0x42, True),
        (DeviceReplies(verify_xor=0x0001), (ENABLE, PROGRAM, STATUS, VERIFY), 0x02, True),
    )
    for replies, transfers, flags, programmed in cases:
        cpu = prepare(image, layout, 0x032F, 1, replies)
        request(cpu, 4, 0x0330)
        checked_call(cpu, layout.write_service)
        checked_call(cpu, layout.write_service)
        assert tuple(cpu.transfers) == transfers
        assert cpu.programs == ([(4, 0x0330)] if programmed else [])
        checked_finish(cpu, flags, reports=1)
        assert cpu.ram_word(layout.mileage) == 0x0330
        checked_call(cpu, layout.write_service)
        assert tuple(cpu.transfers) == transfers + (REFRESH,)
    return len(cases)


def check_poll_deadline(image, layout):
    commands = (ENABLE, PROGRAM, VERIFY)
    for command in commands:
        cpu = prepare(image, layout, 0x0390, 3, DeviceReplies(slow_command=command, polls=255))
        request(cpu, 0, 0x0391)
        checked_call(cpu, layout.write_service)
        checked_call(cpu, layout.write_service)
        assert cpu.transfers == [ENABLE, PROGRAM, STATUS, VERIFY]
        assert cpu.programs == [(0, 0x0391)]
        checked_finish(cpu, 0x02)
    return len(commands)


def check_repeated_failures(image, layout):
    row = image[layout.write_fault_row:layout.write_fault_row + 10]
    assert row[0:2] == bytes((0x31, 0x09)) and row[6:8] == bytes((0x16, 0x96))
    cpu = prepare(image, layout, 0x032F, 1, DeviceReplies(slow_command=ENABLE, polls=None))
    threshold = row[1]
    for attempt in range(1, threshold + 2):
        request(cpu, 4, 0x0330)
        checked_call(cpu, layout.write_service)
        checked_finish(cpu, 0x42, reports=min(threshold, attempt), recorded=attempt >= threshold)
    assert not cpu.programs
    assert cpu.transfers == [ENABLE, REFRESH] * (threshold + 1)
    return threshold + 1


def seed_non_ring(cpu, addr, value):
    layout = cpu.layout
    cpu.ram_word(layout.address, addr)
    cpu.ram_word(layout.data, value)
    cpu.ram_byte(layout.flags, 0xC0)


def check_address_boundary(image, layout):
    cases = [(address, 0) for address in range(0x1FC, 0x201)]
    cases.extend(((0x1FF, 0x0100), (0x1FF, 0x0001)))
    for address, verify_xor in cases:
        case = (address, verify_xor)
        cpu = prepare(image, layout, 0x032F, 1, DeviceReplies(verify_xor=verify_xor))
        before = bytes(cpu.eeprom)
        value = 0x7BD4
        seed_non_ring(cpu, address, value)
        checked_call(cpu, layout.write_service)

        if address == 0x200:
            assert cpu.transfers == [ENABLE] and not cpu.programs, case
            assert cpu.ram_byte(layout.flags) == 0x40, case
            assert cpu.ram_word(layout.address) == 0xFFFF, case
            assert cpu.ram_byte(layout.flags + 1) == 0xFE and not cpu.reports, case
            assert bytes(cpu.eeprom) == before, case
            checked_call(cpu, layout.write_service)
            assert cpu.transfers == [ENABLE], case
            continue

        split = address & 3 == 3
        command, programmed = (PROGRAM_BYTE, b"\x7B") if split else (PROGRAM, b"\x7B\xD4")
        assert cpu.transfers == [ENABLE, command], case
        assert cpu.programs == [(address, int.from_bytes(programmed, "big"))], case
        assert cpu.ram_byte(layout.flags) == (0xB0 if split else 0xE0), case
        assert bytes(cpu.eeprom) == before[:address] + programmed + before[address + len(programmed):], case
        checked_call(cpu, layout.write_service)
        assert cpu.transfers == [ENABLE, command, STATUS, VERIFY], case

        if split:
            assert cpu.ram_byte(layout.flags) == 0x12 and cpu.ram_word(layout.address) == 0xFFFF, case
            assert cpu.ram_byte(layout.flags + 1) == layout.cursor_limit, case
            assert cpu.reports == ([layout.write_fault_row] if verify_xor & 0xFF00 else []), case
            checked_call(cpu, layout.write_service)
            assert cpu.transfers == [ENABLE, command, STATUS, VERIFY], case
            assert cpu.ram_byte(layout.flags) == 0x12 and cpu.ram_word(layout.address) == 0xFFFF, case
            checked_finish(cpu, 0x12, reports=int(bool(verify_xor & 0xFF00)))
            assert cpu.transfers == [ENABLE, command, STATUS, VERIFY, REFRESH], case
            assert cpu.ram_byte(layout.flags) == 0x10, case
        else:
            checked_finish(cpu, 0x02)
        assert cpu.ram_word(layout.mileage) == 0x1234, case
    return len(cases)


def readback_entry(image, layout, addr):
    table = layout.readback_table
    for cursor in range(0, layout.cursor_limit, 2):
        if int.from_bytes(image[table + cursor:table + cursor + 2], "big") == addr:
            destination = table + layout.cursor_limit + cursor
            return cursor, int.from_bytes(image[destination:destination + 2], "big")
    raise AssertionError(addr)


def check_table_readback(image, layout):
    first_cursor, first_destination = readback_entry(image, layout, 0x1E0)
    second_cursor, second_destination = readback_entry(image, layout, 0x1E1)
    assert second_cursor == first_cursor + 2 and second_destination == first_destination + 1

    settings = (DeviceReplies(), DeviceReplies(status=1), DeviceReplies(slow_command=VERIFY, polls=None))
    for replies in settings:
        cpu = prepare(image, layout, 0x032F, 1)
        cpu.ram_word(first_destination, 0x3A6C)
        seed_non_ring(cpu, 0x1E0, 0x7BD4)
        checked_call(cpu, layout.write_service)
        checked_call(cpu, layout.write_service)
        assert cpu.ram_byte(layout.flags) == 2 and cpu.ram_byte(layout.flags + 1) == (first_cursor - 2) & 0xFF
        assert cpu.ram_word(layout.address) == 0xFFFF and cpu.ram_word(first_destination) == 0x3A6C
        assert not cpu.reports

        cpu.replies = replies
        checked_call(cpu, layout.write_queue)
        assert cpu.ram_byte(layout.flags) == 0 and cpu.ram_byte(layout.flags + 1) == first_cursor
        if replies == DeviceReplies():
            assert cpu.transfers[-2:] == [STATUS, VERIFY]
            assert cpu.ram_word(first_destination) == 0x7B6C
            checked_call(cpu, layout.write_queue)
            assert cpu.ram_byte(layout.flags + 1) == second_cursor
            assert cpu.ram_word(first_destination) == 0x7BD4
        else:
            assert cpu.ram_word(first_destination) == 0x3A6C
            assert cpu.transfers == [ENABLE, PROGRAM, STATUS, VERIFY, STATUS] + (
                [] if replies.status else [VERIFY]
            )
        assert cpu.ram_word(layout.mileage) == 0x1234
    return len(settings)


def check_all_readback_rows(image, layout):
    table = layout.readback_table
    limit = layout.cursor_limit
    entries = (
        (cursor, int.from_bytes(image[table + cursor:table + cursor + 2], "big"),
         int.from_bytes(image[table + limit + cursor:table + limit + cursor + 2], "big"))
        for cursor in range(0, limit, 2)
    )
    replies = (DeviceReplies(), DeviceReplies(status=1),
               DeviceReplies(slow_command=VERIFY, polls=None))
    control = {RAM_BASE + layout.flags, RAM_BASE + layout.flags + 1}
    count = 0
    upper_page = set()
    for cursor, address, destination in entries:
        assert 8 <= address < 0x200 and 0 <= destination < 0x800
        assert destination not in WATCHED and RAM_BASE + destination not in control
        if destination >= 0x700:
            upper_page.add(RAM_BASE + destination)
        cpu = prepare(image, layout, 0x032F, 1)
        expected = (address ^ 0x6F) & 0xFF
        untouched = expected ^ 0xFF
        cpu.eeprom[address] = expected
        original = bytes(cpu.eeprom)
        for response in replies:
            cpu.replies = response
            cpu.ram_byte(destination, untouched)
            cpu.ram_byte(layout.flags, 2)
            cpu.ram_byte(layout.flags + 1, (cursor - 2) & 0xFF)
            cpu.transfers.clear()
            cpu.lowest_sp = cpu.sp
            cpu.call(layout.write_queue, max_steps=5000)
            assert cpu.ram_byte(layout.flags + 1) == cursor and cpu.ram_byte(layout.flags) == 0
            success = response == replies[0]
            allowed = control | ({RAM_BASE + destination} if success else set())
            stack_floor = (cpu.sk << 16) | (cpu.lowest_sp + 1)
            assert max(allowed) < stack_floor
            ram = {location for location in cpu.writes if RAM_BASE <= location < stack_floor}
            assert ram == allowed, (hex(address), hex(destination), response, ram ^ allowed)
            assert cpu.ram_byte(destination) == (expected if success else untouched)
            assert cpu.transfers == ([STATUS] if response.status else [STATUS, VERIFY])
            assert bytes(cpu.eeprom) == original and not cpu.programs and not cpu.reports
            assert cpu.sp == 0x87FE
            count += 1
    return count, sorted(upper_page)


def check_power_down_write(image, layout):
    cases = (
        (0x00C, DeviceReplies(), True, True),
        (0x1FF, DeviceReplies(verify_xor=1), True, True),
        (0x200, DeviceReplies(), False, False),
        (0x00C, DeviceReplies(slow_command=ENABLE, polls=None), False, False),
        (0x00C, DeviceReplies(slow_command=PROGRAM_BYTE, polls=None), False, False),
        (0x00C, DeviceReplies(slow_command=VERIFY, polls=None), True, False),
        (0x00C, DeviceReplies(verify_xor=0x0100), True, False),
    )
    for address, replies, programmed, verified in cases:
        cpu = prepare(image, layout, 0x032F, 1, replies)
        before = bytes(cpu.eeprom)
        seed_non_ring(cpu, address, 0x7BD4)
        checked_call(cpu, layout.power_down_write, max_steps=30000)
        assert cpu.ram_byte(layout.flags) == 0 and cpu.ram_word(layout.address) == 0xFFFF
        assert bool(cpu.c) != verified and not cpu.reports
        assert cpu.programs == ([(address, 0x7B)] if programmed else [])
        assert bytes(cpu.eeprom) == (before[:address] + b"\x7B" + before[address + 1:] if programmed else before)
        if programmed:
            assert cpu.transfers == [ENABLE, PROGRAM_BYTE, VERIFY]
        else:
            assert cpu.transfers == ([ENABLE, PROGRAM_BYTE] if replies.slow_command == PROGRAM_BYTE else [ENABLE])
    return len(cases)


def main():
    spec = json.loads((ROOT / "tools" / "variants.json").read_text(encoding="utf-8"))
    for pn, layout in LAYOUTS.items():
        image = (ROOT / "roms" / f"{pn}.bin").read_bytes()
        assert sha256(image).hexdigest() == spec[pn]["sha256"], pn
        valid = check_acceptance(image, layout)
        failure = check_failures(image, layout)
        deadline = check_poll_deadline(image, layout)
        repeated = check_repeated_failures(image, layout)
        print(f"{pn}: {valid} accepted two-write mileage sequences, "
              f"{failure} EEPROM failure sequences, {deadline} final-poll completions, "
              f"{repeated} consecutive failed requests for the P1696 threshold")
        boundary = check_address_boundary(image, layout)
        readback = check_table_readback(image, layout)
        shutdown = check_power_down_write(image, layout)
        print(f"{pn}: {boundary} high-address cases, {readback} table readback cases, "
              f"{shutdown} controlled-shutdown cases")
    for pn, family in ({pn: pn for pn in LAYOUTS} | SIBLINGS).items():
        image = (ROOT / "roms" / f"{pn}.bin").read_bytes()
        variant = spec.get(pn)
        if variant is None:
            stats = ROOT / "annotations" / "ports" / pn / "stats.json"
            variant = json.loads(stats.read_text(encoding="utf-8"))
        assert len(image) == 0x20000 and sha256(image).hexdigest() == variant["sha256"], pn
        cases, differs = check_restart(image, LAYOUTS[family], RESTART_SITES[family])
        pit, lowest = check_pit_while_selecting(image, LAYOUTS[family], family)
        rows, upper_page = check_all_readback_rows(image, LAYOUTS[family])
        invalid, recovered = check_invalid_ring(image, LAYOUTS[family])
        print(f"{pn}: {cases} cold/warm SRI boundary pairs; "
              f"{differs} cold slot-zero values differ from the newest eligible ring word")
        print(f"{pn}: {pit} nominal PIT/SRI interleavings preserved the live index pair; "
              f"lowest SP ${lowest:04X}")
        print(f"{pn}: {rows} complete EEPROM cursor/readback cases passed")
        print(f"{pn}: P1697 confirmed on {invalid} unusable rings and absent on {recovered} valid-pair controls")
        if upper_page:
            print(f"{pn}: {len(upper_page)} stock upper-page destinations: "
                  + ", ".join(f"${address:05X}" for address in upper_page))


if __name__ == "__main__":
    main()

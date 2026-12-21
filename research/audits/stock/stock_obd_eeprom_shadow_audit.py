#!/usr/bin/env python3
"""Run the stock monitor EEPROM shadow path against supplied QSPI replies."""

from dataclasses import dataclass
from itertools import product

from stock_obd_reset_retention_audit import Probe, RAM_BASE, boot, decode, ram, stock_images


MON_FLAGS = 0x0642
MILEAGE = 0x000D
MILEAGE_LIMIT = 0x05FA
MISFIRE_REC_FLAGS = 0x0638
MIL_REQUEST_FLAGS = 0x064B
FAULT_MEM07 = 0x0129
FAULT_SET07 = 0x0507
FAULT_PENDING1 = 0x0520
FAULT_PENDING_COUNT1 = 0x0522
MON_FLAGS_KEEPERS = (0x0649, 0x064A, MON_FLAGS)
SCRATCH = 0x00F0
WORKING = (0x0644, 0x0645, 0x0646, 0x0647, 0x0648, 0x0635)
SHADOW = (0x064C, 0x064D, 0x064E, 0x064F, 0x0650, 0x0634)
ADDRESSES = (0xCC, 0xCD, 0xCE, 0xCF, 0xD0, 0x80)
SHADOW_SEED = (0x31, 0x42, 0xD5, 0xA6, 0x75, 0x96)
READ_STATUS = 0xFFD03
READ_DATA = 0xFFD04
TX_COMMAND = 0xFFD22
TX_DATA = 0xFFD24
QSPI_CONTROL = 0xFFC1C


@dataclass(frozen=True)
class ShadowLayout:
    enable: int
    reset: int
    store: int
    service: int
    flags: int
    last_reset_mask: int

    @property
    def queue(self):
        return self.service - 0x212

    @property
    def address(self):
        return self.flags - 4

    @property
    def data(self):
        return self.flags - 2


LAYOUTS = {
    "05293190AC": ShadowLayout(0x3353E, 0x3359E, 0x335EC, 0x387FE, 0x094A, 0x7F),
    "05269833AH": ShadowLayout(0x3353E, 0x3359E, 0x335EC, 0x387E4, 0x094A, 0x3F),
    "05269833AI": ShadowLayout(0x3353E, 0x3359E, 0x335EC, 0x387F2, 0x094A, 0x3F),
    "05269834AJ": ShadowLayout(0x3353E, 0x3359E, 0x335EC, 0x387F2, 0x094A, 0x3F),
    "05032017AA": ShadowLayout(0x334E0, 0x33540, 0x3358E, 0x387FE, 0x094C, 0x3F),
}


class ShadowProbe(Probe):
    def __init__(self, image, layout):
        super().__init__(image, layout)
        self.supplied_bytes = {}

    def rb(self, address):
        value = super().rb(address)
        if address in (READ_DATA, READ_DATA + 1) and self.mem[TX_COMMAND] & 7 == 3:
            eeprom_address = ((self.mem[TX_COMMAND] & 8) << 5) | self.mem[TX_COMMAND + 1]
            return self.supplied_bytes.get(eeprom_address + address - READ_DATA, 0)
        return value


def call(cpu, entry):
    cpu.call(entry, max_steps=8000)
    assert cpu.sp == 0x8FFE and cpu.reg20("Z") == RAM_BASE


def values(cpu, offsets):
    return tuple(cpu.ram_byte(offset) for offset in offsets)


def seed(cpu, offsets, data):
    for offset, value in zip(offsets, data, strict=True):
        cpu.ram_byte(offset, value)


def low_ram_writes(cpu):
    return {address - RAM_BASE for address in cpu.writes if RAM_BASE <= address < RAM_BASE + 0xFE0}


def check_layout(image, layout, cfg):
    first = 0x30000 | int.from_bytes(image[layout.eeprom_init + 12:layout.eeprom_init + 14], "big")
    stop = 0x30000 | int.from_bytes(image[layout.eeprom_init + 30:layout.eeprom_init + 32], "big")
    assert first < stop < 0x40000 and (stop - first) % 4 == 0
    words = [int.from_bytes(image[offset:offset + 2], "big") for offset in range(first, stop, 2)]
    table = dict(zip(words[::2], words[1::2], strict=True))
    assert tuple(table[address] for address in ADDRESSES) == SHADOW
    assert {layout.prior + n for n in range(3)}.isdisjoint(table.values())
    assert {0x0658, 0x0659, 0x065A}.isdisjoint(table.values())

    calls = []
    for target in (cfg.enable - 0x30, cfg.service, cfg.queue):
        sites = image.find(bytes((0xFA,)) + target.to_bytes(3, "big"), layout.main, layout.main + 0x500)
        assert sites >= layout.main and decode(image, sites).target() == target
        calls.append(sites)
    assert calls[0] < calls[1] and calls[2] == calls[1] + 4
    return words[::2]


def check_reset(image, layout, cfg):
    for value in range(256):
        cpu = ShadowProbe(image, layout)
        shadow = (0x31, 0x42, value, value, 0x75, 0x96)
        seed(cpu, SHADOW, shadow)
        seed(cpu, WORKING, (0x25,) * len(WORKING))
        cpu.ram_word(0x063C, 0x56AB)
        cpu.ram_byte(MON_FLAGS, 0xA5)
        call(cpu, cfg.reset)
        assert values(cpu, WORKING) == (0x31, 0x42, value & 0x7F, value & cfg.last_reset_mask, 0, 0x96)
        assert values(cpu, SHADOW) == shadow and cpu.ram_word(0x063C) == 0x56AB
        assert cpu.ram_byte(MON_FLAGS) == 0xB5 and cpu.ram_word(0x0636) == 0x56AB
        assert low_ram_writes(cpu) == {MON_FLAGS, 0x0636, 0x0637, *WORKING}
    return 256


def check_enable(image, layout, cfg):
    blocked_in = (
        (FAULT_MEM07, 0x01), (FAULT_MEM07, 0x02), (0x0127, 0x08), (SHADOW[2], 0x40),
        (MILEAGE, 1), (MILEAGE + 1, 0x26), (MILEAGE + 1, 0x27),
    )
    for (blocked, value), keeper in product(blocked_in, (None, *MON_FLAGS_KEEPERS)):
        cpu = ShadowProbe(image, layout)
        cpu.ram_word(MILEAGE, 0x0025)
        cpu.ram_byte(MILEAGE_LIMIT, 0x26)
        cpu.ram_byte(MON_FLAGS, 0x95)
        cpu.ram_byte(MISFIRE_REC_FLAGS, 0xA5)
        cpu.ram_byte(MIL_REQUEST_FLAGS, 0xAF)
        cpu.ram_byte(blocked, value)
        if keeper is not None:
            cpu.ram_byte(keeper, 0xB5 if keeper == MON_FLAGS else 1)
        call(cpu, cfg.enable)
        expected_flags = 0x40 if keeper is None else 0x35 if keeper == MON_FLAGS else 0x15
        assert cpu.ram_byte(MON_FLAGS) == expected_flags
        assert cpu.ram_byte(MISFIRE_REC_FLAGS) == (0 if keeper is None else 0xA5)
        assert cpu.ram_byte(MIL_REQUEST_FLAGS) == (0xAC if keeper is None else 0xAF)
        assert low_ram_writes(cpu) == (
            {MON_FLAGS, MISFIRE_REC_FLAGS, MIL_REQUEST_FLAGS} if keeper is None else {MON_FLAGS}
        )
    for valid in (False, True):
        cpu = ShadowProbe(image, layout)
        cpu.ram_word(MILEAGE, 0x0025)
        cpu.ram_byte(MILEAGE_LIMIT, 0x26)
        cpu.ram_byte(MON_FLAGS, 0x95 if valid else 0x45)
        seed(cpu, SHADOW, (0x31, 0x42, 0x95, 0xE6, 0x75, 0x96))
        call(cpu, cfg.enable)
        assert cpu.ram_byte(MON_FLAGS) == 0x95
        expected = (0x31, 0x42, 0x15, 0xE6 & cfg.last_reset_mask, 0, 0x96)
        assert values(cpu, WORKING) == ((0,) * 6 if valid else expected)
        assert low_ram_writes(cpu) == (set() if valid else {MON_FLAGS, 0x0636, 0x0637, *WORKING})
    return len(blocked_in) * 4 + 2


def verify_store(cpu, cfg, ready, busy, shadow, working):
    seed(cpu, SHADOW, shadow)
    seed(cpu, WORKING, working)
    cpu.ram_byte(MON_FLAGS, 0xB5 if ready else 0xA5)
    cpu.ram_word(cfg.address, 0x01AE)
    cpu.ram_byte(cfg.data, 0x8D)
    cpu.ram_byte(cfg.flags, 0x80 if busy else 0)
    cpu.ram_byte(SCRATCH, 0xED)
    masks = (0xFF, 0xFF, 0xBF, 0xFF, 0xFF, 0xFF)
    mismatch = next(
        (i for i, (old, new, mask) in enumerate(zip(shadow, working, masks, strict=True))
         if old & mask != new & mask), None
    ) if ready else None
    merge = mismatch == 2
    queued = mismatch is not None and not busy
    if merge:
        working = (*working[:2], (working[2] & 0xBF) | (shadow[2] & 0x40), *working[3:])
    call(cpu, cfg.store)
    assert cpu.ram_byte(MON_FLAGS) == (0x85 | (int(ready) << 4) | (int(mismatch is not None) << 5))
    assert values(cpu, SHADOW) == shadow and values(cpu, WORKING) == working
    assert cpu.ram_byte(SCRATCH) == (shadow[2] & 0x40 if merge else 0xED)
    assert cpu.ram_word(cfg.address) == (ADDRESSES[mismatch] if queued else 0x01AE)
    assert cpu.ram_byte(cfg.data) == (working[mismatch] if queued else 0x8D)
    assert cpu.ram_byte(cfg.flags) == (0x80 if busy or queued else 0)
    expected = {MON_FLAGS}
    if queued:
        expected.update((cfg.address, cfg.address + 1, cfg.data, cfg.flags))
    if merge:
        expected.update((SCRATCH, WORKING[2]))
    assert low_ram_writes(cpu) == expected


def check_store(image, layout, cfg):
    cpu = ShadowProbe(image, layout)
    for changed, ready, busy in product(range(64), (False, True), (False, True)):
        working = tuple(value ^ ((changed >> index) & 1) for index, value in enumerate(SHADOW_SEED))
        verify_store(cpu, cfg, ready, busy, SHADOW_SEED, working)
    for value, keep6, busy in product(range(256), (0, 0x40), (False, True)):
        shadow = (*SHADOW_SEED[:2], (SHADOW_SEED[2] & 0xBF) | keep6, *SHADOW_SEED[3:])
        working = (*shadow[:2], value, *shadow[3:])
        verify_store(cpu, cfg, True, busy, shadow, working)
    return 64 * 4 + 256 * 4


def check_round_trip(image, layout, cfg, address_table):
    cpu = ShadowProbe(image, layout)
    cpu.supplied_bytes.update(zip(ADDRESSES, SHADOW_SEED, strict=True))
    call(cpu, layout.eeprom_init)
    assert values(cpu, SHADOW) == SHADOW_SEED
    assert cpu.ram_byte(cfg.flags + 1) == 0xFF
    cpu.ram_byte(MON_FLAGS, 0x10)
    incoming = tuple(value ^ 0x65 for value in SHADOW_SEED)
    seed(cpu, WORKING, incoming)
    expected = list(SHADOW_SEED)
    for index, address in enumerate(ADDRESSES):
        call(cpu, cfg.store)
        data = cpu.ram_byte(WORKING[index])
        assert cpu.ram_byte(cfg.flags) == 0x80 and cpu.ram_word(cfg.address) == address
        assert cpu.ram_byte(cfg.data) == data and cpu.ram_byte(MON_FLAGS) == 0x30

        call(cpu, cfg.service)
        assert cpu.ram_byte(cfg.flags) == 0xA0
        assert cpu.rw(TX_COMMAND) == (0x0200 | address)
        assert cpu.rw(TX_DATA) == data and cpu.rw(QSPI_CONTROL) == 0x0201
        call(cpu, cfg.store)
        assert cpu.ram_byte(cfg.flags) == 0xA0 and cpu.ram_word(cfg.address) == address

        cpu.mem[READ_STATUS] = 1
        call(cpu, cfg.service)
        assert cpu.ram_byte(cfg.flags) == 0xA1 and cpu.ram_word(cfg.address) == address
        assert values(cpu, SHADOW) == tuple(expected)
        cpu.mem[READ_STATUS] = 0
        cpu.supplied_bytes[address] = data
        call(cpu, cfg.service)
        assert cpu.ram_byte(cfg.flags) == 2 and cpu.ram_word(cfg.address) == 0xFFFF
        assert cpu.ram_byte(cfg.flags + 1) == (address_table.index(address) - 1) & 0xFF
        assert values(cpu, SHADOW) == tuple(expected)

        call(cpu, cfg.queue)
        expected[index] = data
        assert cpu.ram_byte(cfg.flags) == 0 and cpu.ram_byte(cfg.flags + 1) == address_table.index(address)
        assert cpu.rw(TX_COMMAND) == (0x0300 | address)
        assert values(cpu, SHADOW) == tuple(expected)
    call(cpu, cfg.store)
    assert cpu.ram_byte(MON_FLAGS) == 0x10
    assert cpu.ram_byte(FAULT_MEM07) & 2 == 0
    return len(ADDRESSES), 2 + len(ADDRESSES) * 6


def check_failed_attempts(image, layout, cfg, address_table):
    fault_id = 0x31
    fault = layout.fault_table + fault_id * 10
    assert image[fault:fault + 10].hex() in ("310963c3020716960000", "31096383020716960000")
    reports_mil = bool(image[fault + 3] & 0x40)
    threshold = image[fault + 1]
    cases = calls = 0
    for device_stays_busy in (False, True):
        cpu = ShadowProbe(image, layout)
        cpu.supplied_bytes[0xCC] = 0x31
        cpu.ram_byte(MON_FLAGS, 0x10)
        cpu.ram_byte(WORKING[0], 0x82)
        cpu.ram_byte(SHADOW[0], 0x31)
        # Reissue on the immediate monitor/store path without aging the fault counter.
        for attempt in range(1, threshold + 2):
            call(cpu, cfg.store)
            assert cpu.ram_word(cfg.address) == 0xCC and cpu.ram_byte(cfg.data) == 0x82
            assert cpu.ram_byte(cfg.flags) == 0x80
            call(cpu, cfg.service)
            assert cpu.ram_byte(cfg.flags) == 0xA0
            if device_stays_busy:
                cpu.mem[READ_STATUS] = 1
                call(cpu, cfg.service)
                assert cpu.ram_byte(cfg.flags) == 0xA1
            call(cpu, cfg.service)
            assert cpu.ram_word(cfg.address) == 0xFFFF and cpu.ram_byte(cfg.flags) == 2
            assert cpu.ram_byte(cfg.flags + 1) == address_table.index(0xCC) - 1
            assert cpu.entries[layout.report] == min(attempt, threshold)
            logged = attempt >= threshold
            assert bool(cpu.ram_byte(FAULT_MEM07) & 2) == logged
            assert bool(cpu.ram_byte(FAULT_SET07) & 2) == logged
            assert cpu.ram_byte(FAULT_PENDING1) == (0 if logged else fault_id)
            assert cpu.ram_byte(FAULT_PENDING_COUNT1) == (0 if logged else attempt)
            assert cpu.entries[layout.freeze] == int(logged and reports_mil)

            cpu.mem[READ_STATUS] = 0
            call(cpu, cfg.queue)
            assert cpu.ram_byte(cfg.flags) == 0
            assert cpu.ram_byte(SHADOW[0]) == 0x31
            assert cpu.ram_byte(MON_FLAGS) == 0x30
            cases += 1
            calls += 4 + device_stays_busy
    return cases, calls


def check_restart(image, layout, cfg):
    cpu = ShadowProbe(image, layout)
    cpu.ram_byte(MON_FLAGS, 0xB0)
    cpu.ram_byte(cfg.flags, 0xA0)
    cpu.ram_word(cfg.address, 0xCC)
    cpu.ram_byte(cfg.data, 0x84)
    seed(cpu, SHADOW + WORKING, (0xA5,) * (len(SHADOW) + len(WORKING)))
    for retained in (False, True):
        snapshot = boot(image, layout, ram(cpu), retained=retained)
        assert snapshot[MON_FLAGS] == 0x40
        assert snapshot[cfg.address:cfg.flags + 2] == bytes(5) + b"\xFF"
        assert all(snapshot[offset] == 0 for offset in SHADOW + WORKING)
    return 2


def main():
    for pn, layout, image in stock_images():
        cfg = LAYOUTS[pn]
        address_table = check_layout(image, layout, cfg)
        resets = check_reset(image, layout, cfg)
        enables = check_enable(image, layout, cfg)
        stores = check_store(image, layout, cfg)
        round_trips, calls = check_round_trip(image, layout, cfg, address_table)
        failures, failure_calls = check_failed_attempts(image, layout, cfg, address_table)
        restarts = check_restart(image, layout, cfg)
        print(f"{pn}: {enables} enable, {resets} monitor reset, {stores} store, "
              f"{round_trips} serial write/readback cases ({calls} calls), "
              f"{failures} failed attempts ({failure_calls} calls) and {restarts} modeled restarts",
              flush=True)


if __name__ == "__main__":
    main()

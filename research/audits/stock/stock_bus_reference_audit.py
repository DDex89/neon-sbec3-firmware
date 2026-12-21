#!/usr/bin/env python3
"""Check queued stock CCD telemetry against a public trace and exercise fuel-frame admission."""

from dataclasses import dataclass
import hashlib
import json

from stock_fuel_distance_audit import (
    LAYOUTS as ACCOUNTING,
    PORT_GP,
    TIMER_CAPTURE_3,
    RawFrameCPU,
    run_irq,
)
from stock_obd_reset_retention_audit import CPU, RAM_BASE, ROOT, decode, stock_images


@dataclass(frozen=True)
class CcdLayout:
    transmit: int
    index: int
    busy: int
    queue: int
    rpm_byte: int
    map_byte: int
    coolant: int
    battery: int
    speed_word: int


LAYOUTS = {
    "04887050": CcdLayout(
        0x14A72, 0x0462, 0x080B, 0x043A, 0x0306, 0x032B, 0x0333, 0x0315, 0x030A,
    ),
    "05293013AC": CcdLayout(
        0x193BC, 0x047C, 0x080B, 0x0454, 0x031D, 0x0345, 0x034D, 0x032C, 0x0321,
    ),
    "05293190AC": CcdLayout(
        0x3060E, 0x09C8, 0x100B, 0x0990, 0x0D59, 0x0A7E, 0x0A6A, 0x0A5A, 0x0A98,
    ),
}
# Telemetry excerpts from the author's recorded CCD log:
# https://chryslerccdsci.wordpress.com/2019/09/29/replaying-ccd-bus-messages/
FRAMES = {
    0xE4: bytes.fromhex("E4 40 87 AB"),
    0x24: bytes.fromhex("24 1A 2B 69"),
    0x8C: bytes.fromhex("8C C4 94 E4"),
}
FUEL_LAYOUTS = {
    "04887050": (0x0426, 0x0463),
    "05293013AC": (0x0440, 0x047D),
}
FUEL_SLOTS = tuple(range(1, 128, 16))
BUFFER_FLAGS = (0x10, 0x08, 0x04)
FUEL_WORDS = (0, 7, 8, 0x07F7, 0x07F8, 0x07FF, 0x0800, 0xFFFF)
PIT_LAYOUTS = {
    "04887050": (0x0541A, 0x0424, 0x02D4),
    "05293013AC": (0x05426, 0x043E, 0x0302),
}


def valid_checksum(frame):
    return (sum(frame[:-1]) & 0xFF) == frame[-1]


def check_ccd(image, layout):
    observed = set()
    fuel_slots = []
    for slot in range(128):
        cpu = CPU(image, ram_size=0x800 if len(image) == 0x20000 else 0x1000)
        # Seed the telemetry bytes and keep the simulated transmitter busy.
        # CcdTransmit builds its RAM queue entry and returns before BusTxStart.
        cpu.ram_byte(layout.busy, 8)
        cpu.ram_byte(layout.index, (slot - 1) & 0x7F)
        cpu.ram_byte(layout.rpm_byte, 0x40)
        cpu.ram_byte(layout.map_byte, 0x87)
        cpu.ram_byte(layout.coolant, 0xC4)
        cpu.ram_byte(layout.battery, 0x94)
        cpu.ram_word(layout.speed_word, 0x06A0)
        sp = cpu.sp
        cpu.call(layout.transmit, max_steps=500)
        assert cpu.sp == sp
        address = RAM_BASE + layout.queue
        frame = bytes(cpu.mem[address:address + 4])
        if frame[0] in FRAMES:
            assert frame == FRAMES[frame[0]], (slot, frame.hex(" "))
            assert valid_checksum(frame)
            observed.add(frame[0])
        if frame[0] == 0x84:
            fuel_slots.append(slot)
    assert observed == FRAMES.keys()
    return tuple(fuel_slots)


def check_fuel_admission(image, layout, flags, fuel_accumulator):
    queue = RAM_BASE + layout.queue
    accumulator = RAM_BASE + fuel_accumulator
    count = 0
    for slot in FUEL_SLOTS:
        for mask_index in range(8):
            mask = mask_index << 2
            for fuel_word in FUEL_WORDS:
                cpu = CPU(image, ram_size=0x800)
                cpu.ram_byte(layout.busy, 8)
                cpu.ram_byte(layout.index, slot - 1)
                cpu.ram_byte(flags, mask)
                cpu.ram_word(fuel_accumulator, fuel_word)
                cpu.ram_byte(fuel_accumulator + 2, 0x5A)
                cpu.ram_byte(fuel_accumulator + 3, 0xAB)
                expected_queue = bytearray([0x65] * 18)
                cpu.mem[queue:queue + 18] = expected_queue

                fuel_removed = min(fuel_word & 0xFFF8, 0x07F8)
                payload = (0x84, fuel_removed >> 3, 0xAB)
                frame = bytes((*payload, sum(payload) & 0xFF))
                expected_flags = mask
                for index, flag in enumerate(BUFFER_FLAGS):
                    if not mask & flag:
                        offset = 6 * index
                        expected_queue[offset:offset + 4] = frame
                        expected_flags |= flag
                        break

                sp = cpu.sp
                cpu.call(layout.transmit, max_steps=500)
                case = (slot, mask, fuel_word)
                assert cpu.sp == sp, case
                assert cpu.mem[queue:queue + 18] == expected_queue, case
                assert cpu.mem[RAM_BASE + flags] == expected_flags, case
                remaining = (fuel_word - fuel_removed).to_bytes(2, "big")
                assert cpu.mem[accumulator:accumulator + 4] == remaining + b"\x5a\x00", case
                count += 1
    return count


def find_pit_mask_boundary(image, pit, transmit):
    address = pit
    while address < pit + 0xB0:
        instruction = decode(image, address)
        assert instruction is not None, address
        address += instruction.size
        if instruction.mn == "JSR" and instruction.target() == transmit:
            restore = decode(image, address)
            assert restore is not None and restore.mn == "ANDP"
            assert dict(restore.vals)["jjkk"] == 0xFF7F
            return address
    raise AssertionError(("PIT transmit call not found", pit))


class PitTrace(RawFrameCPU):
    def __init__(self, image, transmit, restore):
        super().__init__(image, ram_size=0x800)
        self.transmit = transmit
        self.restore = restore
        self.transmit_levels = []
        self.restored_levels = []

    def step(self, pc):
        if pc == self.transmit:
            self.transmit_levels.append((self.ccr() >> 5) & 7)
        super().step(pc)
        if pc == self.restore:
            self.restored_levels.append((self.ccr() >> 5) & 7)


def check_pit_distance_chain(image, pn, layout):
    pit, countdown, heater_sample = PIT_LAYOUTS[pn]
    assert int.from_bytes(image[0x70:0x72], "big") == pit
    restore = find_pit_mask_boundary(image, pit, layout.transmit)
    accounting = ACCOUNTING[pn]
    flags, fuel_accumulator = FUEL_LAYOUTS[pn]
    queue = RAM_BASE + layout.queue
    final_tick = 1 + 24 * 16
    for drop_first in (False, True):
        cpu = PitTrace(image, layout.transmit, restore)
        cpu.mem[0xFF70E] = 0x80  # ADC conversion ready for stock ChargeControl
        cpu.mem[queue:queue + 18] = b"\x65" * 18
        cpu.ram_byte(layout.busy, 8)
        cpu.ram_byte(flags, 0x1C if drop_first else 0)
        cpu.ram_byte(countdown, 1)
        cpu.ram_byte(accounting.distance, 0xFE)
        cpu.ram_word(accounting.injector_dead_time, 0x0030)
        cpu.mem[TIMER_CAPTURE_3:TIMER_CAPTURE_3 + 2] = b"\x12\x34"
        cpu.ram_word(accounting.tip_in, 0x1030)
        cpu.set_ccr(0)
        cpu.b = 1
        cpu.call(accounting.account, max_steps=250)
        for pin in (0, 4):
            cpu.mem[PORT_GP] = pin
            run_irq(cpu, accounting.ic3, accounting.account)
        assert cpu.ram_byte(accounting.distance) == 0xFF

        for tick in range(1, final_tick + 1):
            if tick == 2:
                cpu.ram_byte(heater_sample, 1)
                for _ in range(3):
                    run_irq(cpu, pit, accounting.account)
                    assert cpu.ram_byte(countdown) == 24
                    assert cpu.ram_byte(layout.index) == 1
                cpu.ram_byte(heater_sample, 0)
            if tick == 100:
                cpu.mem[PORT_GP] = 0
                run_irq(cpu, accounting.ic3, accounting.account)
                cpu.ram_word(accounting.tip_in, 0x0810)
                cpu.set_ccr(0)
                cpu.b = 1
                cpu.call(accounting.account, max_steps=250)
            if tick == final_tick:
                # Model the transmitter making the first queue slot available.
                cpu.ram_byte(flags, 0x0C)

            run_irq(cpu, pit, accounting.account)
            assert cpu.ram_byte(countdown) == 24 - ((tick - 1) % 24), tick
            assert cpu.ram_byte(layout.index) == 1 + (tick - 1) // 24, tick
            if tick in (1, final_tick):
                if tick == 1:
                    expected = b"\x65" * 4 if drop_first else bytes.fromhex("84 02 FF 85")
                else:
                    expected = bytes.fromhex("84 01 01 86")
                assert bytes(cpu.mem[queue:queue + 4]) == expected, (tick, drop_first)
                assert cpu.ram_byte(accounting.distance) == 0
                assert cpu.ram_word(fuel_accumulator) == 0
                assert cpu.ram_byte(fuel_accumulator + 2) == (0x30 if tick == 1 else 0x40)

        assert cpu.transmit_levels == [7] * 17
        assert cpu.restored_levels == [3] * 17
    return 2 * (final_tick + 3)


def main():
    for frame in FRAMES.values():
        assert valid_checksum(frame)
        changed = bytearray(frame)
        changed[1] ^= 1
        assert not valid_checksum(changed)

    specs = json.loads((ROOT / "tools" / "variants.json").read_text(encoding="utf-8"))
    for pn, layout in LAYOUTS.items():
        image = (ROOT / "roms" / f"{pn}.bin").read_bytes()
        assert hashlib.sha256(image).hexdigest() == specs[pn]["sha256"], pn
        fuel_slots = check_ccd(image, layout)
        print(f"{pn}: all 128 queue slots scanned, three public CCD frames matched")
        if pn in FUEL_LAYOUTS:
            assert fuel_slots == FUEL_SLOTS, (pn, fuel_slots)
            count = check_fuel_admission(image, layout, *FUEL_LAYOUTS[pn])
            print(f"{pn}: {count} CCD $84 cases passed with all queue occupancy masks")
            ticks = check_pit_distance_chain(image, pn, layout)
            print(f"{pn}: {ticks} PIT IRQs and six IC3 IRQs passed in two fuel/distance chains")

    for pn, _, image in stock_images():
        pci_selected = bool(image[0x032E] & 4)
        assert pci_selected == (pn == "05032017AA")
        print(f"{pn}: Options032E={image[0x032E]:02X}, {'PCI' if pci_selected else 'CCD'}")


if __name__ == "__main__":
    main()

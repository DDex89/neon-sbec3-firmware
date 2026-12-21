#!/usr/bin/env python3
"""Run the stock A/B key-off, checksum and EEPROM shutdown paths offline."""

from dataclasses import dataclass
from hashlib import sha256
from itertools import product
import json

from stock_vss_eeprom_audit import (
    DeviceReplies, ENABLE, LAYOUTS as EEPROM_LAYOUTS, MileageCpu, PROGRAM_BYTE,
    RAM_BASE, ROOT, SPCR1, SPCR2, VERIFY,
)

from cpu16 import decode
from cpu16frames import RawFrameCPU


@dataclass(frozen=True)
class ShutdownLayout:
    start: int
    call_site: int
    wait_for_key_on: int
    hold_entry: int
    flex_option: int
    checksum_limit: int
    stored_ethanol: int
    monitor_start_delay: int
    ref_period: int
    flex_flags: int
    equipment_flags: int
    speed_control_fitted: int
    hold_iterations: int


SHUTDOWN_LAYOUTS = {
    "04887050": ShutdownLayout(
        0x0D328, 0x0D30E, 0x0D508, 0x0E722, 0x0D436, 0x010A, 0x0344, 0x0394,
        0x0363, 0x0034, 0x003E, 0x20, 0x7F80 + 25 * 0x0510 + 0x3FC6,
    ),
    "05293013AC": ShutdownLayout(
        0x0D46C, 0x0D452, 0x0D656, 0x0E822, 0x0D584, 0x013A, 0x035E, 0x03AE,
        0x037D, 0x0036, 0x0011, 0x40, 2 * 0xBF40 + 25 * 0x0510 + 0xBF53,
    ),
}

IO_INPUTS0 = 0x0800
KEY_OFF = 0x08
SYSTEM_FLAGS = 0x0008
ETHANOL = 0x000E
RESET_CHECK = 0x0006
ADC0_RESULT = 0x7711
ADC_STATUS = 0x770F
CALIBRATION_FLEX_OPTION = 0x0324


class ShutdownCpu(MileageCpu):
    def __init__(self, image, memory, shutdown, replies=DeviceReplies()):
        super().__init__(image, memory, bytes(8), replies)
        self.shutdown = shutdown
        self.power_hold_iterations = 0
        self.checksums = []
        self.switch_on_at_hold = False
        self.release_at_checksum = False
        self.eeprom_calls = 0

    def step(self, pc):
        layout = self.shutdown
        if pc == layout.wait_for_key_on and self.release_at_checksum:
            self.ram_byte(IO_INPUTS0, 0)
        elif pc == layout.hold_entry:
            self.power_hold_iterations += 1
            if self.switch_on_at_hold:
                self.ram_byte(IO_INPUTS0, 0)
        elif pc == self.layout.power_down_write:
            self.eeprom_calls += 1
        super().step(pc)

    def wb(self, addr, value):
        # Serve completion of the quiescent QSPI transfer before EEPROM work.
        if addr == RAM_BASE + SPCR1 and value & 0x80 and self.ram_word(SPCR2) == 0:
            RawFrameCPU.wb(self, addr, value)
            self.pending = 0
            self.polls = 3
            self.transfers.append(0)
        else:
            super().wb(addr, value)
        if addr == RAM_BASE + RESET_CHECK + 1:
            record = self.ram_word(RESET_CHECK)
            data = self.mem[RAM_BASE + 8:RAM_BASE + self.shutdown.checksum_limit]
            self.checksums.append((record, sum(data) & 0xFFFF))

    def complete_transfer(self, command):
        if command != 0:
            super().complete_transfer(command)


def cpu_for(image, memory, shutdown, ethanol, stored, fault=False, replies=DeviceReplies()):
    cpu = ShutdownCpu(image, memory, shutdown, replies)
    cpu.call(memory.qspi_init, max_steps=200)
    cpu.ram_word(RESET_CHECK, 0xA55A)
    cpu.ram_byte(ETHANOL, ethanol)
    cpu.ram_byte(shutdown.stored_ethanol, stored)
    cpu.ram_byte(shutdown.flex_flags, 0x14)
    cpu.ram_byte(memory.fault_flags, 2 if fault else 0)
    cpu.ram_word(memory.address, 0x04)
    cpu.ram_word(memory.data, 0xBAD4)
    cpu.ram_byte(memory.flags, 0xC0)
    cpu.ram_byte(ADC_STATUS, 0x01)
    cpu.ram_byte(ADC0_RESULT, 0xFF)
    cpu.ram_byte(shutdown.equipment_flags, shutdown.speed_control_fitted)
    cpu.ram_byte(IO_INPUTS0, KEY_OFF)
    return cpu


def run_until_reset(cpu, image, entry):
    reset = int.from_bytes(image[2:4], "big")
    cpu.jump(entry)
    for _ in range(8_000_000):
        pc = cpu.pk << 16 | cpu.pc
        if pc == reset:
            break
        cpu.step(pc)
    else:
        raise AssertionError(("Reset not reached", hex(pc)))
    assert len(cpu.checksums) == 2 and all(actual == expected for actual, expected in cpu.checksums)
    assert cpu.ram_word(RESET_CHECK) == cpu.checksums[1][0]
    assert cpu.checksums[0][0] == cpu.checksums[1][0] + 4
    expected_sp = 0x87FA if entry == cpu.shutdown.call_site else 0x87FE
    assert cpu.sp == expected_sp and not cpu.reports
    for _ in range(3000):
        cpu.step(cpu.pk << 16 | cpu.pc)
        if len(cpu.checksums) == 3:
            break
    else:
        raise AssertionError("Reset did not publish the outcome marker")
    assert cpu.ram_word(RESET_CHECK) == 0x4AB5
    assert cpu.sp == 0x87FE and cpu.ram_byte(SYSTEM_FLAGS) & 2
    assert not cpu.writes.intersection(range(0xF85F2, 0xF8600))


def check_stock_entry(image, memory, layout):
    controls = ((0, 0x0400, 0xB0, 0), (KEY_OFF, 0x03FF, 0, 0x13), (KEY_OFF, 0x0400, 0, 7))
    for key, ref_period, previous, delay in controls:
        cpu = cpu_for(image, memory, layout, 0x70, 0x20)
        cpu.ram_byte(IO_INPUTS0, key)
        cpu.ram_word(layout.ref_period, ref_period)
        cpu.ram_byte(layout.monitor_start_delay, previous)
        cpu.call(layout.start, max_steps=500)
        assert cpu.ram_byte(layout.monitor_start_delay) == delay
        assert cpu.ram_word(RESET_CHECK) == 0xA55A and not cpu.checksums
        assert not cpu.transfers and cpu.eeprom_calls == 0
    assert not image[CALIBRATION_FLEX_OPTION] & 1
    caller = decode(image, layout.call_site)
    assert caller.mn == "JSR" and caller.target() == layout.start

    for early_return in (True, False):
        cpu = cpu_for(image, memory, layout, 0x70, 0x20)
        cpu.ram_byte(layout.monitor_start_delay, 1)
        cpu.switch_on_at_hold = early_return
        cpu.release_at_checksum = not early_return
        run_until_reset(cpu, image, layout.call_site)
        assert cpu.power_hold_iterations == (1 if early_return else layout.hold_iterations)
        assert bool(cpu.ram_byte(SYSTEM_FLAGS) & 0x20) == early_return
        assert cpu.transfers == [0] and cpu.eeprom_calls == 0 and not cpu.programs
        assert cpu.ram_byte(layout.stored_ethanol) == 0x20
        assert cpu.ram_word(memory.address) == 0x04 and cpu.ram_word(memory.data) == 0xBAD4
        assert cpu.ram_byte(memory.flags) == 0xC0
    return len(controls) + 2


def check_conditional_ethanol_write(image, memory, layout):
    # Audit the gated branch by entering after its real option check in the
    # simulator. The original ROM bytes and calibration remain untouched.
    gate = decode(image, layout.flex_option)
    assert gate.mn == "BRCLR" and dict(gate.vals)["hhll"] == CALIBRATION_FLEX_OPTION
    gated_body = layout.flex_option + gate.size
    ethanol_pairs = (
        (0x38, 0x20), (0x37, 0x20), (0x39, 0x20), (0x20, 0x38), (0x20, 0x37),
        (0x20, 0x39), (0x00, 0xFF), (0xFF, 0x00),
    )
    cases = [
        (current, stored, fault, DeviceReplies())
        for (current, stored), fault in product(ethanol_pairs, (False, True))
    ]
    cases.extend((
        (0x38, 0x20, False, DeviceReplies(slow_command=ENABLE, polls=None)),
        (0x38, 0x20, False, DeviceReplies(slow_command=PROGRAM_BYTE, polls=None)),
        (0x38, 0x20, False, DeviceReplies(slow_command=VERIFY, polls=None)),
        (0x38, 0x20, False, DeviceReplies(verify_xor=0x0100)),
    ))
    for current, stored, fault, replies in cases:
        attempted = not fault and abs(current - stored) >= 0x18
        expected = attempted and replies == DeviceReplies()
        cpu = cpu_for(image, memory, layout, current, stored, fault, replies)
        cpu.ram_byte(IO_INPUTS0, 0)  # key is back on before equipment/heater checks
        run_until_reset(cpu, image, gated_body)
        case = (current, stored, fault, replies)
        assert cpu.eeprom_calls == int(attempted), case
        assert cpu.ram_byte(layout.stored_ethanol) == (current if expected else stored), case
        assert not cpu.ram_byte(layout.flex_flags) & 0x10, case
        assert cpu.ram_word(memory.address) == (0xFFFF if attempted else 0x04), case
        assert cpu.ram_byte(memory.data) == (0xBA if fault else current), case
        assert cpu.ram_byte(memory.data + 1) == 0xD4, case
        assert cpu.ram_byte(memory.flags) == (0 if attempted else 0xC0), case
        if expected:
            assert cpu.transfers == [ENABLE, PROGRAM_BYTE, VERIFY], case
            assert cpu.programs == [(0x0C, current)], case
        elif not attempted:
            assert not cpu.transfers and not cpu.programs, case
        elif replies.slow_command == ENABLE:
            assert cpu.transfers == [ENABLE] and not cpu.programs, case
        elif replies.slow_command == PROGRAM_BYTE:
            assert cpu.transfers == [ENABLE, PROGRAM_BYTE] and not cpu.programs, case
        else:
            assert cpu.transfers == [ENABLE, PROGRAM_BYTE, VERIFY], case
            assert cpu.programs == [(0x0C, current)], case
    return len(cases)


def main():
    variants = json.loads((ROOT / "tools" / "variants.json").read_text(encoding="utf-8"))
    for pn, layout in SHUTDOWN_LAYOUTS.items():
        image = (ROOT / "roms" / f"{pn}.bin").read_bytes()
        assert sha256(image).hexdigest() == variants[pn]["sha256"]
        memory = EEPROM_LAYOUTS[pn]
        stock = check_stock_entry(image, memory, layout)
        gated = check_conditional_ethanol_write(image, memory, layout)
        print(f"{pn}: {stock} stock entry and {gated} conditional branch scenarios passed")


if __name__ == "__main__":
    main()

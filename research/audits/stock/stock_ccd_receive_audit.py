#!/usr/bin/env python3
"""Run ordinary stock CCD messages through both IRQs and the foreground."""

from dataclasses import dataclass
import hashlib
from itertools import product
import json

from stock_ic1_knock_audit import (
    CANDIDATE, CCD_BODY_STATUS, IRQ4_LAYOUTS, RAM_BASE, ROOT, Trace,
    context, decode, equates,
)


# IRQ2 vector, foreground consumer, actual caller, body-message timeout byte.
LAYOUTS = {
    ("04887050", "04887051"): (0x05DAA, 0x14612, 0x0D2C6, 0x0460),
    ("05293013AC", "05293014AC"): (0x05DB6, 0x18F48, 0x0D40A, 0x047A),
}
BUFFER_SIZE = 6
READY_BITS = (0x02, 0x01)
ENGINE_OFF_ID = 0xA9
TRANSMISSION_ID = 0xA1
ENGINE_OFF_LAYOUTS = {
    "04887050": (0x0071, 0x066F),
    "05293013AC": (0x0072, 0x0682),
}
SINGLE_BYTE_LAYOUTS = {
    "04887050": (0x0467, False),
    "05293013AC": (0x0481, True),
}


@dataclass(frozen=True)
class CcdFrame:
    data: int
    length: int | None = None
    checksum_error: bool = False
    ident: int = CCD_BODY_STATUS
    second_byte: int | None = None

    def frame_bytes(self):
        fields = (self.ident, self.data)
        if self.second_byte is not None:
            fields += (self.second_byte,)
        checksum = (sum(fields) & 0xFF) ^ int(self.checksum_error)
        return bytes((*fields, checksum))[:self.length]

    def complete(self):
        expected = 3 + (self.second_byte is not None)
        return (self.length is None or self.length == expected) and not self.checksum_error


BAD_SUM = CcdFrame(0x10, checksum_error=True)
SHORT_ONE = CcdFrame(0x10, length=1)
SHORT_TWO = CcdFrame(0x10, length=2)
SEQUENCES = (
    *((CcdFrame(payload),) for payload in (0, 1, 4, 5, 0x10, 0x11)),
    (BAD_SUM,),
    (SHORT_ONE,),
    (SHORT_TWO,),
    (CcdFrame(0), CcdFrame(0x10)),
    (CcdFrame(1), CcdFrame(5)),
    (CcdFrame(0x10), BAD_SUM),
    (CcdFrame(1), SHORT_TWO),
    (CcdFrame(0), CcdFrame(0x10), CcdFrame(1)),
)


def accepted_irq(cpu, handler, level):
    before = context(cpu)
    resume = cpu.pk << 16 | cpu.pc
    cpu.enter_accepted_irq(handler, level)
    minimum_sp = cpu.sp
    for _ in range(300):
        pc = cpu.pk << 16 | cpu.pc
        if pc == resume:
            break
        cpu.step(pc)
        minimum_sp = min(minimum_sp, cpu.sp)
    else:
        raise AssertionError(("receive interrupt did not return", handler))
    assert context(cpu) == before
    return minimum_sp


def receive(cpu, offsets, buffers, pending, message, irq4, irq2):
    address = RAM_BASE + buffers
    index_offset = offsets["CcdByteIndex"]
    rx_flags = offsets["CcdRxFlags"]
    bus_flags = offsets["CcdBusFlags"]
    slot = next((index for index, value in enumerate(pending) if value is None), None)
    before = bytes(cpu.mem[address:address + 2 * BUFFER_SIZE])
    data = message.frame_bytes()
    ready = sum(flag for flag, value in zip(READY_BITS, pending) if value is not None)
    for index, value in enumerate(data):
        cpu.ram_word(offsets["IoBusData"], value)
        accepted_irq(cpu, irq4, 4)
        assert cpu.ram_byte(rx_flags) == ready
        assert bool(cpu.ram_byte(bus_flags) & 0x20) == (slot is not None)
        if slot is None:
            assert cpu.ram_byte(index_offset) == 0
        else:
            target = address + BUFFER_SIZE * slot
            assert cpu.ram_byte(index_offset) == index + 1
            assert cpu.mem[target:target + index + 1] == data[:index + 1]

    accepted_irq(cpu, irq2, 2)
    assert cpu.ram_byte(index_offset) == 0
    assert cpu.ram_byte(bus_flags) & 0xA0 == 0x80
    if slot is None:
        assert cpu.mem[address:address + 2 * BUFFER_SIZE] == before
    elif message.complete():
        pending[slot] = message
    else:
        target = address + BUFFER_SIZE * slot
        assert cpu.mem[target:target + BUFFER_SIZE] == bytes(BUFFER_SIZE)

    ready = sum(flag for flag, value in zip(READY_BITS, pending) if value is not None)
    assert cpu.ram_byte(rx_flags) == ready
    for slot, value in enumerate(pending):
        if value is not None:
            target = address + BUFFER_SIZE * slot
            expected = value.frame_bytes()
            assert cpu.mem[target:target + len(expected)] == expected
    return len(data)


def run_consumer(cpu, offsets, buffers, pending, caller):
    frame = cpu.sp
    cpu.stores.clear()
    for _ in range(300):
        pc = cpu.pk << 16 | cpu.pc
        if pc == caller + 4:
            break
        cpu.step(pc)
    else:
        raise AssertionError("foreground CCD consumer did not return")
    assert (cpu.sp, cpu.sk, cpu.reg20("Z")) == (frame, 0xF, RAM_BASE)
    assert cpu.ram_byte(offsets["CcdRxFlags"]) == 0

    address = RAM_BASE + buffers
    clears = [(location, width) for location, width in cpu.stores
              if address <= location < address + 2 * BUFFER_SIZE]
    expected_clears = [
        (address + BUFFER_SIZE * slot + offset, 2)
        for slot in (1, 0) if pending[slot] is not None
        for offset in (0, 2, 4)
    ]
    assert clears == expected_clears
    assert cpu.mem[address:address + 2 * BUFFER_SIZE] == bytes(2 * BUFFER_SIZE)
    assert CANDIDATE.isdisjoint(cpu.writes)


def check_body(cpu, offsets, timeout, pending):
    # If both buffers are pending the consumer visits buffer two first.
    last = next((value for value in pending if value is not None), None)
    if last is None:
        assert cpu.ram_byte(timeout) == 0x33
        assert cpu.ram_byte(offsets["FaultSet0D"]) == 3
        assert cpu.ram_byte(offsets["AcFlags"]) == 0xA4
    else:
        request = bool(last.data & 1) and not last.data & 4
        mode = bool(last.data & 0x10)
        expected_ac = 0xA0 | int(request) << 3 | int(mode) << 2
        assert cpu.ram_byte(timeout) == 0
        assert cpu.ram_byte(offsets["FaultSet0D"]) == 1
        assert cpu.ram_byte(offsets["AcFlags"]) == expected_ac


def check_engine_off(image, family, layout, irq4, buffers, offsets):
    irq2, _, caller, timeout = layout
    payload, calibration = ENGINE_OFF_LAYOUTS[family]
    accumulator = payload + 1
    start, flags = (offsets[name] for name in ("EngineOffTimeStart", "FuelModeFlags2"))
    threshold = image[calibration]
    assert threshold == 0x32
    first, second = (CcdFrame(value, ident=ENGINE_OFF_ID) for value in (0x23, 0x78))
    count = 0
    for elapsed, total, latched, sequence in product(
        (0, threshold - 1, threshold, threshold + 1), (0, 0xF0), (False, True),
        ((), (first,), (first, second)),
    ):
        cpu = Trace(image)
        cpu.set_ccr(0xA820)
        cpu.jump(caller)
        cpu.ram_byte(offsets["CcdBusFlags"], 0x80)
        cpu.ram_word(offsets["IoIrqStatus"], 8)
        cpu.ram_byte(timeout, 0x33)
        cpu.ram_byte(payload, 0xA5)
        cpu.ram_byte(accumulator, total)
        cpu.ram_byte(start, elapsed)
        cpu.ram_byte(flags, 0x80 | latched)
        pending = [None, None]
        for message in sequence:
            receive(cpu, offsets, buffers, pending, message, irq4, irq2)
            assert cpu.ram_byte(payload) == 0xA5
            assert cpu.ram_byte(accumulator) == total
        run_consumer(cpu, offsets, buffers, pending, caller)
        updated = bool(sequence) and elapsed < threshold and not latched
        assert cpu.ram_byte(payload) == (first.data if sequence else 0xA5)
        assert cpu.ram_byte(accumulator) == (min(255, total + elapsed) if updated else total)
        assert cpu.ram_byte(flags) == 0x80 | (latched or updated)
        assert cpu.ram_byte(timeout) == (0 if sequence else 0x33)
        count += 1
    return count


def check_transmission(image, layout, irq4, buffers, offsets):
    irq2, _, caller, body_timeout = layout
    timeout = body_timeout + 1
    drive, gear, idle, shift_delay, module = (offsets[name] for name in (
        "DriveFlags", "GearStateFlags", "BusIdleByte", "ShiftIdleDelay", "FaultSet0D",
    ))
    count = 0
    for local_in_gear, reported, initial_gear in product(
        (False, True), (0, 8, 0x10, 0x18), (0, 0xFF),
    ):
        initial_drive = 0x81 | (0x20 if local_in_gear else 0)
        message = CcdFrame(0x6A, ident=TRANSMISSION_ID, second_byte=0x80 | reported)
        cpu = Trace(image)
        cpu.set_ccr(0xA820)
        cpu.jump(caller)
        cpu.ram_byte(offsets["CcdBusFlags"], 0x80)
        cpu.ram_word(offsets["IoIrqStatus"], 8)
        for address, value in ((drive, initial_drive), (gear, initial_gear), (idle, 0xA5),
                               (shift_delay, 0x33), (module, 3), (timeout, 0x44)):
            cpu.ram_byte(address, value)
        pending = [None, None]
        assert receive(cpu, offsets, buffers, pending, message, irq4, irq2) == 4
        assert cpu.ram_byte(idle) == 0xA5 and cpu.ram_byte(gear) == initial_gear
        run_consumer(cpu, offsets, buffers, pending, caller)
        expected_drive, expected_gear, delay = initial_drive, initial_gear, 0x33
        if reported & 8:
            expected_gear &= ~0xD0
            if local_in_gear:
                expected_drive &= ~0x80
            else:
                expected_gear |= 0x28
                delay = 0
        elif reported & 0x10:
            expected_gear &= ~0x20
            if local_in_gear:
                expected_gear |= 0x10
            else:
                expected_drive &= ~0x80
        assert cpu.ram_byte(idle) == 0x6A and cpu.ram_byte(timeout) == 0
        assert cpu.ram_byte(drive) == expected_drive and cpu.ram_byte(gear) == expected_gear
        assert cpu.ram_byte(shift_delay) == delay and cpu.ram_byte(module) == 2
        count += 1
    return count


def check_single_byte(image, family, layout, irq4, buffers, offsets):
    irq2, _, caller, body_timeout = layout
    scaled, reset_timeout = SINGLE_BYTE_LAYOUTS[family]
    transmission_timeout = body_timeout + 1
    bus_flags = offsets["BusFlags9CE"]
    count = 0
    for value, ident in product(range(256), (0x02, 0xDC)):
        cpu = Trace(image)
        cpu.set_ccr(0xA820)
        cpu.jump(caller)
        cpu.ram_byte(offsets["CcdBusFlags"], 0x80)
        cpu.ram_word(offsets["IoIrqStatus"], 8)
        cpu.ram_byte(body_timeout, 0x33)
        cpu.ram_byte(transmission_timeout, 0x44)
        cpu.ram_byte(scaled, 0xA5)
        cpu.ram_byte(bus_flags, 0x5A)
        pending = [None, None]
        receive(cpu, offsets, buffers, pending, CcdFrame(value, ident=ident), irq4, irq2)
        assert cpu.ram_byte(scaled) == 0xA5 and cpu.ram_byte(bus_flags) == 0x5A
        run_consumer(cpu, offsets, buffers, pending, caller)
        assert cpu.ram_byte(scaled) == ((value & 7) * 0x24 if ident == 2 else 0xA5)
        assert cpu.ram_byte(bus_flags) == (value if ident == 0xDC else 0x5A)
        assert cpu.ram_byte(body_timeout) == 0x33
        assert cpu.ram_byte(transmission_timeout) == (0 if ident == 2 and reset_timeout else 0x44)
        count += 1
    return count


def audit(pn, family, layout):
    irq2, consumer, caller, timeout = layout
    image = (ROOT / "roms" / f"{pn}.bin").read_bytes()
    stats = ROOT / "annotations" / "ports" / pn / "stats.json"
    spec = json.loads(stats.read_text(encoding="utf-8"))
    assert len(image) == 0x20000 and hashlib.sha256(image).hexdigest() == spec["sha256"]
    irq4, _, buffers, _ = IRQ4_LAYOUTS[family]
    assert int.from_bytes(image[0x24:0x26], "big") == irq2
    assert int.from_bytes(image[0x28:0x2A], "big") == irq4
    call = decode(image, caller)
    assert call.mn == "JSR" and call.target() == consumer and call.size == 4
    offsets = equates(family)
    byte_interrupts = completion_interrupts = 0
    for sequence in SEQUENCES:
        cpu = Trace(image)
        cpu.set_ccr(0xA820)
        cpu.jump(caller)
        cpu.ram_byte(offsets["CcdBusFlags"], 0x80)
        cpu.ram_word(offsets["IoIrqStatus"], 8)
        cpu.ram_byte(offsets["AcFlags"], 0xA4)
        cpu.ram_byte(offsets["FaultSet0D"], 3)
        cpu.ram_byte(timeout, 0x33)
        pending = [None, None]
        for message in sequence:
            byte_interrupts += receive(cpu, offsets, buffers, pending, message, irq4, irq2)
            completion_interrupts += 1
            assert cpu.ram_byte(timeout) == 0x33
            assert cpu.ram_byte(offsets["FaultSet0D"]) == 3
        run_consumer(cpu, offsets, buffers, pending, caller)
        check_body(cpu, offsets, timeout, pending)
    print(f"{pn}: {len(SEQUENCES)} receive sequences, {byte_interrupts} IRQ4 bytes and "
          f"{completion_interrupts} IRQ2 completions passed")
    engine_off = check_engine_off(image, family, layout, irq4, buffers, offsets)
    transmission = check_transmission(image, layout, irq4, buffers, offsets)
    print(f"{pn}: {engine_off} engine-off and {transmission} transmission receive cases passed")
    single_byte = check_single_byte(image, family, layout, irq4, buffers, offsets)
    print(f"{pn}: {single_byte} CCD $02/$DC payload cases passed")


def main():
    for numbers, layout in LAYOUTS.items():
        for pn in numbers:
            audit(pn, numbers[0], layout)


if __name__ == "__main__":
    main()

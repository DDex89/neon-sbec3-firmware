#!/usr/bin/env python3
"""Exercise stock tip-in accounting, IC3 distance and the 1997 pulse index."""

from dataclasses import dataclass
from itertools import product
import hashlib
import json

from stock_obd_reset_retention_audit import CPU, RAM_BASE, ROOT

from cpu16frames import RawFrameCPU


@dataclass(frozen=True)
class Layout:
    account: int
    accumulator: int
    injector_dead_time: int
    tip_in: int
    ic3: int
    distance: int
    qualified_events: int
    mileage_flags: int


LAYOUTS = {
    "04887050": Layout(0x6DDA, 0x0463, 0x0589, 0x0592, 0x520C, 0x0466, 0x0032, 0x030E),
    "05293013AC": Layout(0x6DF2, 0x047D, 0x0599, 0x05A2, 0x5218, 0x0480, 0x0034, 0x0325),
}


@dataclass(frozen=True)
class TipControl:
    entry: int
    throttle: int
    open_throttle: int
    throttle_state: int
    coolant: int
    cylinder: int
    fuel_bank: int
    engine: int
    previous_throttle: int
    flex_factor: int


TIP_CONTROLS = {
    "04887050": TipControl(
        0x6C44, 0x032F, 0x031B, 0x031F, 0x0333, 0x03A4, 0x057A, 0x0588, 0x05C6, 0x056C
    ),
    "05293013AC": TipControl(
        0x6C56, 0x0349, 0x0332, 0x0336, 0x034D, 0x03BE, 0x058A, 0x0598, 0x05D6, 0x057B
    ),
}
TIMER_MASKS = (0x08, 0x02, 0x01, 0x04)
TIMERS = (0xF8830, 0xF8828, 0xF8824, 0xF882C)
TIMER_BYTES = {address + offset for address in TIMERS for offset in (0, 1)}
IO_STATUS3 = 0x0803
PORT_GP = 0xFF907
TIMER_CAPTURE_3 = 0xFF912

FUEL_EVENT_CALC = 0x846A
START_INJECTOR_PULSE = 0x7810
EVENT_TABLE_CHECK = 0x878E
FUEL_MODE_FLAGS = 0x056A
INJECTOR_INDEX = 0x057F
EVENT_COUNTERS = 0x0700
INDEX_TO_COUNTER = (2, 3, 1, 0)


def check_tip_in(image, layout):
    assert image[0x031D] == 0x02
    assert image[0x4800:0x4804] == bytes(TIMER_MASKS)
    assert image[0x4808:0x4810] == b"".join(
        (address & 0xFFFF).to_bytes(2, "big") for address in TIMERS
    )
    # Exercise expiration and adjustment boundaries as well as an inactive output.
    tip, dead_time = 0x0120, 0x0030
    running_cases = [(False, 0x2468)] + [
        (True, timer) for timer in (0, 4, 5, tip - 1, tip, tip + 1, tip + dead_time,
                                  tip + dead_time + 1)
    ]
    accumulators = (0, 0x12FF00, 0x12FFFF, 0xFFFE00, 0xFFFFFE, 0xFFFFFF)
    count = 0
    for raw_index, (active, timer), initial in product(range(4), running_cases, accumulators):
        channel = (raw_index - 1) & 3
        cpu = CPU(image, ram_size=0x800)
        cpu.d = 0xA500 | raw_index
        cpu.set_ccr(0x0060)
        cpu.ram_byte(IO_STATUS3, TIMER_MASKS[channel] if active else 0x0F ^ TIMER_MASKS[channel])
        cpu.ram_word(layout.injector_dead_time, dead_time)
        cpu.ram_word(layout.tip_in, tip)
        cpu.ram_byte(layout.accumulator, initial >> 16)
        cpu.ram_word(layout.accumulator + 1, initial)
        address = TIMERS[channel]
        cpu.mem[address:address + 2] = timer.to_bytes(2, "big")
        sp = cpu.sp
        cpu.call(layout.account, max_steps=250)

        effective_timer = timer if timer >= 5 else 0
        if not active:
            next_timer, added = tip + dead_time, tip
        elif effective_timer <= tip + dead_time:
            next_timer, added = tip, (tip - effective_timer) & 0xFFFF
        else:
            next_timer, added = effective_timer, 0
        expected_timer_writes = set() if active and effective_timer > tip + dead_time else {
            address, address + 1
        }
        case = (raw_index, active, timer, initial)
        assert cpu.sp == sp and cpu.d == 0xA500 | raw_index, case
        assert cpu.ccr() & 0xE0 == 0, case
        assert cpu.writes & TIMER_BYTES == expected_timer_writes, case
        assert int.from_bytes(cpu.mem[address:address + 2], "big") == next_timer, case
        accumulator = RAM_BASE + layout.accumulator
        assert int.from_bytes(cpu.mem[accumulator:accumulator + 3], "big") == min(
            initial + added, 0xFFFFFF
        ), case
        count += 1
    return count


def check_tip_in_control(image, layout, control):
    # Known stock table results with coolant $6E and a neutral FlexFactor.
    deltas = ((2, 0), (3, 132), (4, 132), (10, 199), (64, 177))
    count = 0
    for cylinder, (delta, tip), bank_enabled, initial in product(
        range(4), deltas, (False, True), (0, 0xFFFFFE)
    ):
        cpu = CPU(image, ram_size=0x800)
        cpu.ram_byte(control.throttle, 0x20 + delta)
        cpu.ram_byte(control.open_throttle, 0x20 + delta)
        cpu.ram_byte(control.throttle_state, 0x80)
        cpu.ram_byte(control.coolant, 0x6E)
        cpu.ram_byte(control.cylinder, cylinder)
        cpu.ram_word(control.fuel_bank, 0x0100 if bank_enabled else 0)
        cpu.ram_byte(control.engine, 0x80)
        cpu.ram_byte(control.previous_throttle, 0x20)
        cpu.ram_byte(control.flex_factor, 0x40)
        cpu.ram_word(layout.injector_dead_time, 0x0030)
        cpu.ram_byte(layout.accumulator, initial >> 16)
        cpu.ram_word(layout.accumulator + 1, initial)
        sp = cpu.sp
        cpu.call(control.entry, max_steps=1000)

        addresses = set()
        if tip and bank_enabled:
            for increment in range(3):
                address = TIMERS[(cylinder + increment - 1) & 3]
                addresses.update((address, address + 1))
                assert int.from_bytes(cpu.mem[address:address + 2], "big") == tip + 0x0030
        accumulator = RAM_BASE + layout.accumulator
        assert cpu.sp == sp and cpu.ram_word(layout.tip_in) == tip
        assert cpu.writes & TIMER_BYTES == addresses
        assert int.from_bytes(cpu.mem[accumulator:accumulator + 3], "big") == min(
            initial + (3 * tip if bank_enabled else 0), 0xFFFFFF
        )
        count += 1
    return count


def run_irq(cpu, handler, resume, *, max_steps=500):
    """Run one already-accepted GPT interrupt through its stock RTI."""
    cpu.jump(resume)
    cpu.set_ccr(0xB120)
    cpu.d, cpu.e, cpu.ix, cpu.iy = 0x1234, 0x2345, 0x3456, 0x4567
    cpu.xk, cpu.yk = 2, 3
    before = (cpu.d, cpu.e, cpu.ix, cpu.iy, cpu.k(), cpu.sp, cpu.sk, cpu.ccr())
    cpu.enter_accepted_irq(handler, level=3)
    for _ in range(max_steps):
        pc = cpu.pk << 16 | cpu.pc
        if pc == resume:
            break
        cpu.step(pc)
    else:
        raise AssertionError(("interrupt did not return", handler, pc))
    after = (cpu.d, cpu.e, cpu.ix, cpu.iy, cpu.k(), cpu.sp, cpu.sk, cpu.ccr())
    assert after == before, (handler, before, after)


def check_distance(image, layout):
    assert int.from_bytes(image[0x86:0x88], "big") == layout.ic3
    count = 0
    for pin_high, distance, event_count in product(
        (False, True), (0, 1, 0x7F, 0xFE, 0xFF), (0, 0x8332, 0x8333, 0xFFFF)
    ):
        cpu = RawFrameCPU(image, ram_size=0x800)
        cpu.mem[PORT_GP] = 4 if pin_high else 0
        cpu.mem[TIMER_CAPTURE_3:TIMER_CAPTURE_3 + 2] = b"\x12\x34"
        cpu.ram_byte(layout.distance, distance)
        cpu.ram_word(layout.qualified_events, event_count)
        run_irq(cpu, layout.ic3, layout.account)
        case = (pin_high, distance, event_count)
        assert cpu.ram_byte(layout.distance) == (distance + (not pin_high)) & 0xFF, case
        assert (RAM_BASE + layout.distance in cpu.writes) == (not pin_high), case
        next_count = (event_count + (not pin_high)) & 0xFFFF
        publish = not pin_high and next_count > 0x8333
        assert cpu.ram_word(layout.qualified_events) == (0 if publish else next_count), case
        assert bool(cpu.ram_byte(layout.mileage_flags) & 4) == publish, case
        count += 1
    return count


class PulseTrace(CPU):
    def __init__(self, image):
        super().__init__(image, ram_size=0x800)
        self.channels = []

    def step(self, pc):
        if pc == START_INJECTOR_PULSE:
            self.channels.append((self.b, self.ram_byte(INJECTOR_INDEX)))
        super().step(pc)


def check_pulse_index(image):
    count = 0
    for index, scaler_on, before in product(range(4), (False, True), (1, 4)):
        cpu = PulseTrace(image)
        cpu.ram_byte(0x0598, 0x10)  # group crank path with hot-start/prime flag
        cpu.ram_byte(0x034D, 0xFF)  # admit the coolant-selected crank pulse
        cpu.ram_byte(0x055D, 0x20)  # first-pass setup already complete
        cpu.ram_word(0x0564, 0x0100)
        cpu.ram_byte(0x0492, 0xFF)  # neither injector-kill index selects a channel
        cpu.ram_byte(0x0493, 0xFF)
        cpu.ram_byte(INJECTOR_INDEX, index)
        cpu.ram_byte(FUEL_MODE_FLAGS, 8 if scaler_on else 0)
        selected = EVENT_COUNTERS + INDEX_TO_COUNTER[index]
        cpu.ram_byte(selected, before)
        sp = cpu.sp
        cpu.call(FUEL_EVENT_CALC, max_steps=1600)

        case = (index, scaler_on, before)
        assert cpu.sp == sp, case
        assert cpu.channels == [(channel, index) for channel in (3, 2, 1, 0)], case
        assert cpu.writes & TIMER_BYTES == TIMER_BYTES, case
        assert cpu.ram_byte(INJECTOR_INDEX) == index, case
        assert cpu.ram_byte(selected) == (0 if scaler_on else before), case
        assert cpu.writes & set(range(RAM_BASE + EVENT_COUNTERS, RAM_BASE + EVENT_COUNTERS + 4)) == (
            {RAM_BASE + selected} if scaler_on else set()
        ), case
        cpu.call(EVENT_TABLE_CHECK, max_steps=150)
        assert cpu.sp == sp and cpu.ram_byte(FUEL_MODE_FLAGS) & 8 == 0, case
        count += 1
    return count


def check_ic4_scaler_gate(image, options):
    handler = int.from_bytes(image[0x90:0x92], "big")
    assert handler == 0x5E68 and image[0x0323] == options
    count = 0
    for turning, elapsed, pending in product((False, True), repeat=3):
        cpu = RawFrameCPU(image, ram_size=0x800)
        cpu.ram_byte(0x0598, 0x80 if turning else 0)
        cpu.ram_byte(0x013B, int(elapsed))
        cpu.ram_byte(0x041B, int(pending))
        cpu.mem[0xFF91F] = 0x80  # TCTL2 selects the second capture edge
        cpu.mem[0xF8706:0xF870A] = b"\xFF" * 4
        run_irq(cpu, handler, 0x6DF2)
        expected = bool(options & 0x80) and turning and elapsed and pending
        assert bool(cpu.ram_byte(FUEL_MODE_FLAGS) & 8) == expected
        assert (RAM_BASE + FUEL_MODE_FLAGS in cpu.writes) == expected
        count += 1
    return count


class FuelSequenceTrace(RawFrameCPU):
    """Observe only the pulse calls made directly by FuelEventCalc."""

    def __init__(self, image):
        super().__init__(image, ram_size=0x800)
        self.phases = []
        self.group_pulses = []
        self.scaled_pulses = []
        self.event_table_calls = 0
        self.in_fuel_calc = False

    def step(self, pc):
        if pc in (0x04EFE, 0x04930):
            self.phases.append(pc)
        elif pc == EVENT_TABLE_CHECK:
            self.event_table_calls += 1
        if pc == FUEL_EVENT_CALC:
            self.in_fuel_calc = True
        elif pc == 0x08672:  # FuelEventCalc return
            self.in_fuel_calc = False
        elif pc == START_INJECTOR_PULSE and self.in_fuel_calc:
            index = self.ram_byte(INJECTOR_INDEX)
            counter = self.ram_byte(EVENT_COUNTERS + INDEX_TO_COUNTER[index])
            self.group_pulses.append((self.b, index, counter))
        elif pc == 0x0781C and self.in_fuel_calc:  # return from EventFuelScaleApply
            self.scaled_pulses.append((self.b, self.e))
        super().step(pc)


def check_ic4_to_group_sequence(image):
    ic1 = int.from_bytes(image[0x82:0x84], "big")
    ic4 = int.from_bytes(image[0x90:0x92], "big")
    run_period_off = int.from_bytes(image[0x0543:0x0545], "big")
    assert (ic1, ic4, run_period_off) == (0x482A, 0x5E68, 0x0134)
    assert image[0x1D48] == 0x45  # EventFuelScale
    option_enabled = bool(image[0x0323] & 0x80)
    count = 0
    for period, park_neutral, index in product(
        (run_period_off - 1, run_period_off, run_period_off + 1), (False, True), range(4)
    ):
        cpu = FuelSequenceTrace(image)
        cpu.ram_byte(0x0598, 0x80)  # supplied turning state, without the prime flag
        cpu.ram_byte(0x013B, 1)  # elapsed Count3s
        cpu.ram_byte(0x031B, 0x20 if park_neutral else 0)
        cpu.ram_byte(0x03BB, 0x83)  # synchronized, previous phase 3
        cpu.ram_byte(0x034D, 0x98)  # coolant
        cpu.ram_byte(0x0492, 0xFF)  # neutral injector-disable selectors
        cpu.ram_byte(0x0493, 0xFF)
        cpu.ram_byte(0x052C, 0x20)  # supplied upstream O2 trim-inhibit state
        cpu.ram_byte(0x054D, 0x20)
        cpu.ram_byte(INJECTOR_INDEX, index)
        cpu.ram_word(0x037D, period)
        cpu.ram_word(0x055F, 0x0120)
        cpu.mem[0xFF70F] = 0xFF  # supplied ADC conversion completion
        cpu.mem[0xFF90C] = 0x80  # pulse accumulator input for the next phase
        cpu.mem[0xFF91F] = 0x40  # TCTL2 selects the first capture edge

        case = (image[0x0323], period, park_neutral, index)
        enabled = option_enabled and park_neutral
        cpu.ram_word(0x791C, 0x0FA0)
        run_irq(cpu, ic4, 0x6DF2)
        assert bool(cpu.ram_byte(0x041B) & 1) == enabled, case
        assert (cpu.mem[0xFF91F] & 0xC0) == (0x80 if option_enabled else 0x40), case
        assert not cpu.ram_byte(FUEL_MODE_FLAGS) & 8, case
        if enabled:
            assert cpu.mem[0xF8706:0xF870C] == b"\xFF" * 6, case

        cpu.ram_word(0x791C, 0x17A0)
        run_irq(cpu, ic4, 0x6DF2)
        assert bool(cpu.ram_byte(FUEL_MODE_FLAGS) & 8) == enabled, case
        counters = RAM_BASE + EVENT_COUNTERS
        initialized = b"\x03" * 4 if enabled else bytes(4)
        assert cpu.mem[counters:counters + 4] == initialized, case

        run_irq(cpu, ic1, 0x6DF2, max_steps=2500)
        assert cpu.event_table_calls == 1, case
        stopped = period >= run_period_off
        assert bool(cpu.ram_byte(0x0598) & 0x80) != stopped, case
        if stopped:
            assert bool(cpu.ram_byte(FUEL_MODE_FLAGS) & 8) == enabled, case
            assert cpu.mem[counters:counters + 4] == initialized, case

        # Only the sampled pulse-accumulator input changes for the next IC1 edge.
        cpu.mem[0xFF90C] &= 0x7F
        run_irq(cpu, ic1, 0x6DF2, max_steps=2500)
        assert cpu.phases == [0x04EFE, 0x04930], case
        assert not cpu.in_fuel_calc, case
        if stopped:
            before_each = (3, 2, 1, 0) if enabled else (0, 0, 0, 0)
            assert cpu.group_pulses == [
                (channel, index, before) for channel, before in zip((3, 2, 1, 0), before_each)
            ], case
            # The returned pulse in E carries into the next channel.
            widths = (0x016D, 0x01CF, 0x024B, 0x024B) if enabled else (0x0120,) * 4
            assert cpu.scaled_pulses == list(zip((3, 2, 1, 0), widths)), case
            expected = bytearray(initialized)
            expected[INDEX_TO_COUNTER[index]] = 0
            assert cpu.mem[counters:counters + 4] == expected, case
            assert cpu.ram_byte(INJECTOR_INDEX) == index, case
        else:
            assert not cpu.group_pulses and not cpu.scaled_pulses, case
        count += 1
    return count


def main():
    specs = json.loads((ROOT / "tools" / "variants.json").read_text(encoding="utf-8"))
    for pn, layout in LAYOUTS.items():
        image = (ROOT / "roms" / f"{pn}.bin").read_bytes()
        assert hashlib.sha256(image).hexdigest() == specs[pn]["sha256"], pn
        tip_in = check_tip_in(image, layout)
        caller = check_tip_in_control(image, layout, TIP_CONTROLS[pn])
        distance = check_distance(image, layout)
        print(f"{pn}: {tip_in} tip-in accounting, {caller} tip-in caller, "
              f"{distance} supplied-IRQ distance cases passed")
        if pn == "05293013AC":
            print(f"{pn}: {check_pulse_index(image)} crank pulse index cases passed")
            print(f"{pn}: {check_ic4_scaler_gate(image, 0x05)} IC4 scaler gate cases passed")
            print(f"{pn}: {check_ic4_to_group_sequence(image)} two-edge IC4 to IC1 sequence cases passed")
    sibling = "05293014AC"
    image = (ROOT / "roms" / f"{sibling}.bin").read_bytes()
    spec = json.loads((ROOT / "annotations" / "ports" / sibling / "stats.json").read_text(
        encoding="utf-8"
    ))
    assert hashlib.sha256(image).hexdigest() == spec["sha256"], sibling
    print(f"{sibling}: {check_ic4_scaler_gate(image, 0x81)} IC4 scaler gate cases passed")
    print(f"{sibling}: {check_ic4_to_group_sequence(image)} two-edge IC4 to IC1 sequence cases passed")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Check stock foreground knock threshold arithmetic with accepted IC1 updates."""

from dataclasses import dataclass
import hashlib
from itertools import product
import json

from stock_ic1_knock_audit import (
    CANDIDATE, CPU, IC1_DISPATCH, LAYOUTS, RAM_BASE, ROOT, Trace, decode,
    equates, ic1_cpu, run_ic1,
)


FOREGROUND = {
    "04887050": (0x0D26E, 0x1D3BA),
    "05293013AC": (0x0D3AE, 0x1551C),
}
RPM_LOW = 0x2000
RPM_HIGH = 0x3700
RPM_CASES = (0, 0x1FFE, 0x1FFF, 0x2000, 0x2001, 0x2300, 0x2B80, 0x3400,
             0x36FF, 0x3700, 0x3701, 0xFFFF)
NOISE_CASES = (
    (0x20, 0x64, 0x40, 0x48, 0x50),
    (0x64, 0x20, 0x40, 0x48, 0x50),
    (0x40, 0x40, 0x40, 0x40, 0x40),
    (0xC0, 0xB0, 0xB0, 0xC0, 0xC0),
)


@dataclass(frozen=True)
class Routine:
    call: int
    noise_reads: tuple[int, ...]
    lookup_call: int
    lookup: int
    table: int
    add_scratch: int


def locate(image, call, entry, addresses):
    jsr = decode(image, call)
    assert jsr.mn == "JSR" and jsr.target() == entry and jsr.size == 4
    instructions = []
    address = entry
    while address < entry + 0x90:
        instruction = decode(image, address)
        instructions.append(instruction)
        address += instruction.size
        if instruction.mn == "RTS":
            break
    assert instructions[-1].mn == "RTS"
    reads = [ins for ins in instructions if ins.mode == "IND8, Y"]
    assert [(ins.mn, dict(ins.vals)["ff"]) for ins in reads] == [
        ("LDAA", 0), ("LDAB", 1), ("SUBB", 0), ("LDAA", 0), ("CMPA", 1)
    ]
    store = next(index for index, ins in enumerate(instructions) if ins.mn == "STAA")
    assert dict(instructions[store].vals)["gggg"] == addresses["Scratch6"]
    load, _, lookup, add = instructions[store + 1:store + 5]
    assert load.mn == "LDX" and lookup.mn == "JSR" and add.mn == "ADDB"
    assert dict(add.vals)["gggg"] == addresses["Scratch6"]
    return Routine(call, tuple(ins.addr for ins in reads), lookup.addr, lookup.target(),
                   dict(load.vals)["jjkk"], add.addr)


def calibration_addend(image, routine, rpm):
    cpu = CPU(image, ram_size=0x800)
    cpu.a = rpm >> 8
    cpu.ix = routine.table
    cpu.call(routine.lookup, max_steps=200)
    return cpu.b


def interpolate(rpm, samples):
    if len(samples) == 1:
        return samples[0]
    first_high, first_low, last_low, last_high = samples
    magnitude = abs(first_high - first_low) * (rpm - RPM_LOW) // (RPM_HIGH - RPM_LOW)
    delta = magnitude if last_low < last_high else -magnitude
    return (last_low + delta) & 0xFF


def call_foreground(cpu, image, routine, before_step=None):
    start_sp = cpu.sp
    cpu.jump(routine.call)
    samples = []
    for _ in range(300):
        pc = cpu.pk << 16 | cpu.pc
        if pc == routine.call + 4:
            break
        if before_step is not None:
            before_step(pc)
        if pc in routine.noise_reads:
            address = cpu.ea(decode(image, pc))
            samples.append((address, cpu.mem[address]))
        cpu.step(pc)
    else:
        raise AssertionError("stock threshold call did not return")
    assert (cpu.sp, cpu.sk, cpu.reg20("Z")) == (start_sp, 0xF, RAM_BASE)
    assert CANDIDATE.isdisjoint(cpu.writes)
    return samples


def ordinary_cases(image, layout, addresses, routine):
    assert image[layout.rpm_table:layout.rpm_table + 10] == bytes.fromhex(
        "20 00 37 00 37 00 37 00 37 00"
    )
    assert image[routine.table:routine.table + 12] == bytes(
        (5, 0x80, 31, 10, 78, 24, 117, 42, 156, 83, 218, 160)
    )
    noise_base = RAM_BASE + layout.noise
    for rpm, values in product(RPM_CASES, NOISE_CASES):
        cpu = Trace(image)
        cpu.ram_word(addresses["EngineRpm"], rpm)
        cpu.ram_word(addresses["Scratch6"], 0xAA5A)
        cpu.mem[noise_base:noise_base + 5] = bytes(values)
        if rpm < RPM_LOW:
            offsets = (0,)
        elif rpm < RPM_HIGH:
            offsets = (1, 0, 0, 1)
        else:
            offsets = (4,)
        samples = [values[offset] for offset in offsets]
        expected = interpolate(rpm, samples)
        actual = call_foreground(cpu, image, routine)
        assert actual == list(zip((noise_base + offset for offset in offsets), samples)), rpm
        assert cpu.ram_byte(addresses["Scratch6"]) == expected
        assert cpu.ram_byte(addresses["Scratch7"]) == 0x5A
        assert cpu.ram_byte(addresses["KnockThresholdNow"]) == min(
            255, expected + calibration_addend(image, routine, rpm)
        )
        assert not set(range(noise_base, noise_base + 5)) & cpu.writes
    return len(RPM_CASES) * len(NOISE_CASES)


def accepted_updates(image, layout, addresses, routine):
    irq = int.from_bytes(image[0x82:0x84], "big")
    assert irq == 0x482A
    noise_base = RAM_BASE + layout.noise
    results = {}
    triggers = (*routine.noise_reads[1:], routine.lookup_call, routine.add_scratch, None)
    for (rpm, updated), (split, trigger) in product(
        ((0x2300, (0x35, 0x64)), (0x3400, (0x20, 0x57))), enumerate(triggers)
    ):
        cpu = ic1_cpu(image, layout, addresses, routine.call, cylinder=0, cam_phase=0)
        cpu.ram_byte(addresses["PACTL"], 0x80)

        def capture(time):
            cpu.ram_word(addresses["TIC1"], time)
            cpu.ram_word(addresses["TCNT"], time + 0x100)
            cpu.ram_word(addresses["TIC2"], time - 0x20)

        for phase in (0, 1):
            capture(0x8000 + 0x0800 * phase)
            run_ic1(cpu, irq, layout, IC1_DISPATCH[phase], layout.sample if not phase else None, ())
        cpu.ram_byte(addresses["Map"], 0x91)
        cpu.ram_word(addresses["EngineRpm"], rpm)
        cpu.ram_word(addresses["Scratch6"], 0xAA5A)
        original = (0x20, 0x64)
        cpu.mem[noise_base:noise_base + 2] = bytes(original)
        capture(0x9000)
        cpu.writes.clear()
        fired = False

        def inject(pc):
            nonlocal fired
            if pc != trigger:
                return
            assert not fired
            earlier_writes = cpu.writes.copy()
            scratch = cpu.ram_word(addresses["Scratch6"])
            run_ic1(cpu, irq, layout, IC1_DISPATCH[2], layout.learn, ())
            assert cpu.ram_word(addresses["Scratch6"]) == scratch
            assert {RAM_BASE + addresses[name] for name in ("Scratch6", "Scratch7")}.isdisjoint(
                cpu.writes
            )
            cpu.writes.update(earlier_writes)
            assert cpu.mem[noise_base:noise_base + 2] == bytes(updated)
            assert cpu.ram_word(addresses["EngineRpm"]) == rpm
            fired = True

        actual = call_foreground(cpu, image, routine, inject)
        assert fired == (trigger is not None)
        offsets = (1, 0, 0, 1)
        samples = [
            (updated if fired and index >= split else original)[offset]
            for index, offset in enumerate(offsets)
        ]
        assert actual == list(zip((noise_base + offset for offset in offsets), samples))
        expected = interpolate(rpm, samples)
        assert cpu.ram_byte(addresses["Scratch6"]) == expected
        assert cpu.ram_byte(addresses["Scratch7"]) == 0x5A
        threshold = cpu.ram_byte(addresses["KnockThresholdNow"])
        assert threshold == min(255, expected + calibration_addend(image, routine, rpm))
        results[rpm, split] = threshold

    # A phase-3 update between the first and second read of cell 0
    # produces a threshold distinct from either coherent endpoint.
    assert tuple(results[0x2300, index] for index in (0, 2, 6)) == (0x46, 0x48, 0x33)
    return len(results), len(results) - 2


def main():
    variants = json.loads((ROOT / "tools" / "variants.json").read_text(encoding="utf-8"))
    for pn, (call, entry) in FOREGROUND.items():
        image = (ROOT / "roms" / f"{pn}.bin").read_bytes()
        assert hashlib.sha256(image).hexdigest() == variants[pn]["sha256"]
        addresses, layout = equates(pn), LAYOUTS[pn]
        routine = locate(image, call, entry, addresses)
        stable = ordinary_cases(image, layout, addresses, routine)
        mixed, interrupts = accepted_updates(image, layout, addresses, routine)
        print(f"{pn}: {stable} threshold cases, {mixed} paired controls "
              f"({interrupts} accepted IC1 updates) passed")


if __name__ == "__main__":
    main()

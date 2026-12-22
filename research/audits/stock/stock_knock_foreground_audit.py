#!/usr/bin/env python3
"""Exercise the stock knock band producer and foreground retard publication."""

from dataclasses import dataclass
from itertools import product
import hashlib
import json

from stock_ic1_knock_audit import (
    CANDIDATE, IC1_DISPATCH, IC1_SIGNED_DIVISION_SITES, LAYOUTS, Trace, equates, ic1_cpu, run_ic1,
)
from stock_obd_reset_retention_audit import RAM_BASE, ROOT, decode


@dataclass(frozen=True)
class Foreground:
    band: int
    band_caller: int
    learn: int
    learn_caller: int
    cells: int
    load_scratch: int
    first_slot_read: int
    publish_sum: int
    calibration: int
    min_learning_coolant: int


FOREGROUND = {
    "04887050": Foreground(
        0x1D334, 0x0D272, 0x1D10C, 0x1BEDC, 0x0067,
        0x1D382, 0x1D1A6, 0x1D1B2, 0x1CCA, 0x1C61,
    ),
    "05293013AC": Foreground(
        0x15496, 0x0D3B2, 0x1526E, 0x14054, 0x0068,
        0x154E4, 0x15308, 0x15314, 0x1CE2, 0x1C79,
    ),
}
INITIAL_CELLS = bytes((-amount & 0xFF) for amount in (0, 1, 3, 4, 6) * 2)
MAP_THRESHOLD = 0x92
SLOT_DECAY_MASK = 0x1F
EVENT_COUNT_MASK = 0x3F
EVENTS_MIN = 6
SIGNAL_MIN = 8
LEARNING_STEP = 3
COLD_CUTOFF = 0x6E
LEARN_CUTOFF = 0x9B


def positions(cpu, address, size):
    start = RAM_BASE + address
    return bytes(cpu.mem[start:start + size])


def seed(cpu, address, values):
    start = RAM_BASE + address
    cpu.mem[start:start + len(values)] = values


def run_caller(cpu, caller, *, publish=False, irq_trigger=None, irq=None):
    """Execute a real stock JSR and its optional foreground publication."""
    cpu.stores.clear()
    cpu.writes.clear()
    cpu.reads.clear()
    initial_sp = cpu.sp
    cpu.jump(caller)
    for _ in range(400):
        pc = (cpu.pk << 16) | cpu.pc
        if pc == caller + 4:
            if publish:
                cpu.step(pc)
            break
        if pc == irq_trigger:
            irq(cpu)
            irq_trigger = None
        cpu.step(pc)
    else:
        raise AssertionError((caller, pc))
    assert irq_trigger is None
    assert cpu.sp == initial_sp and cpu.reg20("Z") == RAM_BASE and cpu.sk == 0xF
    assert CANDIDATE.isdisjoint(cpu.writes)


def expected_band(previous, rpm, load):
    for band, upper in enumerate((0x30, 0x50, 0x70, 0x90)):
        limit = upper + (2 if previous < 2 * band + 2 else 0)
        if rpm <= limit:
            break
    else:
        band = 4
    map_limit = MAP_THRESHOLD + (0x0A if previous & 1 == 0 else 0)
    return 2 * band + (load > map_limit)


def check_band(image, cfg, addresses, scratch):
    cpu = Trace(image)
    scratch6, scratch7 = scratch
    index = addresses["KnockLearnCellIndex"]
    computed = set()
    cases = 0
    for previous, rpm, load in product(range(10), range(256), (0x92, 0x93, 0x9C, 0x9D)):
        cpu.ram_byte(index, previous)
        cpu.ram_byte(addresses["EngineRpm"], rpm)
        cpu.ram_byte(addresses["Map"], load)
        cpu.ram_byte(scratch6, 0x9A)
        cpu.ram_byte(scratch7, 0xA9)
        run_caller(cpu, cfg.band_caller)
        expected = expected_band(previous, rpm, load)
        assert cpu.ram_byte(index) == cpu.ram_byte(scratch6) == expected
        assert cpu.ram_byte(scratch7) == 0xA9
        assert set(cpu.stores) == {(RAM_BASE + scratch6, 1), (RAM_BASE + index, 1)}
        computed.add(expected)
        cases += 1
    assert computed == set(range(10))
    return cases


def seed_learning(cpu, cfg, layout, addresses, index, rpm, load, coolant, slots, events, phase):
    for name, value in (
        ("KnockLearnCellIndex", index), ("EngineRpm", rpm), ("Map", load),
        ("KnockMapThreshold", MAP_THRESHOLD), ("CoolantTemp", coolant), ("KnockEventCount", events),
        ("MainLoopCounter", phase), ("SciLogFlags", 0xA0), ("KnockSignalLearn", 0x23),
        ("FaultSet06", 0), ("FaultSet0B", 0), ("Scratch6", 0x9A), ("Scratch7", 0xA9),
    ):
        cpu.ram_byte(addresses[name], value)
    seed(cpu, cfg.cells, INITIAL_CELLS)
    seed(cpu, layout.retard, bytes((*slots, 0, 0)))


def check_learning_case(cpu, cfg, layout, addresses, scratch, *, index, rpm, slots, events, phase,
                        coolant=LEARN_CUTOFF, load=MAP_THRESHOLD, fault=None):
    seed_learning(cpu, cfg, layout, addresses, index, rpm, load, coolant, slots, events, phase)
    if fault:
        cpu.ram_byte(addresses[fault], 8)
    run_caller(cpu, cfg.learn_caller, publish=True)
    assert positions(cpu, scratch[0], 2) == b"\x9A\xA9"
    assert {RAM_BASE + offset for offset in scratch}.isdisjoint(cpu.reads | cpu.writes)

    expected_writes = {addresses["KnockRetard"]}
    expected_cells = bytearray(INITIAL_CELLS)
    signal, expected_slots, event_count, log = 0x23, tuple(slots), events, 0xA0
    learned_access = set()
    retard = 0
    if fault:
        # The stock fallback scale is zero on these two images.
        expected_cells = bytearray(10)
        event_count, log = 0, 0x20
        # The ten cells are cleared by CLR 0,X (04887050 $1D134, 05293013AC $15296). CLR is write-only
        # (CPU16RM 8.2.2.2), so the fault path reads no learned cell; learned_access stays empty.
        expected_writes.update(range(cfg.cells, cfg.cells + 10))
        expected_writes.update(addresses[name] for name in ("KnockEventCount", "SciLogFlags", "LookupResult"))
    elif coolant < COLD_CUTOFF:
        expected_slots = (0, 0, 0, 0)
        signal, event_count, log = 0, 0, 0x20
        expected_writes.update(range(layout.retard, layout.retard + 4))
        expected_writes.update(addresses[name] for name in ("KnockSignalLearn", "KnockEventCount", "SciLogFlags"))
    else:
        signal = sum(slots)
        expected_writes.add(addresses["KnockSignalLearn"])
        if signal == 0:
            event_count, log = 0, 0x20
            expected_writes.update(addresses[name] for name in ("KnockEventCount", "SciLogFlags"))
        elif phase & EVENT_COUNT_MASK == 0:
            event_count = min(0xFF, events + 1)
            expected_writes.add(addresses["KnockEventCount"])
        if phase & SLOT_DECAY_MASK == 0:
            expected_slots = tuple(max(value - 1, 0) for value in slots)
            expected_writes.update(range(layout.retard, layout.retard + 4))
        if coolant >= LEARN_CUTOFF and load >= MAP_THRESHOLD:
            retard = INITIAL_CELLS[index]
            learned_access.add(RAM_BASE + cfg.cells + index)
            if event_count >= EVENTS_MIN and signal >= SIGNAL_MIN:
                cap = 4 if rpm == 28 else 6  # Exact calibration axes checked below.
                previous_retard = retard - 256 if retard >= 0x80 else retard
                retard = -min(cap, -previous_retard + LEARNING_STEP) & 0xFF
                expected_cells[index], event_count = retard, 0
                expected_writes.update((cfg.cells + index, addresses["KnockEventCount"], addresses["LookupResult"]))

    assert cpu.a == cpu.ram_byte(addresses["KnockRetard"]) == retard
    assert cpu.ram_byte(addresses["KnockSignalLearn"]) == signal
    assert cpu.ram_byte(addresses["KnockEventCount"]) == event_count
    assert cpu.ram_byte(addresses["SciLogFlags"]) == log
    assert positions(cpu, cfg.cells, 10) == expected_cells
    assert positions(cpu, layout.retard, 6) == bytes((*expected_slots, 0, 0))
    assert cpu.reads & set(range(RAM_BASE + cfg.cells, RAM_BASE + cfg.cells + 10)) == learned_access
    assert set(cpu.stores) == {(RAM_BASE + offset, 1) for offset in expected_writes}


def check_learning(image, cfg, layout, addresses, scratch):
    cpu = Trace(image)
    cases = 0
    for index, slots, events, phase, rpm in product(
        range(10), ((0, 0, 0, 0), (1, 1, 2, 3), (1, 1, 2, 4), (8, 8, 8, 8)),
        (5, 6), (0, 1, 0x20, 0x40), (28, 50),
    ):
        check_learning_case(
            cpu, cfg, layout, addresses, scratch, index=index, rpm=rpm,
            slots=slots, events=events, phase=phase,
        )
        cases += 1
    for coolant, load, fault, events in (
        (0x6D, 0x92, None, 6), (0x6E, 0x92, None, 6), (0x9A, 0x92, None, 0xFF),
        (0x9B, 0x91, None, 6), (0x9B, 0x92, "FaultSet06", 6),
        (0x9B, 0x92, "FaultSet0B", 6),
    ):
        check_learning_case(
            cpu, cfg, layout, addresses, scratch, index=3, rpm=50, slots=(2, 2, 2, 2),
            events=events, phase=0, coolant=coolant, load=load, fault=fault,
        )
        cases += 1
    return cases


def check_accepted_ic1(image, pn, cfg, layout, addresses, scratch):
    vector = int.from_bytes(image[0x82:0x84], "big")
    assert vector == 0x0482A
    minimum_sp = []
    for caller, trigger, expected_sum in (
        (cfg.band_caller, None, 0),
        (cfg.band_caller, cfg.load_scratch, 0),
        (cfg.learn_caller, None, 8),
        (cfg.learn_caller, cfg.first_slot_read, 16),
        (cfg.learn_caller, cfg.publish_sum, 8),
    ):
        learn = caller == cfg.learn_caller
        cpu = ic1_cpu(image, layout, addresses, caller, 1, 0)
        seed_learning(
            cpu, cfg, layout, addresses, 3, 28 if learn else 0x71,
            0xB2, LEARN_CUTOFF, (2, 2, 2, 2), 0, 1,
        )
        cpu.ram_byte(addresses["PACTL"], 0x80)
        cpu.ram_byte(addresses["KnockRetardMax"], 8)
        cpu.ram_byte(addresses["SciLogFlags"], 0)
        cpu.ram_byte(addresses["KnockSignalLearn"], 0)

        def irq(cpu):
            before = positions(cpu, scratch[0], 2)
            previous_reads = cpu.reads.copy()
            previous_writes = cpu.writes.copy()
            previous_stores = cpu.stores.copy()
            lowest_sp, divisions = run_ic1(
                cpu, vector, layout, IC1_DISPATCH[0], layout.sample, IC1_SIGNED_DIVISION_SITES[pn],
            )
            assert not divisions
            assert positions(cpu, scratch[0], 2) == before
            assert {RAM_BASE + offset for offset in scratch}.isdisjoint(cpu.writes)
            assert set(range(RAM_BASE + cfg.cells, RAM_BASE + cfg.cells + 10)).isdisjoint(cpu.writes)
            assert cpu.ram_byte(addresses["KnockLearnCellIndex"]) == 3
            assert positions(cpu, layout.retard, 4) == b"\x04" * 4
            cpu.reads.update(previous_reads)
            cpu.writes.update(previous_writes)
            cpu.stores[:0] = previous_stores
            minimum_sp.append(lowest_sp)

        run_caller(cpu, caller, publish=learn, irq_trigger=trigger, irq=irq)
        assert cpu.ram_byte(addresses["KnockSignalLearn"]) == expected_sum
        assert cpu.ram_byte(addresses["KnockLearnCellIndex"]) == (3 if learn else 5)
        assert cpu.ram_byte(scratch[0]) == (0x9A if learn else 5)
        assert cpu.ram_byte(scratch[1]) == 0xA9
        assert positions(cpu, cfg.cells, 10) == INITIAL_CELLS
        if learn:
            assert cpu.ram_byte(addresses["KnockRetard"]) == INITIAL_CELLS[3]
    assert len(minimum_sp) == 3
    return len(minimum_sp), min(minimum_sp)


def main():
    variants = json.loads((ROOT / "tools" / "variants.json").read_text(encoding="utf-8"))
    for pn, cfg in FOREGROUND.items():
        layout = LAYOUTS[pn]
        image = (ROOT / "roms" / f"{pn}.bin").read_bytes()
        assert len(image) == 0x20000 and hashlib.sha256(image).hexdigest() == variants[pn]["sha256"]
        assert image[0x031F] == 0xB0 and image[layout.cylinder_count] == 4
        assert image[cfg.min_learning_coolant] == LEARN_CUTOFF
        assert image[cfg.calibration - 0x0F] == SLOT_DECAY_MASK
        assert image[cfg.calibration:cfg.calibration + 24].hex() == (
            "92305070900a023f060300ff00226e01000802801c043206"
        )
        for caller, entry in ((cfg.band_caller, cfg.band), (cfg.learn_caller, cfg.learn)):
            instruction = decode(image, caller)
            assert instruction.mn == "JSR" and instruction.size == 4 and instruction.target() == entry
        publish = decode(image, cfg.learn_caller + 4)
        addresses = equates(pn)
        assert publish.mn == "STAA" and dict(publish.vals)["gggg"] == addresses["KnockRetard"]
        assert decode(image, cfg.load_scratch).mn == "LDAB"
        assert decode(image, cfg.first_slot_read).mn == "ADDA"
        assert decode(image, cfg.publish_sum).mn == "STAA"
        clear = {"04887050": 0x1D134, "05293013AC": 0x15296}[pn]
        assert decode(image, clear).mn == "CLR" and dict(decode(image, clear).vals) == {"ff": 0}
        scratch = (addresses["Scratch6"], addresses["Scratch7"])
        assert scratch == (0x01F6, 0x01F7)

        bands = check_band(image, cfg, addresses, scratch)
        learn = check_learning(image, cfg, layout, addresses, scratch)
        irqs, minimum_sp = check_accepted_ic1(image, pn, cfg, layout, addresses, scratch)
        print(f"{pn}: {bands} band cases, {learn} foreground learning cases, "
              f"{irqs} supplied accepted IC1 runs with two controls, lowest SP {minimum_sp:#06x}", flush=True)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Check native foreground, GPT/PIT and nested CCD stack frames together."""

from copy import deepcopy
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
import json

from stock_ic1_knock_audit import (
    CANDIDATE, IC1_DISPATCH, IC1_SIGNED_DIVISION_SITES, IRQ4_LAYOUTS, LAYOUTS,
    RAM_BASE, ROOT, STACK_END, STACK_START, context, decode, equates, ic1_cpu,
    receive_irq4, run_ic1, seed_ccd_receive, supply_ic1_capture,
)
from obd_enablement import CONFIG as OBD_OPTIONS


FOREGROUND = {"04887050": (0x0D11E, 0x1F156), "05293013AC": (0x0D25E, 0x1F16E)}
STACK_TOP = 0x87FE


@dataclass(frozen=True)
class Boundary:
    pc: int
    sp: int
    ipl: int
    stock_z: bool


def boundary(cpu):
    return Boundary(cpu.pk << 16 | cpu.pc, cpu.sp, (cpu.ccr() >> 5) & 7,
                    cpu.reg20("Z") == RAM_BASE)


def word(image, address):
    return int.from_bytes(image[address:address + 2], "big")


def prepare(pn, image, caller, row, status, diag, cam):
    eq, layout = equates(pn), LAYOUTS[pn]
    cpu = ic1_cpu(image, layout, eq, caller, 2 + bool(cam), cam)
    ic1 = word(image, 0x82)
    helpers = (layout.sample, None, layout.learn, None)
    for capture in range(7):
        phase = capture % 4
        supply_ic1_capture(cpu, eq, capture)
        run_ic1(cpu, ic1, layout, IC1_DISPATCH[phase], helpers[phase], IC1_SIGNED_DIVISION_SITES[pn])
    _, table, options, count = OBD_OPTIONS[pn]
    assert row < count
    option = options + 4 * row
    mask = image[option + 3]
    assert mask and image[word(image, option)] & mask == mask
    offset = word(image, table + 20 * row + 2)
    assert offset == eq[{0: "MonStatusCatBank1", 2: "MonStatusO2Resp1"}[row]]
    for name, value in {
        "EngineStateFlags": 0x90, "SystemTestMode": 0, "MainLoopCounter": 0,
        "DiagStatusFlags": diag, "O2HeaterSample": 0, "PitTickCounter": 1,
    }.items():
        cpu.ram_byte(eq[name], value)
    cpu.ram_word(eq["IoIrqStatus"], 8)
    cpu.ram_word(eq["Count3s"], 0x0020)
    cpu.ram_byte(offset, status)
    for address in CANDIDATE:
        cpu.mem[address] = address & 0xFF
    cpu.reads.clear()
    cpu.writes.clear()
    cpu.stores.clear()
    return cpu


def walk(cpu, resume, sp, *, before=None):
    trace = []
    for index in range(2400):
        here = boundary(cpu)
        if here.pc == resume and here.sp == sp:
            return trace
        if before is not None:
            before(index, here)
        trace.append(here)
        cpu.step(here.pc)
    raise AssertionError(("execution did not return", here, resume, sp))


def deepest(trace, ipl):
    eligible = [(index, here) for index, here in enumerate(trace) if here.ipl == ipl and here.stock_z]
    assert eligible
    depth = min(here.sp for _, here in eligible)
    at_depth = [index for index, here in eligible if here.sp == depth]
    return tuple(dict.fromkeys((eligible[0][0], at_depth[0], at_depth[-1])))


def reject_equal(cpu, vector):
    assert boundary(cpu).ipl == 3 and 0 <= vector <= 0xFFFF and vector % 2 == 0
    prior = context(cpu)
    try:
        cpu.enter_accepted_irq(vector, 3)
    except ValueError:
        assert context(cpu) == prior
    else:
        raise AssertionError("equal-level interrupt entered without an IPL drop")


def supplied_irq7(cpu, eq, vector):
    """Run one explicitly supplied IRQ7 frame on a copy of the live IRQ4 state."""
    assert boundary(cpu).ipl == 7
    trial = deepcopy(cpu)
    prior = context(trial)
    here = boundary(trial)
    live_start = 0xF0000 | (here.sp + 2)
    live = bytes(trial.mem[live_start:STACK_END])
    old_flags = trial.ram_word(eq["UnexpectedIrqFlags"])
    trial.writes.clear()
    raw = (here.pc + 6) & 0xFFFFF
    saved_ccr = (trial.ccr() & 0xFFF0) | (raw >> 16)
    trial._push_return(raw)
    trial.jump(vector)
    trace = walk(trial, here.pc, here.sp)
    end = min(point.sp for point in trace)
    assert here.sp - end == 10 and context(trial) == prior
    assert bytes(trial.mem[live_start:STACK_END]) == live
    assert trial.ram_word(eq["UnexpectedIrqFlags"]) == old_flags | 0x0800
    assert trial.ram_word(eq["UnexpectedEventContextWord0"]) == cpu.d
    assert trial.ram_word(eq["UnexpectedEventContextWord1"]) == saved_ccr
    context_writes = {RAM_BASE + eq[name] + lane
                      for name in ("UnexpectedIrqFlags", "UnexpectedEventContextWord0", "UnexpectedEventContextWord1")
                      for lane in (0, 1)}
    pin_writes = {RAM_BASE + eq[name] for name in ("PFPAR", "DDRF")}
    stack_writes = set(range((0xF0000 | end) + 2, live_start))
    assert trial.writes == stack_writes | context_writes | pin_writes
    assert CANDIDATE.isdisjoint(trial.writes)
    return end


def interrupt(pn, image, cpu, kind, *, receive_buffer, probe_irq7):
    eq, layout = equates(pn), LAYOUTS[pn]
    irq4, _, rx_buffer, deep_ic1 = IRQ4_LAYOUTS[pn]
    ic1, pit = word(image, 0x82), word(image, 0x70)
    assert ic1 == 0x0482A and irq4 == word(image, 0x28)
    prior = context(cpu)
    original = boundary(cpu)
    live_begin = 0xF0000 | (original.sp + 2)
    live = bytes(cpu.mem[live_begin:STACK_END])
    previous_writes = cpu.writes.copy()
    expected = seed_ccd_receive(cpu, eq, rx_buffer, receive_buffer, bool(receive_buffer))
    nested_sp = None
    irq4_snapshot = None

    def capture_irq4(active, _pc):
        nonlocal irq4_snapshot
        if boundary(active).ipl == 7 and (irq4_snapshot is None or active.sp < irq4_snapshot.sp):
            irq4_snapshot = deepcopy(active)

    before_irq4 = capture_irq4 if probe_irq7 else None

    if kind == "IC1":
        supply_ic1_capture(cpu, eq, 7)

        def inject(active, pc):
            nonlocal nested_sp
            if pc == deep_ic1 and nested_sp is None:
                reject_equal(active, pit)
                nested_sp = receive_irq4(active, irq4, expected, before_step=before_irq4)
                return nested_sp
            return None

        minimum, divisions = run_ic1(cpu, ic1, layout, IC1_DISPATCH[3], None,
                                    IC1_SIGNED_DIVISION_SITES[pn], before_step=inject)
        assert len(divisions) == 3
    else:
        control = deepcopy(cpu)
        control.enter_accepted_irq(pit, 3)
        trace = walk(control, original.pc, original.sp)
        target = deepest(trace, 3)[1]
        cpu.enter_accepted_irq(pit, 3)

        def inject(index, here):
            nonlocal nested_sp
            if index == target:
                assert here == trace[target]
                reject_equal(cpu, ic1)
                nested_sp = receive_irq4(cpu, irq4, expected, before_step=before_irq4)

        trace = walk(cpu, original.pc, original.sp, before=inject)
        minimum = min(nested_sp, min(here.sp for here in trace))

    assert nested_sp is not None and context(cpu) == prior
    assert bytes(cpu.mem[live_begin:STACK_END]) == live
    assert minimum >= (STACK_START & 0xFFFF)
    cpu.writes.update(previous_writes)
    if probe_irq7:
        assert irq4_snapshot is not None and irq4_snapshot.sp == nested_sp
        vector = word(image, 0x2E)
        assert vector == (0x0C658 if pn == "04887050" else 0x0C758)
        return minimum, supplied_irq7(irq4_snapshot, eq, vector)
    return minimum, None


def check(pn, image):
    caller, entry = FOREGROUND[pn]
    op = decode(image, caller)
    assert op.mn == "JSR" and op.target() == entry
    resume = caller + op.size
    minima = dict.fromkeys(("foreground", "IC1", "PIT", "supplied IRQ7"), STACK_TOP)
    counts = dict.fromkeys(("IC1", "PIT", "supplied IRQ7"), 0)
    for row, status, diag in product((0, 2), (0x80, 0xC8, 0xE9), (0, 0x80)):
        initial = prepare(pn, image, caller, row, status, diag, 0x20 if diag else 0)
        control = deepcopy(initial)
        path = walk(control, resume, STACK_TOP)
        minima["foreground"] = min(minima["foreground"], min(here.sp for here in path))
        cuts = deepest(path, 1)
        for index, kind in product(cuts, ("IC1", "PIT")):
            cpu = deepcopy(initial)
            result = None

            def inject(at, here):
                nonlocal result
                if at == index:
                    assert here == path[index]
                    result = interrupt(pn, image, cpu, kind, receive_buffer=bool(diag),
                                       probe_irq7=status == 0xC8 and diag == 0 and index == cuts[1])

            walk(cpu, resume, STACK_TOP, before=inject)
            assert result is not None and cpu.sk == 0xF and cpu.sp == STACK_TOP
            assert CANDIDATE.isdisjoint(cpu.reads | cpu.writes)
            assert all(cpu.mem[address] == address & 0xFF for address in CANDIDATE)
            lowest, abnormal = result
            minima[kind] = min(minima[kind], lowest)
            counts[kind] += 1
            if abnormal is not None:
                minima["supplied IRQ7"] = min(minima["supplied IRQ7"], abnormal)
                counts["supplied IRQ7"] += 1
        assert CANDIDATE.isdisjoint(control.reads | control.writes)
    assert minima["IC1"] < minima["foreground"] and minima["PIT"] < minima["foreground"]
    assert counts == {"IC1": 36, "PIT": 36, "supplied IRQ7": 4}
    assert tuple(minima.values()) == (0x87E2, 0x87A2, 0x87BE, 0x8798), (pn, minima)
    print(f"{pn}: 12 foreground controls, {counts}; lowest physical SP "
          + ", ".join(f"{kind} ${0xF0000 | sp:05X}" for kind, sp in minima.items()), flush=True)


def main():
    variants = json.loads((ROOT / "tools" / "variants.json").read_text(encoding="utf-8"))
    for pn in FOREGROUND:
        image = (ROOT / "roms" / f"{pn}.bin").read_bytes()
        assert len(image) == 0x20000 and sha256(image).hexdigest() == variants[pn]["sha256"]
        check(pn, image)


if __name__ == "__main__":
    main()

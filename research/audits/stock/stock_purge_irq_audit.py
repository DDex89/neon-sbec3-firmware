"""Offline stock interrupt controls at both live purge scratch bytes."""

from copy import deepcopy
from hashlib import sha256
from itertools import product
import json

from stock_ic1_knock_audit import (
    CANDIDATE, IC1_DISPATCH, IRQ4_LAYOUTS, LAYOUTS, RAM_BASE, ROOT, STACK_END,
    Trace, context, equates, ic1_cpu, supply_ic1_capture,
)
from stock_ccd_receive_audit import CcdFrame, receive
from stock_purge_ram_domain_audit import LAYOUT, analyze, pc20

WATCH = {0xF81F0, 0xF81F1}


def enter(cpu, irq, level):
    before, resume, sp = context(cpu), pc20(cpu), cpu.sp
    active = 0xF0000 + sp + 2
    old_stack = bytes(cpu.mem[active:STACK_END])
    cpu.writes.clear()
    cpu.reads.clear()
    cpu.enter_accepted_irq(irq, level)
    path = []
    deepest = cpu.sp
    for _ in range(1500):
        pc = pc20(cpu)
        if pc == resume and sp == cpu.sp:
            assert context(cpu) == before
            assert cpu.mem[active:STACK_END] == old_stack
            assert (WATCH | CANDIDATE).isdisjoint(cpu.writes)
            assert deepest >= 0x8700
            return path, sp - deepest
        path.append(pc)
        cpu.step(pc)
        deepest = min(deepest, cpu.sp)
    raise AssertionError((resume, irq, pc))


def pause(cpu, code, call, bases, offset, base, eq):
    """Run the foreground call and the native save to the selected cut."""
    cpu.ram_byte(eq["PurgeCellRichFlags"], 0x38)
    cpu.ram_byte(eq["CoolantTemp"], 0)
    for table in bases:
        table |= 0xF0000
        cpu.mem[table:table+0x0F] = b"\x30" * 0x0F
        cpu.mem[table+0x0F:table+0x11] = b"\x40\x38"
    cpu.set_ccr(0xA800)
    cpu.jump(call)
    initial_sp = cpu.sp
    cpu.step(call)
    for _ in range(900):
        if pc20(cpu) == offset and cpu.ram_word(0x01F0) == base:
            break
        assert pc20(cpu) in code
        cpu.step(pc20(cpu))
    else:
        raise AssertionError((call, base, offset, "native save not reached"))
    assert cpu.sp == initial_sp - 12
    assert cpu.mem[0xF81F0:0xF81F2] == base.to_bytes(2, "big")
    assert cpu.ccr() >> 5 & 7 == 0


def check_restore(cpu, restore, base):
    """Observe that the original low X and unchanged XK made it back."""
    for _ in range(6):
        if pc20(cpu) == restore:
            cpu.step(restore)
            assert cpu.reg20("X") == 0xF0000 | base
            return
        cpu.step(pc20(cpu))
    raise AssertionError("purge restore not reached")


def readword(image, address):
    return int.from_bytes(image[address:address+2], "big")


def check_other_gpt(image, code, call, bases, cuts, eq):
    """Check input-capture distance and ignition compare alongside live purge."""
    counts = {}
    for number, compare in ((0x43, None), (0x45, 0xFF916), (0x46, 0xFF918), (0x47, 0xFF91A)):
        vector = readword(image, 2 * number)
        qualifying_store_seen = False
        count = 0
        for cut, base, active in product(cuts, bases, (False, True)):
            cpu = Trace(image)
            pause(cpu, code, call, bases, cut, base, eq)
            for name, value in {
                "CrankSyncFlags": 0x44 if active else 0x04, "SparkFlags": 0x20,
                "SparkAdvanceD11": 0x70, "TCTL1": 0x3F, "TMSK1": 0xFF,
                "PORTGP": 0 if active else 4,
            }.items():
                cpu.ram_byte(eq[name], value)
            cpu.ram_word(eq["RefPeriod"], 0x0080)
            cpu.ram_word(eq["TIC3"], 0x1234)
            enter(cpu, vector, 3)
            if compare is None:
                distance = RAM_BASE + eq["DistancePulses"]
                assert (distance in cpu.writes) == active
            elif active:
                qualifying_store_seen |= {compare, compare + 1} <= cpu.writes
            else:
                assert {compare, compare + 1}.isdisjoint(cpu.writes)
            check_restore(cpu, cuts[-1], base)
            count += 1
        if compare is not None:
            assert qualifying_store_seen, (number, vector)
        counts[f"${number:02X}"] = count
    return counts


def check(pn, image):
    start, maximum, end, base1, base2, *_ = LAYOUT[pn]
    code, _, _, _, calls = analyze(image, start, maximum, end)
    call = max(calls)
    assert call >> 16 == 1
    bases = base1, base2
    cuts = [pc for pc in code if maximum < pc < end and code[pc].mn != "RTS"]
    assert [code[pc].mn for pc in cuts] == ["ABX", "CMPA", "BLE", "STAA", "LDX"]
    restore = cuts[-1]
    family = "04887050" if pn.startswith("048") else "05293013AC"
    eq = equates(family)
    irq4, _, rx_buffer, _ = IRQ4_LAYOUTS[family]
    sci = readword(image, 0x1FC)
    irq2 = readword(image, 0x24)
    ic1 = readword(image, 0x82)
    assert irq4 == readword(image, 0x28)
    # All SCI cases remain in the isolated interrupt vector. No parser runs.
    sci_cases, ccd_pairs, ic1_count, max_irq_bytes = 0, 0, 0, 0
    for cut, base in product(cuts, bases):
        for mode, index in product(("rx", "tx", "error"), range(256)):
            cpu = Trace(image)
            pause(cpu, code, call, bases, cut, base, eq)
            cpu.mem[RAM_BASE + eq["DiagBusFlags"]] = 0x80 if mode == "tx" else 0
            cpu.mem[RAM_BASE + eq["ObdRequestIndex"]] = 0xFF
            cpu.mem[RAM_BASE + eq["ObdRequestId"]] = index
            cpu.mem[RAM_BASE + eq["SciObdByte"]] = index
            cpu.mem[RAM_BASE + eq["SCSR_L"]] = 0x42 if mode == "error" else 0xC0
            cpu.mem[RAM_BASE + eq["SCDR_L"]] = 0
            _, used = enter(cpu, sci, 3)
            max_irq_bytes = max(max_irq_bytes, used)
            check_restore(cpu, restore, base)
            sci_cases += 1
        for pair in (False, True):
            cpu = Trace(image)
            pause(cpu, code, call, bases, cut, base, eq)
            active_frame = (cpu.sk << 16 | cpu.sp) + 2
            frame = bytes(cpu.mem[active_frame:STACK_END])
            cpu.ram_byte(eq["CcdBusFlags"], 0x80)
            cpu.ram_word(eq["IoIrqStatus"], 8)
            cpu.writes.clear()
            pending = [None, None]
            for _ in range(1 + pair):
                # Ordinary body status, through both CCD IRQ vectors.
                receive(cpu, eq, rx_buffer, pending, CcdFrame(0x10), irq4, irq2)
                ccd_pairs += 1
            assert (WATCH | CANDIDATE).isdisjoint(cpu.writes)
            assert bytes(cpu.mem[active_frame:STACK_END]) == frame
            check_restore(cpu, restore, base)
    slots = set()
    for cam, cylinder in product((0, 0x20), range(4)):
        ready = ic1_cpu(image, LAYOUTS[family], eq, 0x1000, cylinder, cam)
        ready.set_ccr(0xA800)
        for index in range(8):
            supply_ic1_capture(ready, eq, index)
            for cut, base in product(cuts, bases):
                cpu = deepcopy(ready)
                pause(cpu, code, call, bases, cut, base, eq)
                path, used = enter(cpu, ic1, 3)
                slots.update(set(path) & set(IC1_DISPATCH))
                max_irq_bytes = max(max_irq_bytes, used)
                check_restore(cpu, restore, base)
                ic1_count += 1
            enter(ready, ic1, 3)
    assert slots == set(IC1_DISPATCH)
    other_gpt = check_other_gpt(image, code, call, bases, cuts, eq)
    print(f"{pn}: {sci_cases} SCI, {ccd_pairs} CCD frames, {ic1_count} IC1 captures; "
          f"additional GPT entries by vector {other_gpt}; "
          f"largest observed SCI/IC1 additional stack {max_irq_bytes}; "
          "both MaxStore scratch lanes and native restore preserved", flush=True)


def main():
    for pn in LAYOUT:
        image = (ROOT / "roms" / f"{pn}.bin").read_bytes()
        path = ROOT / "annotations" / "ports" / pn / "stats.json"
        assert len(image) == 0x20000 and sha256(image).hexdigest() == json.loads(path.read_text())["sha256"]
        check(pn, image)


if __name__ == "__main__":
    main()

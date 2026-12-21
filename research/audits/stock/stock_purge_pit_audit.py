"""Trace ordinary PIT retirement while MaxStore has a live saved X word."""

import hashlib
from itertools import product
import json

from stock_bus_reference_audit import PIT_LAYOUTS
from stock_ic1_knock_audit import CANDIDATE, ROOT, Trace, context, decode, equates
from stock_purge_ram_domain_audit import LAYOUT, analyze, pc20


CALLERS = {
    "04887050": (0x11D6C, 0x11D9C, 0x0CFB8, 0x11FAE),
    "05293013AC": (0x11C8A, 0x11CBA, 0x0D0F8, 0x11ECC),
}
UNMASKED = {"rpm_unmask_zero", "rpm_unmask_divide"}


def advance(cpu, end):
    for _ in range(1500):
        pc = pc20(cpu)
        if pc == end:
            return
        cpu.step(pc)
    raise AssertionError(("prefix did not reach", hex(end), hex(pc)))


def ready(image, eq, family, replace, scenario):
    pit, countdown, heater = PIT_LAYOUTS[family]
    _, _, _, base1, base2, flags, ect, fault, _ = LAYOUT[family]
    tick, tx_countdown, heater_sample = scenario
    cpu = Trace(image)
    for base in (base1, base2):
        cpu.mem[0xF0000 + base:0xF0000 + base + 0x11] = b"\0" * 0x11
        cpu.mem[0xF0000 + base:0xF0000 + base + 0x0E] = bytes((0x20 if replace else 0x70,)) * 0x0E
        cpu.mem[0xF0000 + base + 0x0E:0xF0000 + base + 0x11] = b"\x40" * 3
    for offset, value in (
        (flags, 0x38), (ect, 0), (fault, 0), (eq["ControlFlags943"], 0x10),
        (eq["PitTickCounter"], tick), (countdown, tx_countdown), (heater, heater_sample),
        (eq["ADCSTAT"], 0x80), (eq["BatteryVolts2"], 0x9F), (eq["CcdBusFlags"], 0x80),
    ):
        cpu.ram_byte(offset, value)
    assert int.from_bytes(image[0x70:0x72], "big") == pit
    cpu.set_ccr(0x08E0)
    return cpu


def pit_case(cpu, pit, level, allowed):
    at_cut = context(cpu)
    live_start = ((cpu.sk << 16) | cpu.sp) + 2
    live = cpu.mem[live_start:0xF8800]
    original_writes = cpu.writes.copy()
    cpu.writes.clear()
    try:
        cpu.enter_accepted_irq(pit, level)
    except ValueError:
        assert not allowed and context(cpu) == at_cut and not cpu.writes
        cpu.writes.update(original_writes)
        return None
    assert allowed
    minimum = cpu.sp
    resume = at_cut[-2] << 16 | at_cut[-1]
    for _ in range(1200):
        here = pc20(cpu)
        if here == resume and cpu.sp == at_cut[5]:
            break
        cpu.step(here)
        minimum = min(minimum, cpu.sp)
    else:
        raise AssertionError(("PIT did not retire", hex(here), hex(resume)))
    assert context(cpu) == at_cut
    assert {0xF81F0, 0xF81F1}.isdisjoint(cpu.writes)
    assert CANDIDATE.isdisjoint(cpu.writes)
    assert cpu.mem[live_start:0xF8800] == live
    cpu.writes.update(original_writes)
    return minimum


def trace_case(image, eq, family, replace, scenario, origin, base, cut):
    _, max_store, end, *_ = LAYOUT[family]
    period_check, clear, reset_call, rpm_call = CALLERS[family]
    cpu = ready(image, eq, family, replace, scenario)
    allowed = origin in UNMASKED
    caller = reset_call if origin == "reset" else rpm_call
    if allowed:
        # Supply the documented post-period-computation state at the native IPL clear.
        unmask = decode(image, clear)
        assert unmask.mn == "ANDP" and dict(unmask.vals)["jjkk"] == 0xFF1F
        if origin == "rpm_unmask_divide":
            cpu.ix = 0x100
            cpu.d = 0x4000
        cpu.jump(clear)
        advance(cpu, caller)
    elif origin == "reset":
        cpu.jump(caller)
    else:
        assert decode(image, period_check).mn == "CLRD"
        period = 0x7F00 if origin == "rpm_long" else 0
        cpu.ram_word(eq["RefPeriod"], period)
        cpu.jump(period_check)
        advance(cpu, caller)
    count = 0
    min_sp = 0x87FE
    saved_x = None
    for _ in range(1200):
        pc = pc20(cpu)
        if pc == caller + 4 and cpu.sp == 0x87FE:
            assert CANDIDATE.isdisjoint(cpu.reads | cpu.writes)
            return count, min_sp
        if pc == max_store:
            saved_x = cpu.reg20("X")
        if cut is not None and count == 0 and pc == cut and saved_x == (0xF0000 | base):
            assert cpu.ram_word(0x1F0) == base
            min_sp = pit_case(cpu, PIT_LAYOUTS[family][0], 3, allowed)
            assert cpu.ram_word(0x1F0) == base
            count += 1
        assert (cpu.ccr() >> 5) & 7 == (0 if allowed else 7)
        cpu.step(pc)
        if pc == end - 6:
            assert cpu.reg20("X") == saved_x
    raise AssertionError(("purge call did not return", hex(pc)))


def main():
    for pn in LAYOUT:
        image = (ROOT / "roms" / f"{pn}.bin").read_bytes()
        metadata = ROOT / "annotations" / "ports" / pn / "stats.json"
        expected = json.loads(metadata.read_text(encoding="utf-8"))["sha256"]
        assert len(image) == 0x20000 and hashlib.sha256(image).hexdigest() == expected
        family = {"04887051": "04887050", "05293014AC": "05293013AC"}.get(pn, pn)
        eq = equates(family)
        start, max_store, end, base1, base2, *_ = LAYOUT[pn]
        code, _, _, _, callers = analyze(image, start, max_store, end)
        assert callers == list(CALLERS[family][2:])
        cuts = tuple(pc for pc in sorted(code) if max_store < pc < end and code[pc].mn != "RTS")
        assert tuple(code[pc].mn for pc in cuts) == ("ABX", "CMPA", "BLE", "STAA", "LDX")
        scenarios = ((0, 2, 1), (0, 2, 0), (0, 1, 0), (1, 1, 0), (2, 1, 0), (3, 1, 0))
        results = {}
        for origin in ("rpm_unmask_zero", "rpm_unmask_divide", "rpm_short", "rpm_long", "reset"):
            total = 0
            lowest_sp = 0x87FE
            for replace, scenario, base, cut in product((False, True), scenarios, (base1, base2), cuts):
                if code[cut].mn == "STAA" and not replace:
                    continue
                n, sp = trace_case(image, eq, family, replace, scenario, origin, base, cut)
                assert n == 1, (family, origin, replace, scenario, base, cut)
                assert (sp is not None) == (origin in UNMASKED)
                lowest_sp = min(lowest_sp, sp or 0x87FE)
                total += n
            results[origin] = (total, f"$F{lowest_sp:04X}")
        print(pn, results, flush=True)


if __name__ == "__main__":
    main()

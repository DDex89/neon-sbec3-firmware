#!/usr/bin/env python3
"""CalcEngineRpm's IPL-7 leak at a stall, at key-off, at rekey and in an overrev, on exact 05269854 (stock against
a model-only fix).

CalcEngineRpm raises the mask to IPL 7 and two branches skip the ANDP that lowers it again
(docs/en/calcengine-rpm-mask.md): the stopped value (RefPeriod >= $7F00) and the low-period
branch (7812 rpm and above). With the ASD relay flag clear, the routine then returns at IPL 7 and
the main loop runs masked until a later ANDP. This audit runs the full firmware (Reset, main loop,
PIT, GPT; CPU16RM timing with the SBEC3 wait states) on the exact stock image and on the same
image with a model-only fix: the join at $11DB0 (TDE / ADDD >EngineRpm) calls a helper that runs
ANDP #$FF1F and the two displaced instructions (6 hook bytes, 14 helper bytes in the erased
$10E80). The fix is not a proposal of bytes for a car; it is the control that shows what the leak
changes.

Cases (800 rpm crank/cam profile of tools/crank_cam_fixture.py, from power-on; clock 16.000 MHz):
  stall    engine stops with the key on; 3 s after the last reference (the ASD relay drops on its
           own timer)
  keyoff   key off while running; the references stop 0.3 s later; power-down runs to its key
           wait, the key comes back (the shutdown audit's "full" scenario) and Reset runs to MainLoop
  cancel   engine stopped, key off for four main calls and back on before power-down qualifies
  overrev  800 rpm start, then a ramp to 8000 rpm (above the 7812 rpm low-period threshold and the
           6720 rpm fuel cut, as in a missed downshift) held for 40 cycles; reports the IC1
           overruns, the IC1 interrupts against the crank edges and the windows during the hold

Per case and image: the masked foreground windows opened inside CalcEngineRpm ($11D60-$11DCF),
the longest of any other context, PIT interrupts against the PIT period (lost ticks), IC1
overruns, and the power-down sequence (main calls, qualification, polls, checksum stores, the
NV checksum words, Reset markers). The fix may change the windows; the audit reports whether it
changes anything else.

    python3 tools/stock_rpm_mask_keyoff_audit.py [--json out.json] [--case stall keyoff cancel overrev]
                                                                      # needs build/05269854.bin
"""
import argparse
import json
import sys
from copy import deepcopy
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import crank_cam_fixture as ccf                                   # noqa: E402
import stock_05269854_shutdown_audit as sd                         # noqa: E402

# The system clock of docs/en/architecture.md (SYNCR $7F80, 16.000 MHz, TCNT 1 us). The shutdown
# audit assumes 2^24 Hz; with that clock an "8000 rpm" timeline reaches the ECU as 7629 rpm
# (RefPeriod $000F5C), below the 7812 rpm threshold, so this audit sets its own clock.
PN, FSYS = sd.PN, int(ccf.FSYS)
sd.FSYS = FSYS
ORP_AT = 0x11D60                 # ORP #$00E0 in CalcEngineRpm
CALC_SPAN = (0x11D60, 0x11DD0)   # a window opened inside CalcEngineRpm (the model names it by the next pc)
JOIN, HELPER = 0x11DB0, 0x10E80
JOIN_BYTES = bytes.fromhex("277b37e10306")            # TDE ; ADDD >EngineRpm,Z
HOOK = bytes.fromhex("fa010e80274c")                   # JSR $10E80 ; NOP
HELPER_BYTES = bytes.fromhex("373aff1f") + JOIN_BYTES + bytes.fromhex("27f7")   # ANDP ; TDE ; ADDD ; RTS
RELAY_FLAGS, RELAY_MASK = 0x47E, 0x18                  # ControlFlags943 bits 4/3: ASD and fuel pump off
REF_PERIOD = 0x363
WINDOW_MIN_US = 50


def fixed_image(stock):
    img = bytearray(stock)
    assert img[JOIN:JOIN + 6] == JOIN_BYTES and all(b == 0xFF for b in img[HELPER:HELPER + 0x60])
    img[JOIN:JOIN + 6] = HOOK
    img[HELPER:HELPER + len(HELPER_BYTES)] = HELPER_BYTES
    hdr = int.from_bytes(img[0x202:0x204], "big")
    img[hdr + 13] = (img[hdr + 13] + img[hdr + 3] - sum(img)) & 0xFF
    assert sum(img) & 0xFF == img[hdr + 3]
    return bytes(img)


class MaskBench(sd.ShutdownBench):
    """ShutdownBench with CPU16RM timing and a log of masked windows and relay flag changes."""

    def __init__(self, *a):
        super().__init__(*a)
        self.timing = ccf.Timing()
        self.windows = []                      # (start clk, clocks, context)
        self.relay_log = []                    # (clk, flags)
        self.events = []

    def mask_track(self, ip, pc):
        since, ctx = self.mask_since, self.mask_ctx
        super().mask_track(ip, pc)
        if since is not None and self.mask_since is None:
            d = self.clk - since
            if d * 1e6 / FSYS >= WINDOW_MIN_US:
                self.windows.append((since, d, ctx))

    def wb(self, address, value):
        before = self.mem[address] if address == 0xF8000 + RELAY_FLAGS else None
        super().wb(address, value)
        if before is not None and (before ^ value) & RELAY_MASK:
            self.relay_log.append((self.clk, value & RELAY_MASK))


def bench(image, profile, cycles, points=None):
    timeline = ccf.Timeline(points or [(0, 800), (720 * max(cycles, 1), 800)], FSYS)
    pins, edges = ccf.edges_from_profile(profile, 1, 1, 0, timeline, 0, max(cycles, 1))
    cpu = MaskBench(image, timeline, pins, edges)
    cpu.ram_word(6, 1)
    assert cpu.boot(FSYS // 2) == sd.MAIN
    return cpu


def pit_vector(cpu):
    vs = {v for v, _, _ in cpu.isr_log} - {0x40, 0x41}
    return max(vs, key=lambda v: sum(1 for x, _, _ in cpu.isr_log if x == v)) if vs else None


def summary(cpu, t0, t1, label):
    us = lambda c: round(c * 1e6 / FSYS, 1)
    win = [(s, d, c) for s, d, c in cpu.windows if t0 <= s < t1]
    in_calc = lambda c: c.startswith("fg $") and CALC_SPAN[0] <= int(c[4:9], 16) < CALC_SPAN[1]
    calc = [d for s, d, c in win if in_calc(c)]
    other = {}
    for s, d, c in win:
        if not in_calc(c):
            other[c] = max(other.get(c, 0), d)
    vec = pit_vector(cpu)
    return dict(
        case=label,
        span_ms=round((t1 - t0) * 1e3 / FSYS, 1),
        calc_windows=len(calc), calc_max_us=us(max(calc)) if calc else 0.0,
        calc_masked_ms=round(sum(calc) * 1e3 / FSYS, 2),
        other_max_us={k: us(v) for k, v in sorted(other.items(), key=lambda x: -x[1])[:4]},
        pit_vector="$%02X" % vec if vec is not None else None,
        ic1_overruns=cpu.ic1_overruns,
        relay=[(round((c - t0) * 1e3 / FSYS, 1), f) for c, f in cpu.relay_log if t0 <= c < t1])


def pit_count(cpu, vec):
    return sum(1 for v, _, _ in cpu.isr_log if v == vec)


def case_stall(image, profile):
    cpu = bench(image, profile, 40)
    last = max(t for t, pin, _, _ in cpu.edges if pin == "crank")
    assert not cpu.run(last)
    vec = pit_vector(cpu)
    n0 = pit_count(cpu, vec)
    assert not cpu.run(last + 3 * FSYS)
    s = summary(cpu, last, last + 3 * FSYS, "stall")
    st = summary(cpu, cpu.t0, cpu.t0 + FSYS, "start")
    s["start_calc_max_us"], s["start_calc_windows"] = st["calc_max_us"], st["calc_windows"]
    s["pit_entries"] = pit_count(cpu, vec) - n0
    s["asd_off_ms"] = next((round((c - last) * 1e3 / FSYS, 1) for c, f in cpu.relay_log if c >= last and f == RELAY_MASK), None)
    return s


def case_keyoff(image, profile):
    cpu = bench(image, profile, 40)
    last = max(t for t, pin, _, _ in cpu.edges if pin == "crank")
    t_off = last - int(0.3 * FSYS)
    assert not cpu.run(t_off)
    vec = pit_vector(cpu)
    n0 = pit_count(cpu, vec)
    cpu.scenario, cpu.off = "full", True
    assert cpu.run(cpu.clk + 12 * FSYS, stop_pc=sd.RESET), dict(cpu.counts)
    t_reset = cpu.clk
    nv = bytes(cpu.mem[sd.NV_START:sd.NV_END])
    assert cpu.run(cpu.clk + FSYS, stop_pc=sd.MAIN)
    s = summary(cpu, t_off, cpu.clk, "keyoff")
    s["pit_entries"] = pit_count(cpu, vec) - n0
    s.update(reset_ms=round((t_reset - t_off) * 1e3 / FSYS, 1),
             counts={k: cpu.counts[k] for k in sorted(cpu.counts)},
             checksums=[("$%05X" % p, "$%04X" % w, "$%02X" % f) for p, w, f in cpu.checksums],
             markers=["$%04X" % m for m in cpu.marker], nv_sha=sha256(nv).hexdigest()[:16])
    return s


def case_cancel(image, profile):
    cpu = bench(image, profile, 12)
    last = max(t for t, pin, _, _ in cpu.edges if pin == "crank")
    assert not cpu.run(last + FSYS // 4)
    t0 = cpu.clk
    vec = pit_vector(cpu)
    n0 = pit_count(cpu, vec)
    cpu.scenario, cpu.off = "cancel", True
    assert not cpu.run(cpu.clk + FSYS // 2)
    s = summary(cpu, t0, cpu.clk, "cancel")
    s["pit_entries"] = pit_count(cpu, vec) - n0
    s.update(counts={k: cpu.counts[k] for k in sorted(cpu.counts)}, qualified=cpu.shutdown_started,
             markers=["$%04X" % m for m in cpu.marker])
    return s


def case_overrev(image, profile):
    points = [(0, 800), (720 * 8, 800), (720 * 20, 8000), (720 * 60, 8000)]
    cpu = bench(image, profile, 60, points)
    hold = cpu.t0 + int(ccf.Timeline(points, FSYS).clk(720 * 20))
    crank = sorted(t for t, pin, _, _ in cpu.edges if pin == "crank")
    assert not cpu.run(hold)
    o0, r0 = cpu.ic1_overruns, sum(1 for v, _, _ in cpu.isr_log if v == 0x41)
    assert not cpu.run(crank[-1] + FSYS // 100)
    s = summary(cpu, hold, cpu.clk, "overrev")
    s["ic1_overruns"] = cpu.ic1_overruns - o0
    s["ic1_entries"] = sum(1 for v, _, _ in cpu.isr_log if v == 0x41) - r0
    s["crank_edges"] = sum(1 for t in crank if hold <= t < cpu.clk)
    return s


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--json", type=Path)
    p.add_argument("--case", nargs="*", default=["stall", "keyoff", "cancel", "overrev"])
    a = p.parse_args()
    stock = (ROOT / "build" / f"{PN}.bin").read_bytes()
    assert sha256(stock).hexdigest() == sd.SHA256
    profile = json.loads(Path(ccf.DEFAULT_PROFILE).read_text())
    images = {"stock": stock, "fixed (model only)": fixed_image(stock)}
    run = {"stall": case_stall, "keyoff": case_keyoff, "cancel": case_cancel, "overrev": case_overrev}
    out = []
    for case in a.case:
        for name, img in images.items():
            r = run[case](img, profile)
            r["image"] = name
            out.append(r)
            print(json.dumps(r), flush=True)
    same = []
    for case in a.case:
        s, f = [r for r in out if r["case"] == case]
        keys = [k for k in s if k not in ("image", "calc_windows", "calc_max_us", "calc_masked_ms", "other_max_us", "span_ms",
                                          "reset_ms", "relay", "pit_entries", "start_calc_max_us", "start_calc_windows", "asd_off_ms",
                                          "ic1_overruns", "ic1_entries")]
        diff = {k: (s[k], f[k]) for k in keys if s[k] != f[k]}
        same.append((case, diff))
        print("%s: outside the masked windows and timing, stock and fix %s" % (case, "agree" if not diff else "differ: %s" % diff))
    if a.json:
        a.json.write_text(json.dumps(dict(part=PN, window_min_us=WINDOW_MIN_US, results=out), indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

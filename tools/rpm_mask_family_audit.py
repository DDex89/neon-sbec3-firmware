#!/usr/bin/env python3
"""CalcEngineRpm's IPL-7 leak on every 128 KiB family: start, stall, key-off and rekey, a cancelled
key-off and an overrev, each on the exact stock image and on the same image with a model-only fix.

The detailed audit of 05269854 is tools/stock_rpm_mask_keyoff_audit.py; it knows the power-down
code of that image address by address. This audit needs no such addresses and runs on 04887050,
05269854, 05293013AC, 05007038 and 05293148AA (docs/en/calcengine-rpm-mask.md):

  fix     found in each image: in CalcEngineRpm the BCC after CPE #$7F00 jumps to the join past
          ANDP #$FF1F (the low-period BLS lands just before it). The instructions at the join
          (TDE / ADDD EngineRpm) move into a helper in an erased block (in the same bank where there
          is one) that runs
          ANDP #$FF1F first; the join gets JSR helper (and NOPs), the checksum is corrected.
          A model-only control, not bytes for a car.
  key     IoInputs0 ($0800) bit 3 read as set while the key is off (as in the 05269854 audits).
  relays  ControlFlags943 bits 4 and 3 (ASD and fuel pump relay, off when set).

Cases (800 rpm crank/cam profile of tools/crank_cam_fixture.py from power-on, CPU16RM timing,
16.000 MHz):
  stall    12 cycles, then 1.5 s after the last reference with the key on (the ASD relay drops
           on its own timer, 0.79 s on 05269854); the first second gives the start windows
  keyoff   12 cycles; key off 0.3 s before the last reference, back on 3 s later (after the
           2.06 s power-down hold of 05269854, in its key wait); runs to Reset and on to MainLoop
  cancel   engine stopped, key off for 50 ms, then on; 0.5 s
  overrev  800 rpm start, ramp to 8000 rpm (above the 7812 rpm low-period threshold), held 40 cycles

Reported per case and image: masked foreground windows opened inside CalcEngineRpm (50 us or
longer), IC1 overruns and entries against crank edges, relay flag changes, Reset entries, the
ResetCheckWord marker at each Reset and at the end. Stock and fix must agree on everything but the
windows and the interrupt counts.

    python3 tools/rpm_mask_family_audit.py [--pn 04887050 ...] [--case stall keyoff cancel overrev]
                                           [--json out.json]          # needs build/<pn>.bin
"""
import argparse
import json
import os
import re
import sys
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import crank_cam_fixture as ccf  # noqa: E402

FSYS = int(ccf.FSYS)
PARTS = ("04887050", "05269854", "05293013AC", "05007038", "05293148AA")
KEY_INPUT, KEY_BIT = 0xF8800, 0x08
RELAY_MASK = 0x18
WINDOW_MIN_US = 50
NOP, RTS, ANDP = bytes.fromhex("274c"), bytes.fromhex("27f7"), bytes.fromhex("373aff1f")


def routine_spans(pn):
    """name -> (start, end) from the '; Name ($xxxxx)' headers of the sources."""
    heads = []
    d = ROOT / "src" / pn
    for f in sorted(os.listdir(d)):
        if re.match(r"bank\d\.asm$", f):
            for line in open(d / f, encoding="utf-8"):
                m = re.match(r"; (\w+) \(\$([0-9A-F]{5})\)\s*$", line)
                if m:
                    heads.append((int(m.group(2), 16), m.group(1)))
    heads.sort()
    return {n: (a, heads[i + 1][0] if i + 1 < len(heads) else a + 0x400) for i, (a, n) in enumerate(heads)}


def find_fix(image, pn):
    """Join, displaced bytes and helper address of the model-only fix in this image."""
    spans = routine_spans(pn)
    a, end = spans["CalcEngineRpm"]
    orp = andp = join = None
    while a < end:
        ins = ccf.decode(image, a)
        raw = image[a:a + ins.size]
        if raw == bytes.fromhex("373b00e0") and orp is None:
            orp = a
        if raw == ANDP and andp is None:
            andp = a
        if ins.mn == "CPE" and dict(ins.vals).get("jjkk") == 0x7F00 and join is None:
            nxt = ccf.decode(image, a + ins.size)
            assert nxt.mn == "BCC", (pn, nxt.mn)
            join = nxt.target()
        a += ins.size
    assert orp and andp and join and andp < join < end, (pn, orp, andp, join)
    moved, b = b"", join
    while len(moved) < 4:
        ins = ccf.decode(image, b)
        assert ins.mn in ("TDE", "ADDD"), (pn, ins.mn)
        moved += image[b:b + ins.size]
        b += ins.size
    # an erased block for the helper, word aligned: in the bank of the join if there is one,
    # else anywhere in the code above $08000 (JSR takes a 20-bit address)
    bank = join & 0xF0000
    need = len(ANDP) + len(moved) + len(RTS)
    helper = None
    for lo, hi in ((bank + 0x100, bank + 0x10000), (0x8000, len(image))):
        for h in range(lo, min(hi, len(image)) - 0x60, 0x10):
            if all(x == 0xFF for x in image[h - 0x40:h + 0x60]):
                helper = h
                break
        if helper is not None:
            break
    assert helper is not None and need <= 0x30, pn
    return dict(orp=orp, andp=andp, join=join, moved=moved, helper=helper, span=spans["CalcEngineRpm"],
                reset=spans["Reset"][0])


def fixed_image(stock, fx):
    img = bytearray(stock)
    j, moved, h = fx["join"], fx["moved"], fx["helper"]
    hook = bytes([0xFA, (h >> 16) & 0x0F, (h >> 8) & 0xFF, h & 0xFF])
    hook += NOP * ((len(moved) - len(hook)) // 2)
    assert len(hook) == len(moved)
    img[j:j + len(moved)] = hook
    helper = ANDP + moved + RTS
    img[h:h + len(helper)] = helper
    hdr = int.from_bytes(img[0x202:0x204], "big")
    assert sum(stock) & 0xFF == stock[hdr + 3]
    img[hdr + 13] = (img[hdr + 13] + img[hdr + 3] - sum(img)) & 0xFF
    assert sum(img) & 0xFF == img[hdr + 3]
    return bytes(img)


class AuditBench(ccf.Bench):
    """Bench with a key input, masked window and relay logs, Reset entries."""

    def setup(self, fx, eq):
        self.off = False
        self.fx = fx
        self.relay_addr = 0xF8000 + eq["ControlFlags943"]
        self.marker_addr = eq["ResetCheckWord"]
        self.windows, self.relay_log, self.resets = [], [], []

    def rb(self, address):
        value = super().rb(address)
        if address == KEY_INPUT:
            return (value & ~KEY_BIT) | (KEY_BIT if self.off else 0)
        return value

    def wb(self, address, value):
        before = self.mem[address] if address == self.relay_addr else None
        super().wb(address, value)
        if before is not None and (before ^ value) & RELAY_MASK:
            self.relay_log.append((self.clk, value & RELAY_MASK))

    def mask_track(self, ip, pc):
        since, ctx = self.mask_since, self.mask_ctx
        super().mask_track(ip, pc)
        if since is not None and self.mask_since is None:
            d = self.clk - since
            if d * 1e6 / FSYS >= WINDOW_MIN_US:
                self.windows.append((since, d, ctx))

    def step(self, pc):
        if pc == self.fx["reset"]:
            self.resets.append((self.clk, self.ram_word(self.marker_addr)))
        super().step(pc)


def bench(image, pn, fx, profile, cycles, points=None):
    eq = ccf.labels(pn)
    tl = ccf.Timeline(points or [(0, 800), (720 * max(cycles, 1), 800)], FSYS)
    pins, edges = ccf.edges_from_profile(profile, 1, 1, 0, tl, 0, max(cycles, 1))
    cpu = AuditBench(image, eq, pins, edges, tl, 0, {}, FSYS, 1.0, "rm")
    cpu.setup(fx, eq)
    cpu.ram_word(eq["ResetCheckWord"], 1)
    cpu.main = cpu.boot(FSYS // 2)
    cpu.resets = []
    return cpu


def summary(cpu, t0, t1, label):
    us = lambda c: round(c * 1e6 / FSYS, 1)
    lo, hi = cpu.fx["span"]
    def in_calc(c):
        m = re.match(r"fg \$([0-9A-F]{5})", c)
        return bool(m) and lo <= int(m.group(1), 16) < hi
    calc = [d for s, d, c in cpu.windows if t0 <= s < t1 and in_calc(c)]
    return dict(case=label, calc_windows=len(calc), calc_max_us=us(max(calc)) if calc else 0.0,
                calc_masked_ms=round(sum(calc) * 1e3 / FSYS, 2),
                relay=[(round((c - t0) * 1e3 / FSYS, 1), f) for c, f in cpu.relay_log if t0 <= c < t1],
                resets=[(round((c - t0) * 1e3 / FSYS, 1), "$%04X" % m) for c, m in cpu.resets if t0 <= c < t1])


def last_crank(cpu):
    return max(t for t, pin, _, _ in cpu.edges if pin == "crank")


def case_stall(image, pn, fx, profile):
    cpu = bench(image, pn, fx, profile, 12)
    last = last_crank(cpu)
    o0 = cpu.ic1_overruns
    assert not cpu.run(last + 3 * FSYS // 2)
    s = summary(cpu, last, last + 3 * FSYS // 2, "stall")
    st = summary(cpu, cpu.t0, cpu.t0 + FSYS, "start")
    s.update(start_calc_windows=st["calc_windows"], start_calc_max_us=st["calc_max_us"],
             ic1_overruns=cpu.ic1_overruns - o0)
    return s


def case_keyoff(image, pn, fx, profile):
    cpu = bench(image, pn, fx, profile, 12)
    last = last_crank(cpu)
    t_off = last - int(0.3 * FSYS)
    assert not cpu.run(t_off)
    o0 = cpu.ic1_overruns
    cpu.off = True
    cpu.run(t_off + 3 * FSYS)
    cpu.off = False
    n = len(cpu.resets)
    t_end = cpu.clk + 12 * FSYS
    while len(cpu.resets) == n and cpu.clk < t_end:
        cpu.run(min(cpu.clk + FSYS // 10, t_end))
    reached_reset = len(cpu.resets) > n
    reached_main = bool(reached_reset and cpu.run(cpu.clk + 2 * FSYS, stop_pc=cpu.main))
    s = summary(cpu, t_off, cpu.clk, "keyoff")
    s.update(ic1_overruns=cpu.ic1_overruns - o0, reached_main=reached_main,
             marker_end="$%04X" % cpu.ram_word(cpu.marker_addr))
    return s


def case_cancel(image, pn, fx, profile):
    cpu = bench(image, pn, fx, profile, 12)
    last = last_crank(cpu)
    assert not cpu.run(last + FSYS // 4)
    t0 = cpu.clk
    cpu.off = True
    assert not cpu.run(t0 + FSYS // 20)
    cpu.off = False
    assert not cpu.run(t0 + FSYS // 2)
    s = summary(cpu, t0, cpu.clk, "cancel")
    s["marker_end"] = "$%04X" % cpu.ram_word(cpu.marker_addr)
    return s


def case_overrev(image, pn, fx, profile):
    points = [(0, 800), (720 * 8, 800), (720 * 20, 8000), (720 * 60, 8000)]
    cpu = bench(image, pn, fx, profile, 60, points)
    hold = cpu.t0 + int(ccf.Timeline(points, FSYS).clk(720 * 20))
    crank = sorted(t for t, pin, _, _ in cpu.edges if pin == "crank")
    assert not cpu.run(hold)
    o0, r0 = cpu.ic1_overruns, sum(1 for v, _, _ in cpu.isr_log if v == 0x41)
    assert not cpu.run(crank[-1] + FSYS // 100)
    s = summary(cpu, hold, cpu.clk, "overrev")
    s.update(ic1_overruns=cpu.ic1_overruns - o0,
             ic1_entries=sum(1 for v, _, _ in cpu.isr_log if v == 0x41) - r0,
             crank_edges=sum(1 for t in crank if hold <= t < cpu.clk))
    return s


CASES = {"stall": case_stall, "keyoff": case_keyoff, "cancel": case_cancel, "overrev": case_overrev}
TIMING_KEYS = {"calc_windows", "calc_max_us", "calc_masked_ms", "start_calc_windows", "start_calc_max_us",
               "ic1_overruns", "ic1_entries", "image", "pn"}


def agree(s, f):
    """Differences other than the windows and the interrupt counts (relay and Reset times to 1 ms)."""
    diff = {}
    for k in s:
        if k in TIMING_KEYS:
            continue
        a, b = s[k], f[k]
        if k in ("relay", "resets"):
            same = len(a) == len(b) and all(x[1] == y[1] and abs(x[0] - y[0]) <= 1.0 for x, y in zip(a, b))
        else:
            same = a == b
        if not same:
            diff[k] = (a, b)
    return diff


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--pn", nargs="*", default=list(PARTS))
    p.add_argument("--case", nargs="*", default=list(CASES))
    p.add_argument("--json", type=Path)
    a = p.parse_args()
    profile = json.loads(Path(ccf.DEFAULT_PROFILE).read_text())
    out = []
    for pn in a.pn:
        stock = (ROOT / "build" / f"{pn}.bin").read_bytes()
        fx = find_fix(stock, pn)
        images = {"stock": stock, "fixed (model only)": fixed_image(stock, fx)}
        print("%s: ORP $%05X, ANDP $%05X, join $%05X (%s), helper $%05X; stock %s" % (
            pn, fx["orp"], fx["andp"], fx["join"], fx["moved"].hex(), fx["helper"],
            sha256(stock).hexdigest()[:16]), flush=True)
        for case in a.case:
            rows = []
            for name, img in images.items():
                r = CASES[case](img, pn, fx, profile)
                r.update(pn=pn, image=name)
                rows.append(r)
                print(json.dumps(r), flush=True)
            d = agree(*rows)
            print("%s %s: outside the windows and interrupt counts stock and fix %s" % (
                pn, case, "agree" if not d else "differ: %s" % d), flush=True)
            out.extend(rows)
            out.append(dict(pn=pn, case=case, agree=not d, diff={k: list(v) for k, v in d.items()}))
    if a.json:
        a.json.write_text(json.dumps(dict(window_min_us=WINDOW_MIN_US, results=out), indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

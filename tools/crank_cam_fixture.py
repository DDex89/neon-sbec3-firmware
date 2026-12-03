#!/usr/bin/env python3
"""Run a crank/cam edge pattern through the stock SBEC3 decoder in the CPU16 model.

    python3 tools/crank_cam_fixture.py build/04887050.bin
    python3 tools/crank_cam_fixture.py build/05293013AC.bin --profile <ECU-Test-Bench>/profiles/NEON_420A_CANDIDATE_01.json
    python3 tools/crank_cam_fixture.py build/04887050.bin --one 1,1,0 --rpm 800 --trace

The pattern is an ECU-Test-Bench profile (crank and cam high windows over 720 crank degrees,
levels at the sensor connector). The fixture turns it into pin edges at a fixed rpm and feeds
them to the stock interrupt code of the image (Isr_GPT_PAI, Isr_GPT_IC1 and every GPT interrupt
those enable), with a small model of the GPT, ADC and QSPI around the CPU16 instruction model:

- GPT set up as Reset does for the image's option bytes: ICR $B340 (PAI moved to vector $40,
  level 3, vectors $40-$4F), TCTL2 IC1 rising / IC2 falling, TMSK1/TMSK2, PACTL $75 or $65
  (PAIS at reset), TCNT = system clock / 16 (TMSK2 CPR = 2).
- The crank signal drives IC1 and IC2 (PORTGP bits 0 and 1), the cam signal the PAI pin.
  IC1/IC2 capture TCNT into TIC1/TIC2 and set their flags on the selected edge. The pulse
  accumulator counts in gated mode while PAI is at its active level (PEDGE), sets PAOVF on
  overflow and PAIF on the trailing edge of the active level. Output compares set their flags
  when TCNT passes TOCx and apply the TCTL1 / OC1M-OC1D pin actions; CFORC forces them.
- Flags clear when 0 is written to a set bit. ADC conversions are complete when read (all
  channels return --adc); the QSPI is always finished; other peripherals are plain memory.
- No main loop runs: between interrupts the CPU idles with IP = 0. Interrupts are taken at
  instruction boundaries when enabled and above the current IP, in GPT priority order.
- Time: every instruction costs 2 + 2 x its length in system clocks, an interrupt entry 16 and
  the clock is --fsys (16.777216 MHz by default). This is a rough timing model; it is only used
  so that the IC1 noise filter, which waits on TCNT, and the output compares see time pass.

Polarity of the input stages is not known, so each run picks it: --one INV_CRANK,INV_CAM,SHIFT
(1 = the MCU pin is the inverse of the sensor level; SHIFT = cam pattern moved by 0 or 360
crank degrees). Without --one the fixture runs all eight combinations at each rpm and several
start angles and prints which ones synchronise, keep sync and give each TDC its own cylinder
index.

Reported per run: time to the first sync (CrankSyncFlags bit 7), sync drops after it, the cam
error count CamCrankCount689, the cylinder index after the last reference of each group by the
candidate TDC the group belongs to (TDC 0/180/360/540 = cylinders 1/3/4/2 of the profile), the
longest interrupt in model time and the output compare pin edges of the last cycle in crank
degrees. A failed run (simulator halt, an opcode the model lacks, a runaway routine) is reported
as such, never as a result.

--scenarios runs, with the locking polarity (or --one), speed ramps and sensor faults from the
third cycle: missing crank pulses and cam windows (once or every cycle), a dead cam, short pulses,
notches and bursts on either signal, and edge jitter. It reports drops, the resync angle, cam errors, 4th references accepted with the wrong
cylinder index and whether the last cycle is correct; --check compares with SCENARIO_EXPECTED.
Speed changes are linear in crank angle between breakpoints (Timeline).

This is a model of the stock code against a candidate pattern; it is no proof of the real input
stage, sensor phase or absolute TDC (see the profile's own gates).
"""
import argparse, hashlib, json, math, os, random, re, sys
from multiprocessing import Pool

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from cpu16frames import RawFrameCPU
from cpu16sim import Halt, RAM_BASE

DEFAULT_PROFILE = os.path.join(ROOT, "third_party", "ecu-test-bench", "NEON_420A_CANDIDATE_01.json")
SENTINEL = 0xFFFF0                 # "main loop" address: the CPU idles there between interrupts
GPT, ADC, QSM = 0xFF900, 0xFF700, 0xFFC00
R = dict(PORTGP=GPT + 0x07, OC1M=GPT + 0x08, OC1D=GPT + 0x09, TCNT=GPT + 0x0A, PACTL=GPT + 0x0C,
         PACNT=GPT + 0x0D, TIC1=GPT + 0x0E, TIC2=GPT + 0x10, TIC3=GPT + 0x12, TOC1=GPT + 0x14,
         TOC2=GPT + 0x16, TOC3=GPT + 0x18, TOC4=GPT + 0x1A, TI4O5=GPT + 0x1C, TCTL1=GPT + 0x1E,
         TCTL2=GPT + 0x1F, TMSK1=GPT + 0x20, TMSK2=GPT + 0x21, TFLG1=GPT + 0x22, TFLG2=GPT + 0x23,
         CFORC=GPT + 0x24, ICR=GPT + 0x04)
TDC_CYL = {0: 1, 180: 3, 360: 4, 540: 2}


def labels(pn):
    src = os.path.join(ROOT, "src", pn)
    eq = {}
    text = open(os.path.join(src, "00_equates.asm")).read()
    for n, v in re.findall(r"^(\w+)\s+equ\s+\$([0-9A-Fa-f]+)", text, re.M):
        eq[n] = int(v, 16)
    return eq


class Timeline:
    """Crank angle (degrees from the start) <-> system clocks.

    rpm changes linearly with angle between (angle, rpm) breakpoints and stays at the last value
    after the last one; a constant speed is two equal breakpoints."""

    def __init__(self, points, fsys):
        self.fsys = fsys
        self.seg = []
        t = 0.0
        for (a0, r0), (a1, r1) in zip(points, points[1:]):
            w0, w1 = r0 * 6.0 / fsys, r1 * 6.0 / fsys          # degrees per clock
            k = (w1 - w0) / (a1 - a0)
            self.seg.append((a0, w0, k, t))
            t += (a1 - a0) / w0 if k == 0 else math.log(w1 / w0) / k
        a_end, r_end = points[-1]
        self.seg.append((a_end, r_end * 6.0 / fsys, 0.0, t))

    def clk(self, a):
        for i, (a0, w0, k, t0) in enumerate(self.seg):
            if i == len(self.seg) - 1 or a < self.seg[i + 1][0]:
                d = a - a0
                return t0 + (d / w0 if k == 0 else math.log((w0 + k * d) / w0) / k)

    def angle(self, t):
        for i, (a0, w0, k, t0) in enumerate(self.seg):
            if i == len(self.seg) - 1 or t < self.seg[i + 1][3]:
                dt = t - t0
                return a0 + (w0 * dt if k == 0 else (w0 / k) * (math.exp(k * dt) - 1))

    def rpm_at(self, a):
        for i, (a0, w0, k, t0) in enumerate(self.seg):
            if i == len(self.seg) - 1 or a < self.seg[i + 1][0]:
                return (w0 + k * (a - a0)) * self.fsys / 6.0


def sensor_windows(prof, shift, first_cycle, last_cycle):
    """High windows of the sensor signals in absolute crank degrees."""
    out = {"crank": [], "cam": []}
    for c in range(first_cycle, last_cycle + 1):
        for w in prof["ckpHighWindows"]:
            out["crank"].append([c * 720 + w["start"], c * 720 + w["end"]])
        for w in prof["cmpHighWindows"]:
            a, b = w["start"] + shift, w["end"] + shift
            if b <= a:
                b += 720
            out["cam"].append([c * 720 + a, c * 720 + b])
    for k in out:
        out[k].sort()
    return out


def apply_faults(wins, faults, timeline, start):
    """Faults on the sensor windows: ("drop", pin, angle) removes the high window that contains
    the angle; ("glitch", pin, angle, microseconds) inverts the sensor level for that long;
    ("dead", pin, angle) holds the sensor low from that angle on. ("jitter", pin, us, seed) is
    applied to the edge times by edges_from_profile."""
    for f in faults:
        pin, a = f[1], f[2]
        if f[0] == "drop":
            hit = [w for w in wins[pin] if w[0] <= a < w[1]]
            if len(hit) != 1:
                raise ValueError("no single %s window at %s" % (pin, a))
            wins[pin].remove(hit[0])
        elif f[0] == "glitch":
            t0 = timeline.clk(a - start)
            b = start + timeline.angle(t0 + f[3] * 1e-6 * timeline.fsys)
            new = []
            for w in wins[pin]:                     # symmetric difference with [a, b)
                if w[1] <= a or w[0] >= b:
                    new.append(w)
                    continue
                if w[0] < a:
                    new.append([w[0], a])
                if w[1] > b:
                    new.append([b, w[1]])
                if w[0] > a:
                    new.append([a, w[0]])
                if w[1] < b:
                    new.append([w[1], b])
            if not any(w[0] <= a < w[1] for w in wins[pin]):
                new.append([a, b])
            merged = []
            for w in sorted(new):
                if merged and w[0] <= merged[-1][1]:
                    merged[-1][1] = max(merged[-1][1], w[1])
                else:
                    merged.append(list(w))
            wins[pin] = merged
        elif f[0] == "dead":
            wins[pin] = [w for w in wins[pin] if w[1] <= a]   # sensor stays low from the angle on
        elif f[0] == "jitter":
            pass                                                # applied to the edge times
        else:
            raise ValueError(f)
    return wins


def edges_from_profile(prof, inv_crank, inv_cam, shift, timeline, start_deg, cycles, faults=()):
    """Pin edges (clock, pin, MCU level, angle) from start_deg for `cycles` engine cycles."""
    end_deg = start_deg + cycles * 720
    wins = apply_faults(sensor_windows(prof, shift, int(start_deg // 720) - 1, int(end_deg // 720) + 1),
                        faults, timeline, start_deg)
    inv = {"crank": inv_crank, "cam": inv_cam}
    init, out = {}, []
    for pin in ("crank", "cam"):
        init[pin] = int(any(w[0] <= start_deg < w[1] for w in wins[pin])) ^ inv[pin]
        for w in wins[pin]:
            for a, lv in ((w[0], 1), (w[1], 0)):
                if start_deg < a <= end_deg:
                    out.append((int(round(timeline.clk(a - start_deg))), pin, lv ^ inv[pin], a))
    for f in faults:                    # ("jitter", pin, microseconds, seed): uniform +-us per edge
        if f[0] == "jitter":
            rnd = random.Random(f[3])
            span = f[2] * 1e-6 * timeline.fsys
            out = [(int(round(t + rnd.uniform(-span, span))) if p == f[1] else t, p, lv, a) for t, p, lv, a in out]
    out.sort()
    for pin in ("crank", "cam"):        # jitter must not swap the two edges of a pulse
        lv = [e[2] for e in out if e[1] == pin]
        if any(x == y for x, y in zip(lv, lv[1:])):
            raise ValueError("jitter reordered %s edges" % pin)
    return init, out


class Bench(RawFrameCPU):
    def __init__(self, image, eq, init_pins, edges, timeline, start_deg, adc, fsys, cost=1.0):
        super().__init__(image, 0x1000)
        self.cost = cost
        self.eq = eq
        self.clk = 0
        self.edges, self.ei = edges, 0
        self.pin = dict(init_pins)
        self.timeline, self.start_deg = timeline, start_deg
        self.adc = adc
        self.tflg1 = self.tflg2 = 0
        self.tic = {1: 0, 2: 0, 3: 0}
        self.pacnt, self.pa_t = 0, 0
        self.oc_pins = {n: 0 for n in range(1, 6)}
        self.oc_log = []
        self.tcnt_prev = 0
        self.isr_log = []
        self.events = []
        self.cur_isr = None
        # Reset's GPT set-up (bank0 Reset, "LDD #$B340 / STD >ICR,Z" block), by the option bytes.
        o31d, o323 = image[0x31D], image[0x323]
        m = self.mem
        m[R["ICR"]:R["ICR"] + 2] = b"\xB3\x40"
        m[GPT + 0x06] = 0x78
        m[R["OC1M"]] = 0x08
        if o31d & 0x60:
            pactl = 0x74
        else:
            pactl = 0x65 if self.pin["cam"] else 0x75
        m[R["PACTL"]] = pactl
        m[R["TCTL1"]] = 0x2A | (1 if o323 & 0x40 else 0)
        m[R["TCTL2"]] = 0xA9 if o323 & 0x80 else 0x29
        m[R["TMSK1"]] = 0x85 if o323 & 0x80 else 0x05
        m[R["TMSK2"]] = 0x12
        m[GPT + 0x25] = 0x30
        self.sk, self.sp = 0xF, 0x87FE
        self.jump(SENTINEL)
        self.set_ccr(self.ccr() & ~0xE0, pk=False)

    # ----- time
    def tdiv(self):
        cpr = self.mem[R["TMSK2"]] & 7
        return 4 << cpr if cpr < 7 else 1 << 30

    def tcnt_at(self, clk):
        return (clk // self.tdiv()) & 0xFFFF

    def pa_account(self, t1):
        pactl = self.mem[R["PACTL"]]
        t0, self.pa_t = self.pa_t, t1
        if not pactl & 0x40 or not pactl & 0x20:
            return
        active = 0 if pactl & 0x10 else 1
        if self.pin["cam"] != active:
            return
        div = {0: 512, 1: self.tdiv()}.get(pactl & 3)
        if div is None:
            return
        n = t1 // div - t0 // div
        if n > 0:
            v = self.pacnt + n
            if v > 0xFF:
                self.tflg2 |= 0x20                 # PAOVF
            self.pacnt = v & 0xFF

    def apply_edge(self, t, pin, nl, ang):
        self.pa_account(t)
        old = self.pin[pin]
        self.pin[pin] = nl
        tc = self.tcnt_at(t)
        if pin == "crank":
            e1 = self.mem[R["TCTL2"]] & 3
            if (e1 == 1 and nl) or (e1 == 2 and not nl) or e1 == 3:
                self.tic[1] = tc
                self.tflg1 |= 0x01
            e2 = (self.mem[R["TCTL2"]] >> 2) & 3
            if (e2 == 1 and nl) or (e2 == 2 and not nl) or e2 == 3:
                self.tic[2] = tc
                self.tflg1 |= 0x02
        else:
            pactl = self.mem[R["PACTL"]]
            if pactl & 0x40 and pactl & 0x20:
                active = 0 if pactl & 0x10 else 1
                if old == active and nl != active:
                    self.tflg2 |= 0x10             # PAIF: trailing edge of the gated period
        self.events.append(("edge", ang, pin, nl))

    def oc_action(self, ch, t):
        if ch == 1:
            m, d = self.mem[R["OC1M"]], self.mem[R["OC1D"]]
            for i in range(5):
                if m & (0x80 >> i):
                    self.set_oc_pin(i + 1, (d >> (7 - i)) & 1, t, 1)
            return
        sh = {2: 0, 3: 2, 4: 4, 5: 6}[ch]
        act = (self.mem[R["TCTL1"]] >> sh) & 3
        if act == 1:
            self.set_oc_pin(ch, self.oc_pins[ch] ^ 1, t, ch)
        elif act >= 2:
            self.set_oc_pin(ch, act & 1, t, ch)

    def set_oc_pin(self, pin, v, t, src):
        if self.oc_pins[pin] != v:
            self.oc_pins[pin] = v
            self.oc_log.append((t, pin, v, src))

    def oc_scan(self, t_prev, t_now):
        a, b = self.tcnt_at(t_prev), self.tcnt_at(t_now)
        if a == b:
            return
        span = (b - a) & 0xFFFF
        for ch, reg, bit in ((1, "TOC1", 0x08), (2, "TOC2", 0x10), (3, "TOC3", 0x20), (4, "TOC4", 0x40)):
            toc = (self.mem[R[reg]] << 8) | self.mem[R[reg] + 1]
            d = (toc - a) & 0xFFFF
            if 0 < d <= span:
                self.tflg1 |= bit
                self.oc_action(ch, t_prev + d * self.tdiv())
        if not self.mem[R["PACTL"]] & 0x04:     # I4/O5 = 0: OC5
            toc = (self.mem[R["TI4O5"]] << 8) | self.mem[R["TI4O5"] + 1]
            d = (toc - a) & 0xFFFF
            if 0 < d <= span:
                self.tflg1 |= 0x80
                self.oc_action(5, t_prev + d * self.tdiv())
        if b < a:
            self.tflg2 |= 0x80                     # TOF

    def advance(self, n):
        new = self.clk + n
        while self.ei < len(self.edges) and self.edges[self.ei][0] <= new:
            t, pin, nl, ang = self.edges[self.ei]
            self.ei += 1
            self.oc_scan(self.clk, max(t, self.clk))
            self.clk = max(t, self.clk)
            self.apply_edge(self.clk, pin, nl, ang)
        self.oc_scan(self.clk, new)
        self.clk = new
        self.pa_account(new)

    # ----- peripherals
    def rb(self, a):
        a &= 0xFFFFF
        if a < 0xFF000:
            return super().rb(a)
        if a in (R["TCNT"], R["TCNT"] + 1):
            v = self.tcnt_at(self.clk)
            return v >> 8 if a == R["TCNT"] else v & 0xFF
        if a == R["PORTGP"]:
            return (self.mem[a] & 0xFC) | (self.pin["crank"] * 3)
        if a == R["PACTL"]:
            return (self.mem[a] & 0x77) | (0x80 if self.pin["cam"] else 0)
        if a == R["PACNT"]:
            self.pa_account(self.clk)
            return self.pacnt
        for k in (1, 2, 3):
            ra = R["TIC%d" % k]
            if a in (ra, ra + 1):
                return self.tic[k] >> 8 if a == ra else self.tic[k] & 0xFF
        if a == R["TFLG1"]:
            return self.tflg1
        if a == R["TFLG2"]:
            return self.tflg2
        if a == ADC + 0x0E:
            return 0x80
        if a == ADC + 0x0F:
            return 0xFF
        if ADC + 0x10 <= a < ADC + 0x40:
            v = self.adc if a < ADC + 0x20 else self.adc << 6
            return (v >> 8) & 0xFF if not a & 1 else v & 0xFF
        if a == QSM + 0x1F:
            return 0x80
        return super().rb(a)

    def wb(self, a, v):
        a &= 0xFFFFF
        v &= 0xFF
        if a < 0xFF000:
            return super().wb(a, v)
        self.writes.add(a)
        if a == R["TFLG1"]:
            self.tflg1 &= v | ~self.tflg1 & 0xFF
            return
        if a == R["TFLG2"]:
            self.tflg2 &= v | ~self.tflg2 & 0xFF
            return
        if a == R["PACTL"]:
            self.pa_account(self.clk)
            self.mem[a] = v & 0x77
            return
        if a == R["PACNT"]:
            self.pa_account(self.clk)
            self.pacnt = v
            return
        if a in (R["TCNT"], R["TCNT"] + 1) or R["TIC1"] <= a < R["TOC1"]:
            return
        if a == R["CFORC"]:
            for i in range(5):
                if v & (0x80 >> i):
                    self.oc_action(i + 1, self.clk)
            return
        self.mem[a] = v

    # ----- instructions the shared model lacks (CPU16RM: LDED/STED move E then D as a long word)
    def op_LDED(self, ins, f, nxt):
        a = self.ea(ins)
        self.e, self.d = self.rw(a), self.rw(a + 2)

    def op_STED(self, ins, f, nxt):
        a = self.ea(ins)
        self.ww(a, self.e)
        self.ww(a + 2, self.d)

    # ----- interrupts and run loop
    def pending(self):
        t1, t2 = self.tflg1 & self.mem[R["TMSK1"]], self.tflg2 & self.mem[R["TMSK2"]]
        if t2 & 0x10:
            return 0x40                            # PAIF, moved to the top by ICR PAB = $B
        for bit, vec in ((0x01, 0x41), (0x02, 0x42), (0x04, 0x43), (0x08, 0x44), (0x10, 0x45),
                         (0x20, 0x46), (0x40, 0x47), (0x80, 0x48)):
            if t1 & bit:
                return vec
        if t2 & 0x80:
            return 0x49
        if t2 & 0x20:
            return 0x4A
        return None

    def angle(self, clk=None):
        return self.start_deg + self.timeline.angle(self.clk if clk is None else clk)

    def run(self, end_clk, max_isr_steps=60000):
        while self.clk < end_clk:
            pc = (self.pk << 16) | self.pc
            if pc == SENTINEL and self.cur_isr:
                v, t0, n = self.cur_isr
                self.isr_log.append((v, self.clk - t0, n))
                self.cur_isr = None
                self.snapshot(t0)
            ip = (self.ccr() >> 5) & 7
            vec = self.pending() if ip < 3 else None
            if vec is not None:
                if pc == SENTINEL:
                    self.cur_isr = [vec, self.clk, 0]
                handler = (self.mem[vec * 2] << 8) | self.mem[vec * 2 + 1]
                self.enter_accepted_irq(handler, 3)
                self.advance(16)
                if vec in (0x40, 0x41):
                    self.events.append(("isr", self.angle(), vec))
                continue
            if pc == SENTINEL:
                nxt = [end_clk]
                if self.ei < len(self.edges):
                    nxt.append(self.edges[self.ei][0])
                nxt.append(self.next_oc_clk())
                self.advance(max(1, min(nxt) - self.clk))
                continue
            ins_pc = pc
            self.step(pc)
            if self.cur_isr:
                self.cur_isr[2] += 1
                if self.cur_isr[2] > max_isr_steps:
                    raise Halt("interrupt $%02X runs past %d instructions (pc $%05X)" % (self.cur_isr[0], max_isr_steps, ins_pc))
            self.advance(int((2 + 2 * self.ins.size) * self.cost))

    def next_oc_clk(self):
        a = self.tcnt_at(self.clk)
        best = 1 << 62
        regs = [("TOC1", 0x08), ("TOC2", 0x10), ("TOC3", 0x20), ("TOC4", 0x40)]
        if not self.mem[R["PACTL"]] & 0x04:
            regs.append(("TI4O5", 0x80))
        for reg, bit in regs:
            toc = (self.mem[R[reg]] << 8) | self.mem[R[reg] + 1]
            d = (toc - a) & 0xFFFF or 0x10000
            base = self.clk - self.clk % self.tdiv()
            best = min(best, base + d * self.tdiv())
        return best

    def snapshot(self, t0):
        """State after an interrupt, stamped with the angle at which it was entered."""
        eq = self.eq
        self.events.append(("state", self.angle(t0), self.isr_log[-1][0], self.mem[RAM_BASE + eq["CrankSyncFlags"]],
                            self.mem[RAM_BASE + eq["CylinderIndex"]], self.mem[RAM_BASE + eq["CamCrankCount689"]]))


# Recorded result for NEON_420A_CANDIDATE_01 (both 128 KB ROMs, 150-7000 rpm, model timing x1):
# verdict by (crank inverted, cam inverted) and, for LOCK, the cylinder index after the 4th
# reference of each candidate TDC group by cam shift.
EXPECTED = {(0, 0): "drops", (0, 1): "drops", (1, 0): "sync, index unstable", (1, 1): "LOCK"}
LOCK_MAP = {0: {0: [1], 180: [2], 360: [3], 540: [0]}, 360: {0: [3], 180: [0], 360: [1], 540: [2]}}


# Recorded scenario result (both 128 KiB ROMs, model timing x1): drops, accepted 4th references
# with the wrong cylinder index, correct index and sync in the last cycle.
SCENARIO_EXPECTED = {
    'crank 150->3000 rpm over 3 cycles': (0, 0, True),
    'crank 150->1500 rpm in 1 cycle': (0, 0, True),
    'decel 6000->800 rpm over 2 cycles': (0, 0, True),
    'accel 800->5000 rpm in 1 cycle': (0, 0, True),
    '800 rpm, missing crank wide window before TDC 360': (1, 0, True),
    '800 rpm, missing crank 2nd reference': (1, 0, True),
    '800 rpm, missing crank 3rd reference': (1, 0, True),
    '800 rpm, missing crank 4th reference': (1, 0, True),
    '800 rpm, missing cam 150° window': (1, 0, True),
    '800 rpm, missing cam 210° window': (1, 0, True),
    '800 rpm, crank pulse 10 us between references': (0, 0, True),
    '800 rpm, crank pulse 10 us at the 200° cam edge': (0, 2, True),
    '800 rpm, cam pulse 300 us in low gap': (1, 0, True),
    '800 rpm, crank notch 20 us in wide window': (0, 0, True),
    '800 rpm, crank pulse 20 us between references': (1, 0, True),
    '800 rpm, cam notch 20 us in 210° window': (0, 0, True),
    '800 rpm, cam pulse 20 us in low gap': (0, 0, True),
    '800 rpm, crank notch 200 us in wide window': (1, 0, True),
    '800 rpm, crank pulse 200 us between references': (1, 0, True),
    '800 rpm, cam notch 200 us in 210° window': (1, 0, True),
    '800 rpm, cam pulse 200 us in low gap': (0, 0, True),
    '3000 rpm, missing crank wide window before TDC 360': (1, 0, True),
    '3000 rpm, missing crank 2nd reference': (1, 0, True),
    '3000 rpm, missing crank 3rd reference': (1, 0, True),
    '3000 rpm, missing crank 4th reference': (1, 0, True),
    '3000 rpm, missing cam 150° window': (1, 0, True),
    '3000 rpm, missing cam 210° window': (1, 0, True),
    '3000 rpm, crank pulse 10 us between references': (0, 0, True),
    '3000 rpm, crank pulse 10 us at the 200° cam edge': (0, 2, True),
    '3000 rpm, cam pulse 300 us in low gap': (1, 0, True),
    '3000 rpm, crank notch 20 us in wide window': (0, 0, True),
    '3000 rpm, crank pulse 20 us between references': (1, 0, True),
    '3000 rpm, cam notch 20 us in 210° window': (0, 0, True),
    '3000 rpm, cam pulse 20 us in low gap': (0, 0, True),
    '3000 rpm, crank notch 200 us in wide window': (1, 0, True),
    '3000 rpm, crank pulse 200 us between references': (1, 0, True),
    '3000 rpm, cam notch 200 us in 210° window': (1, 0, True),
    '3000 rpm, cam pulse 200 us in low gap': (0, 0, True),
    '800 rpm, edge jitter +-5 us on both signals': (0, 0, True),
    '800 rpm, edge jitter +-20 us on both signals': (0, 0, True),
    '800 rpm, edge jitter +-50 us on both signals': (0, 0, True),
    '3000 rpm, edge jitter +-5 us on both signals': (0, 0, True),
    '3000 rpm, edge jitter +-20 us on both signals': (0, 0, True),
    '3000 rpm, edge jitter +-50 us on both signals': (0, 0, True),
    '6000 rpm, edge jitter +-5 us on both signals': (0, 0, True),
    '6000 rpm, edge jitter +-20 us on both signals': (0, 0, True),
    '6000 rpm, edge jitter +-50 us on both signals': (0, 0, True),
    '800 rpm, crank 2nd reference missing every cycle': (5, 0, True),
    '800 rpm, cam dead from cycle 3': (1, 0, False),
    '800 rpm, crank burst 5 x 10 us low, 100 us apart': (0, 0, True),
    '800 rpm, crank burst 5 x 20 us high in wide window': (0, 0, True),
    '800 rpm, cam burst 5 x 100 us in low gap': (1, 0, True),
    '3000 rpm, crank 2nd reference missing every cycle': (5, 0, True),
    '3000 rpm, cam dead from cycle 3': (1, 0, False),
    '3000 rpm, crank burst 5 x 10 us low, 100 us apart': (0, 0, True),
    '3000 rpm, crank burst 5 x 20 us high in wide window': (0, 0, True),
    '3000 rpm, cam burst 5 x 100 us in low gap': (1, 0, True),
    'cam dead from start, 800 rpm': (0, 0, False),
}


def scenarios():
    """Speed changes and sensor faults, run from start angle 0 for 6 cycles (faults in cycle 3,
    around candidate TDC 360 = 1800° absolute)."""
    C = 1440
    sc = [
        dict(name="crank 150->3000 rpm over 3 cycles", rpm=[(0, 150), (2160, 3000)]),
        dict(name="crank 150->1500 rpm in 1 cycle", rpm=[(0, 150), (720, 1500)]),
        dict(name="decel 6000->800 rpm over 2 cycles", rpm=[(0, 6000), (1440, 6000), (2880, 800)]),
        dict(name="accel 800->5000 rpm in 1 cycle", rpm=[(0, 800), (1440, 800), (2160, 5000)]),
    ]
    for rpm in (800, 3000):
        for a, what in ((260, "wide window before TDC 360"), (308, "2nd reference"), (328, "3rd reference"),
                        (348, "4th reference")):
            sc.append(dict(name="%d rpm, missing crank %s" % (rpm, what), rpm=[(0, rpm), (1, rpm)],
                           faults=[("drop", "crank", C + a)]))
        for a, what in ((100, "150° window"), (500, "210° window")):
            sc.append(dict(name="%d rpm, missing cam %s" % (rpm, what), rpm=[(0, rpm), (1, rpm)],
                           faults=[("drop", "cam", C + a)]))
        sc.append(dict(name="%d rpm, crank pulse 10 us between references" % rpm, rpm=[(0, rpm), (1, rpm)],
                       faults=[("glitch", "crank", C + 215, 10)]))
        sc.append(dict(name="%d rpm, crank pulse 10 us at the 200° cam edge" % rpm, rpm=[(0, rpm), (1, rpm)],
                       faults=[("glitch", "crank", C + 200, 10)]))
        sc.append(dict(name="%d rpm, cam pulse 300 us in low gap" % rpm, rpm=[(0, rpm), (1, rpm)],
                       faults=[("glitch", "cam", C + 300, 300)]))
        for us in (20, 200):
            sc.append(dict(name="%d rpm, crank notch %d us in wide window" % (rpm, us), rpm=[(0, rpm), (1, rpm)],
                           faults=[("glitch", "crank", C + 260, us)]))
            sc.append(dict(name="%d rpm, crank pulse %d us between references" % (rpm, us), rpm=[(0, rpm), (1, rpm)],
                           faults=[("glitch", "crank", C + 215, us)]))
            sc.append(dict(name="%d rpm, cam notch %d us in 210° window" % (rpm, us), rpm=[(0, rpm), (1, rpm)],
                           faults=[("glitch", "cam", C + 500, us)]))
            sc.append(dict(name="%d rpm, cam pulse %d us in low gap" % (rpm, us), rpm=[(0, rpm), (1, rpm)],
                           faults=[("glitch", "cam", C + 300, us)]))
    for rpm in (800, 3000, 6000):
        for us in (5, 20, 50):
            sc.append(dict(name="%d rpm, edge jitter +-%d us on both signals" % (rpm, us), rpm=[(0, rpm), (1, rpm)],
                           faults=[("jitter", "crank", us, 1), ("jitter", "cam", us, 2)]))
    for rpm in (800, 3000):
        sc.append(dict(name="%d rpm, crank 2nd reference missing every cycle" % rpm, rpm=[(0, rpm), (1, rpm)],
                       faults=[("drop", "crank", c * 720 + 308) for c in range(1, 6)]))
        sc.append(dict(name="%d rpm, cam dead from cycle 3" % rpm, rpm=[(0, rpm), (1, rpm)],
                       faults=[("dead", "cam", C)]))
        sc.append(dict(name="%d rpm, crank burst 5 x 10 us low, 100 us apart" % rpm, rpm=[(0, rpm), (1, rpm)],
                       faults=[("glitch", "crank", C + 215 + k * 100e-6 * rpm * 6, 10) for k in range(5)]))
        sc.append(dict(name="%d rpm, crank burst 5 x 20 us high in wide window" % rpm, rpm=[(0, rpm), (1, rpm)],
                       faults=[("glitch", "crank", C + 250 + k * 100e-6 * rpm * 6, 20) for k in range(5)]))
        sc.append(dict(name="%d rpm, cam burst 5 x 100 us in low gap" % rpm, rpm=[(0, rpm), (1, rpm)],
                       faults=[("glitch", "cam", C + 300 + k * 200e-6 * rpm * 6, 100) for k in range(5)]))
    sc.append(dict(name="cam dead from start, 800 rpm", rpm=[(0, 800), (1, 800)], faults=[("dead", "cam", -1e9)]))
    for d in sc:
        d.setdefault("faults", [])
    return sc


def next_tdc(a):
    a %= 720
    return int(((a // 180) + 1) * 180) % 720


def one_run(args):
    image_path, pn, prof, inv_crank, inv_cam, shift, rpm, start, cycles, adc, fsys, cost, trace = args[:13]
    scen = args[13] if len(args) > 13 else None
    image = open(image_path, "rb").read()
    eq = labels(pn)
    points = scen["rpm"] if scen else [(0, rpm), (cycles * 720, rpm)]
    faults = scen["faults"] if scen else ()
    tl = Timeline(points, fsys)
    init, edges = edges_from_profile(prof, inv_crank, inv_cam, shift, tl, start, cycles, faults)
    cpu = Bench(image, eq, init, edges, tl, start, adc, fsys, cost)
    res = dict(inv_crank=inv_crank, inv_cam=inv_cam, shift=shift, rpm=rpm, start=start)
    if scen:
        res["scenario"] = scen["name"]
    try:
        cpu.run(int(tl.clk(cycles * 720)))
    except (Halt, NotImplementedError, KeyError, IndexError) as e:
        res["error"] = "%s: %s" % (type(e).__name__, e)
        return res
    sync_t, drops, prev = None, 0, 0
    drop_angles, resync, ref_state = [], [], []
    for ev in cpu.events:
        if ev[0] == "state":
            _, ang, vec, csf, cyl, cce = ev
            synced = csf >> 7 & 1
            if synced and sync_t is None:
                sync_t = ang - start
            if prev and not synced:
                drops += 1
                drop_angles.append(round(ang, 1))
            if synced and not prev and drop_angles:
                resync.append(round(ang - drop_angles[-1], 1))
            prev = synced
            if vec == 0x41:
                ref_state.append((ang, csf, cyl))
    # cylinder index after the 4th reference of each group (counter = 4), after sync settled
    settle = (sync_t or 0) + start + 720
    per_tdc = {}
    wrong = []
    for i, (ang, csf, cyl) in enumerate(ref_state):
        # a reference the code accepted as the 4th of its group: the counter went from 3 to 4
        # (a rejected glitch leaves the counter where it was)
        if csf & 0x80 and (csf & 7) == 4 and i and (ref_state[i - 1][1] & 0x87) == 0x83 and ang >= settle:
            tdc = next_tdc(ang - 2)
            per_tdc.setdefault(tdc, set()).add(cyl)
            want = LOCK_MAP.get(shift, {}).get(tdc)
            if inv_crank and inv_cam and want and cyl != want[0]:
                wrong.append(round(ang, 1))
    last_cycle = start + (cycles - 1) * 720
    res.update(sync_deg=None if sync_t is None else round(sync_t, 1), drops=drops, drop_angles=drop_angles,
               resync_deg=resync,
               wrong_index=wrong,
               last_cycle_ok=bool(inv_crank and inv_cam) and prev == 1 and not [w for w in wrong if w >= last_cycle],
               cam_errors=cpu.mem[RAM_BASE + eq["CamCrankCount689"]],
               refs=sum(1 for e in cpu.events if e[0] == "isr" and e[2] == 0x41),
               cyl_by_tdc={k: sorted(v) for k, v in sorted(per_tdc.items())},
               isr_max_us={("$%02X" % v): round(max(d for vv, d, n in cpu.isr_log if vv == v) / fsys * 1e6, 1)
                           for v in sorted({x[0] for x in cpu.isr_log})},
               isr_max_ins={("$%02X" % v): max(n for vv, d, n in cpu.isr_log if vv == v)
                            for v in sorted({x[0] for x in cpu.isr_log})},
               final_flags=cpu.mem[RAM_BASE + eq["CrankSyncFlags"]])
    lc = int(tl.clk((cycles - 1) * 720))
    res["oc_edges"] = [(pin, v, round((cpu.angle(t) - start) % 720, 1)) for t, pin, v, src in cpu.oc_log if t >= lc]
    if trace:
        res["trace"] = list(cpu.events)
    return res


def verdict(r):
    if "error" in r:
        return "ERROR"
    if r["sync_deg"] is None:
        return "no sync"
    if r["drops"]:
        return "drops"
    m = r["cyl_by_tdc"]
    if len(m) == 4 and all(len(v) == 1 for v in m.values()) and len({v[0] for v in m.values()}) == 4:
        return "LOCK"
    return "sync, index unstable"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("image")
    ap.add_argument("--pn", help="part number (default: image file name)")
    ap.add_argument("--profile", default=DEFAULT_PROFILE)
    ap.add_argument("--rpm", default="150,300,800,3000,6000")
    ap.add_argument("--starts", default="0,250,500")
    ap.add_argument("--cycles", type=int, default=6)
    ap.add_argument("--adc", type=lambda s: int(s, 0), default=0x200, help="10-bit value of every ADC channel")
    ap.add_argument("--fsys", type=float, default=16.777216e6)
    ap.add_argument("--cost", type=float, default=1.0, help="scale of the instruction time model (timing sensitivity)")
    ap.add_argument("--one", help="INV_CRANK,INV_CAM,SHIFT for a single combination")
    ap.add_argument("--scenarios", action="store_true",
                    help="speed changes, missing edges and glitches with the locking polarity (or --one)")
    ap.add_argument("--trace", action="store_true")
    ap.add_argument("--json", help="write all results to this file")
    ap.add_argument("--check", action="store_true",
                    help="exit 1 unless the verdicts match the recorded result for the vendored profile")
    ap.add_argument("-j", type=int, default=os.cpu_count())
    a = ap.parse_args()
    pn = a.pn or os.path.splitext(os.path.basename(a.image))[0]
    raw = open(a.profile, "rb").read()
    prof = json.loads(raw)
    print("image %s, profile %s (sha256 %s), status %s" % (pn, prof["id"], hashlib.sha256(raw).hexdigest()[:16], prof.get("status")))
    if a.scenarios:
        c, m, sh = (int(x) for x in (a.one or "1,1,0").split(","))
        jobs = [(a.image, pn, prof, c, m, sh, sc["rpm"][-1][1], 0, 6, a.adc, a.fsys, a.cost, False, sc)
                for sc in scenarios()]
        with Pool(a.j) as p:
            res = p.map(one_run, jobs)
        print("%-50s %-5s %-20s %-10s %-6s %s" % ("scenario", "drops", "drop at (deg)", "resync°", "camerr", "wrong index at (deg) / last cycle"))
        for r in res:
            if "error" in r:
                print("%-50s ERROR %s" % (r["scenario"], r["error"]))
                continue
            w = r["wrong_index"]
            print("%-50s %-5s %-20s %-10s %-6s %s / %s" % (r["scenario"], r["drops"],
                  ",".join(map(str, r["drop_angles"][:4])) or "-", ",".join(map(str, r["resync_deg"][:4])) or "-", r["cam_errors"],
                  (",".join(map(str, w[:4])) + (" (+%d)" % (len(w) - 4) if len(w) > 4 else "")) or "-",
                  "ok" if r["last_cycle_ok"] else "NOT OK"))
        if a.json:
            with open(a.json, "w") as f:
                json.dump(res, f, indent=1)
        if a.check:
            bad = [r for r in res if "error" in r or SCENARIO_EXPECTED.get(r["scenario"]) !=
                   (r["drops"], len(r["wrong_index"]), r["last_cycle_ok"])]
            print("check: %d of %d scenarios differ from the recorded result" % (len(bad), len(res)))
            return 1 if bad else 0
        return 0
    combos = [tuple(int(x) for x in a.one.split(","))] if a.one else \
        [(c, m, s) for c in (0, 1) for m in (0, 1) for s in (0, 360)]
    jobs = [(a.image, pn, prof, c, m, s, int(r), int(st), a.cycles, a.adc, a.fsys, a.cost, a.trace)
            for (c, m, s) in combos for r in a.rpm.split(",") for st in a.starts.split(",")]
    with Pool(a.j) as p:
        res = p.map(one_run, jobs)
    if a.trace:
        for r in res:
            for e in r.pop("trace", []):
                if e[0] == "state":
                    print("  %7.1f  %s flags=$%02X cyl=%d camerr=%d" % (e[1], "IC1" if e[2] == 0x41 else "PAI" if e[2] == 0x40 else "$%02X" % e[2], e[3], e[4], e[5]))
                elif e[0] == "edge":
                    print("  %7.1f  %s -> %d" % (e[1], e[2], e[3]))
    print("%-5s %-4s %-5s %-6s %-5s  %-20s %-6s %-5s %s" % ("crank", "cam", "shift", "rpm", "start", "verdict", "sync°", "drops", "TDC->cylinder index"))
    for r in res:
        v = verdict(r)
        if "error" in r:
            print("%-5s %-4s %-5s %-6s %-5s  %-20s %s" % ("inv" if r["inv_crank"] else "dir", "inv" if r["inv_cam"] else "dir", r["shift"], r["rpm"], r["start"], v, r["error"]))
            continue
        m = " ".join("%d:%s" % (k, "/".join(map(str, c))) for k, c in r["cyl_by_tdc"].items())
        print("%-5s %-4s %-5s %-6s %-5s  %-20s %-6s %-5s %s" % ("inv" if r["inv_crank"] else "dir", "inv" if r["inv_cam"] else "dir", r["shift"], r["rpm"], r["start"], v,
                                                         r["sync_deg"], r["drops"], m))
    if a.json:
        with open(a.json, "w") as f:
            json.dump(res, f, indent=1)
    if a.check:
        bad = [r for r in res if verdict(r) != EXPECTED[(r["inv_crank"], r["inv_cam"])]
               or (verdict(r) == "LOCK" and r["cyl_by_tdc"] != LOCK_MAP[r["shift"]])]
        print("check: %d of %d runs differ from the recorded result" % (len(bad), len(res)))
        return 1 if bad else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())

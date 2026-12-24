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
- Flags clear when 0 is written to a set bit. ADC conversions are complete when read (inputs as
  under --main below); the QSPI is always finished; SYNCR reports the synthesizer locked; other
  peripherals are plain memory.
- Without --main no main loop runs: between interrupts the CPU idles with IP = 0. Interrupts are
  taken at instruction boundaries when enabled and above the current IP, GPT in its priority
  order, then the PIT at the same level.
- Time: every instruction costs 2 + 2 x its length in system clocks, an interrupt entry 16 and
  the clock is --fsys (16.000 MHz by default: SYNCR $7F80 = 512 x a 31.25 kHz reference, from the
  serial rates and rpm constants, docs/en/fcc-crosscheck.md; until 2026-12-24 16.777216 MHz). This is a rough timing model; it is only used
  so that the IC1 noise filter, which waits on TCNT, and the output compares see time pass.
  --timing rm uses tools/cpu16_timing.py instead (CPU16RM Table 6-36 cycles, program and operand
  accesses, one wait state on the flash and CS2, interrupt entry 22 clocks); the recorded results
  and --check use the rough model. An interrupt is recognised only after the first instruction of
  the previous handler has run (CPU16RM 9.6, Multiple Exceptions). Either way the run records the IC1 delay and
  overruns, IP >= 3 windows per context, nesting and the lowest SP.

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

--main boots the image through Reset (the reset vector until MainLoop, the target of Reset's wait
for SLOCK) and then runs the stock main loop between interrupts, with the PIT at the rate and
level Reset programs (PITR/PICR). Sensors are 8-bit ADC inputs (ADC_DEFAULT: about 1.5 V MAP,
14 V battery, closed throttle); coolant and air are given in deg C and read as a resistive sensor
that follows the IoCtl12 range switch (the ThermistorHot/ThermistorCold count for that
temperature); channels 1 and 2 return the input the port C multiplexer selects
(ReadAnalogInputs' tables). --inputs overrides any of them. CPU16RM leaves the quotient of an
EDIV/EDIVS overflow unspecified: --div-overflow chooses what the model leaves (default: IX and D
unchanged) and every case is counted. --main is about 20 times slower than the plain model;
--check uses SCENARIO_EXPECTED_MAIN with it. Results also list cam/crank errors (increments of
CamCrankCount689, which the main loop clears), CamCrankFaultCounter and the faults reported
through ReportFault with the time of the first report; --long adds a 200-cycle scenario that
reaches P1391 with --main.

--relays (always with Reset and the main loop) records when ControlFlags943 bits 4/3 (ASD and fuel
pump relays, active low: set = off) change, in seven cases: key-on without cranking, key-on cold
(coolant 0 deg C), cranking at 200 rpm for 8 cycles and then stopped, the same with no cam signal,
800 rpm for 60 cycles and then stopped, 1500 rpm for 32 s (past the 13 s that select
AsdOffRefCountRunning) and then stopped, and cranking cold at 10.5 V (AsdOffRefCountColdLowVolts). Times are from power-on (the reset vector); --check
compares with RELAY_EXPECTED within one 2 ms sample plus 30 ms.

This is a model of the stock code against a candidate pattern; it is no proof of the real input
stage, sensor phase or absolute TDC (see the profile's own gates).
"""
import argparse, hashlib, json, math, os, random, re, sys
from multiprocessing import Pool

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from cpu16frames import RawFrameCPU
from cpu16sim import Halt, RAM_BASE
from cpu16 import decode
from cpu16_timing import Timing, EXCEPTION_CLOCKS

DEFAULT_PROFILE = os.path.join(ROOT, "third_party", "ecu-test-bench", "NEON_420A_CANDIDATE_01.json")
SENTINEL = 0xFFFF0                 # "main loop" address: the CPU idles there between interrupts
GPT, ADC, QSM = 0xFF900, 0xFF700, 0xFFC00
R = dict(PORTGP=GPT + 0x07, OC1M=GPT + 0x08, OC1D=GPT + 0x09, TCNT=GPT + 0x0A, PACTL=GPT + 0x0C,
         PACNT=GPT + 0x0D, TIC1=GPT + 0x0E, TIC2=GPT + 0x10, TIC3=GPT + 0x12, TOC1=GPT + 0x14,
         TOC2=GPT + 0x16, TOC3=GPT + 0x18, TOC4=GPT + 0x1A, TI4O5=GPT + 0x1C, TCTL1=GPT + 0x1E,
         TCTL2=GPT + 0x1F, TMSK1=GPT + 0x20, TMSK2=GPT + 0x21, TFLG1=GPT + 0x22, TFLG2=GPT + 0x23,
         CFORC=GPT + 0x24, ICR=GPT + 0x04)
TDC_CYL = {0: 1, 180: 3, 360: 4, 540: 2}


# System clock: 512 x a 31.25 kHz reference (docs/en/fcc-crosscheck.md). TCNT = FSYS / 16 = 1 us.
FSYS = 16.0e6

# Direct ADC channels (ReadAnalogInputs) and default sensor inputs, 8 bits for 0-5 V.
ADC_DIRECT = ["MapRaw", "O2DownBank1Raw", "AcSensorRaw", "BatteryVolts", "O2UpBank1Raw", "O2UpBank2Raw",
              "ThrottleRaw", "ReadAnalogA4B"]
ADC_DEFAULT = {"MapRaw": 77, "O2DownBank1Raw": 23, "O2DownBank2Raw": 23, "O2UpBank1Raw": 23,
               "O2UpBank2Raw": 23, "AcSensorRaw": 77, "BatteryVolts": 0xE0, "ThrottleRaw": 40,
               "ReadAnalogA4B": 0xF0, "CoolantC": 90, "AirC": 25, "*": 0x80}
# Thermistor inputs given as a temperature: RAM name -> (input name, IoCtl12 byte bit of its range)
THERMISTOR_INPUT = {"CoolantRaw": ("CoolantC", 0x08), "AirTempRaw": ("AirC", 0x10)}
# Input profiles for images whose source leaves names unset that a mode needs. A profile is applied
# only by the modes that ask for it (--relays) and only to the exact FLASH it was checked on (its
# SHA-256 in roms/README.md), so it
# cannot change the inputs of another image, of another mode or of scripts that import this module.
# 05269854 (ReCore references/05269854): checked against this FLASH on 2026-12-11. AsdRelayControl
# sets and clears bits 4/3 of $047E; ReadAnalogInputs stores coolant and intake air at $0314/$0312;
# ProcessCoolantTemp selects the thermistor table on $0812 bits 3/4; the tables at $4034/$4024 match
# 04887050 byte for byte and are loaded by the same 14 LDX sites.
IMAGE_PROFILES = {
    "05269854": {
        "ram": {"ControlFlags943": 0x047E, "CoolantRaw": 0x0314, "AirTempRaw": 0x0312, "IoCtl12": 0x0812},
        "thermistor": {"ThermistorHot": 0x4034, "ThermistorCold": 0x4024},
    },
}


def rom_identities():
    """Exact identities (part number -> size, SHA-256) from the table in roms/README.md, the single
    identity source of this repository."""
    out = {}
    text = open(os.path.join(ROOT, "roms", "README.md"), encoding="utf-8").read()
    for m in re.finditer(r"^\| `(\w+)\.bin` \| (\d+) KB \| `([0-9a-f]{64})` \|", text, re.M):
        out[m.group(1)] = (int(m.group(2)) * 1024, m.group(3))
    return out


def identify_image(image, claimed=None, explicit=False):
    """Return the part number of an exact known image. A file name or --pn is a claim, not an
    identity: an unknown image, or a known image named as another known part number (or under an
    explicit --pn that differs), stops the run; a file name that is no part number is ignored."""
    digest = hashlib.sha256(image).hexdigest()
    known = [pn for pn, (size, sha) in rom_identities().items() if sha == digest and size == len(image)]
    if not known:
        raise ValueError("unknown image (%d bytes, SHA-256 %s...): not in roms/README.md; give --unlisted "
                         "with --pn to run it as an unqualified image" % (len(image), digest[:16]))
    if claimed and claimed != known[0] and (explicit or claimed in rom_identities()):
        raise ValueError("image is %s by its SHA-256, not %s as named; rename it or drop --pn"
                         % (known[0], claimed))
    return known[0]


def apply_image_profile(image, eq):
    """Add the input profile of eq's part number to eq, if it has one; refuse another FLASH."""
    pn = eq["__pn__"]
    prof = IMAGE_PROFILES.get(pn)
    if prof is None:
        return False
    digest = hashlib.sha256(image).hexdigest()
    pinned = rom_identities().get(pn, (None, ""))[1]
    if digest != pinned:
        raise ValueError("%s: the input profile was checked on FLASH %s... only, this image is %s...; "
                         "verify the addresses on this image and add a profile for it"
                         % (pn, pinned[:16], digest[:16]))
    for name, address in prof["ram"].items():
        eq.setdefault(name, address)
    eq["__thermistor__"] = dict(prof["thermistor"])
    return True


def thermistor_tables(image, pn, eq=None):
    """ThermistorHot/ThermistorCold as [(raw, tempc)] from their 2D tables in the image."""
    src = open(os.path.join(ROOT, "src", pn, "bank0.asm")).read()
    out = {}
    for name in ("ThermistorHot", "ThermistorCold"):
        m = re.search(r"^; %s \(\$([0-9A-F]{4,5})\)" % name, src, re.M)
        if m:
            a = int(m.group(1), 16)
        elif eq and name in eq.get("__thermistor__", {}):
            a = eq["__thermistor__"][name]
        else:
            continue
        n = image[a]
        out[name] = [(image[a + 2 + 2 * k], image[a + 3 + 2 * k]) for k in range(n)]
    return out


def thermistor_raw(table, temp_c):
    """Invert a raw -> tempc table (tempc = deg C + 128, falling with raw); clamp at its ends."""
    y = temp_c + 128
    pts = sorted(table)
    if y >= pts[0][1]:
        return pts[0][0]
    if y <= pts[-1][1]:
        return pts[-1][0]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if y1 <= y <= y0:
            return int(round(x0 + (y0 - y) * (x1 - x0) / float(y0 - y1)))
    return pts[-1][0]


def adc_mux(image, pn, eq):
    """(channel, port C select) -> RAM name, from the two tables ReadAnalogInputs loads (select
    masks, then destination pairs for channels 1 and 2)."""
    src = open(os.path.join(ROOT, "src", pn, "bank1.asm")).read()
    a = int(re.search(r"^; ReadAnalogInputs \(\$([0-9A-F]{5})\)", src, re.M).group(1), 16)
    imm = []
    for _ in range(80):
        ins = decode(image, a)
        if ins.mn in ("LDX", "LDY") and ins.mode == "IMM16":
            imm.append(dict(ins.vals)["jjkk"])
        a += ins.size
        if len(imm) == 2:
            break
    bank = a & 0xF0000
    names = {v: n for n, v in eq.items() if isinstance(v, int) and v < 0x1000}
    out = {}
    for k in range(8):
        m = image[bank | imm[0] + k]
        if not m:
            continue
        for ch in (1, 2):
            d = int.from_bytes(image[(bank | imm[1]) + 4 * k + 2 * (ch - 1):][:2], "big")
            if d:
                out[(ch, m & 7)] = names.get(d, "$%04X" % d)
    return out


def fault_rows(image, pn):
    """ReportFault entry address and FaultTable row address -> P-code text, from the sources."""
    src = "".join(open(os.path.join(ROOT, "src", pn, b + ".asm")).read() for b in ("bank0", "bank1"))
    rf = int(re.search(r"^; ReportFault \(\$([0-9A-F]{5})\)", src, re.M).group(1), 16)
    m = re.search(r"; FaultTable \(\$([0-9A-F]+)\): (\d+) rows", src)
    if m is None:
        return rf, {}  # Preserve raw row addresses when the source has no named table.
    table, count = int(m.group(1), 16), int(m.group(2))
    names = {}
    for i in range(count):
        a = table + 10 * i
        code = (image[a + 6] << 8) | image[a + 7]
        names[a] = "P%04X" % code if code else "row $%04X (blink %d)" % (a, image[a + 2])
    return rf, names


def labels(pn):
    src = os.path.join(ROOT, "src", pn)
    eq = {}
    text = open(os.path.join(src, "00_equates.asm")).read()
    for n, v in re.findall(r"^(\w+)\s+equ\s+\$([0-9A-Fa-f]+)", text, re.M):
        eq[n] = int(v, 16)
    if pn == "05269854":
        # Verified in this ROM's Isr_GPT_IC1, Isr_GPT_PAI and CamCrankSyncMonitor.
        for name, address in (("CrankSyncFlags", 0x03A1), ("CylinderIndex", 0x03A4),
                              ("CamCrankCount689", 0x0167), ("CamCrankFaultCounter", 0x06D7)):
            eq.setdefault(name, address)
    eq["__pn__"] = pn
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
    def __init__(self, image, eq, init_pins, edges, timeline, start_deg, adc, fsys, cost=1.0, timing="rough"):
        super().__init__(image, 0x1000)
        self.cost = cost
        # "rough": 2 + 2 x length clocks per instruction, 16 per interrupt entry (the original model);
        # "rm": CPU16RM Table 6-36 cycles with the SBEC3 wait states (tools/cpu16_timing.py)
        self.timing = Timing() if timing == "rm" else None
        self._ar, self._aw = [], []
        # gate measurements (both timing models): lowest SP, masked windows, IC1 service latency, nesting
        self.min_sp = 0x87FE
        self.mask_since, self.mask_ctx = None, None
        self.mask_max = {}                         # context -> longest window with IP >= 3 (clocks)
        self.ic1_set_t, self.ic1_lat_max, self.ic1_overruns = None, 0, 0
        self.nest_max, self.nested = 0, {}
        self.recog_hold = False                    # CPU16RM 9.6: the first handler instruction runs first
        self.isr_unmasked = {}                     # vector -> instructions run below IP 3 inside it (mask drops)
        self.fsys = fsys
        self.eq = eq
        self.clk = 0
        self.edges, self.ei = edges, 0
        self.pin = dict(init_pins)
        self.timeline, self.start_deg = timeline, start_deg
        self.adc_in = dict(ADC_DEFAULT)
        if isinstance(adc, dict):
            self.adc_in.update(adc)
        self.adc_mux = adc_mux(image, eq["__pn__"], eq) if eq else {}
        self.therm = thermistor_tables(image, eq["__pn__"], eq) if eq else {}
        self.tflg1 = self.tflg2 = 0
        self.tflg_read = [0, 0]                    # TFLG1/TFLG2 bits read as 1 since the last write
        self.tic = {1: 0, 2: 0, 3: 0}
        self.pacnt, self.pa_t = 0, 0
        self.oc_pins = {n: 0 for n in range(1, 6)}
        self.oc_log = []
        self.tcnt_prev = 0
        self.isr_log = []
        self.events = []
        self.isr_stack = []
        # CamCrankCount689 is consumed by the main loop (CamCrankSyncMonitor moves it into
        # CamCrankFaultCounter every 4th pass and clears it), so its increments are counted here.
        self.cce_addr = RAM_BASE + eq["CamCrankCount689"] if eq else None
        self.cam_err_events = 0
        self.rf_addr, self.fault_names = fault_rows(image, eq["__pn__"]) if eq else (None, {})
        self.faults = {}                  # ReportFault calls: name -> first clock
        self.div_policy = "keep"
        self.div_overflows = []
        self.t0 = 0                       # clock at which the engine pattern starts (after boot)
        self.pit_next = None              # next PIT tick (clock) once PITR/PICR enable it
        self.pit_flag = False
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
                if self.tflg1 & 0x01:
                    self.ic1_overruns += 1         # previous IC1 edge not yet serviced
                else:
                    self.ic1_set_t = t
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
            # GPT RM: OC1M/OC1D bit 3 = OC1, 4 = OC2, 5 = OC3, 6 = OC4, 7 = IC4/OC5
            m, d = self.mem[R["OC1M"]], self.mem[R["OC1D"]]
            for n in range(1, 6):
                if m & (1 << (n + 2)):
                    self.set_oc_pin(n, (d >> (n + 2)) & 1, t, 1)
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
        div = self.tdiv()
        base = t_prev - t_prev % div
        for ch, reg, bit in ((1, "TOC1", 0x08), (2, "TOC2", 0x10), (3, "TOC3", 0x20), (4, "TOC4", 0x40)):
            toc = (self.mem[R[reg]] << 8) | self.mem[R[reg] + 1]
            d = (toc - a) & 0xFFFF
            if 0 < d <= span:
                self.tflg1 |= bit
                self.oc_action(ch, base + d * div)
        if not self.mem[R["PACTL"]] & 0x04:     # I4/O5 = 0: OC5
            toc = (self.mem[R["TI4O5"]] << 8) | self.mem[R["TI4O5"] + 1]
            d = (toc - a) & 0xFFFF
            if 0 < d <= span:
                self.tflg1 |= 0x80
                self.oc_action(5, base + d * div)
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
        if self.pit_next is not None and new >= self.pit_next:
            self.pit_flag = True
            per = self.pit_period()
            self.pit_next = None if per is None else self.pit_next + per * ((new - self.pit_next) // per + 1)

    def pit_period(self):
        """SIM periodic timer: PITM x 4 (x 512 with PTP) cycles of the reference clock, in system
        clocks; the reference is the system clock / 512 (SYNCR $7F80), whatever --fsys is. None while
        PITM or the PICR level is zero."""
        pitr = (self.mem[0xFFA24] << 8) | self.mem[0xFFA25]
        if not pitr & 0xFF or not self.mem[0xFFA22] & 0x07:
            return None
        return (pitr & 0xFF) * 4 * (512 if pitr & 0x100 else 1) * 512

    # ----- peripherals
    def rb(self, a):
        a &= 0xFFFFF
        self._ar.append(a)
        if a < 0xFF000:
            return super().rb(a)
        if a in (R["TCNT"], R["TCNT"] + 1):
            v = self.tcnt_at(self.clk)
            return v >> 8 if a == R["TCNT"] else v & 0xFF
        if a == R["PORTGP"]:
            pins = (self.mem[a] & 0xFC) | (self.pin["crank"] * 3)
            if self.eq.get("__pn__") == "05269854":
                # GPT UM §11.6: PORTGP reads the pin, including active OC outputs.
                # With timer control disabled the PORTGP data latch drives the output.
                control = self.mem[R["TCTL1"]]
                for channel, shift, mask in ((3, 2, 0x20), (4, 4, 0x40)):
                    if self.mem[GPT + 6] & mask and (control >> shift & 3 or self.mem[R["OC1M"]] & mask):
                        pins = pins & ~mask | self.oc_pins[channel] * mask
            return pins
        if a == R["PACTL"]:
            return (self.mem[a] & 0x77) | (0x80 if self.pin["cam"] else 0)
        if a == R["PACNT"]:
            self.pa_account(self.clk)
            return self.pacnt
        for k in (1, 2, 3):
            ra = R["TIC%d" % k]
            if a in (ra, ra + 1):
                return self.tic[k] >> 8 if a == ra else self.tic[k] & 0xFF
        # GPT RM / EB265: a flag clears when it was read as 1 and is then written 0; remember the
        # bits read as 1 since the last write of the register.
        if a == R["TFLG1"]:
            self.tflg_read[0] |= self.tflg1
            return self.tflg1
        if a == R["TFLG2"]:
            self.tflg_read[1] |= self.tflg2
            return self.tflg2
        if a == ADC + 0x0E:
            return 0x80
        if a == ADC + 0x0F:
            return 0xFF
        if ADC + 0x10 <= a < ADC + 0x40:
            ch = (a - ADC - 0x10) // 2 % 8
            v = self.adc_value(ch)
            if a < ADC + 0x20:                     # right justified (the code reads the low byte)
                return v if a & 1 else 0
            return 0 if a & 1 else v               # left justified
        if a == QSM + 0x1F:
            return 0x80
        if a == 0xFFA05:                           # SYNCR low byte: SLOCK, synthesizer locked
            return self.mem[a] | 0x08
        return super().rb(a)

    def wb(self, a, v):
        a &= 0xFFFFF
        v &= 0xFF
        self._aw.append(a)
        if a < 0xFF000:
            if a == self.cce_addr and v == (self.mem[a] + 1) & 0xFF:
                self.cam_err_events += 1           # Isr_GPT_IC1 counted a cam/crank error
            return super().wb(a, v)
        self.writes.add(a)
        if a == R["TFLG1"]:
            self.tflg1 &= ~(self.tflg_read[0] & ~v) & 0xFF
            self.tflg_read[0] = 0
            return
        if a == R["TFLG2"]:
            self.tflg2 &= ~(self.tflg_read[1] & ~v) & 0xFF
            self.tflg_read[1] = 0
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
        if 0xFFA22 <= a <= 0xFFA25:              # PICR/PITR: (re)start the periodic timer
            self.mem[a] = v
            per = self.pit_period()
            self.pit_next = None if per is None else self.clk + per
            return
        if a == ADC + 0x0D:                         # ADCTL1 low: a conversion sequence starts
            self.adc_sel = self.mem[0xFFA41] & 7  # external multiplexer select, port C bits 0-2
        if a == R["CFORC"]:                        # GPT RM: FOC1 bit 3 ... FOC4 bit 6, FOC5 bit 7
            for n in range(1, 6):
                if v & (1 << (n + 2)):
                    self.oc_action(n, self.clk)
            return
        self.mem[a] = v

    def adc_value(self, ch):
        """8-bit result of channel ch: a direct input, or for channels 1 and 2 the multiplexed
        input that port C selected when the sequence started."""
        sel = getattr(self, "adc_sel", 0)
        name = self.adc_mux.get((ch, sel)) if sel else None
        if name is None:
            name = ADC_DIRECT[ch]
        if name in self.adc_in:
            return self.adc_in[name]
        if name in THERMISTOR_INPUT and self.therm:
            temp, bit = self.adc_in.get(THERMISTOR_INPUT[name][0]), THERMISTOR_INPUT[name][1]
            if temp is not None:
                # A resistive sensor follows the pull-up switch: the count for this temperature on
                # the table the code uses in the current range (IoCtl12 byte bit set: cold range).
                return thermistor_raw(self.therm["ThermistorCold" if self.mem[RAM_BASE + self.eq["IoCtl12"]] & bit
                                                  else "ThermistorHot"], temp)
        return self.adc_in.get("*", 0x80)

    # ----- instructions the shared model lacks (CPU16RM: LDED/STED move E then D as a long word)
    def op_LDED(self, ins, f, nxt):
        a = self.ea(ins)
        self.e, self.d = self.rw(a), self.rw(a + 2)

    def op_STED(self, ins, f, nxt):
        a = self.ea(ins)
        self.ww(a, self.e)
        self.ww(a + 2, self.d)

    # CPU16RM leaves IX and D unspecified after a divide overflow (EDIV, EDIVS) and the shared
    # model stops there. The real quotient is unknown, so the fixture applies a stated policy
    # (--div-overflow) and counts every case; a run that depends on it says so in its result.
    def _div_overflow(self, ins, q, signed):
        self.div_overflows.append(ins.addr)
        self.v = 1
        pol = self.div_policy
        if pol == "halt":
            raise Halt("%s quotient overflow at $%05X" % ("EDIVS" if signed else "EDIV", ins.addr))
        if pol == "saturate":
            self.ix = (0x7FFF if q > 0 else 0x8000) if signed else 0xFFFF
        elif pol == "truncate":
            self.ix = q & 0xFFFF
        # "keep": IX and D unchanged

    def op_EDIV(self, ins, f, nxt):
        num = (self.e << 16) | self.d
        if self.ix == 0:
            raise Halt("EDIV divide by zero at $%05X" % ins.addr)
        q, r = divmod(num, self.ix)
        if q > 0xFFFF:
            return self._div_overflow(ins, q, False)
        self.v = 0
        self.ix, self.d = q, r
        self.z = int(q == 0)
        self.c = 0

    def op_EDIVS(self, ins, f, nxt):
        dividend = (self.e << 16) | self.d
        dividend -= (1 << 32) if dividend & 0x80000000 else 0
        divisor = self.ix - (0x10000 if self.ix & 0x8000 else 0)
        if divisor == 0:
            raise Halt("EDIVS divide by zero at $%05X" % ins.addr)
        q, mag = divmod(abs(dividend), abs(divisor))
        if (dividend < 0) != (divisor < 0):
            q = -q
        if not -0x8000 <= q <= 0x7FFF:
            return self._div_overflow(ins, q, True)
        self.v = 0
        self.ix = self.nz(q, 16)
        self.d = (-mag if dividend < 0 else mag) & 0xFFFF
        self.c = int(2 * mag >= abs(divisor))

    # ----- interrupts and run loop
    def pending(self, ip):
        """Highest-priority interrupt above IP: (vector, level) or None. GPT at its ICR level
        (3), PIT at its PICR level and vector; GPT is taken first at the same level."""
        glev = (self.mem[R["ICR"]] >> 0) & 0x07 or 3
        if glev > ip:
            t1, t2 = self.tflg1 & self.mem[R["TMSK1"]], self.tflg2 & self.mem[R["TMSK2"]]
            if t2 & 0x10:
                return 0x40, glev                  # PAIF, moved to the top by ICR PAB = $B
            for bit, vec in ((0x01, 0x41), (0x02, 0x42), (0x04, 0x43), (0x08, 0x44), (0x10, 0x45),
                             (0x20, 0x46), (0x40, 0x47), (0x80, 0x48)):
                if t1 & bit:
                    return vec, glev
            if t2 & 0x80:
                return 0x49, glev
            if t2 & 0x20:
                return 0x4A, glev
        if self.pit_flag and (self.mem[0xFFA22] & 7) > ip:
            self.pit_flag = False                  # acknowledged
            return self.mem[0xFFA23], self.mem[0xFFA22] & 7
        return None

    def angle(self, clk=None):
        return self.start_deg + self.timeline.angle(max(0, (self.clk if clk is None else clk) - self.t0))

    def run(self, end_clk, max_isr_steps=60000, stop_pc=None):
        while self.clk < end_clk:
            pc = (self.pk << 16) | self.pc
            if pc == stop_pc:
                return True
            ip = (self.ccr() >> 5) & 7
            self.mask_track(ip, pc)
            p = None if self.recog_hold else self.pending(ip)
            if p is not None:
                vec, lev = p
                if vec == 0x41 and self.ic1_set_t is not None:
                    self.ic1_lat_max = max(self.ic1_lat_max, self.clk - self.ic1_set_t)
                    self.ic1_set_t = None
                if self.isr_stack:
                    key = (self.isr_stack[-1][0], vec)
                    self.nested[key] = self.nested.get(key, 0) + 1
                self.isr_stack.append([vec, self.clk, 0])
                self.nest_max = max(self.nest_max, len(self.isr_stack))
                handler = (self.mem[vec * 2] << 8) | self.mem[vec * 2 + 1]
                self.enter_accepted_irq(handler, lev)
                self.min_sp = min(self.min_sp, self.sp)
                self.recog_hold = True
                self.advance(EXCEPTION_CLOCKS if self.timing else 16)
                if vec in (0x40, 0x41):
                    self.events.append(("isr", self.angle(), vec))
                continue
            if pc == SENTINEL:
                nxt = [end_clk]
                if self.ei < len(self.edges):
                    nxt.append(self.edges[self.ei][0])
                nxt.append(self.next_oc_clk())
                if self.pit_next is not None:
                    nxt.append(self.pit_next)
                self.advance(max(1, min(nxt) - self.clk))
                continue
            ins_pc = pc
            if pc == self.rf_addr:
                n = self.fault_names.get(self.iy, "row $%04X" % self.iy)
                self.faults.setdefault(n, self.clk)
            self._ar, self._aw = [], []
            self.step(pc)
            self.recog_hold = False
            self.min_sp = min(self.min_sp, self.sp)
            if self.isr_stack:
                self.isr_stack[-1][2] += 1
                if self.isr_stack[-1][2] > max_isr_steps:
                    raise Halt("interrupt $%02X runs past %d instructions (pc $%05X)" % (self.isr_stack[-1][0], max_isr_steps, ins_pc))
                if self.ins.mn == "RTI":
                    v, t0, n = self.isr_stack.pop()
                    self.isr_log.append((v, self.clk - t0, n))
                    self.snapshot(t0)
            if self.timing:
                ins = self.ins
                taken = ((self.pk << 16) | self.pc) != ((ins.addr + ins.size) & 0xFFFFF)
                n = self.timing.clocks(ins, taken, self._ar, self._aw)
            else:
                n = 2 + 2 * self.ins.size
            self.advance(int(n * self.cost))
        return False

    def mask_track(self, ip, pc):
        """Windows with IP >= 3 (the GPT, PIT and SCI level): the longest per context (the
        interrupt vector that raised the mask, or the foreground address of the ORP)."""
        if ip < 3 and self.isr_stack:
            v = self.isr_stack[-1][0]
            self.isr_unmasked[v] = self.isr_unmasked.get(v, 0) + 1
        if ip >= 3:
            if self.mask_since is None:
                self.mask_since = self.clk
                if self.isr_stack:
                    self.mask_ctx = "isr $%02X" % self.isr_stack[-1][0]
                else:
                    rp = self.eq.get("RefPeriod") if self.eq else None
                    stopped = rp is not None and self.mem[RAM_BASE + rp] >= 0x7F    # CalcEngineRpm's stopped test
                    self.mask_ctx = "fg $%05X%s" % (pc, " stopped" if stopped else "")
        elif self.mask_since is not None:
            d = self.clk - self.mask_since
            if d > self.mask_max.get(self.mask_ctx, 0):
                self.mask_max[self.mask_ctx] = d
            self.mask_since = None

    def boot(self, max_clk):
        """Run Reset from the reset vector until MainLoop (the target of Reset's wait for SLOCK),
        with the engine pattern held back; then start the pattern from the current clock."""
        reset = (self.mem[2] << 8) | self.mem[3]
        mainloop = None
        a = reset
        for _ in range(20000):
            ins = decode(self.mem, a)
            if ins is None:
                break
            if ins.mn == "BRSET" and dict(ins.vals).get("gggg") == 0x7A05 and dict(ins.vals).get("mm") == 0x08:
                mainloop = ins.target()
                break
            a += ins.size
        if mainloop is None:
            raise Halt("MainLoop not found after Reset")
        edges, self.edges, self.ei = self.edges, [], 0
        self.zk, self.sk = self.mem[0] & 15, self.mem[1] >> 4      # word 0: ZK, SK, PK
        self.sp = (self.mem[4] << 8) | self.mem[5]
        self.iz = (self.mem[6] << 8) | self.mem[7]
        self.jump(reset)
        self.set_ccr(self.ccr() | 0xE0, pk=False)
        if not self.run(max_clk, stop_pc=mainloop):
            raise Halt("Reset did not reach MainLoop ($%05X)" % mainloop)
        self.t0 = self.clk
        self.mask_since = None                     # windows of the boot are not measured
        self.min_sp, self.ic1_lat_max, self.ic1_overruns = 0x87FE, 0, 0
        self.mask_max, self.nested, self.nest_max, self.isr_unmasked = {}, {}, 0, {}
        self.edges = [(t + self.t0, p, lv, ang) for t, p, lv, ang in edges]
        self.events = []
        self.isr_log = []
        self.oc_log = []
        return mainloop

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
    '250 rpm, crank pulse 10 us between references': (0, 0, True),
    '250 rpm, crank notch 20 us in wide window': (0, 0, True),
    '250 rpm, crank pulse 10 us at the 200° cam edge': (0, 2, True),
}

# The same with --main (Reset, main loop and PIT running); where the ROMs differ, by part number.
SCENARIO_EXPECTED_MAIN = {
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
    '3000 rpm, crank burst 5 x 20 us high in wide window': {'04887050': (1, 0, True), '05293013AC': (0, 0, True)},
    '3000 rpm, cam burst 5 x 100 us in low gap': (1, 0, True),
    'cam dead from start, 800 rpm': (0, 0, False),
    '250 rpm, crank pulse 10 us between references': (1, 0, True),
    '250 rpm, crank notch 20 us in wide window': (1, 0, True),
    '250 rpm, crank pulse 10 us at the 200° cam edge': (1, 1, True),
}


def scenarios(long=False):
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
    # cranking speed, where the IC1 noise filter is off once RefPeriod's high byte is non-zero
    # (needs --main: without the main loop RefPeriod stays too small and the filter stays on)
    for us, what, a in ((10, "pulse 10 us between references", 215), (20, "notch 20 us in wide window", 260),
                        (10, "pulse 10 us at the 200° cam edge", 200)):
        sc.append(dict(name="250 rpm, crank %s" % what, rpm=[(0, 250), (1, 250)],
                       faults=[("glitch", "crank", C + a, us)]))
    if long:
        # long enough for CamCrankSyncMonitor's check every 256 main-loop passes (about 3.2 s)
        sc.append(dict(name="3000 rpm, 2nd reference missing every cycle, 200 cycles", rpm=[(0, 3000), (1, 3000)],
                       faults=[("drop", "crank", c * 720 + 308) for c in range(1, 200)], cycles=200))
    for d in sc:
        d.setdefault("faults", [])
    return sc


def next_tdc(a):
    a %= 720
    return int(((a // 180) + 1) * 180) % 720


# --relays cases: (name, key-on delay before the first edge in s, rpm, cycles, time after the last
# edge in s, extra inputs, drop the cam edges)
RELAY_CASES = [("key-on, no cranking", 3.0, 200, 1, 0.0, {}, False),
               ("key-on, coolant 0 deg C", 3.0, 200, 1, 0.0, {"CoolantC": 0}, False),
               ("cranking 200 rpm, 8 cycles, then stopped", 1.5, 200, 8, 3.0, {}, False),
               ("cranking 200 rpm without cam signal", 1.5, 200, 8, 3.0, {}, True),
               ("800 rpm, 60 cycles, then stopped", 1.0, 800, 60, 3.0, {}, False),
               ("1500 rpm, 400 cycles (32 s), then stopped", 1.0, 1500, 400, 2.0, {}, False),
               ("cranking 200 rpm at 0 deg C and 10.5 V, then stopped", 1.5, 200, 8, 4.0,
                {"CoolantC": 0, "BatteryVolts": 0xA8}, False)]
# Recorded change times in ms from power-on ("00" = both relays on, "18" = both off); per image,
# so a result recorded for one image never stands for another. Recorded at 16.000 MHz on 2026-12-24.
RELAY_EXPECTED = {
    "04887050": [[(23.9, "00"), (735.9, "18"), (3063.9, "00")],
                 [(19.0, "00"), (1485.0, "18"), (3059.0, "00")],
                 [(23.9, "00"), (735.9, "18"), (1563.9, "00"), (7071.9, "18")],
                 [(23.9, "00"), (735.9, "18")],
                 [(23.9, "00"), (735.9, "18"), (1033.9, "00"), (10809.9, "18")],
                 [(23.9, "00"), (735.9, "18"), (1027.9, "00"), (33551.9, "18")],
                 [(19.0, "00"), (1485.0, "18"), (1559.0, "00"), (8547.0, "18")]],
    # 05269854: FLASH from ReCore references/05269854 (aef58a61...), run with that file path; uses
    # IMAGE_PROFILES["05269854"]
    "05269854": [[(23.9, "00"), (735.9, "18"), (3063.9, "00")],
                 [(18.9, "00"), (1484.9, "18"), (3058.9, "00")],
                 [(23.9, "00"), (735.9, "18"), (1563.9, "00"), (7071.9, "18")],
                 [(23.9, "00"), (735.9, "18")],
                 [(23.9, "00"), (735.9, "18"), (1033.9, "00"), (10809.9, "18")],
                 [(23.9, "00"), (735.9, "18"), (1027.9, "00"), (33551.9, "18")],
                 [(18.9, "00"), (1484.9, "18"), (1558.9, "00"), (8546.9, "18")]],
    "05293013AC": [[(24.5, "00"), (736.5, "18"), (3064.5, "00")],
                   [(19.5, "00"), (1483.5, "18"), (3059.5, "00")],
                   [(24.5, "00"), (736.5, "18"), (1564.5, "00"), (7072.5, "18")],
                   [(24.5, "00"), (736.5, "18")],
                   [(24.5, "00"), (736.5, "18"), (1034.5, "00"), (10810.5, "18")],
                   [(24.5, "00"), (736.5, "18"), (1028.5, "00"), (33552.5, "18")],
                   [(19.5, "00"), (1483.5, "18"), (1559.5, "00"), (8547.5, "18")]],
}


def relay_run(args):
    image_path, pn, prof, case, adc, fsys = args
    name, delay, rpm, cycles, after, extra, dead_cam = case
    image = open(image_path, "rb").read()
    eq = labels(pn)
    res = dict(case=name)
    try:
        apply_image_profile(image, eq)
    except ValueError as e:
        res["error"] = str(e)
        return res
    tl = Timeline([(0, rpm), (cycles * 720, rpm)], fsys)
    init, edges = edges_from_profile(prof, 1, 1, 0, tl, 0, cycles, ())
    if dead_cam:
        edges = [e for e in edges if e[1] != "cam"]
    d = int(delay * fsys)
    edges = [(e[0] + d,) + tuple(e[1:]) for e in edges]
    cpu = Bench(image, eq, init, edges, tl, 0, dict(adc, **extra), fsys, 1.0)
    try:
        cpu.boot(int(0.5 * fsys))
        a943 = RAM_BASE + eq["ControlFlags943"]
        end = cpu.t0 + d + int(tl.clk(cycles * 720)) + int(after * fsys)
        step, t, prev, out = int(2e-3 * fsys), cpu.t0, None, []
        while t < end:
            t += step
            cpu.run(t)
            v = cpu.mem[a943] & 0x18
            if v != prev:
                out.append((round(cpu.clk / fsys * 1e3, 1), "%02X" % v))
                prev = v
    except (Halt, NotImplementedError, KeyError, IndexError) as e:
        res["error"] = "%s: %s" % (type(e).__name__, e)
        return res
    res.update(boot_ms=round(cpu.t0 / fsys * 1e3, 1), first_edge_ms=round((cpu.t0 + d) / fsys * 1e3, 1),
               last_edge_ms=round((cpu.t0 + d + tl.clk(cycles * 720)) / fsys * 1e3, 1), changes=out)
    return res


def one_run(args):
    image_path, pn, prof, inv_crank, inv_cam, shift, rpm, start, cycles, adc, fsys, cost, trace = args[:13]
    scen = args[13] if len(args) > 13 else None
    main = args[14] if len(args) > 14 else False
    div_policy = args[15] if len(args) > 15 else "keep"
    timing = args[16] if len(args) > 16 else "rough"
    image = open(image_path, "rb").read()
    eq = labels(pn)
    points = scen["rpm"] if scen else [(0, rpm), (cycles * 720, rpm)]
    faults = scen["faults"] if scen else ()
    tl = Timeline(points, fsys)
    init, edges = edges_from_profile(prof, inv_crank, inv_cam, shift, tl, start, cycles, faults)
    cpu = Bench(image, eq, init, edges, tl, start, adc, fsys, cost, timing)
    cpu.div_policy = div_policy
    res = dict(inv_crank=inv_crank, inv_cam=inv_cam, shift=shift, rpm=rpm, start=start, timing=timing)
    if scen:
        res["scenario"] = scen["name"]
    try:
        if main:
            cpu.boot(int(0.5 * fsys))
            res["boot_ms"] = round(cpu.t0 / fsys * 1e3, 2)
        cpu.run(cpu.t0 + int(tl.clk(cycles * 720)))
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
               cam_errors=cpu.cam_err_events,
               cam_fault_counter=cpu.mem[RAM_BASE + eq["CamCrankFaultCounter"]],
               faults_reported={n: round((t - cpu.t0) / fsys, 3) for n, t in sorted(cpu.faults.items(), key=lambda x: x[1])},
               refs=sum(1 for e in cpu.events if e[0] == "isr" and e[2] == 0x41),
               cyl_by_tdc={k: sorted(v) for k, v in sorted(per_tdc.items())},
               isr_max_us={("$%02X" % v): round(max(d for vv, d, n in cpu.isr_log if vv == v) / fsys * 1e6, 1)
                           for v in sorted({x[0] for x in cpu.isr_log})},
               isr_max_ins={("$%02X" % v): max(n for vv, d, n in cpu.isr_log if vv == v)
                            for v in sorted({x[0] for x in cpu.isr_log})},
               final_flags=cpu.mem[RAM_BASE + eq["CrankSyncFlags"]],
               div_overflows={("$%05X" % a): cpu.div_overflows.count(a) for a in sorted(set(cpu.div_overflows))},
               min_sp="$F%04X" % cpu.min_sp,
               mask_max_us={k: round(v / fsys * 1e6, 1) for k, v in sorted(cpu.mask_max.items(), key=lambda x: -x[1])[:6]},
               ic1_latency_max_us=round(cpu.ic1_lat_max / fsys * 1e6, 1), ic1_overruns=cpu.ic1_overruns,
               nest_max=cpu.nest_max, nested={"$%02X in $%02X" % (b, a): n for (a, b), n in sorted(cpu.nested.items())},
               isr_unmasked={"$%02X" % v: n for v, n in sorted(cpu.isr_unmasked.items())})
    lc = cpu.t0 + int(tl.clk((cycles - 1) * 720))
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
    ap.add_argument("--pn", help="claimed part number (default: image file name); the image's SHA-256 "
                                 "in roms/README.md decides")
    ap.add_argument("--unlisted", action="store_true",
                    help="run an image that is not in roms/README.md (patched or new) under --pn; no input "
                         "profile, no recorded result and no --check")
    ap.add_argument("--profile", default=DEFAULT_PROFILE)
    ap.add_argument("--rpm", default="150,300,800,3000,6000")
    ap.add_argument("--starts", default="0,250,500")
    ap.add_argument("--cycles", type=int, default=6)
    ap.add_argument("--inputs", default="",
                    help="sensor inputs as NAME=value (8-bit raw ADC, 0-255 for 0-5 V), comma separated; "
                         "names from ADC_DEFAULT, '*' for any other input")
    ap.add_argument("--fsys", type=float, default=FSYS, help="system clock in Hz (default 16.000 MHz)")
    ap.add_argument("--cost", type=float, default=1.0, help="scale of the instruction time model (timing sensitivity)")
    ap.add_argument("--timing", default="rough", choices=("rough", "rm"),
                    help="instruction time: rough (2 + 2 x length clocks, the recorded results) or rm (CPU16RM "
                         "Table 6-36 cycles with the SBEC3 wait states, tools/cpu16_timing.py)")
    ap.add_argument("--one", help="INV_CRANK,INV_CAM,SHIFT for a single combination")
    ap.add_argument("--div-overflow", default="keep", choices=("keep", "saturate", "truncate", "halt"),
                    help="what EDIV/EDIVS leave on quotient overflow, which CPU16RM leaves unspecified "
                         "(keep: IX and D unchanged); every case is counted in the result")
    ap.add_argument("--main", action="store_true",
                    help="boot through Reset and run the stock main loop and PIT between interrupts (slow)")
    ap.add_argument("--scenarios", action="store_true",
                    help="speed changes, missing edges and glitches with the locking polarity (or --one)")
    ap.add_argument("--relays", action="store_true",
                    help="ASD and fuel pump relay bit timeline after Reset in seven cases (main loop, slow)")
    ap.add_argument("--trace", action="store_true")
    ap.add_argument("--only", help="run only the scenarios whose name contains this text")
    ap.add_argument("--long", action="store_true", help="add the 200-cycle cam/crank fault scenario (with --main: P1391)")
    ap.add_argument("--json", help="write all results to this file")
    ap.add_argument("--check", action="store_true",
                    help="exit 1 unless the verdicts match the recorded result for the vendored profile")
    ap.add_argument("-j", type=int, default=os.cpu_count())
    a = ap.parse_args()
    claimed = a.pn or os.path.splitext(os.path.basename(a.image))[0]
    image_bytes = open(a.image, "rb").read()
    if a.unlisted:
        if not a.pn or a.check:
            ap.error("--unlisted needs --pn and excludes --check")
        if any(sha == hashlib.sha256(image_bytes).hexdigest() for _, sha in rom_identities().values()):
            ap.error("this image is listed in roms/README.md; run it without --unlisted")
        pn = a.pn
        print("UNQUALIFIED image %s (SHA-256 %s...), run under the labels of %s"
              % (a.image, hashlib.sha256(image_bytes).hexdigest()[:16], pn))
    else:
        try:
            pn = identify_image(image_bytes, claimed, explicit=bool(a.pn))
        except ValueError as e:
            ap.error(str(e))
        if pn != claimed:
            print("identified as %s by SHA-256 (file name %s)" % (pn, os.path.basename(a.image)))
    a.adc = {k: int(v, 0) for k, v in (x.split("=") for x in a.inputs.split(",") if x)}
    raw = open(a.profile, "rb").read()
    prof = json.loads(raw)
    print("image %s, profile %s (sha256 %s), status %s" % (pn, prof["id"], hashlib.sha256(raw).hexdigest()[:16], prof.get("status")))
    if a.relays:
        jobs = [(a.image, pn, prof, c, a.adc, a.fsys) for c in RELAY_CASES]
        with Pool(min(a.j, len(jobs))) as p:
            res = p.map(relay_run, jobs)
        print("ControlFlags943 bits 4/3 (00 = ASD and fuel pump on, 18 = off), ms from power-on")
        for r in res:
            if "error" in r:
                print("%-45s ERROR %s" % (r["case"], r["error"]))
                continue
            print("%-45s edges %s-%s ms: %s" % (r["case"], r["first_edge_ms"], r["last_edge_ms"],
                  ", ".join("%s %s" % (v, t) for t, v in r["changes"])))
        if a.json:
            with open(a.json, "w") as f:
                json.dump(res, f, indent=1)
        if a.check:
            want = RELAY_EXPECTED.get(pn)
            bad = 0
            for r, w in zip(res, want or []):
                got = r.get("changes")
                if not got or len(got) != len(w) or any(gv != wv or abs(gt - wt) > 32 for (gt, gv), (wt, wv) in zip(got, w)):
                    bad += 1
            if want is None:
                bad = len(res)
            print("check: %d of %d relay cases differ from the recorded result" % (bad, len(res)))
            return 1 if bad else 0
        return 0
    if a.scenarios:
        c, m, sh = (int(x) for x in (a.one or "1,1,0").split(","))
        jobs = [(a.image, pn, prof, c, m, sh, sc["rpm"][-1][1], 0, sc.get("cycles", 6), a.adc, a.fsys, a.cost, False, sc,
                 a.main, a.div_overflow, a.timing)
                for sc in scenarios(a.long) if not a.only or a.only in sc["name"]]
        with Pool(a.j) as p:
            res = p.map(one_run, jobs)
        print("%-50s %-5s %-20s %-10s %-9s %s" % ("scenario", "drops", "drop at (deg)", "resync°", "camerr/flt", "wrong index at (deg) / last cycle"))
        for r in res:
            if "error" in r:
                print("%-50s ERROR %s" % (r["scenario"], r["error"]))
                continue
            w = r["wrong_index"]
            print("%-50s %-5s %-20s %-10s %-9s %s / %s" % (r["scenario"], r["drops"],
                  ",".join(map(str, r["drop_angles"][:4])) or "-", ",".join(map(str, r["resync_deg"][:4])) or "-",
                  "%d/%d" % (r["cam_errors"], r["cam_fault_counter"]),
                  (",".join(map(str, w[:4])) + (" (+%d)" % (len(w) - 4) if len(w) > 4 else "")) or "-",
                  "ok" if r["last_cycle_ok"] else "NOT OK"))
        if a.json:
            with open(a.json, "w") as f:
                json.dump(res, f, indent=1)
        if a.check:
            def want(name):
                w = (SCENARIO_EXPECTED_MAIN if a.main else SCENARIO_EXPECTED).get(name)
                return w.get(pn) if isinstance(w, dict) else w
            bad = [r for r in res if "error" in r or want(r["scenario"]) !=
                   (r["drops"], len(r["wrong_index"]), r["last_cycle_ok"])]
            bad = [r for r in bad if r["scenario"] in SCENARIO_EXPECTED or "error" in r]
            print("check: %d of %d scenarios differ from the recorded result" % (len(bad), len(res)))
            return 1 if bad else 0
        return 0
    combos = [tuple(int(x) for x in a.one.split(","))] if a.one else \
        [(c, m, s) for c in (0, 1) for m in (0, 1) for s in (0, 360)]
    jobs = [(a.image, pn, prof, c, m, s, int(r), int(st), a.cycles, a.adc, a.fsys, a.cost, a.trace, None, a.main, a.div_overflow, a.timing)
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

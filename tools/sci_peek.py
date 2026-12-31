#!/usr/bin/env python3
"""Read-only memory access to a stock SBEC3 PCM over SCI with a ChryslerScanner (V1 or V2).

The stock 128 KiB SBEC3 firmware answers SCI command $26 with one byte of memory: the request is
26 BB HH LL (bank, address high, address low), banks $00/$01 are flash, bank $0F is RAM and
registers. Each request byte is echoed, then the answer byte follows. The command needs no security
unlock and writes nothing (traced on 04887050 $133E0 and 05293013AC $16600; CPU16-model check in
ReCore patches/spark/v2/stock_sci_memory_read_audit.py; the self-test below also runs 05269854).

This program sends only that command, and only for banks $00, $01 and $0F. It never sends a write,
an unlock or any other command to the PCM.

Modes:

  poll   read a RAM range again and again (default $F85F2..$F85FF, the ReCore candidate bytes) and
         log every value with time and a scenario label to CSV; nonzero values are flagged.
  dump   read banks $00 and $01 (128 KiB flash) into a file, resumable (key on, engine off).
  peek   read single addresses.
  log    read a list of named RAM parameters (labels from src/<image>) once per sweep and write one
         CSV row per sweep (`log --list` shows them). Default --params fuel,ignition:
           fuel      the inputs and output of CalcFuelPulse, the O2 trims, coolant;
           ignition  final spark angle (spark), base table (spark_base), EGR adder (spark_egr),
                     coolant and intake air terms (spark_coolant, spark_iat), knock retard
                     (knock_retard, negative = retard), EGR output bit (egr_flags bit 2), throttle,
                     intake air temperature. Degrees = signed byte / 2, in the *_deg columns.
           wot       not in the default: rpm, MAP, FuelModeFlags (bit 5 = WOT mode), throttle and the
                     adaptive trim, five single-byte reads, for full-throttle pulls logged beside a
                     wideband (about 0.55 s a row at 110 ms a read).
         16-bit values are read high, low, high and read again if the high byte changed in between,
         so a row never holds a torn word. --params fuel alone gives faster rows.
  selftest  run the packet code against a simulated scanner whose PCM is the stock firmware in the
         CPU16 model (needs roms/<image>.bin or the build in build/, and src/<image>); no hardware.

ChryslerScanner USB framing (V1 UART protocol and V2 API reference of laszlodaniel/ChryslerScanner):
3D, length (2 bytes, big endian, = payload + 2), routing/data code, mode/sub-data code, payload,
8-bit sum. Message to the PCM: routing $26, mode $02 (single message), payload = the raw SCI bytes.
Messages from the PCM: routing $87 (V1) or $A7 (V2), payload = 4-byte timestamp + bytes received
on the SCI line (the echo and the answer). USB serial 250000 baud 8N1.

The SCI bus must be set to the PCM at 7812.5 baud with the configuration the car needs. Either set
it once in the ChryslerScanner GUI (then close the GUI, the port can have only one user) or pass
--set-sci A|B (non-inverted logic, low speed). The settings byte differs between the V1 protocol of
2020 and the later V1 and V2 firmware; both are handled and the scanner's confirmation is checked.

Without --port (or with --port auto) the scanner is found automatically: each serial port is opened
in turn, USB adapters of the kinds a ChryslerScanner uses first, and the first one that answers the
ChryslerScanner handshake is used. This writes the handshake request to every port it tries, so with
other serial devices attached, give --port.

  python3 tools/sci_peek.py log --pn 05269854 --scenario idle --csv stock.csv    # port found automatically
  python3 tools/sci_peek.py poll --port COM5 --scenario idle --csv bench.csv
  python3 tools/sci_peek.py poll --port /dev/ttyUSB0 --range F85F2-F85FF --sweeps 20
  python3 tools/sci_peek.py dump --port COM5 --out pcm_dump.bin
  python3 tools/sci_peek.py peek --port COM5 --debug 00000 F85F2      # first contact: raw frames
  python3 tools/sci_peek.py log --list --pn 05269854
  python3 tools/sci_peek.py log --pn 05269854 --params wot --scenario wot --csv wot.csv   # beside a wideband
  python3 tools/sci_peek.py selftest
"""
import argparse
import csv
import os
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SYNC = 0x3D
TX_SCI_PCM = 0x26               # V1: source USB, target PCM, message TX; V2: host->scanner, SCI PCM, TX
RX_SCI_PCM = (0x87, 0xA7)       # V1: source PCM, target USB, message RX; V2: scanner->host, SCI PCM, RX
ALLOWED_BANKS = (0x00, 0x01, 0x0F)


def frame(routing, mode, payload=b""):
    body = bytes([SYNC, (len(payload) + 2) >> 8, (len(payload) + 2) & 0xFF, routing, mode]) + bytes(payload)
    return body + bytes([sum(body) & 0xFF])


def read_request(bank, addr):
    """The only PCM message this program builds: 26 BB HH LL."""
    if bank not in ALLOWED_BANKS or not 0 <= addr <= 0xFFFF:
        raise ValueError("refused: bank $%02X address $%04X (read-only banks $00, $01, $0F)" % (bank, addr))
    return bytes([0x26, bank, addr >> 8, addr & 0xFF])


class Parser:
    """Splits the scanner's USB stream into frames; keeps the bytes received from the PCM."""

    def __init__(self):
        self.buf = bytearray()
        self.sci = bytearray()
        self.frames = []

    def feed(self, data):
        self.buf += data
        while True:
            i = self.buf.find(SYNC)
            if i < 0:
                self.buf.clear()
                return
            del self.buf[:i]
            if len(self.buf) < 5:
                return
            n = (self.buf[1] << 8) | self.buf[2]
            total = n + 4
            if n < 2 or n > 1030:
                del self.buf[0]
                continue
            if len(self.buf) < total:
                return
            f = bytes(self.buf[:total])
            if sum(f[:-1]) & 0xFF != f[-1]:
                del self.buf[0]
                continue
            del self.buf[:total]
            routing, mode, payload = f[3], f[4], f[5:-1]
            self.frames.append((routing, mode, payload))
            if routing in RX_SCI_PCM and len(payload) > 4:
                self.sci += payload[4:]


class Scanner:
    def __init__(self, port, baud=250000, timeout=0.05, link=None, debug=False):
        if link is None:
            import serial                                  # pyserial
            link = serial.Serial()
            link.port, link.baudrate, link.timeout = port, baud, timeout
            # Both modem lines off before the port opens, as the ChryslerScanner GUI has them (.NET
            # SerialPort defaults). V1 (Arduino Mega): DTR would reset the board. V2 (ESP32): the
            # USB-UART auto-reset circuit holds EN low while RTS is on and DTR off, so with pyserial's
            # default RTS the ESP32 stays in reset for as long as the port is open and never answers.
            link.dtr = False
            link.rts = False
            link.open()
        self.link = link
        self.p = Parser()
        self.version = None
        self.debug = debug
        self.restarts = 0
        if port is not None and getattr(link, "is_open", False):
            self.wait_ready()

    def wait_ready(self, quiet=1.5, limit=8.0):
        """Wait until the scanner can take a request. Opening the port can restart the V2: the line
        changes reach the ESP32's reset circuit. It then prints its boot log on the same port,
        restores its settings and announces the restart (Reset, mode 01). A request that arrives
        while it starts can crash it (seen with firmware v0.8.9: assert in xQueueGenericSend, then a
        restart, again and again while requests keep coming). So nothing is sent before that
        announcement, or before the port has been quiet for `quiet` seconds (no restart: V1, or a
        V2 that did not restart). Returns "ready", "quiet" or "timeout"."""
        start = last = time.time()
        seen = False
        raw = bytearray()
        while time.time() - start < limit:
            data = self.link.read(self.link.in_waiting or 1)
            now = time.time()
            if data:
                if self.debug:
                    print("  usb <- " + data.hex(" ").upper())
                last, seen = now, True
                raw += data
                self.p.feed(data)
                if any(r == 0x80 and m == 0x01 for r, m, _ in self.p.frames):
                    self.pump(0.3)                     # settings echoes that may follow
                    self.p.frames.clear()
                    self.restarts = raw.count(b"Rebooting")
                    return "ready"
            elif now - last >= quiet:
                self.p.frames.clear()
                self.restarts = raw.count(b"Rebooting")
                return "ready" if seen else "quiet"
        self.restarts = raw.count(b"Rebooting")
        return "timeout"

    def pump(self, seconds):
        end = time.time() + seconds
        while time.time() < end:
            data = self.link.read(self.link.in_waiting or 1)
            if data:
                if self.debug:
                    print("  usb <- " + data.hex(" ").upper())
                self.p.feed(data)

    def handshake(self, timeout=2.5):
        """Handshake request (bus USB, command 1, mode 0). If it gets no answer within 1 s, one
        hardware/firmware information request (command 4, mode 1; what the GUI sends first) is
        sent; a V2 answers it with routing $85, mode 1. No other repeats."""
        self.p.frames.clear()
        self.link.write(frame(0x01, 0x00))
        end = time.time() + timeout
        info_at = time.time() + 1.0
        while time.time() < end:
            if info_at and time.time() >= info_at:
                self.link.write(frame(0x04, 0x01))
                info_at = None
            self.pump(0.05)
            for routing, mode, payload in self.p.frames:
                text = bytes(payload).decode("ascii", "replace")
                if "CHRYSLERCCDSCISCANNER" in text:
                    self.version = 1
                    return 1
                if "CHRYSLERSCANNER" in text or (routing == 0x85 and mode == 0x01):
                    self.version = 2
                    return 2
        raise RuntimeError("no handshake from the scanner (port, baud rate, GUI still open?)")

    def set_sci(self, config):
        """SCI bus to the PCM: 7812.5 baud, not inverted, pins of configuration A or B. Returns True
        when the scanner confirms the setting.

        The V2 and the V1 firmware of 2024 (v0.9.12) use the same settings byte. The V1 protocol
        document of 2020 has another one: there bit 5 means "change the settings" and bit 4 "enabled",
        in the newer firmware bit 5 selects the transmission controller and bit 4 NGC mode. So the
        newer byte goes first. A V1 with the old firmware ignores it, because bit 5 is clear, and
        then gets the old byte."""
        b = (config.upper() == "B") << 2 | 0x01
        new, old = 0x80 | b, 0x80 | 0x20 | 0x10 | b
        for value in (new, old, new) if self.version == 1 else (new,):
            self.p.frames.clear()
            self.link.write(frame(0x03, 0x03, bytes([value])))
            end = time.time() + 0.6
            while time.time() < end:
                self.pump(0.05)
                r = [bytes(p) for c, m, p in self.p.frames if c & 0x0F == 0x03 and m == 0x03]
                if value == new and bytes([new]) in r or value == old and bytes([0, old & ~0x20]) in r:
                    return True
                if value == old and bytes([old]) in r:
                    break              # a newer firmware that missed the first request: set it right again
        return False

    def read(self, bank, addr, timeout=0.6, retries=3):
        req = read_request(bank, addr)
        for _ in range(retries):
            self.p.sci.clear()
            f = frame(TX_SCI_PCM, 0x02, req)
            if self.debug:
                print("  usb -> " + f.hex(" ").upper())
            self.link.write(f)
            end = time.time() + timeout
            while time.time() < end:
                self.pump(0.01)
                s = bytes(self.p.sci)
                i = s.find(req)
                if i >= 0 and len(s) > i + 4:
                    return s[i + 4]
            s = bytes(self.p.sci)
            if len(s) == 1:
                # a scanner firmware that strips the echo delivers the answer byte alone
                return s[0]
            time.sleep(0.05)
        return None


# USB serial adapters a ChryslerScanner is built on (VID): Silicon Labs CP210x, WCH CH340, FTDI,
# Arduino, Espressif. Tried first; other ports (Bluetooth and the like) only after them.
SCANNER_VIDS = (0x10C4, 0x1A86, 0x0403, 0x2341, 0x303A)


def serial_ports():
    """Serial port names, USB adapters of the known kinds first."""
    from serial.tools import list_ports
    ports = list(list_ports.comports())
    ports.sort(key=lambda p: (p.vid not in SCANNER_VIDS, p.vid is None, p.device))
    return [p.device for p in ports]


def find_scanner(baud, debug=False, ports=None, opener=None, handshake_timeout=2.5):
    """--port auto: open each serial port in turn and keep the first one whose device answers the
    ChryslerScanner handshake (the same request the GUI sends first). Returns (port, Scanner)."""
    ports = serial_ports() if ports is None else ports
    opener = opener or (lambda port: Scanner(port, baud, debug=debug))
    tried = []
    for port in ports:
        try:
            sc = opener(port)
        except Exception as e:                     # busy (GUI open), no access, not a serial device
            tried.append("%s: cannot open (%s)" % (port, e.__class__.__name__))
            continue
        try:
            sc.handshake(handshake_timeout)
            return port, sc
        except RuntimeError:
            tried.append("%s: no answer%s" % (port, ", restarted %d times while starting" % sc.restarts
                                                 if getattr(sc, "restarts", 0) else ""))
            try:
                sc.link.close()
            except Exception:
                pass
    raise SystemExit("no ChryslerScanner found at %d baud (%s). Close the ChryslerScanner GUI, check the "
                     "cable and the scanner's USB baud rate (GUI menu; --baud 115200), or give --port COMx"
                     % (baud, "; ".join(tried) or "no serial ports"))


def parse_range(text):
    a, _, b = text.partition("-")
    lo = int(a, 16)
    hi = int(b, 16) if b else lo
    return lo, hi


def split(addr20):
    bank = addr20 >> 16
    if bank not in ALLOWED_BANKS:
        raise ValueError("refused: $%05X (read-only banks $00, $01, $0F)" % addr20)
    return bank, addr20 & 0xFFFF


def cmd_poll(sc, a):
    lo, hi = parse_range(a.range)
    new = not os.path.exists(a.csv)
    with open(a.csv, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["time", "scenario", "sweep", "address", "value", "flag"])
        sweep = 0
        while a.sweeps == 0 or sweep < a.sweeps:
            sweep += 1
            row = []
            for x in range(lo, hi + 1):
                v = sc.read(*split(x))
                flag = "no answer" if v is None else ("NONZERO" if v else "")
                w.writerow([time.strftime("%Y-%m-%d %H:%M:%S"), a.scenario, sweep, "$%05X" % x,
                            "" if v is None else "$%02X" % v, flag])
                row.append("--" if v is None else "%02X" % v)
            f.flush()
            nz = any(c not in ("00", "--") for c in row)
            print("%s sweep %d [%s] %s%s" % (time.strftime("%H:%M:%S"), sweep, a.scenario, " ".join(row),
                                           "   <- NONZERO" if nz else ""))
            time.sleep(a.interval)


def cmd_dump(sc, a):
    size = 0x20000
    out = Path(a.out)
    start = out.stat().st_size if out.exists() else 0
    t0 = time.time()
    with open(out, "ab") as f:
        for x in range(start, size):
            v = sc.read(x >> 16, x & 0xFFFF)
            if v is None:
                f.flush()
                print("\nno answer at $%05X after retries; rerun the same command to resume" % x)
                return 1
            f.write(bytes([v]))
            if x % 256 == 255:
                f.flush()
                done = x + 1 - start
                rate = done / max(time.time() - t0, 1e-6)
                print("\r$%05X  %5.1f %%  %.0f bytes/s  ~%d min left" % (
                    x + 1, 100.0 * (x + 1) / size, rate, (size - x - 1) / rate / 60), end="", flush=True)
    print("\n%s: %d bytes. Check it: python3 tools/dumpcheck.py %s" % (out, size, out))
    return 0


def cmd_peek(sc, a):
    for t in a.addresses:
        x = int(t, 16)
        v = sc.read(*split(x))
        print("$%05X = %s" % (x, "no answer" if v is None else "$%02X" % v))


# ----------------------------------------------------------------------------- self-test

# log mode: name -> (label in src/<image>/00_equates.asm, bytes, signed, scale, unit, meaning).
# Default set (LOG_DEFAULT): the CalcFuelPulse inputs and output (what DinoFuel V2 changes), the
# closed-loop trims, then the spark terms behind light-throttle knock: the final angle, the base
# table value, the EGR adder, the knock retard and the EGR output bit. CalcSpark (bank 1) adds the
# terms as signed bytes, half a degree per count, and the start ramp limit gives SparkAdvanceD11.
# Scales are given only where the code fixes them; the two pulse columns also rest on the injector
# timer count of 4 us that the FCC analysis infers (not measured; docs/en/fuel-logging.md, Scales).
LOG_PARAMS = {
    "rpm":         ("EngineRpm", 1, False, 32, "rpm", "high byte of EngineRpm: the fuel and spark axis input (XDF: X*32 rpm)"),
    "map":         ("Map", 1, False, None, "raw", "MAP byte: the fuel table row input (kPa = raw / 2.428, as the ChryslerScanner GUI converts it)"),
    "fuel_mode":   ("FuelModeFlags", 1, False, None, "bits", "bit 0 WOT enrichment on, bit 1 decel fuel cut, bit 5 WOT mode (WOT fuel table)"),
    "wot_enrich":  ("WotTimeEnrich", 1, False, None, "raw", "WOT time enrichment, used when FuelModeFlags bit 0 is set"),
    "baro_adder":  ("BaroFuelAdder", 2, False, None, "counts", "BARO adder added to the base pulse"),
    "fuel_pulse":  ("FuelPulse", 2, False, 0.002, "ms", "base pulse from CalcFuelPulse, before trims and corrections; half injector timer counts (ms at 4 us per count, inferred)"),
    "stft":        ("ShortTermTrim1", 1, True, 100.0 / 512, "%", "short-term trim, bank 1; fuel factor 1 + value/512 (FuelCorrections: ASRA, then x(1 + A/256))"),
    "ltft":        ("O2AdaptValue1", 1, True, 100.0 / 512, "%", "adaptive (long-term) value of the active cell, bank 1; same factor"),
    "o2":          ("O2UpBank1Raw", 1, False, None, "raw", "upstream O2 sensor, bank 1, raw byte"),
    "coolant":     ("CoolantTemp", 1, False, None, "raw", "coolant temperature byte (deg C = raw - 128, as the ChryslerScanner GUI converts it)"),
    "cell":        ("O2MemCell", 1, False, None, "index", "active adaptive memory cell"),
    "o2_flags":    ("O2Bank1Flags", 1, False, None, "bits", "bank 1 closed-loop and adaptive state bits"),
    "bank1_pulse": ("FuelPulseBank1", 2, False, 0.004, "ms", "bank 1 pulse after the fuel factor (FinishFuelPulse), injector timer counts without the dead time (ms at 4 us per count, inferred)"),
    "tps":         ("ThrottleRaw", 1, False, None, "raw", "throttle position, raw ADC byte"),
    "iat":         ("AirTemp", 1, False, None, "raw", "intake air temperature byte (deg C = raw - 128, as the ChryslerScanner GUI converts it)"),
    "tip_in":      ("TipIn802", 1, False, None, "raw", "TipIn input of CalcFuelPulse (read only when the TipIn option is set)"),
    # Spark, knock and EGR. Degrees BTDC = signed byte / 2 (diagnostic PID 0E reports SparkAdvanceD11 so).
    "spark":       ("SparkAdvanceD11", 1, True, 0.5, "deg", "final spark advance, the angle the spark timer gets (sum of the terms, start ramp limit)"),
    "spark_base":  ("SparkTermBase", 1, True, 0.5, "deg", "base spark: PartThrottleSpark, or WotSpark in WOT mode (CalcBaseSpark)"),
    "spark_egr":   ("SparkTermEgr", 1, True, 0.5, "deg", "EGR spark adder (EgrSpark table) while the EGR output is on; the real EGR flow is not checked"),
    "knock_retard": ("KnockRetard", 1, True, 0.5, "deg", "knock retard added to the spark sum, negative = retard; 0 below KnockMapThreshold MAP or with cold coolant"),
    "spark_coolant": ("SparkTermCoolant", 1, True, 0.5, "deg", "coolant spark term (CoolantSparkMap): extra advance with a cold engine at mid and high load, 0 once warm"),
    "spark_iat":   ("SparkTermHook", 1, True, 0.5, "deg", "intake air temperature spark term (SparkHook: AirTempSparkMapRpm x AirTempSparkFactor), retard with hot intake air"),
    "egr_flags":   ("ControlFlags944", 1, False, None, "bits", "bit 2: EGR output on (EgrEnable; the solenoid passes vacuum to the valve)"),
    "knock_signal": ("KnockSignal", 1, False, None, "raw", "knock sensor signal of the last cylinder event (one sample per sweep, short knock can be missed)"),
    "knock_threshold": ("KnockThresholdNow", 1, False, None, "raw", "knock threshold now: learned noise plus the KnockThreshold table"),
}
# Named sets for --params: "fuel" is the fuel set alone (faster sweeps, the columns compare_logs needs),
# "ignition" the spark, knock, EGR and temperature columns. The default is both. "wot" is the short set
# for full-throttle pulls beside a wideband (five byte reads).
LOG_SETS = {
    "fuel": "rpm,map,fuel_mode,wot_enrich,baro_adder,fuel_pulse,stft,ltft,o2,coolant",
    "ignition": "rpm,map,tps,coolant,iat,spark,spark_base,spark_egr,spark_coolant,spark_iat,knock_retard,egr_flags",
    "wot": "rpm,map,fuel_mode,tps,ltft",
}
LOG_DEFAULT = "fuel,ignition"


def log_names(text):
    """--params text to parameter names: set names expanded, each name once, in order."""
    out = []
    for n in (t.strip() for t in text.split(",")):
        for m in (LOG_SETS[n].split(",") if n in LOG_SETS else [n] if n else []):
            if m not in out:
                out.append(m)
    return out


def log_columns(names):
    cols = []
    for n in names:
        label, size, signed, scale, unit, _ = LOG_PARAMS[n]
        cols.append(n)
        if scale is not None:
            cols.append("%s_%s" % (n, "pct" if unit == "%" else unit))
    return cols


def log_plan(pn, names):
    """[(name, RAM address, size, signed, scale, unit)] from the labels of src/<pn>."""
    src = ROOT / "src" / pn
    if not (src / "00_equates.asm").exists():
        raise SystemExit("no source for %s in src/ (use the part number of the PCM)" % pn)
    _, eq = _labels(src)
    plan = []
    for n in names:
        if n not in LOG_PARAMS:
            raise SystemExit("unknown parameter %r; see log --list" % n)
        label, size, signed, scale, unit, _ = LOG_PARAMS[n]
        if label not in eq:
            raise SystemExit("%s: label %s not in src/%s" % (n, label, pn))
        plan.append((n, 0xF8000 + eq[label], size, signed, scale, unit))
    return plan


def read_word(sc, addr, tries=3):
    """High, low, high: repeat while the high byte changed between the two reads."""
    for _ in range(tries):
        hi = sc.read(*split(addr))
        lo = sc.read(*split(addr + 1))
        hi2 = sc.read(*split(addr))
        if None in (hi, lo, hi2):
            return None, "no answer"
        if hi == hi2:
            return (hi << 8) | lo, ""
    return (hi2 << 8) | lo, "unstable"


def log_sweep(sc, plan):
    """One row: {name: value or None}, list of problems."""
    row, problems = {}, []
    for n, addr, size, signed, scale, unit in plan:
        if size == 2:
            v, why = read_word(sc, addr)
        else:
            v = sc.read(*split(addr))
            why = "" if v is not None else "no answer"
        if v is not None and signed and v & 0x80:
            v -= 0x100
        row[n] = v
        if why:
            problems.append("%s %s" % (n, why))
    return row, problems


def log_values(plan, row):
    out = []
    for n, addr, size, signed, scale, unit in plan:
        v = row[n]
        out.append("" if v is None else v)
        if scale is not None:
            out.append("" if v is None else round(v * scale, 3))
    return out


def cmd_log(sc, a, plan):
    names = [p[0] for p in plan]
    header = ["time", "pn", "scenario", "sweep", "elapsed_s", "sweep_s"] + log_columns(names) + ["problems"]
    new = not os.path.exists(a.csv) or os.path.getsize(a.csv) == 0
    if not new:
        with open(a.csv, newline="") as f:
            if next(csv.reader(f), None) != header:
                raise SystemExit("%s has other columns; use a new --csv for this parameter set" % a.csv)
    path = os.path.abspath(a.csv)
    if not getattr(a, "quiet", False):
        print("writing %s (%s); Ctrl+C stops, every row is already saved" % (path, "new file" if new else "appending"))
    with open(a.csv, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(header)
        try:
            _log_loop(sc, a, plan, names, w, f, time.time())
        except KeyboardInterrupt:
            pass
    if not getattr(a, "quiet", False):
        print("stopped; rows are in %s" % path)


def _log_loop(sc, a, plan, names, w, f, t0):
    """One CSV row per sweep, flushed at once, so a Ctrl+C loses at most the sweep in progress."""
    sweep = 0
    while a.sweeps == 0 or sweep < a.sweeps:
        sweep += 1
        t = time.time()
        row, problems = log_sweep(sc, plan)
        stamp = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t)) + ".%03d" % int((t % 1) * 1000)
        w.writerow([stamp, a.pn, a.scenario, sweep, round(t - t0, 3), round(time.time() - t, 3)] + log_values(plan, row)
                   + ["; ".join(problems)])
        f.flush()
        shown = " ".join("%s=%s" % (n, "--" if row[n] is None else row[n]) for n in names)
        if not getattr(a, "quiet", False):
            print("%s #%d [%s] %s%s" % (time.strftime("%H:%M:%S"), sweep, a.scenario, shown,
                                       ("   <- " + "; ".join(problems)) if problems else ""))
        if a.interval:
            time.sleep(a.interval)


def cmd_log_list(pn):
    src = ROOT / "src" / pn
    _, eq = _labels(src) if (src / "00_equates.asm").exists() else ({}, {})
    default = log_names(LOG_DEFAULT)
    for n, (label, size, signed, scale, unit, meaning) in LOG_PARAMS.items():
        addr = ("$%05X" % (0xF8000 + eq[label])) if label in eq else "(no label)"
        print("%-15s %-17s %-8s %d byte%s %-7s %s%s" % (n, label, addr, size, "s" if size > 1 else " ", unit, meaning,
                                                     "  [default]" if n in default else ""))


def _labels(src):
    out, eq = {}, {}
    for f in sorted(src.glob("bank*.asm")):
        for m in re.finditer(r"^; (\w+) \(\$([0-9A-F]{5})\)", f.read_text(), re.M):
            out[m.group(1)] = int(m.group(2), 16)
    for n, v in re.findall(r"^(\w+)\s+equ\s+\$([0-9A-Fa-f]+)", (src / "00_equates.asm").read_text(), re.M):
        eq[n] = int(v, 16)
    return out, eq


class _FakeScanner:
    """A ChryslerScanner (V1 or V2 framing) with a stock PCM behind it, simulated in the CPU16 model:
    each SCI byte from the host is handed to SciRequestReceive and BusDataRequest, one main-loop
    pass per byte, and the bytes the PCM transmits come back as RX frames, split in two to test
    the reassembly."""

    def __init__(self, image, lab, version, ram_seed, old_v1=False):
        self.old_v1, self.bus = old_v1, None      # bus: what the last settings byte means to this scanner
        sys.path.insert(0, str(ROOT / "tools"))
        from cpu16sim import CPU, RAM_BASE

        class SciCPU(CPU):
            def __init__(s, img):
                super().__init__(img)
                s.rx, s.tx = None, []
                s.mem[0xFFC08:0xFFC0A] = b"\x00\x40"
                s.sk, s.sp = 0xF, 0x87FE

            def rb(s, x):
                x &= 0xFFFFF
                if x == 0xFFC0C:
                    return 0x01
                if x == 0xFFC0D:
                    return 0x80 | (0x40 if s.rx is not None else 0)
                if x == 0xFFC0F:
                    return s.rx or 0
                return super().rb(x)

            def wb(s, x, v):
                x &= 0xFFFFF
                if x == 0xFFC0F:
                    s.tx.append(v & 0xFF)
                    s.rx = None
                    return
                super().wb(x, v)

        self.cpu = SciCPU(image)
        for off, v in ram_seed.items():
            self.cpu.mem[RAM_BASE + off] = v
        self.lab, self.version = lab, version
        self.out = bytearray()
        self.in_waiting = 0
        self.sent = []
        self.hook = None            # called after each PCM message: hook(fake, request bytes)

    def settings(self, v):
        """The settings byte as the V1 protocol of 2020 (old_v1) and as the V1 firmware of 2024 and
        the V2 read it."""
        rest = ("B" if v & 4 else "A", (976, 7812, 62500, 125000)[v & 3])
        if not self.old_v1:
            self.bus = ("TCM" if v & 0x20 else "PCM",) + rest
            self.out += frame(0x83, 0x03, bytes([v]))
        elif v & 0x20:
            self.bus = ({2: "PCM", 3: "TCM"}.get(v >> 6),) + rest
            self.out += frame(0x03, 0x03, bytes([0, v & ~0x20]))

    def write(self, data):
        p = Parser()
        p.feed(bytes(data))
        for routing, mode, payload in p.frames:
            if routing == 0x01:
                text = b"CHRYSLERCCDSCISCANNER" if self.version == 1 else b"CHRYSLERSCANNER"
                self.out += frame(0x81 if self.version == 2 else 0x01, 0x00, text)
            elif routing == 0x03:
                self.settings(payload[0])
            elif routing == TX_SCI_PCM:
                self.sent.append(bytes(payload))
                self.out += frame(0x86 if self.version == 2 else 0x06, 0x02, b"\x00\x02")
                c = self.cpu
                c.tx = []
                for byte in payload:
                    c.rx = byte
                    c.call(self.lab["SciRequestReceive"])
                    c.call(self.lab["BusDataRequest"])
                for _ in range(3):
                    c.call(self.lab["SciRequestReceive"])
                    c.call(self.lab["BusDataRequest"])
                rx = bytes(c.tx)
                code = 0xA7 if self.version == 2 else 0x87
                mode = 0x01 if self.version == 2 else 0x02
                ts = b"\x00\x01\x02\x03"
                self.out += frame(code, mode, ts + rx[:2]) + frame(code, mode, ts + rx[2:])
                if self.hook:
                    self.hook(self, bytes(payload))
        self.in_waiting = len(self.out)

    def read(self, n):
        data, self.out[:] = bytes(self.out[:n]), self.out[n:]
        self.in_waiting = len(self.out)
        return data


def _log_seed(plan):
    """Distinct test values for the log parameters: {RAM offset: byte}, {name: expected value}."""
    seed, want = {}, {}
    for i, (n, addr, size, signed, scale, unit) in enumerate(plan):
        off = addr - 0xF8000
        v = (0x1234 + 0x0F1D * i) & 0xFFFF if size == 2 else (0x90 + 0x0B * i) & 0xFF
        if size == 2:
            seed[off], seed[off + 1] = v >> 8, v & 0xFF
        else:
            seed[off] = v
        want[n] = v - 0x100 if signed and size == 1 and v & 0x80 else v
    return seed, want


def cmd_selftest(a):
    image_src = {"04887050": "04887050", "05293013AC": "05293013AC", "05269854": "05269854"}
    tested = None
    for pn, src in image_src.items():
        seed = {off: (off * 7 + 3) & 0xFF for off in range(0x5F2, 0x600)}
        rom = ROOT / "roms" / (pn + ".bin")
        if not rom.exists():
            rom = ROOT / "build" / (pn + ".bin")          # the byte-identical build, e.g. in CI
        if not rom.exists():
            print("%s: skipped (no ROM in roms/ or build/)" % pn)
            continue
        image = rom.read_bytes()
        lab, _ = _labels(ROOT / "src" / src)
        tested = (image, lab)
        plan = log_plan(src, list(LOG_PARAMS))
        log_seed, want = _log_seed(plan)
        assert not set(log_seed) & set(seed), "log test values overlap the candidate bytes"
        seed.update(log_seed)
        for version in (1, 2):
            fake = _FakeScanner(image, lab, version, seed)
            sc = Scanner(None, link=fake)
            assert sc.handshake() == version
            assert sc.set_sci("A") and fake.bus == ("PCM", "A", 7812), (pn, version, fake.bus)
            for off in range(0x5F2, 0x600):
                v = sc.read(0x0F, 0x8000 + off, timeout=0.2)
                assert v == seed[off], (pn, version, hex(off), v)
            for x in (0x00000, 0x04000, 0x1FFFE):
                assert sc.read(x >> 16, x & 0xFFFF, timeout=0.2) == image[x], (pn, version, hex(x))
            for bad in ((0x02, 0x0000), (0x0E, 0x8000)):
                try:
                    read_request(*bad)
                    raise AssertionError("not refused")
                except ValueError:
                    pass
            row, problems = log_sweep(sc, plan)
            assert row == want and not problems, (pn, version, row, want, problems)
            # A word that changes between its reads: the high byte moves after the first read.
            fp = next(p for p in plan if p[0] == "fuel_pulse")[1]
            req_hi = read_request(0x0F, fp & 0xFFFF)
            state = {"n": 0}

            def bump(f, req):
                if req == req_hi:
                    state["n"] += 1
                    if state["n"] == 1:
                        f.cpu.mem[fp:fp + 2] = bytes([0xAB, 0xCD])
            fake.hook = bump
            v, why = read_word(sc, fp)
            fake.hook = None
            assert (v, why) == (0xABCD, "") and state["n"] == 4, (pn, version, hex(v or 0), why, state)
            # The CSV the log mode writes: header, two rows with the seeded values and the scaled trims.
            import tempfile
            with tempfile.TemporaryDirectory() as tmp:
                out = os.path.join(tmp, "log.csv")
                args = argparse.Namespace(csv=out, sweeps=2, interval=0.0, scenario="selftest", pn=pn,
                                          quiet=True)
                names = log_names(LOG_DEFAULT)
                assert names[:10] == LOG_SETS["fuel"].split(",") and len(names) == 19, names
                wot = log_plan(src, log_names("wot"))
                assert [x[0] for x in wot] == ["rpm", "map", "fuel_mode", "tps", "ltft"] and all(x[2] == 1 for x in wot), wot
                cmd_log(sc, args, log_plan(src, names))
                with open(out, newline="") as f:
                    rows = list(csv.DictReader(f))
                # Ctrl+C during the third sweep: no traceback, the two finished rows stay in the file.
                stop = {"n": 0}
                real_read = sc.read

                def read_then_stop(bank, addr, *rest, **kw):
                    stop["n"] += 1
                    if stop["n"] > 2 * 23 + 5:
                        raise KeyboardInterrupt
                    return real_read(bank, addr, *rest, **kw)
                sc.read = read_then_stop
                out2 = os.path.join(tmp, "ctrl_c.csv")
                cmd_log(sc, argparse.Namespace(csv=out2, sweeps=0, interval=0.0, scenario="selftest", pn=pn,
                                               quiet=True), log_plan(src, names))
                del sc.read
                with open(out2, newline="") as f:
                    assert len(list(csv.DictReader(f))) == 2
            assert len(rows) == 2 and all(r["scenario"] == "selftest" and r["problems"] == "" for r in rows), rows
            for r in rows:
                for n in names:
                    assert int(r[n]) == (0xABCD if n == "fuel_pulse" else want[n]), (n, r[n])
                assert float(r["stft_pct"]) == round(want["stft"] * 100.0 / 512, 3)
                assert float(r["fuel_pulse_ms"]) == round(0xABCD * 0.002, 3), r["fuel_pulse_ms"]
                for n in ("spark", "spark_egr", "knock_retard", "spark_iat"):   # signed half degrees
                    assert float(r[n + "_deg"]) == round(want[n] * 0.5, 3), (n, r[n], r[n + "_deg"])
                assert int(r["rpm_rpm"]) == want["rpm"] * 32
            assert all(m[0] == 0x26 and m[1] in ALLOWED_BANKS and len(m) == 4 for m in fake.sent), fake.sent
            print("%s V%d: handshake, 14 candidate reads with seeded values, 3 flash reads, log sweep of %d "
                  "parameters, torn word read again, 2 CSV rows, Ctrl+C keeps the rows; only 26 BB HH LL sent; banks $02/$0E refused"
                  % (pn, version, len(plan)))
    if tested:
        for name, version, old in (("V1 of 2024", 1, False), ("V1 of 2020", 1, True), ("V2", 2, False)):
            fake = _FakeScanner(tested[0], tested[1], version, {}, old)
            sc = Scanner(None, link=fake)
            sc.handshake()
            for config in "AB":
                assert sc.set_sci(config) and fake.bus == ("PCM", config, 7812), (name, fake.bus)
        print("--set-sci: engine controller, 7812.5 baud, A and B on V1 of 2024, V1 of 2020 and V2")
        # --port auto: a port that cannot be opened, a device that never answers, then the scanner.
        class _Silent:
            in_waiting = 0
            closed = False

            def write(self, data):
                pass

            def read(self, n):
                time.sleep(0.01)
                return b""

            def close(self):
                self.closed = True
        silent = _Silent()

        def opener(port):
            if port == "COM1":
                raise OSError("port busy")
            if port == "COM2":
                return Scanner(port, link=silent)
            return Scanner(port, link=_FakeScanner(tested[0], tested[1], 2, {}))
        port, sc = find_scanner(250000, ports=["COM1", "COM2", "COM3"], opener=opener, handshake_timeout=0.3)
        assert port == "COM3" and sc.version == 2 and silent.closed, (port, sc.version, silent.closed)
        try:
            find_scanner(250000, ports=["COM1", "COM2"], opener=opener, handshake_timeout=0.3)
            raise AssertionError("no scanner, but found one")
        except SystemExit as e:
            assert "COM1: cannot open" in str(e) and "COM2: no answer" in str(e), str(e)
        print("--port auto: busy port skipped, silent device closed, scanner found on the third port; "
              "no scanner reported with the reasons")
    # A real port opens with DTR and RTS off (V1 Arduino reset, V2 ESP32 auto-reset circuit).
    import types

    class _FakeSerial:
        opened = []

        def __init__(self):
            self.dtr = self.rts = True                     # pyserial's defaults
            self.port = self.baudrate = self.timeout = None

        def open(self):
            _FakeSerial.opened.append((self.port, self.baudrate, self.dtr, self.rts))

        def reset_input_buffer(self):
            pass
    fake = types.ModuleType("serial")
    fake.Serial = _FakeSerial
    saved = sys.modules.get("serial")
    sys.modules["serial"] = fake
    try:
        Scanner("COM9", 250000)
    finally:
        if saved is None:
            del sys.modules["serial"]
        else:
            sys.modules["serial"] = saved
    assert _FakeSerial.opened == [("COM9", 250000, False, False)], _FakeSerial.opened
    print("serial port: opened with DTR and RTS off")

    # Start-up: a V2 that restarts on open (boot log, a crash and restart, settings echo, Reset
    # announcement) gets no request before the announcement; the handshake is not answered, the
    # hardware/firmware information request is, as v0.8.9 does for the GUI.
    class _Booting:
        def __init__(self, script, answer_info):
            self.t0 = time.time()
            self.script = list(script)
            self.out = bytearray()
            self.writes = []
            self.answer_info = answer_info

        @property
        def in_waiting(self):
            now = time.time() - self.t0
            while self.script and self.script[0][0] <= now:
                self.out += self.script.pop(0)[1]
            return len(self.out)

        def read(self, n):
            if not self.in_waiting:
                time.sleep(0.01)
                return b""
            d = bytes(self.out[:n])
            del self.out[:n]
            return d

        def write(self, data):
            self.writes.append((time.time() - self.t0, bytes(data)))
            if self.answer_info and bytes(data) == frame(0x04, 0x01):
                self.out += frame(0x85, 0x01, bytes(23))
    boot = [(0.05, bytes([0x38, 0xC6, 0xF8] * 40)), (0.2, b"I (736) SAE_J2610_SCI: ...\r\nRebooting...\r\n"),
            (0.35, bytes([0x06, 0x38] * 50)), (0.5, b"I (666) SAE_J1567_CCD: Restoring CCD-bus settings\r\n"),
            (0.55, frame(0x83, 0x02, b"\x41")), (0.6, frame(0x83, 0x03, b"\x81")), (0.8, frame(0x80, 0x01, b"\x01"))]
    link = _Booting(boot, True)
    sc = Scanner("COM9", link=link)
    assert sc.wait_ready() == "ready" and sc.restarts == 1, sc.restarts
    assert not link.writes
    assert sc.handshake() == 2
    assert [w for _, w in link.writes] == [frame(0x01, 0x00), frame(0x04, 0x01)], link.writes
    assert link.writes[0][0] >= 0.8 and link.writes[1][0] - link.writes[0][0] >= 0.95, link.writes
    quiet = _Booting([], False)
    sc = Scanner("COM9", link=quiet)
    assert sc.wait_ready(quiet=0.3) == "quiet" and not quiet.writes
    print("start-up: no request before the scanner's Reset announcement (boot log and one restart "
          "skipped); hardware/firmware request answered after an unanswered handshake; quiet port ready")
    print("sci_peek self-test passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="mode", required=True)
    for name in ("poll", "dump", "peek", "log"):
        s = sub.add_parser(name)
        s.add_argument("--port", default="auto",
                       help="serial port of the scanner, e.g. COM5 or /dev/ttyUSB0; auto (default) tries each port")
        s.add_argument("--baud", type=int, default=250000, help="USB serial baud rate of the scanner")
        s.add_argument("--set-sci", choices=("A", "B"), help="configure SCI PCM 7812.5 baud, config A or B")
        s.add_argument("--debug", action="store_true", help="print the raw USB frames")
        if name == "poll":
            s.add_argument("--range", default="F85F2-F85FF")
            s.add_argument("--scenario", default="unlabelled")
            s.add_argument("--csv", default="sci_poll.csv")
            s.add_argument("--sweeps", type=int, default=0, help="0 = until Ctrl+C")
            s.add_argument("--interval", type=float, default=0.5, help="seconds between sweeps")
        if name == "dump":
            s.add_argument("--out", default="pcm_dump.bin")
        if name == "peek":
            s.add_argument("addresses", nargs="+")
        if name == "log":
            s.add_argument("--pn", required=True, help="PCM part number with source in src/, e.g. 05269854")
            s.add_argument("--params", default=LOG_DEFAULT,
                           help="comma-separated names (log --list) or sets: fuel, ignition; default fuel,ignition")
            s.add_argument("--list", action="store_true", help="show the parameters and their addresses")
            s.add_argument("--scenario", default="unlabelled")
            s.add_argument("--csv", default="sci_log.csv")
            s.add_argument("--sweeps", type=int, default=0, help="0 = until Ctrl+C")
            s.add_argument("--interval", type=float, default=0.0, help="seconds between sweeps")
    sub.add_parser("selftest")
    a = ap.parse_args()
    if a.mode == "selftest":
        return cmd_selftest(a)
    plan = None
    if a.mode == "log":
        if a.list:
            return cmd_log_list(a.pn)
        plan = log_plan(a.pn, log_names(a.params))
    if a.port.lower() == "auto":
        port, sc = find_scanner(a.baud, debug=a.debug)
    else:
        port = a.port
        try:
            sc = Scanner(port, a.baud, debug=a.debug)
        except Exception as e:
            raise SystemExit("cannot open %s (%s). Close the ChryslerScanner GUI or any other program on "
                             "that port" % (port, e))
        try:
            sc.handshake()
        except RuntimeError:
            raise SystemExit("no answer from a ChryslerScanner on %s at %d baud%s. Check the port, the "
                             "scanner's USB baud rate (GUI menu; --baud 115200) and the cable; --debug shows "
                             "the raw USB bytes" % (port, a.baud, ", it restarted %d times while starting"
                                                    % sc.restarts if sc.restarts else ""))
    print("ChryslerScanner V%d on %s" % (sc.version, port))
    if a.set_sci and not sc.set_sci(a.set_sci):
        print("the scanner did not confirm the SCI bus setting; if nothing answers, set the bus in the GUI")
    try:
        if a.mode == "log":
            return cmd_log(sc, a, plan)
        return {"poll": cmd_poll, "dump": cmd_dump, "peek": cmd_peek}[a.mode](sc, a)
    except KeyboardInterrupt:
        print("\nstopped")
        return 0


if __name__ == "__main__":
    sys.exit(main() or 0)

#!/usr/bin/env python3
"""SCI data tables of a stock 128 KiB SBEC3: what each diagnostic request number reads.

Two stock ways to read live values over SCI, besides the memory read $26 (tools/sci_peek.py):

- Request $14 nn (7812.5 baud): BusDataRequest looks up nn in a table of 16-bit RAM offsets
  (one byte answered, $FFFF = no entry). A range of numbers runs special routines instead
  (ADC reads and the like); one number also sets a diagnostic hold bit, see below.
- High-speed mode: request $12 switches the SCI to 62500 baud (SCCR0 = 8). SciLogReceive, called
  from the PIT interrupt, then answers each byte at once: $F4 or $F5 selects a table, every
  following byte is an index into it and is answered with the RAM byte at that table entry
  ($FE leaves the mode). The ChryslerScanner GUI calls these "RAM table F4/F5".

The table addresses are taken from the code of the image (src/<image>), the entries from the ROM.
--check runs each request in the CPU16 model through the stock receive code (SciRequestReceive,
BusDataRequest, SciLogReceive) with distinct values seeded in RAM and compares every answer.

    python3 tools/sci_tables.py 05269854 [--check] [--md docs/en/sci-data-tables-05269854.md] [--lang en|ru]

Images whose code does not follow this pattern (families C and the 256 KiB images) are refused.
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))


def labels(pn):
    src = ROOT / "src" / pn
    routines, eq = {}, {}
    for f in sorted(src.glob("bank*.asm")):
        for m in re.finditer(r"^; (\w+) \(\$([0-9A-F]{5})\)", f.read_text(encoding="utf-8", errors="replace"), re.M):
            routines[m.group(1)] = int(m.group(2), 16)
    for n, v in re.findall(r"^(\w+)\s+equ\s+\$([0-9A-Fa-f]+)", (src / "00_equates.asm").read_text(encoding="utf-8", errors="replace"), re.M):
        eq.setdefault(n, int(v, 16))
    return routines, eq


def find_tables(pn):
    """{'14': (base, first, last, special_lo, special_hi, hold), 'F4': (base, limit, invalid), 'F5': ...}"""
    src = ROOT / "src" / pn
    out = {}
    for f in sorted(src.glob("bank*.asm")):
        bank = int(re.search(r"bank(\d)", f.name).group(1))
        lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
        for i, l in enumerate(lines):
            m = re.match(r"\s+LDX\s+#\$([0-9A-F]{4})$", l)
            if not m or i + 3 >= len(lines):
                continue
            # $14: LDX #tab / TED / SUBB #$01 / ASLB, after CMPB #$10, #$40, #$4C, #$5B
            if lines[i + 1].strip() == "TED" and lines[i + 2].strip() == "SUBB    #$01" and lines[i + 3].strip() == "ASLB":
                cmps = [int(x, 16) for x in re.findall(r"CMPB\s+#\$([0-9A-F]{2})", "\n".join(lines[max(0, i - 30):i]))]
                if len(cmps) >= 4 and cmps[0] == 0x10:
                    out["14"] = ((bank << 16) | int(m.group(1), 16), 1, cmps[3], cmps[1], cmps[2], cmps[0])
            # F4/F5: LDX #f4 / BRSET >SciLogFlags,Z,#$01 / LDX #f5, then CPD #limit and CPE #invalid
            if "BRSET   >SciLogFlags,Z,#$01" in lines[i + 1]:
                m2 = re.match(r"\s+LDX\s+#\$([0-9A-F]{4})$", lines[i + 2])
                if m2:
                    tail = "\n".join(lines[i:i + 16])
                    limit = int(re.search(r"CPD\s+#\$([0-9A-F]{4})", tail).group(1), 16)
                    invalid = int(re.search(r"CPE\s+#\$([0-9A-F]{4})", tail).group(1), 16)
                    out["F4"] = ((bank << 16) | int(m.group(1), 16), limit, invalid)
                    out["F5"] = ((bank << 16) | int(m2.group(1), 16), limit, invalid)
    if set(out) != {"14", "F4", "F5"}:
        raise SystemExit("%s: the $14 or F4/F5 table code was not found (only family A/B 128 KiB images)" % pn)
    return out


def entries(rom, tables):
    """[(kind, number, RAM offset or None)] for every request number."""
    rows = []
    base, first, last, slo, shi, hold = tables["14"]
    for p in range(first, last + 1):
        if slo <= p < shi:
            rows.append(("14", p, "special"))
            continue
        e = int.from_bytes(rom[base + 2 * (p - 1):base + 2 * p], "big")
        rows.append(("14", p, None if e == 0xFFFF else e))
    for kind in ("F4", "F5"):
        base, limit, invalid = tables[kind]
        for i in range(1, limit // 2):
            if i in MODE_BYTES:                 # a mode command, never an index
                rows.append((kind, i, "command"))
                continue
            e = int.from_bytes(rom[base + 2 * i:base + 2 * i + 2], "big")
            rows.append((kind, i, e if e < invalid else None))
    return rows


# In high-speed mode these bytes are commands (SciLogReceive echoes them): $F2 index mode,
# $F4 and $F5 table select, $F6 raw-index mode, $FE leave.
MODE_BYTES = (0xF2, 0xF4, 0xF5, 0xF6, 0xFE)


def name_of(eq_by_addr, a):
    if a in eq_by_addr:
        return eq_by_addr[a]
    if a - 1 in eq_by_addr:
        return eq_by_addr[a - 1] + " (low byte)"
    return "?"


def check(pn, rom, rows, routines, eq):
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

    def fresh(addr=None, value=0):
        c = SciCPU(rom)                 # RAM starts cleared; only the entry under test is seeded
        if addr is not None:
            c.mem[RAM_BASE + addr] = value
        return c

    def request(c, payload, settle=3):
        c.tx = []
        for b in payload:
            c.rx = b
            c.call(routines["SciRequestReceive"])
            c.call(routines["BusDataRequest"])
        for _ in range(settle):
            c.call(routines["SciRequestReceive"])
            c.call(routines["BusDataRequest"])
        return c.tx

    def value_for(n):
        v = (0x5A + 0x3B * n) & 0xFF
        return v if v not in (0x00, 0x0F, 0xF0) else v ^ 0x81

    bad, done = [], 0
    for kind, n, e in rows:
        if kind != "14" or e in (None, "special"):
            continue
        want = value_for(n)
        c = fresh(e, want)
        tx = request(c, [0x14, n])
        # the PCM echoes each request byte and then sends the answer
        if not tx or tx[-1] != want:
            bad.append("$14 %02X: want %02X got %s" % (n, want, tx))
        done += 1
    for kind in ("F4", "F5"):
        for k, n, e in rows:
            if k != kind:
                continue
            want = value_for(n)
            c = fresh(e, want) if isinstance(e, int) else fresh()
            request(c, [0x12])                  # enter high-speed mode
            sccr0 = (c.mem[0xFFC08] << 8) | c.mem[0xFFC09]
            if not c.mem[RAM_BASE + eq["DiagFlags"]] & 0x80 or sccr0 != 0x0008:
                bad.append("%s %02X: request $12 did not enter high-speed mode (SCCR0 $%04X)" % (kind, n, sccr0))
                continue
            for byte in (int(kind, 16), n):     # select the table, then the index
                c.tx = []
                c.rx = byte
                c.call(routines["SciLogReceive"])
            got = c.tx[-1] if c.tx else None
            if e == "command":
                ok = got == n                   # the command byte is echoed
            elif e is None:
                ok = got in (0xF0, 0x0F)        # no entry: $F0 or $0F, alternating with the main loop
            else:
                ok = got == want
            if not ok:
                bad.append("%s %02X: entry %s want %s got %s" % (kind, n, e, None if e is None else want, got))
            done += 1
    return done, bad


HEAD = {
    "en": ("# SCI data tables of {pn}\n\nGenerated by `python3 tools/sci_tables.py {pn} --md ...`; do not edit by hand. "
           "See [fuel-logging.md](fuel-logging.md) for how to use them.\n\n"
           "- `$14 nn` at 7812.5 baud: table at `${b14:05X}`, numbers ${first:02X}-${last:02X}; ${slo:02X}-${shim1:02X} run special routines; "
           "`$14 {hold:02X}` reads EngineRpm but also sets or clears ThrottleState bit 1 (a diagnostic hold, probably the minimum air flow test of idle and spark), so do not log it; every other `$14` request clears that bit.\n"
           "- High-speed mode (`$12`, 62500 baud): the `F4` entry of index i is the word at `${bf4:05X}` + 2i, the `F5` entry at `${bf5:05X}` + 2i, index 01-{lim:02X}; "
           "an index without an entry answers `$F0` or `$0F`; `$F2`, `$F4`, `$F5`, `$F6` are mode commands (echoed), `$FE` leaves the mode.\n{checked}\n"
           "| Request | RAM | Label |\n|---|---|---|\n"),
    "ru": ("# Таблицы данных SCI {pn}\n\nСоздано `python3 tools/sci_tables.py {pn} --md ... --lang ru`; руками не править. "
           "Как ими пользоваться — в [fuel-logging.md](fuel-logging.md).\n\n"
           "- `$14 nn` на 7812,5 бод: таблица по `${b14:05X}`, номера ${first:02X}-${last:02X}; ${slo:02X}-${shim1:02X} запускают особые подпрограммы; "
           "`$14 {hold:02X}` читает EngineRpm, но ещё ставит или снимает ThrottleState бит 1 (диагностическое удержание, вероятно тест минимального расхода воздуха с удержанием ХХ и угла), поэтому его не логировать; любой другой запрос `$14` этот бит снимает.\n"
           "- Высокоскоростной режим (`$12`, 62500 бод): запись `F4` для индекса i — слово по `${bf4:05X}` + 2i, запись `F5` — по `${bf5:05X}` + 2i, индекс 01-{lim:02X}; "
           "индекс без записи отвечает `$F0` или `$0F`; `$F2`, `$F4`, `$F5`, `$F6` — команды режима (возвращаются эхом), `$FE` выходит из режима.\n{checked}\n"
           "| Запрос | RAM | Метка |\n|---|---|---|\n"),
}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("pn")
    ap.add_argument("--check", action="store_true", help="run every request in the CPU16 model")
    ap.add_argument("--md", help="write a markdown table to this file")
    ap.add_argument("--lang", default="en", choices=("en", "ru"))
    a = ap.parse_args()
    rom_path = ROOT / "roms" / (a.pn + ".bin")
    if not rom_path.exists():
        rom_path = ROOT / "build" / (a.pn + ".bin")
    rom = rom_path.read_bytes()
    routines, eq = labels(a.pn)
    eq_by_addr = {}
    for n, v in eq.items():
        eq_by_addr.setdefault(v, n)
    tables = find_tables(a.pn)
    rows = entries(rom, tables)
    checked = ""
    if a.check:
        done, bad = check(a.pn, rom, rows, routines, eq)
        for b in bad:
            print("MISMATCH", b)
        print("%s: %d requests run in the CPU16 model, %d mismatches" % (a.pn, done, len(bad)))
        if bad:
            return 1
        checked = ("\nChecked in the CPU16 model: %d requests through the stock receive code, every answer as expected: "
                   "the seeded RAM byte, `$F0`/`$0F` for an index without an entry, the echo for a mode command.\n"
                   % done) if a.lang == "en" else (
                   "\nПроверено в модели CPU16: %d запросов через стоковый код приёма, каждый ответ такой, как ожидалось: "
                   "заложенный в RAM байт, `$F0`/`$0F` для индекса без записи, эхо для команды режима.\n" % done)
    lines = []
    for kind, n, e in rows:
        req = "$14 %02X" % n if kind == "14" else "%s %02X" % (kind, n)
        if e == "command":
            continue
        if e == "special":
            lines.append("| `%s` | — | %s |" % (req, "special routine" if a.lang == "en" else "особая подпрограмма"))
        elif e is None:
            continue
        else:
            lines.append("| `%s` | `$%04X` | %s |" % (req, e, name_of(eq_by_addr, e)))
    b14, first, last, slo, shi, hold = tables["14"]
    text = HEAD[a.lang].format(pn=a.pn, b14=b14, first=first, last=last, slo=slo, shim1=shi - 1, hold=hold,
                               bf4=tables["F4"][0], bf5=tables["F5"][0], lim=tables["F4"][1] // 2 - 1,
                               checked=checked) + "\n".join(lines) + "\n"
    if a.md:
        Path(a.md).write_text(text, encoding="utf-8")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())

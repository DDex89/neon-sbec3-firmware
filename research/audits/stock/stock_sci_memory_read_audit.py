#!/usr/bin/env python3
"""Stock SCI memory read ($26) as a read-only window on $F85F2..$F85FF (Spark V2 option 2, step 2).

The stock SCI command $26 takes three parameter bytes (bank, address high, address low; the command
length table gives $30 = three bytes) and answers with one byte read at bank:address. Banks $00,
$01 and $0F only; no security unlock (DiagRamFlags) is checked. Each received byte is echoed.

This program runs the stock SciRequestReceive and BusDataRequest of each exact ROM in the CPU16
model with a synthetic SCI register block (receive data, RDRF, TDRE, SCCR0 = $0040), one main-loop
pass per received byte, as MainLoop calls them. It checks for every candidate byte:

* the echo of the four request bytes and a single answer byte equal to the seeded RAM value
  (two seeds per byte: the address low byte and its complement);
* that the request writes RAM only in the SCI request state (DiagCommand, DiagParam1-3,
  DiagFlags, SciErrors, SciUnlockState and the two bytes the receive code clears for other
  commands), never in $F85F2..$F85FF; stack writes stay in the return frames above $F87C0
  (SP starts at $87FE as after Reset);
* controls: bank $02 gives no answer; the same request with the unlock bit set or clear answers
  the same.

Groundwork for step 3 (stack watermark; not to be used on an ECU without the user's approval): the
stock seed/key exchange ($2B returns the seed and a checksum; $2C takes key = seed * 4 + $9018 and a
checksum) unlocks command $1F, which writes one byte at $F8700 + index; the written bytes read back
with $26.

Model only: SCI line timing, the scan tool side and the physical ECU are not simulated.

    python3 research/audits/stock/stock_sci_memory_read_audit.py [--src <neon-sbec3-firmware/src>] [--rom-dir roms]
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from cpu16sim import CPU, RAM_BASE  # noqa: E402

# image -> source folder whose labels and equates describe the same program
TARGETS = {"04887050": "04887050", "05293013AC": "05293013AC", "05293148AA": "05007038"}
CANDIDATE = range(0x85F2, 0x8600)
SCI = 0xFFC00
TCNT = 0xFF90A


def labels(src):
    out, eq = {}, {}
    for f in sorted(src.glob("bank*.asm")):
        for m in re.finditer(r"^; (\w+) \(\$([0-9A-F]{5})\)", f.read_text(), re.M):
            out[m.group(1)] = int(m.group(2), 16)
    for n, v in re.findall(r"^(\w+)\s+equ\s+\$([0-9A-Fa-f]+)", (src / "00_equates.asm").read_text(), re.M):
        eq[n] = int(v, 16)
    return out, eq


class SciCPU(CPU):
    """CPU16 model with the SCI data/status registers as a synthetic device."""

    def __init__(self, image):
        super().__init__(image)
        self.rx = None
        self.tx = []
        self.tcnt = 0x1234
        self.mem[SCI + 0x08:SCI + 0x0A] = b"\x00\x40"      # SCCR0: baud value the receive code expects
        self.sk, self.sp = 0xF, 0x87FE                      # stack as set by Reset (LDS #$87FE)

    def rb(self, a):
        a &= 0xFFFFF
        if a == SCI + 0x0C:                                 # SCSR high byte: TDRE (bit 8 of the word)
            return 0x01
        if a == SCI + 0x0D:                                 # SCSR low byte: RDRF when a byte waits, TC
            return 0x80 | (0x40 if self.rx is not None else 0)
        if a == SCI + 0x0F:
            v = self.rx if self.rx is not None else 0
            return v
        if a in (TCNT, TCNT + 1):                           # free-running timer: fixed value for the seed
            return (self.tcnt >> (8 if a == TCNT else 0)) & 0xFF
        return super().rb(a)

    def wb(self, a, v):
        a &= 0xFFFFF
        if a == SCI + 0x0F:                                 # SCDR low byte: transmitted byte
            self.tx.append(v & 0xFF)
            self.rx = None                                  # the stock code reads SCDR before echoing
            return
        super().wb(a, v)


def request(image, lab, eq, frame, seed=None, unlocked=False):
    c = SciCPU(image)
    for off in CANDIDATE:
        c.mem[RAM_BASE + (off - 0x8000)] = seed(off) if seed else 0
    if unlocked:
        c.mem[RAM_BASE + eq["DiagRamFlags"]] |= 0x01
    before = bytes(c.mem[RAM_BASE:RAM_BASE + 0x1000])
    writes = set()
    for byte in frame:
        c.rx = byte
        c.call(lab["SciRequestReceive"])
        writes |= c.writes
        c.call(lab["BusDataRequest"])
        writes |= c.writes
    for _ in range(3):                                      # further main-loop passes: nothing more to send
        c.call(lab["SciRequestReceive"])
        writes |= c.writes
        c.call(lab["BusDataRequest"])
        writes |= c.writes
    stack = {a for a in writes if RAM_BASE + 0x700 <= a < RAM_BASE + 0x800}
    ram = {a - RAM_BASE for a in writes if RAM_BASE <= a < RAM_BASE + 0x700
           and c.mem[a] != before[a - RAM_BASE]}
    return c.tx, ram, stack


def session(image, lab, frames, passes=6):
    """Send frames to a fresh simulated ECU; see session_from."""
    return session_from(SciCPU(image), lab, frames, passes)


def write_path(image, lab, eq):
    """Point 3 groundwork (not used on the ECU without approval): seed $2B, key $2C, byte write $1F
    into the diagnostic RAM page $F8700, read back with $26."""
    c, out = session(image, lab, [[0x2B]])
    seed = (out[0][1] << 8) | out[0][2]
    assert out[0][0] == 0x2B and out[0][3] == (out[0][1] + out[0][2] + 0x2B) & 0xFF, out
    assert seed == 0x1234, hex(seed)
    key = (seed * 4 + 0x9018) & 0xFFFF
    frames = [[0x2C, key >> 8, key & 0xFF, ((key >> 8) + (key & 0xFF) + 0x2C) & 0xFF]]
    pattern = {i: (0xA5 ^ i) & 0xFF for i in range(0x01, 0x34)}
    frames += [[0x1F, i, v] for i, v in pattern.items()]
    frames += [[0x26, 0x0F, 0x87, i] for i in pattern]
    c2, out = session_from(c, lab, frames)              # the same ECU for the whole exchange
    assert out[0] == frames[0] + [0x00], ("key", out[0])
    for k, (i, v) in enumerate(pattern.items()):
        assert out[1 + k] == [0x1F, i, v, 0xE5], ("write", hex(i), out[1 + k])
        assert c2.mem[0xF8700 + i] == v
    for k, (i, v) in enumerate(pattern.items()):
        assert out[1 + len(pattern) + k] == [0x26, 0x0F, 0x87, i, v], ("read back", hex(i))
    return len(pattern), key


def session_from(c, lab, frames, passes=6):
    """One main-loop pass per received byte, in the MainLoop order SciRequestReceive, BusDataRequest,
    DiagRamSession1, DiagRamSession2, then a few idle passes; returns the CPU and the bytes
    transmitted for each frame (echo first)."""
    out = []
    loop = [lab[n] for n in ("SciRequestReceive", "BusDataRequest", "DiagRamSession1", "DiagRamSession2")]
    for frame in frames:
        c.tx = []
        for byte in frame:
            c.rx = byte
            for r in loop:
                c.call(r)
        for _ in range(passes):
            for r in loop:
                c.call(r)
        out.append(list(c.tx))
    return c, out


def audit(pn, rom_dir, src_root):
    image = (rom_dir / (pn + ".bin")).read_bytes()
    lab, eq = labels(src_root / TARGETS[pn])
    for name in ("SciRequestReceive", "BusDataRequest"):
        assert name in lab, (pn, name)
    state = {eq[n] for n in ("DiagCommand", "DiagParam1", "DiagParam2", "DiagParam3", "DiagFlags",
                             "SciErrors", "SciUnlockState")}
    allowed = state | {eq.get("ThrottleState", -1), eq.get("SystemTestRejects", -1)}
    seeds = (lambda off: off & 0xFF, lambda off: (~off) & 0xFF)
    cases = 0
    for off in CANDIDATE:
        frame = [0x26, 0x0F, off >> 8, off & 0xFF]
        for seed in seeds:
            for unlocked in (False, True):
                tx, ram, stack = request(image, lab, eq, frame, seed, unlocked)
                assert tx[:4] == frame, (pn, hex(off), "echo", tx)
                assert tx[4:] == [seed(off)], (pn, hex(off), "answer", tx)
                assert not (ram - allowed), (pn, hex(off), "RAM writes", sorted(ram - allowed))
                assert not any(0x5F2 <= r < 0x600 for r in ram), (pn, hex(off), "candidate written")
                assert all(a >= RAM_BASE + 0x7C0 for a in stack), (pn, "stack below $F87C0")
                cases += 1
    # control: bank $02 is refused (no answer byte after the echo)
    tx, ram, _ = request(image, lab, eq, [0x26, 0x02, 0x85, 0xF2], seeds[0])
    assert tx == [0x26, 0x02, 0x85, 0xF2], (pn, "bank $02", tx)
    # control: ROM read in bank 0 answers the ROM byte (the same command reads flash)
    tx, _, _ = request(image, lab, eq, [0x26, 0x00, 0x40, 0x00])
    assert tx == [0x26, 0x00, 0x40, 0x00, image[0x4000]], (pn, "ROM read", tx)
    nw, key = write_path(image, lab, eq)
    return cases, lab, nw


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", type=Path, default=ROOT / "src")
    ap.add_argument("--rom-dir", type=Path, default=ROOT / "roms")
    a = ap.parse_args()
    total = 0
    for pn in TARGETS:
        if not (a.src / TARGETS[pn]).exists() or not (a.rom_dir / (pn + ".bin")).exists():
            print("%s: skipped (no source or ROM)" % pn)
            continue
        n, lab, nw = audit(pn, a.rom_dir, a.src)
        total += n
        print("%s: SciRequestReceive $%05X, BusDataRequest $%05X; %d requests 26 0F 85 F2..85 FF "
              "(2 seeds x unlock clear/set): echo + seeded byte, RAM writes only in the SCI request state; "
              "bank $02 refused, bank $00 ROM read answered; write path: seed $1234 -> key $%04X accepted, "
              "%d pattern bytes written to $F8701.. with $1F and read back with $26" % (
                  pn, lab["SciRequestReceive"], lab["BusDataRequest"], n, (0x1234 * 4 + 0x9018) & 0xFFFF, nw))
    print("stock SCI memory read audit passed (%d requests)" % total)


if __name__ == "__main__":
    main()

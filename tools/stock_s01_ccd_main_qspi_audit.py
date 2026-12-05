"""Verify nominal background EEPROM read completion before stock CCD Main receive."""
import argparse
from hashlib import sha256
from pathlib import Path
import re
import sys

PARTS = {
    "05269833AI": (0x0DE3E, 0x0DE46, 0x0DE5E),
    "05293190AC": (0x0DE60, 0x0DE68, 0x0DE80),
    "05269834AJ": (0x0DE3E, 0x0DE46, 0x0DE5E),
}
SPE, SPCR2, SPSR = 0xFFC1A, 0xFFC1C, 0xFFC1F
RR1, RR2, TR1 = 0xFFD02, 0xFFD04, 0xFFD22
POLL = 0x382A0
RING = set(range(0xF80F0, 0xF80FA))
REQUEST = set(range(0xF8946, 0xF894B))
CASES = {
    "first-poll completion": (1, 1, False, False),
    "third-poll completion": (3, 3, False, False),
    "EEPROM reports busy": (1, 1, True, False),
    "background read lacks SPIF": (1, None, False, False),
    "QSPI already in use": (None, None, False, True),
}


def expect(condition, detail):
    if not condition:
        raise AssertionError(detail)


def qspi_fixture(parent, limits, busy, value):
    class ReadOnlyQspiCPU(parent):
        def __init__(self, image):
            super().__init__(image)
            self.transfers = []
            self.polls = []
            self.completed = []

        def wb(self, addr, value_written):
            super().wb(addr, value_written)
            if addr == SPE and value_written & 0x80:
                selector = self.mem[SPCR2] << 8 | self.mem[SPCR2 + 1]
                command = self.mem[TR1] << 8 | self.mem[TR1 + 1]
                expect(selector in (0x0101, 0x0201), "unexpected QSPI transaction")
                expect(len(self.transfers) < len(limits), "extra QSPI transaction")
                self.transfers.append((selector, command))
                self.polls.append(0)

        def rb(self, addr):
            if addr == SPSR and self.ins.addr == POLL:
                index = len(self.transfers) - 1
                expect(index >= 0, "poll before SPE")
                self.polls[index] += 1
                if self.polls[index] == limits[index]:
                    self.mem[SPSR] |= 0x80
                    selector = self.transfers[index][0]
                    if selector == 0x0101:
                        self.mem[RR1 + 1] = int(busy)
                    else:
                        self.mem[RR2] = value
                    self.completed.append(selector)
            return super().rb(addr)

    return ReadOnlyQspiCPU


def run(image, cpu_type, span, initial_cursor, mode):
    status_delay, read_delay, busy, claimed = CASES[mode]
    cursor = (initial_cursor + 1) & 0xFF
    row = 0x38448 + 4 * cursor
    address = int.from_bytes(image[row:row+2], "big")
    dest = int.from_bytes(image[row+2:row+4], "big")
    expect((address, dest) == (cursor, 0x0AD0 + cursor), "unexpected stock table row")
    value = 0x50 + cursor
    cpu = qspi_fixture(cpu_type, (status_delay, read_delay), busy, value)(image)
    cpu.set_ccr(cpu.ccr() & ~0xE0, pk=False)
    cpu.ram_byte(0x94B, initial_cursor)
    cpu.ram_byte(dest, 0xA5)
    cpu.ram_byte(0x945, 0x80 if claimed else 0)
    cpu.ram_byte(0x97D, 2)
    for i, byte in enumerate((0x7E, 1, 0x7F, 0, 0, 0)):
        cpu.ram_byte(0x9A2 + i, byte)

    start, gate, stop = span
    start_sp = cpu.sp
    cpu.jump(start)
    at_selector = False
    while (pc := (cpu.pk << 16) | cpu.pc) != stop:
        expect(cpu.steps < 4000, "Main slice exceeded budget")
        if pc == gate:
            at_selector = True
            publish = not (claimed or busy or read_delay is None)
            expect(cpu.ram_byte(0x97D) == 2, "foreground frame prematurely retired")
            expect(cpu.ram_byte(dest) == (value if publish else 0xA5), "background destination mismatch")
            expect(cpu.ram_byte(0x94B) == (initial_cursor if claimed else cursor), "scan cursor mismatch")
        cpu.step(pc)

    expected = [] if claimed else [(0x0101, 0x0500)]
    if not claimed and not busy:
        expected.append((0x0201, 0x0300 | address))
    expect(cpu.transfers == expected, "unexpected transaction sequence")
    if not claimed:
        expect(cpu.completed == [sel for (sel, _), delay in zip(expected, (status_delay, read_delay)) if delay is not None],
               "unexpected completions")
        expect(cpu.polls[0] == status_delay, "status poll count")
        if read_delay is not None and not busy:
            expect(cpu.polls[1] == read_delay, "read poll count")
    expect(bool(cpu.ram_byte(0x6B6) & 2) == (mode == "background read lacks SPIF"), "timeout flag")
    expect(at_selector and cpu.ram_byte(0x97D) == 0 and cpu.ram_byte(0xC21) & 0x0C == 8,
           "CCD application did not complete")
    expect(cpu.sp == start_sp and cpu.ccr() & 0xE0 == 0, "stack/mask restore")
    expect(not cpu.writes & (RING | REQUEST), "unexpected RING/request write")
    expect(cpu.mem[:len(image)] == image, "original ROM unchanged")
    print(f"  PASS cursor={initial_cursor:02X} {mode}: polls={cpu.polls}, instructions={cpu.steps}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tools", type=Path, required=True)
    parser.add_argument("--rom-dir", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.tools.resolve()))
    from cpu16sim import CPU

    manifest = args.manifest.read_text(encoding="utf-8")
    expected = dict(re.findall(r"`([0-9A-Z]+)\.bin`.*?`([0-9a-f]{64})`", manifest))
    for part, span in PARTS.items():
        image = (args.rom_dir / (part + ".bin")).read_bytes()
        expect(sha256(image).hexdigest() == expected[part], "original ROM hash")
        expect(image[0x32E] & 4 == 0, "stock CCD option")
        print(part)
        for cursor in (0xFF, 0):
            for mode in CASES:
                run(image, CPU, span, cursor, mode)
    print("30/30 selected EEPROM predecessor and CCD Main compositions passed")


if __name__ == "__main__":
    main()

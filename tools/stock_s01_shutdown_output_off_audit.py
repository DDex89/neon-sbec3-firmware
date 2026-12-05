"""Execute stock shutdown checksum and output-off commands up to the first hold."""
import argparse
from hashlib import sha256
from pathlib import Path
import re
import sys

# Admission entry, checksum comparison, QSPI wait, first hold call, software output flags.
PARTS = {
    "05269833AI": (0xDEAE, 0x2193A, 0x38292, 0xDF88, 0x942),
    "05269834AJ": (0xDEAE, 0x2193A, 0x38292, 0xDF88, 0x942),
    "05293190AC": (0xDED0, 0x2194C, 0x38292, 0xDFAA, 0x942),
    "05032017AA": (0xDEF6, 0x21934, 0x3829A, 0xDFD0, 0x944),
}
Z_BASE = 0xF8000
OUTPUT_WORDS = range(0x1056, 0x1070, 2)
TR0, SPSR, SPCR1, SPCR2 = 0xFFD20, 0xFFC1F, 0xFFC1A, 0xFFC1C


def expect(condition, detail):
    if not condition:
        raise AssertionError(detail)


def audit(image, addresses, completed, parent, decode):
    start, comparison, wait, hold, output_flags = addresses
    expected_sum = sum(image) & 0xFF
    expect(image[0x0305] == expected_sum, "ROM checksum oracle")
    expect(decode(image, hold).target() == 0x0C468, "first hold call")

    class ShutdownCPU(parent):
        def __init__(self):
            super().__init__(image)
            self.polls = 0
            self.commands = []
            self.key_reads = 0

        def rb(self, addr):
            if addr == Z_BASE + 0x1000:
                self.key_reads += 1
            if addr == SPSR and self.ins.addr == wait + 0x0E:
                self.polls += 1
                if completed and self.polls == 3:
                    self.mem[SPSR] |= 0x80
            return super().rb(addr)

        def wb(self, addr, value):
            super().wb(addr, value)
            if addr == SPCR1 and value & 0x80:
                command = self.mem[TR0] << 8 | self.mem[TR0 + 1]
                selector = self.mem[SPCR2] << 8 | self.mem[SPCR2 + 1]
                self.commands.append((selector, command))

    cpu = ShutdownCPU()
    cpu.set_ccr(cpu.ccr() & ~0xE0, pk=False)
    cpu.ram_byte(0x1000, 8)
    cpu.ram_byte(0xC40, 1)
    for offset in OUTPUT_WORDS:
        cpu.ram_word(offset, 0x55AA)

    cpu.jump(start)
    checksum_seen = False
    fault_called = False
    while (pc := (cpu.pk << 16) | cpu.pc) != hold:
        expect(cpu.steps < 550000, "shutdown slice exceeded budget")
        if pc == comparison:
            expect(cpu.a == expected_sum, "computed checksum from original routine")
            checksum_seen = True
        if pc == comparison + 10:
            fault_called = True
        cpu.step(pc)

    expect(checksum_seen and not fault_called, "checksum mismatch path reached")
    expect(cpu.key_reads == 33, "one entry key read and 32 confirmations")
    expect(all(cpu.ram_word(offset) == 0 for offset in OUTPUT_WORDS), "injector/driver words cleared")
    expect(cpu.ram_byte(0x791E) == (0x2B if image[0x032B] & 0x20 else 0x2A), "TCTL1 command")
    expect(cpu.ram_word(0x7924) == (0x7218 if image[0x0335] & 4 else 0x7200), "CFORC command")
    for offset in range(output_flags, output_flags + 3):
        expect(cpu.ram_byte(offset) == 0xFF, "stock output-control software value")
    expect(cpu.commands == [(0, 0xFFFF)], "one output-driver QSPI transaction")
    expect(cpu.polls == (3 if completed else 255), "completion or timeout poll count")
    expect(bool(cpu.ram_byte(0x6B6) & 2) == (not completed), "QSPI timeout flag")
    expect(cpu.ram_byte(0x00A) & 0x20, "power-down work flag set")
    expect(cpu.ccr() & 0xE0 == 0xE0 and cpu.ix == 0xBF40, "first hold boundary and mask")
    expect(not cpu.writes & set(range(0xF80F0, 0xF80FA)), "RING scratch unchanged")
    expect(cpu.mem[:len(image)] == image, "ROM unchanged")
    print(f"  PASS {'supplied SPIF' if completed else 'no SPIF'}: sum={expected_sum:02X}, "
          f"polls={cpu.polls}, steps={cpu.steps}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tools", type=Path, required=True)
    parser.add_argument("--rom-dir", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.tools.resolve()))
    from cpu16 import decode
    from cpu16sim import CPU

    manifest = args.manifest.read_text(encoding="utf-8")
    expected = dict(re.findall(r"`([0-9A-Z]+)\.bin`.*?`([0-9a-f]{64})`", manifest))
    for part, addresses in PARTS.items():
        image = (args.rom_dir / (part + ".bin")).read_bytes()
        expect(sha256(image).hexdigest() == expected[part], "original ROM hash")
        print(part, flush=True)
        for spif in (True, False):
            audit(image, addresses, spif, CPU, decode)
    print("8/8 selected shutdown checksum and output commands passed")


if __name__ == "__main__":
    main()

"""Selected stock key-off admission up to the checksum call in CheckPowerDown."""
import argparse
from hashlib import sha256
from pathlib import Path
import re
import sys

# Entry, key confirmation, checksum call, QSPI flag branch, RefPeriod and QSPI flags.
PARTS = {
    "05269833AI": (0xDEAE, 0xDEF2, 0xDF00, 0xDED6, 0xABD, 0x945),
    "05269834AJ": (0xDEAE, 0xDEF2, 0xDF00, 0xDED6, 0xABD, 0x945),
    "05293190AC": (0xDED0, 0xDF14, 0xDF22, 0xDEF8, 0xABD, 0x945),
    "05032017AA": (0xDEF6, 0xDF3A, 0xDF48, 0xDF1E, 0xAC1, 0x947),
}
IO_INPUT, DELAY = 0xF9000, 0xC40
RING = set(range(0xF80F0, 0xF80FA))


class ReachedChecksum(Exception):
    pass


def expect(condition, detail):
    if not condition:
        raise AssertionError(detail)


def verify(image, addresses, parent, halted):
    entry, sample, checksum, qspi_branch, ref, sysflags = addresses

    class KeyoffCPU(parent):
        def __init__(self, *, stable=32, keyoff=True, release=None):
            super().__init__(image)
            self.stable = stable
            self.keyoff = keyoff
            self.release = release
            self.samples = 0
            self.qspi_reads = 0
            self.set_ccr(self.ccr() & ~0xE0, pk=False)

        def rb(self, addr):
            if addr == IO_INPUT:
                self.reads.add(addr)
                if self.ins.addr == sample:
                    self.samples += 1
                    return 8 if self.samples <= self.stable else 0
                if self.ins.addr == entry:
                    return 8 if self.keyoff else 0
            if addr == 0xF8000 + sysflags and self.ins.addr == qspi_branch:
                self.qspi_reads += 1
                if self.release is not None and self.qspi_reads >= self.release:
                    self.mem[addr] &= 0x7F
            return super().rb(addr)

        def step(self, pc):
            if pc == checksum:
                raise ReachedChecksum
            return super().step(pc)

    def execute(cpu, budget=2000):
        sp = cpu.sp
        try:
            cpu.call(entry, max_steps=budget)
        except ReachedChecksum:
            expect(cpu.ccr() & 0xE0 == 0xE0, "entry to shutdown checksum is masked")
            result = "admitted"
        except halted as error:
            if not str(error).startswith("step limit at"):
                raise
            result = "waiting"
        else:
            expect(cpu.ccr() & 0xE0 == 0 and cpu.sp == sp, "normal return restores IPL and stack")
            result = "returned"
        expect(not cpu.writes & RING and cpu.mem[:len(image)] == image, "workspace/ROM preservation")
        return result

    for stable in range(33):
        cpu = KeyoffCPU(stable=stable)
        cpu.ram_byte(DELAY, 1)
        result = execute(cpu)
        expect(result == ("admitted" if stable == 32 else "returned"), "confirmation outcome")
        expect(cpu.samples == min(stable + 1, 32), "exact confirmations")
        if stable < 32:
            expect(cpu.ram_byte(DELAY) == 0, "debounce cleared after key-on")
    print("  33/33 key-off confirmation patterns")

    for initial, change in ((3, False), (4, False), (3, True), (4, True)):
        cpu = KeyoffCPU()
        calls = 20 if initial == 3 else 8
        for n in range(calls):
            cpu.ram_byte(ref, 7-initial if change and n else initial)
            result = execute(cpu)
            if n + 1 < calls:
                expect(result == "returned" and cpu.samples == 0, "countdown return")
                expect(cpu.ram_byte(DELAY) == calls - n - 1, "countdown value")
            else:
                expect(result == "admitted" and cpu.samples == 32, "countdown expiry")
    print("  4/4 initial and changed RefPeriod countdown histories")

    for sign, busy, release, stable, expected, reads in (
        (False, True, None, 32, "admitted", 0),
        (True, False, None, 32, "admitted", 1),
        (True, True, 3, 32, "admitted", 3),
        (True, True, 3, 0, "returned", 3),
        (True, True, None, 32, "waiting", None),
    ):
        cpu = KeyoffCPU(stable=stable, release=release)
        cpu.ram_byte(DELAY, 1)
        cpu.ram_byte(sysflags, 0x80 if busy else 0)
        cpu.ram_word(0x7C1C, 0x8000 if sign else 0)
        expect(execute(cpu, 300) == expected, "QSPI wait outcome")
        if reads is None:
            expect(cpu.qspi_reads > 1 and cpu.samples == 0, "wait did not reach confirmation")
        else:
            expect(cpu.qspi_reads == reads, "QSPI branch reads")
            expect(cpu.samples == (1 if stable == 0 else 32), "confirmation follows QSPI gate")
    print("  5/5 QSPI gate controls")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tools", type=Path, required=True)
    parser.add_argument("--rom-dir", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.tools.resolve()))
    from cpu16sim import CPU, Halt

    manifest = args.manifest.read_text(encoding="utf-8")
    expected = dict(re.findall(r"`([0-9A-Z]+)\.bin`.*?`([0-9a-f]{64})`", manifest))
    for part, addresses in PARTS.items():
        image = (args.rom_dir / (part + ".bin")).read_bytes()
        expect(sha256(image).hexdigest() == expected[part], "original ROM hash")
        print(part)
        verify(image, addresses, CPU, Halt)
    print("168/168 selected key-off admission histories and controls passed")


if __name__ == "__main__":
    main()

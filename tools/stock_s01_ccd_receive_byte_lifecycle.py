"""Verify ordinary CCD byte receive, completion and foreground consumption."""
import argparse
from hashlib import sha256
from pathlib import Path
import re
import sys

PARTS = {
    "05269833AI": (0x30C22, 0x08A02),
    "05293190AC": (0x30C28, 0x08A2C),
    "05269834AJ": (0x30C22, 0x08A02),
}
RAM = 0xF8000
BUS_FLAGS, READY, COUNT, AC = 0x979, 0x97D, 0x9AE, 0xC21
BUS_DATA, BUS_STATUS = 0x1016, 0x101A
PRIMARY, SECONDARY = 0x9A2, 0x9A8
WORKSPACE = set(range(0xF80F0, 0xF80FA))


def expect(condition, detail):
    if not condition:
        raise AssertionError(detail)


def verify(image, irq4, irq2, cpu_class):
    def buffer(cpu, offset):
        return bytes(cpu.mem[RAM + offset:RAM + offset + 6])

    def call(cpu, entry):
        before = cpu.sp
        cpu.call(entry, max_steps=1000)
        expect(cpu.sp == before, "stack pointer restored")
        expect(not cpu.writes & WORKSPACE, "RING scratch untouched")

    def receive(cpu, offset, payload, valid):
        identifier = 0x7E
        checksum = (identifier + payload) & 0xFF
        frame = bytes((identifier, payload, checksum if valid else checksum ^ 1))
        ready_before = cpu.ram_byte(READY)
        other = SECONDARY if offset == PRIMARY else PRIMARY
        other_before = buffer(cpu, other)
        expect(buffer(cpu, offset) == bytes(6), "receiving buffer initially empty")
        for index, value in enumerate(frame):
            cpu.ram_word(BUS_STATUS, 0)
            cpu.ram_word(BUS_DATA, value)
            call(cpu, irq4)
            expect(cpu.ram_byte(COUNT) == index + 1, "byte counter advanced")
            expect(cpu.ram_byte(READY) == ready_before, "no premature publication")
            expect(buffer(cpu, offset) == frame[:index+1].ljust(6, b"\0"), "assembled prefix")
            expect(buffer(cpu, other) == other_before, "other buffer unchanged during byte receive")
        call(cpu, irq2)
        expect(cpu.ram_byte(COUNT) == 0, "byte counter reset on completion")
        expected_ready = ready_before | (2 if offset == PRIMARY else 1)
        expect(cpu.ram_byte(READY) == (expected_ready if valid else ready_before), "completion readiness")
        expect(buffer(cpu, offset) == (frame.ljust(6, b"\0") if valid else bytes(6)), "completion buffer")
        expect(buffer(cpu, other) == other_before, "other buffer unchanged during completion")

    def foreground(cpu, ac):
        call(cpu, 0x3017C)
        expect(cpu.ram_byte(READY) == 0, "foreground clears ready indications")
        expect(buffer(cpu, PRIMARY) == buffer(cpu, SECONDARY) == bytes(6), "buffers clear after foreground")
        expect(cpu.ram_byte(AC) & 0x0C == ac, "final A/C status")

    histories = {
        "idle, then foreground": (((), 0),),
        "one nominal frame": ((((PRIMARY, 0x01, True),), 0x08),),
        "two nominal frames": ((((PRIMARY, 0x01, True), (SECONDARY, 0x10, True)), 0x08),),
        "two nominal frames, reverse status": ((((PRIMARY, 0x10, True), (SECONDARY, 0x01, True)), 0x04),),
        "rejected second frame keeps the first":
            ((((PRIMARY, 0x01, True), (SECONDARY, 0x10, False)), 0x08),),
        "second foreground cycle reuses primary":
            ((((PRIMARY, 0x01, True),), 0x08), (((PRIMARY, 0x10, True),), 0x04)),
    }
    totals = [0, 0, 0, 0]
    for name, cycles in histories.items():
        cpu = cpu_class(image)
        cpu.ram_byte(BUS_FLAGS, 0x80)
        for events, ac in cycles:
            for event in events:
                receive(cpu, *event)
                totals[1] += 3
                totals[2] += 1
            foreground(cpu, ac)
            totals[3] += 1
        expect(cpu.mem[:len(image)] == image, "original ROM unchanged")
        totals[0] += 1
        print("  PASS", name)
    return totals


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
    aggregate = [0, 0, 0, 0]
    for part, (irq4, irq2) in PARTS.items():
        image = (args.rom_dir / (part + ".bin")).read_bytes()
        expect(sha256(image).hexdigest() == expected[part], "ROM hash mismatch for " + part)
        expect(image[0x32E] & 4 == 0, "stock CCD option")
        print(f"{part}: IRQ4 body ${irq4:05X}, IRQ2 dispatch ${irq2:05X}")
        aggregate = [a + b for a, b in zip(aggregate, verify(image, irq4, irq2, CPU))]
    print("Histories / IRQ4 body / IRQ2 dispatch / foreground calls:", *aggregate)


if __name__ == "__main__":
    main()

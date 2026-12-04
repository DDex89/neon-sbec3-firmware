#!/usr/bin/env python3
"""Verify the documented absolute option branches on the exact P05269854 ROM."""

from collections import Counter
from hashlib import sha256
from pathlib import Path
import re

from analyse import Analysis
from cpu16sim import CPU


ROOT = Path(__file__).resolve().parents[1]
STOCK_SHA256 = "aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38"
GROUP = re.compile(r"^\| \$([0-9A-F]{4}) \| \$([0-9A-F]{2}) \| \$([0-9A-F]{2})"
                   r" \| \$([0-9A-F]{2}) \| (\d+) \|$", re.MULTILINE)


def main():
    stock = (ROOT / "build/05269854.bin").read_bytes()
    assert len(stock) == 0x20000 and sha256(stock).hexdigest() == STOCK_SHA256
    inventory = (ROOT / "docs/en/05269854-option-xrefs.md").read_text(encoding="utf-8")
    expected = {}
    for raw_address, raw_option, raw_mask, raw_masked, count in GROUP.findall(inventory):
        address, option, mask, masked = (
            int(value, 16) for value in (raw_address, raw_option, raw_mask, raw_masked)
        )
        assert stock[address] == option and option & mask == masked
        assert (address, mask) not in expected
        expected[address, mask] = int(count)
    options = {address for address, _ in expected}
    assert len(options) == 13 and len(expected) == 87 and sum(expected.values()) == 305

    observed = Counter()
    outcomes = Counter()
    cpu = CPU(stock)
    for pc, ins in sorted(Analysis(stock).run().insn.items()):
        operands = dict(ins.vals)
        address = operands.get("hhll")
        if ins.mn not in ("BRSET", "BRCLR") or address not in options:
            continue
        mask = operands["mm"]
        target, fallthrough = ins.target(), pc + ins.size
        assert target != fallthrough, ins
        cpu.reset_regs()
        cpu.ek = 0
        cpu.jump(pc)
        cpu.step(pc)
        bits = stock[address] & mask
        taken = bits == (mask if ins.mn == "BRSET" else 0)
        successor = cpu.pk << 16 | cpu.pc
        assert successor == (target if taken else fallthrough), (ins, successor, taken)
        observed[address, mask] += 1
        outcomes[ins.mn, taken] += 1
    assert observed == expected, (Counter(expected) - observed, observed - Counter(expected))
    print(f"05269854: {sum(observed.values())} exact-ROM option branches, {len(observed)} groups, {len(options)} bytes")
    for mnemonic in ("BRCLR", "BRSET"):
        print(f"  {mnemonic}: {outcomes[mnemonic, True]} taken, {outcomes[mnemonic, False]} fallthrough")
    thresholds = (int.from_bytes(stock[0x51D6:0x51D8], "big"),
                  int.from_bytes(stock[0x51D8:0x51DA], "big"), *stock[0x51DA:0x51DD])
    assert thresholds == (58, 118, 16, 24, 69)
    print(f"  ASD thresholds: {thresholds}")


if __name__ == "__main__":
    main()

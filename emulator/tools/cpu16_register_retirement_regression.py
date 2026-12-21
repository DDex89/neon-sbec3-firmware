#!/usr/bin/env python3
"""Isolated nominal retirement of pinned CPU16 register instructions."""
import argparse
import hashlib
from itertools import combinations_with_replacement
import json
from pathlib import Path
import platform
import sys


PINS = {
    "cpu16sim.py": "f5c4cfb51094d65720a95ce361888025dac3b65c",
    "cpu16frames.py": "eb61ab99665496de6c06d94efd42b32c1cb49e58",
    "cpu16.py": "9da4a5068bda97cd35f7b0f7556c166edeee2085",
    "cpu16_isa.json": "63f0b9ba88564ec65ea8768e58d8545180a14047",
    "cpu16-timing-reference-v1.json": "5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14",
}
# CPU16RM table 6-36: explicit synthetic fixtures, with literal nominal boundaries.
TRANSFERS = {
    "3717": ("a", "b", 8), "3707": ("b", "a", 8),
    "277B": ("d", "e", 16), "27FB": ("e", "d", 16),
}
EXCHANGES = {
    "371A": ("a", "b"), "277A": ("d", "e"),
    "37CC": ("d", "ix"), "37DC": ("d", "iy"), "37EC": ("d", "iz"),
    "374C": ("e", "ix"), "375C": ("e", "iy"), "376C": ("e", "iz"),
}
ARITHMETIC = {
    "370B": ("a", "b", 8, 1, True), "370A": ("a", "b", 8, -1, True),
    "371B": ("a", "b", 8, -1, False), "2778": ("e", "d", 16, 1, True),
    "2779": ("e", "d", 16, -1, True), "3731": ("e", None, 16, 1, True),
    "3730": ("e", None, 16, -1, True),
}
HISTORIES = (
    ("3717", "370B", "3707", "27F8", "371B"),
    ("277B", "2778", "27FB", "2779", "37318000"),
    ("371A", "370A", "274C", "277A", "3730FFFF"),
    ("37CC", "37DC", "37EC", "374C", "375C", "376C"),
    ("37310001", "37300001", "37310001", "274C"),
)
INITIALS = (
    (0x7F01, 0x7FFF, 0xD1F0),
    (0x80FF, 0x8000, 0x2E00),
    (0x0000, 0xFFFF, 0x0000),
)
REGS = ("a", "b", "e", "ix", "iy", "iz")
APPROVED = set(TRANSFERS) | set(EXCHANGES) | set(ARITHMETIC) | {"27F8", "274C"}


def require(condition, context):
    if not condition:
        raise AssertionError(context)


def identity(path):
    data = path.read_bytes()
    raw = b"blob %d\0" % len(data) + data
    return {
        "git_blob": hashlib.sha1(raw, usedforsecurity=False).hexdigest(),
        "sha256": hashlib.sha256(data).hexdigest(),
    }


class NominalRetirement:
    def __init__(self, cpu, image, decode, reference):
        self.cpu = cpu
        self.instructions = []
        self.elapsed = 0
        self.completed = 0
        self.events = []
        self.remaining = 0
        pc = 0
        while pc < len(image):
            ins = decode(image, pc)
            if ins is None or ins.key not in APPROVED:
                raise ValueError(f"Unsupported register-stream form at offset {pc}")
            row = reference[ins.key]
            clt = row["fixed_clt"]
            if (row["kind"], row["bytes"], row["mnemonic"], row["mode"]) != (
                "fixed", ins.size, ins.mn, ins.mode
            ) or type(clt) is not int or clt < 1:
                raise ValueError(f"Missing fixed nominal CLT for {ins.key}")
            self.instructions.append((pc, ins.key, clt))
            pc += ins.size
        if self.instructions:
            self.remaining = self.instructions[0][2]

    def advance(self, clocks):
        while clocks and self.completed < len(self.instructions):
            paid = min(clocks, self.remaining)
            self.remaining -= paid
            self.elapsed += paid
            clocks -= paid
            if self.remaining == 0:
                pc, opcode, _ = self.instructions[self.completed]
                self.cpu.step(pc)
                self.completed += 1
                self.events.append((self.elapsed, opcode, self.cpu.pc))
                if self.completed < len(self.instructions):
                    self.remaining = self.instructions[self.completed][2]


def get(regs, name):
    return regs["a"] * 256 + regs["b"] if name == "d" else regs[name]


def put(regs, name, value):
    if name == "d":
        regs["a"], regs["b"] = divmod(value, 256)
    else:
        regs[name] = value


def signed(value, modulus):
    return (value + modulus // 2) % modulus - modulus // 2


def nz(value, width):
    return ((value >= 2 ** (width - 1)) << 11) | ((value == 0) << 10)


def prefixes(history, initial):
    d, e, ccr = initial
    a, b = divmod(d, 256)
    regs = dict(zip(REGS, (a, b, e, 0x1357, 0x2468, 0xFFFF)))
    clock = pc = 0
    events = []
    states = [(clock, pc, dict(regs), ccr, tuple(events))]
    for form in history:
        op = form[:4]
        if op in TRANSFERS:
            src, dst, width = TRANSFERS[op]
            value = get(regs, src)
            put(regs, dst, value)
            ccr = (ccr & ~0x0E00) | nz(value, width)
        elif op in EXCHANGES:
            left, right = EXCHANGES[op]
            x, y = get(regs, left), get(regs, right)
            put(regs, left, y)
            put(regs, right, x)
        elif op in ARITHMETIC:
            dst, src, width, sign, write = ARITHMETIC[op]
            mod = 2 ** width
            x = get(regs, dst)
            y = get(regs, src) if src else int(form[4:], 16)
            raw = x + sign * y
            signed_result = signed(x, mod) + sign * signed(y, mod)
            result = raw % mod
            if write:
                put(regs, dst, result)
            overflow = not (-mod // 2 <= signed_result < mod // 2)
            ccr = (ccr & ~0x0F00) | nz(result, width) | (overflow << 9) | ((raw != result) << 8)
            if op == "370B":
                ccr = (ccr & ~0x2000) | (((x % 16) + (y % 16) >= 16) << 13)
        elif op == "27F8":
            regs["a"] = 255 if regs["b"] >= 128 else 0
            ccr = (ccr & ~0x0C00) | nz(regs["a"], 8)
        else:
            require(op == "274C", op)
        # All selected forms except the two immediate word forms are two CLT.
        clock += 4 if op in {"3730", "3731"} else 2
        pc += len(form) // 2
        events.append((clock, op, pc))
        states.append((clock, pc, dict(regs), ccr, tuple(events)))
    return states


def make_run(cpu_type, image, state, decode, reference):
    cpu = cpu_type(image)
    _, _, regs, ccr, _ = state
    for name, value in regs.items():
        setattr(cpu, name, value)
    cpu.set_ccr(ccr)
    return NominalRetirement(cpu, image, decode, reference)


def check_histories(types, decode, reference):
    plans = completed = clocks = checks = schedules = 0
    executed = set()
    for cpu_type in types:
        for history in HISTORIES:
            image = bytes.fromhex("".join(history))
            for initial in INITIALS:
                states = prefixes(history, initial)
                total = states[-1][0]
                for first, second in combinations_with_replacement(range(total + 1), 2):
                    schedules += 1
                    plans += len(history)
                    run = make_run(cpu_type, image, states[0], decode, reference)
                    end = 0
                    bank_stack = run.cpu.k(), run.cpu.sk, run.cpu.sp
                    for stop in (first, second, total, total + 3):
                        run.advance(stop - end)
                        end = stop
                        elapsed = min(stop, total)
                        expect = max(index for index, row in enumerate(states) if row[0] <= elapsed)
                        _, pc, registers, ccr, events = states[expect]
                        cpu = run.cpu
                        facts = (run.elapsed == elapsed, run.completed == expect,
                                 cpu.steps == expect, cpu.pc == pc and cpu.pk == 0,
                                 tuple(run.events) == events, cpu.ccr() == ccr,
                                 all(getattr(cpu, n) == v for n, v in registers.items()),
                                 (cpu.k(), cpu.sk, cpu.sp) == bank_stack,
                                 not cpu.reads and not cpu.writes and bytes(cpu.mem[:len(image)]) == image)
                        require(all(facts), (cpu_type.__name__, history, initial, first, second, stop, facts))
                        checks += len(facts)
                    completed += run.completed
                    clocks += run.elapsed
                    executed.update(opcode for _, opcode, _ in run.events)
    require(plans == completed and executed == APPROVED, "incomplete nominal retirement replay")
    return plans, completed, clocks, checks, schedules, sorted(executed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate-tools", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    args = parser.parse_args()
    source = args.candidate_tools.resolve()
    paths = {name: source / name for name in PINS}
    paths["cpu16-timing-reference-v1.json"] = args.reference
    hashes = {name: identity(path) for name, path in paths.items()}
    require({name: item["git_blob"] for name, item in hashes.items()} == PINS, hashes)
    sys.path.insert(0, str(source))
    from cpu16 import decode
    from cpu16frames import RawFrameCPU
    from cpu16sim import CPU

    reference = json.loads(args.reference.read_text(encoding="utf-8"))["forms"]
    types = (CPU, RawFrameCPU)
    rejected = 0
    for cls in types:
        for image in (bytes.fromhex("373100"), bytes.fromhex("C600")):
            cpu = cls(image)
            try:
                NominalRetirement(cpu, image, decode, reference)
            except ValueError:
                require(cpu.steps == 0 and cpu.pc == 0 and not cpu.reads and not cpu.writes, "rejection state")
                rejected += 1
            else:
                raise AssertionError("out-of-scope or truncated form accepted")
    plans, completed, nominal, checks, schedules, forms = check_histories(types, decode, reference)
    print(json.dumps({
        "python": platform.python_version(), "inputs": hashes,
        "runner": identity(Path(__file__)), "sequenceTemplates": len(HISTORIES),
        "schedules": schedules, "assertions": checks,
        "planned": plans + rejected, "attempted": completed + rejected,
        "completed": completed, "unsupported": rejected, "forms": forms,
        "nominalClt": nominal, "observedClt": None, "physicalClt": None,
        "newUniqueSemanticCoverage": 0,
    }, sort_keys=True))


if __name__ == "__main__":
    main()

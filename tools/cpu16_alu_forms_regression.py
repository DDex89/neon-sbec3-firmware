"""CPU16RM arithmetic, logical, compare and sign-extension checks."""
from itertools import product

from cpu16_alu_regression import ISA, expected, signed
from cpu16frames import RawFrameCPU
from cpu16sim import CPU

REGISTER = {
    "A": "a", "B": "b", "D": "d", "E": "e",
    "S": "sp", "X": "ix", "Y": "iy", "Z": "iz",
}
OPS = {
    **{prefix + reg: ("OR" if prefix == "ORA" else prefix, reg, 8)
       for reg in "AB" for prefix in ("ADD", "ADC", "SUB", "SBC", "CMP", "AND", "ORA", "EOR", "BIT")},
    **{prefix + reg: (prefix, reg, 16) for reg in "DE"
       for prefix in ("ADD", "ADC", "SUB", "SBC", "AND", "OR", "EOR")},
    **{"CP" + reg: ("CMP", reg, 16) for reg in "DEXYZS"},
}
CPUS = CPU, RawFrameCPU


def operand(cpu, mode, value):
    if mode.startswith("IMM"):
        encoded_bits = int(mode[3:])
        return value.to_bytes(encoded_bits // 8, "big"), None
    if mode == "EXT":
        return b"\x51\x37", (cpu.ek * 65536) + 0x5137
    kind, index = mode.split(", ")
    base = getattr(cpu, index.lower() + "k") * 65536 + getattr(cpu, REGISTER[index])
    if kind == "E":
        return b"", base + signed(cpu.e, 16)
    if kind == "IND8":
        return b"\x93", base + 0x93
    assert kind == "IND16"
    return b"\xff\x6d", base - 0x93


def machine(cpu, x, reg, flags):
    cpu.reset_regs()
    cpu.d, cpu.e = 0xA57C, 0xFF37
    cpu.ix, cpu.iy, cpu.iz, cpu.sp = 0x0082, 0xFF73, 0x8124, 0x8FFC
    cpu.xk, cpu.yk, cpu.zk, cpu.ek, cpu.sk = 3, 5, 7, 9, 11
    setattr(cpu, reg, x)
    cpu.set_ccr(flags)
    cpu.reads.clear()
    cpu.writes.clear()


def check_alu():
    count = forms = 0
    names = set()
    for opcode, spec in ISA.items():
        mnemonic, mode = spec["mn"], spec["mode"]
        if mnemonic not in OPS:
            continue
        op, r, bits = OPS[mnemonic]
        reg = REGISTER[r]
        width = bits // 8
        max_word = (1 << bits) - 1
        sign = 1 << (bits - 1)
        values = (0, 1, 15, 16, sign - 1, sign, sign + 1, max_word - 1, max_word)
        inputs = (0, 1, 15, 16, 0x7F, 0x80, 0x81, 0xFE, 0xFF) if mode == "IMM8" else values
        for cls in CPUS:
            cpu = cls(b"")
            for x, raw_y, c, h in product(values, inputs, (0, 1), (0, 1)):
                flags = 0xDEF0 | (h << 13) | (c << 8)
                machine(cpu, x, reg, flags)
                arg, address = operand(cpu, mode, raw_y)
                image = bytes.fromhex(opcode) + arg
                entry = 0x22000
                assert len(image) == spec["size"]
                cpu.mem[entry:entry + len(image)] = image
                y = raw_y
                if mode == "IMM8" and bits == 16:
                    y = signed(raw_y, 8) & max_word
                accesses = set()
                if address is not None:
                    cpu.mem[address:address + width] = y.to_bytes(width, "big")
                    accesses = set(range(address, address + width))
                before = {n: getattr(cpu, n) for n in
                          ("a", "b", "e", "ix", "iy", "iz", "sp", "ek", "xk", "yk", "zk", "sk")}
                result, n, z, v, out_c = expected(op, x, y, bits, c)
                if bits == 8 and op in ("ADD", "ADC"):
                    h = int((x % 16) + (y % 16) + (c if op == "ADC" else 0) >= 16)
                want_ccr = (flags & ~0x2F00) | (h << 13) | (n << 11) | (z << 10) | (v << 9) | (out_c << 8) | 2
                if reg == "d":
                    before.update(a=result >> 8, b=result & 255)
                else:
                    before[reg] = result
                cpu.step(entry)
                assert cpu.ccr() == want_ccr, (mnemonic, mode, x, y, cpu.ccr(), want_ccr)
                assert all(getattr(cpu, n) == value for n, value in before.items()), (mnemonic, mode, x, y)
                assert cpu.reads == accesses and not cpu.writes, (mnemonic, mode, address)
                assert (cpu.pk << 16 | cpu.pc) == entry + len(image)
                count += 1
        forms += 1
        names.add(mnemonic)
    assert forms and names == OPS.keys()
    print(f"ALU {forms} forms, {len(names)} mnemonics, {count} result/CCR/access cases PASS")


def check_sxt():
    count = 0
    for cls in CPUS:
        cpu = cls(bytes.fromhex("27F8"))
        for b, flags in product(range(256), (0x0000, 0xFFF0, 0xA990, 0x5660)):
            cpu.a, cpu.b = 0x42, b
            cpu.set_ccr(flags)
            cpu.step(0)
            high = 0xFF if b >= 128 else 0
            nz = 0x0800 if high else 0x0400
            assert cpu.d == high * 256 + b
            assert cpu.ccr() == (flags & ~0x0C00) | nz, (b, flags, cpu.ccr())
            assert cpu.pc == 2 and not cpu.reads and not cpu.writes
            count += 1
    print(f"SXT {count} result/CCR cases PASS")


if __name__ == "__main__":
    check_sxt()
    check_alu()

"""Check the nominal GPT clock setup and stock register-repair slices."""

from hashlib import sha256
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from cpu16 import decode
from cpu16sim import CPU


TARGETS = {
    "04887050": (0x0C77A, 0x0C8F2, (0x0DC28, 0x0DE16, 0x0E010)),
    "04887051": (0x0C77A, 0x0C8F2, (0x0DC28, 0x0DE16, 0x0E010)),
    "05293013AC": (0x0C87A, 0x0C9F2, (0x0DD7E, 0x0DF6C, 0x0E166)),
    "05293014AC": (0x0C87A, 0x0C9F2, (0x0DD7E, 0x0DF6C, 0x0E166)),
}
TMSK2 = 0xFF921


def check_reset_word(image, pc, load_size, load_mn, load_field, value, store_mn, offset):
    load = decode(image, pc - load_size)
    store = decode(image, pc)
    assert load.mn == load_mn and dict(load.vals) == {load_field: value}
    assert store.mn == store_mn and store.mode == "IND16, Z"
    assert dict(store.vals) == {"gggg": offset}


def check_repair(cpu, image, start):
    clear_branch = decode(image, start)
    assert clear_branch.mn == "BRCLR" and clear_branch.mode.endswith(", Z")
    assert dict(clear_branch.vals)["gggg"] == 0x7921
    assert dict(clear_branch.vals)["mm"] == 0xAD
    set_branch = decode(image, clear_branch.target())
    assert set_branch.mn == "BRSET" and set_branch.mode.endswith(", Z")
    assert dict(set_branch.vals)["gggg"] == 0x7921
    assert dict(set_branch.vals)["mm"] == 2
    end = set_branch.target()

    for value in range(256):
        cpu.reset_regs()
        cpu.mem[TMSK2] = value
        cpu.jump(start)
        for _ in range(12):
            pc = (cpu.pk << 16) | cpu.pc
            if pc == end:
                break
            cpu.step(pc)
        else:
            raise AssertionError((hex(start), hex(value), "did not reach end"))
        result = cpu.mem[TMSK2]
        assert result == ((value & 0x52) | 2), (hex(start), hex(value), hex(result))


def main():
    roms = ROOT / "roms"
    stock = (roms / "README.md").read_text(encoding="utf-8").splitlines()
    for pn, (syncr, tmsk2, slices) in TARGETS.items():
        filename = f"{pn}.bin"
        image = (roms / filename).read_bytes()
        row = next(line for line in stock if f"`{filename}`" in line)
        expected = re.search(r"[0-9a-f]{64}", row).group(0)
        assert len(image) == 0x20000 and sha256(image).hexdigest() == expected

        check_reset_word(image, syncr, 4, "LDD", "jjkk", 0x7F80, "STD", 0x7A04)
        check_reset_word(image, tmsk2, 2, "LDAA", "ii", 0x12, "STAA", 0x7921)
        cpu = CPU(image)
        for start in slices:
            check_repair(cpu, image, start)
        print(f"{pn}: 2 reset stores pinned, {256 * len(slices)} TMSK2 repair cases passed")


if __name__ == "__main__":
    main()

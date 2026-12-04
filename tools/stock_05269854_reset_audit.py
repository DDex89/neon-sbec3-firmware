"""Check the warm and cold RAM clears around 05269854 OBD initialization."""
from hashlib import sha256
from itertools import product
from pathlib import Path
import sys

from cpu16sim import CPU, RAM_BASE

WATCH = (0x20, 0xB9, 0xBA, 0xBF, 0xC0)
COLD_START, WARM_START, CLEAR_DONE = 0xCAF0, 0xCA42, 0xCB16


def run(image, warm, seed):
    cpu = CPU(image, ram_size=0x800)
    watched = WATCH + (0x31, 0x32, 0x109, 0x10A, 0x6FF, 0x700)
    for offset in watched:
        cpu.ram_byte(offset, seed)
    if warm:
        cpu.ram_word(0x06, 0x4AB5)
    cpu.writes.clear()
    cpu.jump(WARM_START if warm else COLD_START)
    entries = set()
    for _ in range(20000):
        pc = (cpu.pk << 16) | cpu.pc
        if pc == CLEAR_DONE:
            break
        entries.add(pc)
        cpu.step(pc)
    else:
        raise AssertionError(f"RAM clear did not finish: PC=${pc:05X}")

    start = 0x10A if warm else 0x32
    assert (0x1F646 in entries) == (not warm)
    assert 0x1FBE6 not in entries
    for offset in range(0x32, 0x701):
        assert (RAM_BASE + offset in cpu.writes) == (start <= offset < 0x700)
    for offset in watched:
        if offset != 0x20:
            assert cpu.ram_byte(offset) == (0 if start <= offset < 0x700 else seed)
    assert cpu.ram_byte(0x20) == (seed if warm else 0xE1)

    destinations = {int.from_bytes(image[i:i+2], "big") for i in range(0x13FEA, 0x14050, 2)}
    assert destinations.isdisjoint(WATCH)
    expected = [cpu.ram_byte(offset) for offset in WATCH]
    expected[WATCH.index(0xBF)] &= 0x7F
    # Run the downstream stock routines in reset order. Analog/QSPI stages
    # between the RAM clear and these calls are outside this fixture.
    for entry in (0x1FB28, 0x08CD6, 0x0B618):
        cpu.call(entry, max_steps=20000)
        assert [cpu.ram_byte(offset) for offset in WATCH] == expected


if __name__ == "__main__":
    image = Path(sys.argv[1]).read_bytes()
    assert sha256(image).hexdigest() == "aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38"
    for warm, seed in product((False, True), (0, 0x55, 0xFF)):
        run(image, warm, seed)
    print("05269854: six stock cold/warm OBD and RAM-clear scenarios")

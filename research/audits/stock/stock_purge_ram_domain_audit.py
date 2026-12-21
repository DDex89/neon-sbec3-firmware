"""Check stock purge-cell indexed RAM accesses for the four exact A/B ROMs."""

from hashlib import sha256
from itertools import product
import json
from stock_ic1_knock_audit import CANDIDATE, RAM_BASE, ROOT, Trace
from analyse import Analysis


LAYOUT = {
    '04887050': (0x0EC10, 0x0EDC2, 0x0EDD4, 0x803F, 0x8050, 0x0061, 0x0333, 0x0134, 0x139B),
    '04887051': (0x0EC10, 0x0EDC2, 0x0EDD4, 0x803F, 0x8050, 0x0061, 0x0333, 0x0134, 0x139B),
    '05293013AC': (0x0EEA4, 0x0F056, 0x0F068, 0x8040, 0x8051, 0x0062, 0x034D, 0x0164, 0x13B3),
    '05293014AC': (0x0EEA4, 0x0F056, 0x0F068, 0x8040, 0x8051, 0x0062, 0x034D, 0x0164, 0x13B3),
}


def analyze(image, start, maximum, end):
    graph = Analysis(image).run()
    assert not graph.problems and not graph.indirect
    routine = sorted((pc, op) for pc, op in graph.insn.items() if start <= pc < end)
    write_ops = {pc for pc, op in routine if op.mode == 'IND8, X' and op.mn in ('STAA', 'STAB')}
    assert len(write_ops) == 3
    helper = [op for pc, op in routine if maximum <= pc < end]
    assert [op.mn for op in helper] == ['STX', 'ABX', 'CMPA', 'BLE', 'STAA', 'LDX', 'RTS']
    assert dict(helper[0].vals)['gggg'] == dict(helper[5].vals)['gggg'] == 0x01F0
    ext_refs = {dict(op.vals)['hhll'] for pc, op in routine if op.mode == 'EXT' and op.mn == 'CMPB'}
    assert len(ext_refs) == 3
    cells = tuple(image[pc] for pc in sorted(ext_refs))
    assert len(set(cells)) == 3 and max(cells) <= 0x0D
    entry_calls = sorted(pc for pc, op in graph.insn.items() if op.target() == start)
    assert len(entry_calls) == 2
    return dict(routine), write_ops, max(write_ops), cells, entry_calls


def pc20(cpu):
    return (cpu.pk << 16) | cpu.pc


def execute(pn, image, config):
    start, maximum, end, base1, base2, flags, ect, fault, threshold = config
    code, writes, max_writer, cells, entry_calls = analyze(image, start, maximum, end)
    stock_manual = bool(image[0x0325] & 0x20)
    expected = {max_writer} if stock_manual else writes
    examined = {0xF0000 + x + offset for x in (base1, base2) for offset in range(0x11)}
    limit = image[threshold]
    cpu = Trace(image)
    cases = 0
    addressed = {pc: set() for pc in writes}
    scratch_pairs = set()
    for call, caller_xk, cool, rich, fault_flag, level, stagger in product(
        entry_calls, (0, 15), (0, limit, 0xFF), (0, 0x38), (0, 0x18),
        (0, 1, 0x40, 0x7F, 0x80, 0xFF), (False, True)
    ):
        cpu.reset_regs()
        cpu.stores.clear()
        cpu.reads.clear()
        cpu.writes.clear()
        cpu.mem[RAM_BASE:RAM_BASE + 0x800] = b'\x00' * 0x800
        cpu.mem[0xF81F0:0xF81F2] = b'\xA5\x5A'
        for x in (base1, base2):
            cpu.mem[0xF0000 + x:0xF0000 + x + 0x0E] = bytes([(level + 1) & 0xFF]) * 0x0E
            for offset in (0x0E, 0x0F, 0x10):
                cpu.mem[0xF0000 + x + offset] = level
            if stagger:
                cpu.mem[0xF0000 + x + 0x0C:0xF0000 + x + 0x0E] = b'\x80\x7F'
        cpu.mem[RAM_BASE + flags] = rich
        cpu.mem[RAM_BASE + ect] = cool
        cpu.mem[RAM_BASE + fault] = fault_flag
        cpu.set20('X', caller_xk << 16 | 0x85FE)
        lo = min(CANDIDATE)
        candidate = bytes(range(0xA0, 0xA0 + len(CANDIDATE)))
        cpu.mem[lo:lo+len(candidate)] = candidate
        sp = cpu.sp
        cpu.jump(call)
        cpu.step(call)
        assert pc20(cpu) == start
        for _ in range(1200):
            pc = pc20(cpu)
            if pc == call + 4:
                break
            op = code[pc]
            if op.mode == 'IND8, X':
                address = cpu.ea(op)
                assert address in examined, (pn, hex(pc), hex(address))
                if pc in writes:
                    addressed[pc].add(address)
            if pc == maximum:
                saved_x = cpu.reg20('X')
                scratch_pairs.add(saved_x)
            if pc == end - 2:
                assert cpu.reg20('X') == saved_x
            cpu.step(pc)
        else:
            raise AssertionError((pn, hex(call), 'no return'))
        assert cpu.sp == sp and cpu.reg20('Z') == RAM_BASE
        assert CANDIDATE.isdisjoint(cpu.writes | cpu.reads) and cpu.mem[lo:lo+len(candidate)] == candidate
        cases += 1
    assert {pc for pc, addresses in addressed.items() if addresses} == expected
    bases = {0xF0000 + b for b in (base1, base2)}
    assert scratch_pairs == bases
    assert addressed[max_writer] == {base + off for base in bases for off in set(range(13)) | set(cells)}
    print(pn, cases, 'synchronous invocations; cell offsets', tuple(map(hex, cells)), flush=True)
    for pc, addresses in sorted(addressed.items()):
        print(f'  ${pc:05X}: {", ".join(f"${a:05X}" for a in sorted(addresses)) or "stock option bypass"}', flush=True)
    print('  Scratch0 restored original X in synchronous run; candidate untouched.', flush=True)


def main():
    for pn, cfg in LAYOUT.items():
        image = (ROOT / 'roms' / f'{pn}.bin').read_bytes()
        metadata = ROOT / 'annotations' / 'ports' / pn / 'stats.json'
        expected = json.loads(metadata.read_text(encoding='utf-8'))['sha256']
        assert len(image) == 0x20000 and sha256(image).hexdigest() == expected, pn
        execute(pn, image, cfg)


if __name__ == '__main__':
    main()

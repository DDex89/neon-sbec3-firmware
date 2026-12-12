"""B04 CrankFuel original-ROM structural admission only; no CPU execution or I/O."""
from collections import Counter
from hashlib import sha1, sha256
from pathlib import Path
import json
import sys
from cpu16 import decode

PINS = {
    "cpu16.py": "9da4a5068bda97cd35f7b0f7556c166edeee2085",
    "cpu16_isa.json": "7cc7427ae08bd042e4ec007aab8f3458257d5742",
}
# ID, original image hash, reset call site, entry, exclusive end, expected static count.
ROMS = {
    "AI": ("05269833AI", "37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd", 0xDA90, 0x1211C, 0x123D0, 223),
    "AJ": ("05269834AJ", "936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3", 0xDA90, 0x1211C, 0x123D0, 223),
    "F": ("05293190AC", "f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea", 0xDA96, 0x123C0, 0x12680, 225),
    "G": ("05032017AA", "0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4", 0xDAC4, 0x121E6, 0x1249A, 223),
}
LOOKUPS = Counter({0xC08E: 11, 0xC214: 2})

def require(test, detail):
    if not test:
        raise AssertionError(detail)

def inspect(n, r, record):
    ident, digest, site, entry, end, count = record
    require(len(r) == 262144 and sha256(r).hexdigest() == digest, ("ROM pin", n))
    call = decode(r, site)
    require(call is not None and call.mn == "JSR" and call.size == 4 and call.target() == entry, ("reset call", n, call))
    ins = {}
    pc = entry
    while pc < end:
        x = decode(r, pc)
        require(x is not None and x.size > 0 and pc + x.size <= end, ("decode", n, hex(pc)))
        ins[pc] = x
        pc += x.size
    require(pc == end and len(ins) == count, ("instruction count", n, len(ins), count))
    calls = Counter(x.target() for x in ins.values() if x.mn in ("JSR", "BSR", "LBSR"))
    require(calls == LOOKUPS, ("lookup call sites", n, calls))
    require([p for p,x in ins.items() if x.mn == "RTS"] == [end-2], ("return", n))
    # A branch must resolve to an instruction boundary in this same routine.
    for p,x in ins.items():
        if x.mn not in ("JSR", "BSR", "LBSR") and x.target() is not None:
            require(x.target() in ins, ("branch target", n, hex(p), x.target()))
    # Structural reachability, assuming the called lookup routines return.
    todo = [entry]
    reached = set()
    while todo:
        p = todo.pop()
        if p in reached:
            continue
        require(p in ins, ("CFG edge", n, hex(p)))
        reached.add(p)
        x = ins[p]
        if x.mn == "RTS":
            continue
        if x.mn not in ("JSR", "BSR", "LBSR") and x.target() is not None:
            todo.append(x.target())
        if x.falls_through():
            todo.append(p + x.size)
    require(reached == set(ins), ("unreachable instruction", n, sorted(set(ins)-reached)))
    return dict(rom=n, id=ident, sha256=digest, entry=f"{entry:05X}", reset_call=f"{site:05X}",
                reset_return=f"{site+call.size:05X}", end_exclusive=f"{end:05X}",
                routine_sha256=sha256(r[entry:end]).hexdigest(), instructions=len(ins),
                reachable=len(reached), lookup2d=calls[0xC08E], lookup3d=calls[0xC214])

def main():
    require(len(sys.argv) == 2, "usage: b04_crankfuel_preflight.py PRIVATE_ROM_DIRECTORY")
    for filename, expected in PINS.items():
        b = Path(__file__).with_name(filename).read_bytes()
        require(sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest() == expected, ("decoder pin", filename))
        print("PIN", filename, expected, flush=True)
    root = Path(sys.argv[1])
    require(root.is_dir(), ("ROM directory", str(root)))
    images = {}
    # Exact full-image hashes, not filename assumptions. Do not print private bytes.
    wanted = {v[1]: n for n,v in ROMS.items()}
    for p in sorted(root.rglob("*")):
        if not p.is_file() or p.stat().st_size != 262144:
            continue
        raw = p.read_bytes()
        n = wanted.get(sha256(raw).hexdigest())
        if n is not None:
            images[n] = raw
    require(set(images) == set(ROMS), ("missing original ROMs", sorted(set(ROMS)-set(images))))
    for n, record in ROMS.items():
        print("ROM_PREFLIGHT", json.dumps(inspect(n, images[n], record), sort_keys=True), flush=True)
    print("STRUCTURAL PREFLIGHT PASS 4/4; CPU EXECUTION NOT RUN", flush=True)

if __name__ == "__main__":
    main()

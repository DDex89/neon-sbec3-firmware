#!/usr/bin/env python3
"""Hardware view of each stock image, read from its generated source: what the code sets up and uses.

    python3 tools/hw_matrix.py [--json out.json]

For every image under src/ (siblings with identical code are listed with their family image):
  - flash size and the module register blocks in use
  - immediate values written to the set-up registers (chip selects, clock, GPT, QSM, ADC, ports)
  - exception and interrupt vectors that have their own handler
  - ADC result registers and GPT capture/compare registers read or written
  - external I/O ASIC registers (Io* names) and their base
  - EEPROM addresses passed to the EEPROM routines
  - bus and immobiliser code present (CCD, PCI, SKIM)

The values are what the code writes, not a board schematic: they show where two images agree on the
hardware they drive and where they differ. Read-only; nothing is changed.
"""
import collections, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIBLINGS = {"04887050": ["04887051"], "05293013AC": ["05293014AC"], "05007038": ["05293148AA"],
            "05269833AI": ["05269834AJ"]}
SETUP = ["SYNCR", "SYPCR", "SIMCR", "PICR", "PITR", "CSPAR0", "CSPAR1", "CSBARBT", "CSORBT"] + \
        ["CSBAR%d" % i for i in range(11)] + ["CSOR%d" % i for i in range(11)] + \
        ["PORTE0", "DDRE", "PEPAR", "PORTF0", "DDRF", "PFPAR", "PORTC",
         "GPTMCR", "ICR", "DDRGP", "PORTGP", "OC1M", "OC1D", "PACTL", "TCTL1", "TCTL2", "TMSK1", "TMSK2",
         "PWMC", "PWMA", "PWMB", "ADCMCR", "ADCTL0", "ADCTL1", "QSMCR", "QILR", "QIVR", "SCCR0", "SCCR1",
         "PORTQS", "PQSPAR", "DDRQS", "SPCR0", "SPCR1", "SPCR2", "SPCR3"] + ["CR%X" % i for i in range(16)]
LOADS = {"LDAA": "A", "LDAB": "B", "LDD": "D", "LDE": "E"}
STORES = {"STAA": "A", "STAB": "B", "STD": "D", "STE": "E"}
READS = ("LDAA", "LDAB", "LDD", "LDE", "BRSET", "BRCLR", "TST", "TSTW", "CMPA", "CMPB", "CPD", "CPE",
         "ADDA", "ADDB", "ADDD", "SUBD", "ANDA", "ANDB", "ORAA", "ORAB")
WRITES = STORES.keys() | {"CLR", "CLRW", "BSET", "BCLR", "BSETW", "BCLRW", "MOVB", "MOVW", "INC", "DEC"}


def parse(pn):
    d = os.path.join(ROOT, "src", pn)
    eq, lines = {}, []
    for f in sorted(os.listdir(d)):
        for ln in open(os.path.join(d, f), encoding="utf-8"):
            m = re.match(r"^(\w+)\s+equ \$([0-9A-F]+)", ln)
            if m:
                eq[m.group(1)] = int(m.group(2), 16)
            elif f != "00_equates.asm":
                lines.append(ln.rstrip("\n"))
    return eq, lines


def scan(pn):
    eq, lines = parse(pn)
    data = open(os.path.join(ROOT, "roms", pn + ".bin"), "rb").read()
    regs = {v["name"] for v in json.load(open(os.path.join(ROOT, "annotations", "hc16z_registers.json"))).values()
            if isinstance(v, dict)}
    setup = collections.defaultdict(set)
    reads, writes = collections.Counter(), collections.Counter()
    io = collections.Counter()
    routines, routine = set(), None
    eeprom = collections.defaultdict(set)
    acc = {}
    recent = []
    adc_map = collections.defaultdict(collections.Counter)
    pending = None                       # (ADC register, instructions left) waiting for its store
    labels_code = {}
    for n, ln in enumerate(lines):
        m = re.match(r"^([A-Za-z_]\w*):", ln)
        if m:
            nxt = next((x.split(";")[0].strip() for x in lines[n + 1:n + 6] if x.split(";")[0].strip()), "")
            labels_code[m.group(1)] = nxt
    for ln in lines:
        m = re.match(r"^([A-Za-z_]\w*):", ln)
        if m:
            if not re.match(r"^L[0-9A-F]{5}$", m.group(1)):
                routine = m.group(1)
                routines.add(routine)
            acc = {}
            continue
        code = ln.split(";")[0].strip()
        if not code:
            continue
        parts = code.split(None, 1)
        mn, op = parts[0], parts[1] if len(parts) > 1 else ""
        recent = (recent + [(mn, op)])[-4:]
        if mn in LOADS:
            mi = re.match(r"^#\$([0-9A-F]+)$", op)
            acc[LOADS[mn]] = int(mi.group(1), 16) if mi else None
            if LOADS[mn] == "D":
                acc["A"] = acc["B"] = None
        sym = re.match(r"^[<>]?(\w+)(?:,|$)", op)
        name = sym.group(1) if sym else None
        if name and name not in regs and re.sub(r"_[LH]$", "", name) in regs:
            name = re.sub(r"_[LH]$", "", name)   # byte access to one half of a 16-bit register
        if pending and mn in STORES and name and name not in regs and name not in ("E", "Scratch0", "LookupResult"):
            adc_map[pending[0]][name] += 1
            pending = None
        elif pending:
            pending = (pending[0], pending[1] - 1) if pending[1] > 1 else None
        if name in regs and mn in ("LDAA", "LDAB", "LDD") and re.match(r"^(RJURR|LJURR|LJSRR)\d$", name):
            pending = (name, 3)
        if name in regs:
            if mn in STORES:
                v = acc.get(STORES[mn])
                if name in SETUP:
                    setup[name].add("$%X" % v if v is not None else "?")
                writes[name] += 1
            elif mn in WRITES:
                writes[name] += 1
            if mn in READS:
                reads[name] += 1
        if name and name.startswith("Io") and name in eq:
            io[name] += 1
        if mn == "JSR" and re.search(r"Eeprom", op):
            for pm, po in reversed(recent[:-1]):
                mi = re.match(r"^#\$([0-9A-F]+)$", po)
                if pm == "LDD" and mi:
                    eeprom[op].add(int(mi.group(1), 16))
                    break
    vecs = {}
    names = json.load(open(os.path.join(ROOT, "annotations", "vectors.json")))
    targets = collections.Counter((data[2 * n] << 8) | data[2 * n + 1] for n in range(4, 256))
    default = targets.most_common(1)[0][0]
    for k, v in names.items():
        if k.startswith("_"):
            continue
        n = int(k, 16)
        t = (data[2 * n] << 8) | data[2 * n + 1]
        if t != default:
            vecs[v] = "$%04X" % t
    stubs = sorted(v for k, v in names.items() if not k.startswith("_") and labels_code.get(v) == "RTI")
    io_base = min((eq[n] for n in io), default=None)
    # option bytes: the same addresses $031E-$032F in every image (Options031E ... Options032F)
    opt = {"Options%04X" % a: "$%02X" % data[a] for a in range(0x31E, 0x330)}
    return {
        "flash": len(data),
        "setup": {k: sorted(v) for k, v in setup.items()},
        "vectors": vecs,
        "vector_stubs": stubs,
        "adc_reads": {k: n for k, n in sorted(reads.items()) if re.match(r"^(RJURR|LJURR|LJSRR)\d$", k)},
        "adc_stores": {k: sorted(v) for k, v in sorted(adc_map.items())},
        "gpt": {k: [reads.get(k, 0), writes.get(k, 0)] for k in ("TIC1", "TIC2", "TIC3", "TOC1", "TOC2", "TOC3",
                                                                    "TOC4", "TI4O5", "PACNT", "PWMA", "PWMB", "PORTGP")},
        "qspi": {k: [reads.get(k, 0), writes.get(k, 0)] for k in sorted(reads.keys() | writes.keys())
                 if re.match(r"^(RR|TR)[0-9A-F]$", k)},
        "io_base": "$%04X" % io_base if io_base is not None else None,
        "io": dict(sorted(io.items())),
        "eeprom": {k: ["$%03X" % x for x in sorted(v)] for k, v in sorted(eeprom.items())},
        "bus": sorted(r for r in routines if re.search(r"Ccd|Pci|J1850|Bus|Sci", r)),
        "skim": sorted(r for r in routines if re.search(r"Skim|Security|Immob", r, re.I)),
        "options": opt,
    }


def main():
    images = sorted(os.listdir(os.path.join(ROOT, "src")))
    out = {pn: dict(scan(pn), siblings=SIBLINGS.get(pn, [])) for pn in images}
    if "--json" in sys.argv:
        json.dump(out, open(sys.argv[sys.argv.index("--json") + 1], "w"), indent=1)
    else:
        json.dump(out, sys.stdout, indent=1)


if __name__ == "__main__":
    main()

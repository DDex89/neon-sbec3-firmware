#!/usr/bin/env python3
"""Does the SBEC3 still have the errors that the FCC "OEM Bugfix" build repairs?

    python3 tools/fcc_bugfix_crosscheck.py [part ...] [--json out.json]

The FCC analysis (neon-fcc-firmware, docs/en/stock_findings.md) found errors in the 1995 program that
its OEM Bugfix build repairs. Its TODO asks whether the 1996 SBEC3 program still has them. Each check
below reads the stock image (build/<part>.bin, the source listing for the names) and, where the
question is about behaviour, runs the stock routine in the CPU16 interpreter (tools/cpu16frames.py):

  scan14    FCC finding 6: scan tool command $14 accepts one number more than its jump table holds.
            Here: the bounds of the command table and of the $14 tables against their contents.
  ccd_a4    FCC finding 7: bit 7 of the second byte of CCD message $A4 comes from a stale address.
            Here: the bit sources of both bytes (CollectBits descriptor tables).
  freeze    FCC finding 14: a monitor that passes after one failed trip takes back the pending fault
            and should erase the freeze frame only if the frame belongs to that fault.
            Here: FreezeFrameSelect for every OBD record, once with a pending frame of the fault number
            ObdFaultProcess stores for that record and once with the frame of an unrelated fault.
  knock     FCC finding 4, first race: the main loop takes a step of knock retard back while the
            crank interrupt adds one. Here: the decay loop of KnockLearn (main loop) with the knock
            step of KnockSample (Isr_GPT_IC1) injected at every instruction boundary of the loop.
  zbase     FCC finding 16: a routine of the timer interrupt returns with the register that the
            rest of the interrupt uses as I/O base changed. Here: every instruction that changes Z,
            the base of RAM and of all on-chip and external registers.
  surge     FCC finding 17: the driveline shock retard multiplies by what the map routine left in
            B, the lower row without interpolation between the rows. Here: every table SurgeControl
            reads, run through its lookup routine in the model with a test pattern in the table (model
            memory only): A and B on return, and the value half way between two rows.
  spark     FCC finding 18: when the crank interrupt sets the spark time again, the time goes into
            the multiplication with its high byte only. Here: the two spark time calculations of
            Isr_GPT_IC1, run in the model for periods of 4000-40000 counts and every angle, against
            the exact product.

The second race of finding 4 (a start delay of the idle control set by the crank interrupt and
counted down by the main loop) has no counterpart to run: see docs/en/fcc-bugfix-crosscheck.md.
"""
import argparse, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from cpu16 import decode  # noqa: E402
from cpu16frames import RawFrameCPU  # noqa: E402

IMAGES = ["04887050", "05269854", "05293013AC", "05007038", "05293148AA",
          "05032017AA", "05269833AH", "05269833AI", "05293190AC"]
RAM = 0xF8000


def load(pn):
    d = os.path.join(ROOT, "src", pn)
    eq = {n: int(v, 16) for n, v in re.findall(r"^(\w+)\s+equ\s+\$([0-9A-Fa-f]+)",
                                                open(os.path.join(d, "00_equates.asm")).read(), re.M)}
    src = ""
    for f in sorted(os.listdir(d)):
        if f.startswith("bank") and f.endswith(".asm"):
            src += open(os.path.join(d, f)).read()
    eq.update({n: int(a, 16) for n, a in re.findall(r"^; (\w+) \(\$([0-9A-F]+)\)", src, re.M)})
    img = open(os.path.join(ROOT, "build", pn + ".bin"), "rb").read()
    return img, eq, src


def walk(img, a, n):
    out = []
    for _ in range(n):
        i = decode(img, a)
        if i is None:
            break
        out.append(i)
        a += i.size
    return out


def val(i, field=None):
    for f, v in i.vals:
        if field is None or f == field:
            return v
    return None


def cpu(img):
    c = RawFrameCPU(img)
    c.reset_regs()
    c.iz, c.zk, c.sk, c.sp, c.ek = 0x8000, 0xF, 0xF, 0x87F0, 0
    return c


# --- FCC finding 6: scan tool command $14 ----------------------------------------------------------

def check_scan14(img, eq, src):
    ins = walk(img, eq["BusDataRequest"], 30)
    jmp = next(i for i in ins if i.mn == "JMP" and "X" in i.mode)
    base = val(jmp)
    limit = next(val(i) for i in ins if i.mn == "CPE" and val(i) not in (0x0A,))
    first = next(val(i) for i in ins if i.mn == "SUBE")
    commands = limit // 4
    after_cmd = base + limit                       # the next table starts here (the $14 sub-table)
    handler = decode(img, base + 4 * (0x14 - first)).target()
    h = walk(img, handler, 26)
    k = next(n for n, i in enumerate(h) if i.mn == "CMPB" and val(i) == 0x4C)
    sub = walk(img, h[k + 1].target(), 10)
    sub_limit = next(val(i) for i in sub if i.mn == "CMPB")
    sub_base = val(next(i for i in sub if i.mn == "JMP"))
    sub_jumps = [decode(img, sub_base + 4 * j) for j in range(sub_limit // 4)]
    maxnum = next(val(i) for i in h if i.mn == "CMPB" and val(i) not in (0x10, 0x40, 0x4C))
    ldx = next(i for i in h if i.mn == "LDX" and i.mode.startswith("IMM"))
    words = (handler & 0xF0000) | val(ldx)
    ram = 0x800 if handler < 0x20000 else 0x1000
    entries = [int.from_bytes(img[words + 2 * (q - 1):words + 2 * q], "big")
               for q in range(1, maxnum + 1) if not 0x40 <= q < 0x4C]
    bad = [w for w in entries if w != 0xFFFF and w >= ram]
    ok = (all(i is not None and i.mn == "JMP" for i in sub_jumps) and sub_limit // 4 == 12 and not bad
          and after_cmd == sub_base)
    return {"commands": "$%02X-$%02X" % (first, first + commands - 1), "table": "$%05X" % base,
            "next_table_at_end": after_cmd == sub_base, "handler14": "$%05X" % handler,
            "numbers_40_4B": {"accepted": sub_limit // 4, "jump_table": "$%05X" % sub_base,
                              "entries_are_jumps": all(i is not None and i.mn == "JMP" for i in sub_jumps)},
            "numbers_other": {"highest": "$%02X" % maxnum, "word_table": "$%05X" % words,
                              "entries": len(entries), "ram_or_none": not bad,
                              "words_after": ["$%04X" % int.from_bytes(img[words + 2 * maxnum + 2 * j:
                                                                         words + 2 * maxnum + 2 * j + 2], "big")
                                              for j in range(3)]},
            "same_error_as_fcc": not ok}


# --- FCC finding 7: CCD message $A4 ------------------------------------------------------------------

def collect_tables(img, routine, stop=None):
    """(table, address of JSR CollectBits) pairs of a routine, in order."""
    out, last = [], None
    for i in walk(img, routine, 140):
        if i.mn == "LDX" and i.mode.startswith("IMM"):
            last = val(i)
        if i.mn == "JSR" and last is not None:
            out.append(last)
            last = None
        if stop and i.addr >= stop:
            break
        if i.mn == "RTS" and out:
            break
    return out


def check_ccd_a4(img, eq, src):
    names = {v: n for n, v in eq.items() if v < 0x1000}
    if "CcdA4StatusBytes" in eq:
        tables = collect_tables(img, eq["CcdA4StatusBytes"])[:2]
    else:                                         # 256 KiB: BusStatusBytes stores the two bytes
        tables = collect_tables(img, eq["BusStatusBytes"])
        stab = next(i.addr for i in walk(img, eq["BusStatusBytes"], 200)
                    if i.mn == "STAB" and val(i) == eq["BusStatus9D4"])
        tables = [t for t in collect_tables(img, eq["BusStatusBytes"], stab)][-1:]
    out = []
    for t in tables:
        bits = {}
        for j in range(8):
            a = t + 4 * j
            w, mask, bit = int.from_bytes(img[a:a + 2], "big"), img[a + 2], img[a + 3]
            for b in range(8):
                if bit >> b & 1:
                    bits.setdefault(b, []).append("unused (mask 0)" if not mask else
                                                  "%s & $%02X" % (names.get(w, "$%04X" % w), mask))
        out.append({"table": "$%05X" % t, "bit7": bits.get(7, ["not in the table"])})
    second = out[-1]["bit7"]
    return {"tables": out, "second_byte_bit7": second,
            "same_error_as_fcc": False}


# --- FCC finding 14: freeze frame taken back with the pending fault ---------------------------------

def cpx_list(src, routine, n=40):
    body = src[src.index(routine + ":"):]
    body = body[:body.index("RTS")] if routine != "ObdFaultProcess" else "\n".join(body.splitlines()[:n])
    return [int(x, 16) for x in re.findall(r"CPX\s+#\$([0-9A-F]{4})", body)]


def check_freeze(img, eq, src):
    """A monitor record that passes after one failed trip takes its pending fault back and calls
    FreezeFrameSelect, which should erase the stored frame if it belongs to one of the record's faults.

    The fault number a pending frame carries is the one ObdFaultProcess passes to FreezeFrameCapture:
    on family A (its record list before the capture) the byte behind the record's pointer, read
    through the pointer for the records of that list; on the other families the descriptor that
    ObdFaultCondition reports. A record's descriptors: the word at +6, or for the records that
    ObdFaultCondition treats specially the descriptor words of the area it points to."""
    m = re.search(r"^; ObdMonitorTable \(\$([0-9A-F]+)\): (\d+) rows", src, re.M)
    tab, rows = int(m.group(1), 16), int(m.group(2))
    bank = tab & 0xF0000
    ft = eq["FaultTable"]
    nrows = int(re.search(r"^; FaultTable \(\$[0-9A-F]+\): (\d+) rows", src, re.M).group(1))
    w = lambda a: int.from_bytes(img[a:a + 2], "big")
    is_desc = lambda d: ft <= d < ft + 10 * nrows and (d - ft) % 10 == 0
    special = {bank | x for x in cpx_list(src, "ObdFaultCondition")}
    select = {bank | x for x in cpx_list(src, "FreezeFrameSelect")}
    body = src[src.index("ObdFaultProcess:"):]
    a_style = "LDAB    $00,Y\n        STAB    >Scratch5,Z\n        PULM    K,Y" in body[:1500] and \
        body[:1500].index("CPX") < body[:1500].index("Scratch5")
    process = {bank | x for x in cpx_list(src, "ObdFaultProcess", 14)} if a_style else set()

    def descriptors(rec):
        d = w(rec + 6)
        if rec not in special:
            return [d]
        out, a = [], bank | d
        while is_desc(w(a)):
            out.append(w(a))
            a += 2
        return out

    def pending_numbers(rec):
        d = w(rec + 6)
        if a_style:
            return [img[w(bank | d)]] if rec in process else [img[d]]
        return [img[x] for x in descriptors(rec)]

    def erased(rec, frame_fault):
        c = cpu(img)
        c.mem[RAM + eq["FreezeFrame00"]] = 2              # a pending frame (priority 1 or 2)
        c.mem[RAM + eq["FreezeFrame01"]] = frame_fault
        c.set20("X", rec)
        c.call(eq["FreezeFrameSelect"], max_steps=20000)
        return c.mem[RAM + eq["FreezeFrame01"]] == 0

    recs = [tab + 20 * i for i in range(rows)]
    known = {img[x] for r in recs for x in descriptors(r)} | {f for r in recs for f in pending_numbers(r)}
    other = next(v for v in range(1, 255) if v not in known)
    erased_other = ["$%05X" % r for r in recs if erased(r, other)]
    kept_own = {"$%05X" % r: ["$%02X" % f for f in pending_numbers(r) if not erased(r, f)] for r in recs}
    kept_own = {k: v for k, v in kept_own.items() if v}
    wrong_number = {"$%05X" % r: ["$%02X" % f for f in pending_numbers(r)] for r in recs
                    if not set(pending_numbers(r)) <= {img[x] for x in descriptors(r)}}
    return {"records": rows, "condition_special": ["$%05X" % r for r in sorted(special)],
            "select_list": ["$%05X" % r for r in sorted(select)],
            "process_list": ["$%05X" % r for r in sorted(process)],
            "unrelated_frame_erased_by": erased_other, "pending_frame_kept_by": kept_own,
            "pending_frame_with_wrong_fault": wrong_number,
            "same_error_as_fcc": bool(kept_own), "other_error": bool(erased_other)}


# --- FCC finding 4: knock retard step lost between main loop and crank interrupt ---------------------

def knock_points(img, eq):
    """(start, end) of the slot decay loop in KnockLearn and the knock step entry in KnockSample."""
    ins = walk(img, eq["KnockLearn"], 200)
    for n, i in enumerate(ins):
        if (i.mn == "TZX" and ins[n + 1].mn == "LDX" and ins[n + 6].mn == "LDAA" and ins[n + 6].mode == "E, X"
                and ins[n + 7].mn == "DECA"):
            loop = ins[n + 6].addr
            end = next(j for j in ins[n + 6:] if j.mn == "BPL" and j.target() == loop)
            start, slots, stop = i.addr, val(ins[n + 1]), end.addr + end.size
            count = val(ins[n + 3])                  # LDAB CylinderCount (ROM byte, bank 0)
    entry = next(i.addr for i in walk(img, eq["KnockSample"], 200)
                 if i.mn == "LDAA" and val(i) == eq["KnockSignal"])
    return start, stop, (RAM & 0xF0000) | slots, entry, count


def check_knock(img, eq, src):
    start, stop, slots, entry, count = knock_points(img, eq)
    n = img[count]

    def state(c):
        for s in range(n):
            c.mem[slots + s] = 10
        c.mem[RAM + eq["KnockSignal"]] = 200
        c.mem[RAM + eq["KnockThresholdNow"]] = 40
        c.mem[RAM + eq["KnockRetardMax"]] = 0x7F
        c.mem[RAM + eq["CylinderIndex"]] = 1

    def snap(c):
        return (c.a, c.b, c.e, c.ix, c.iy, c.iz, c.xk, c.yk, c.zk, c.ek, c.sk, c.sp, c.ccr(), c.pk, c.pc)

    def restore(c, s):
        (c.a, c.b, c.e, c.ix, c.iy, c.iz, c.xk, c.yk, c.zk, c.ek, c.sk, c.sp, ccr, pk, pc) = s
        c.set_ccr(ccr)
        c.pk, c.pc = pk, pc

    def decay(inject_at=None, then_step=False):
        c = cpu(img)
        state(c)
        c.jump(start)
        k = 0
        while True:
            pc = (c.pk << 16) | c.pc
            if pc == stop:
                break
            if k == inject_at:                      # the crank interrupt adds a knock step here
                s = snap(c)
                c.call(entry, max_steps=20000)
                restore(c, s)
            c.step(pc)
            k += 1
        if then_step:                               # the crank interrupt after the whole loop
            c.call(entry, max_steps=20000)
        return [c.mem[slots + j] for j in range(n)], k

    def step_only():
        c = cpu(img)
        state(c)
        c.call(entry, max_steps=20000)
        return [c.mem[slots + j] for j in range(n)]

    plain, length = decay()
    added = step_only()
    before = [max(v - 1, 0) for v in added]            # crank interrupt before the whole loop
    after, _ = decay(then_step=True)                   # crank interrupt after the whole loop
    # Between two slots the step lands on decayed or undecayed slots: at most one decay step below
    # the serial results. A slot further down has lost the knock step.
    floor = [min(b, a) - 1 for b, a in zip(before, after)]
    lost = []
    for k in range(length):
        got, _ = decay(k)
        if any(g < f for g, f in zip(got, floor)):
            lost.append((k, got))
    return {"decay_loop": "$%05X-$%05X" % (start, stop), "slots": "$%05X x %d" % (slots, n),
            "knock_step_entry": "$%05X" % entry, "instructions_in_loop": length,
            "step_of_knock_retard": max(added) - 10, "serial_results": [before, after],
            "boundaries_losing_the_step": len(lost), "example": lost[:1],
            "same_error_as_fcc": bool(lost)}


# --- FCC finding 16: base register after a routine of the timer interrupt ----------------------------

def check_zbase(img, eq, src):
    zw = re.compile(r"^\s+(LDZ|TBZK|XGDZ|XGEZ|TXZ|TYZ|TSZ|AIZ)\b")
    found, rout, saved = {}, None, False
    for line in src.splitlines():
        m = re.match(r"^; (\w+) \(\$([0-9A-F]+)\)", line)
        if m:
            rout, saved = m.group(1), False
            continue
        if re.match(r"^\s+PSHM\s+.*\bZ\b", line):
            saved = True
        if re.match(r"^\s+PULM\s+.*\bZ\b", line):
            saved = False
        if zw.match(line):
            found.setdefault(rout, set()).add("saved and restored" if saved else "sets Z = $F8000")
    reset_like = {"Reset", "Exc_SoftwareInterrupt", "HardwareCheck"}
    unsaved = [r for r, k in found.items() if "sets Z = $F8000" in k and r not in reset_like]
    return {"routines_changing_z": {r: sorted(k) for r, k in found.items()},
            "same_error_as_fcc": bool(unsaved)}


# --- FCC finding 17: driveline shock retard from the lower map row --------------------------------

def routine_text(src, name):
    return re.split(r"\n; \w+ \(\$[0-9A-F]+\)", src.split("; %s (" % name)[1])[0]


def check_surge(img, eq, src):
    calls = re.findall(r"LDX\s+#(\$?\w+)\s*(?:;[^\n]*)?\n\s+JSR\s+(Lookup\w+)", routine_text(src, "SurgeControl"))
    out, bad = {}, False
    for name, rout in dict.fromkeys(calls):
        tab = int(name[1:], 16) if name.startswith("$") else eq[name]
        if rout == "Lookup3D":
            rows, cols = img[tab], img[tab + 1]
            axis = [10 + 30 * k for k in range(cols)]
            data = tab + 3 + cols
            stock = [list(img[data + i * cols:data + (i + 1) * cols]) for i in range(rows)]
            off = differ = points = 0
            for j in range(cols):
                for r in range(rows - 1):
                    for frac in (0, 0.5):
                        a = round((r + frac) * 256 / (rows - 1))
                        c = cpu(img)
                        for k in range(cols):               # test pattern, model memory only
                            c.mem[tab + 3 + k] = axis[k]
                        for i in range(rows):
                            for k in range(cols):
                                c.mem[data + i * cols + k] = 40 * i + 3 * k
                        c.a, c.b, c.ix = a, axis[j], tab & 0xFFFF
                        c.call(eq[rout])
                        points += 1
                        differ += c.a != c.b
                        off += abs(c.a - (40 * (r + frac) + 3 * j)) > 1
            out[name] = {"routine": rout, "table": "$%04X" % tab, "rows_x_columns": "%dx%d" % (rows, cols),
                         "points": points, "a_differs_from_b": differ, "not_interpolated_between_rows": off,
                         "stock_rows_equal": all(row == stock[0] for row in stock),
                         "stock_all_zero": not any(any(row) for row in stock)}
            bad |= bool(off or differ)
        else:
            differ = 0
            for a in range(0, 256, 5):
                c = cpu(img)
                c.a, c.ix = a, tab & 0xFFFF
                c.call(eq[rout])
                differ += c.a != c.b
            out[name] = {"routine": rout, "table": "$%04X" % tab, "a_differs_from_b": differ}
            bad |= bool(differ)
    return {"tables": out, "same_error_as_fcc": bad}


# --- FCC finding 18: spark time from the high byte of the period ------------------------------------

def find_seq(img, src, line_re, mns, first_imm=None):
    """Addresses of every instruction sequence `mns` that starts on a source line matching line_re."""
    found, lines = [], src.splitlines()
    for n, line in enumerate(lines):
        if not re.match(line_re, line):
            continue
        for k in range(n, -1, -1):                       # the label before it gives the address
            m = re.match(r"^(L[0-9A-F]{5}):", lines[k])
            if m:
                ins = walk(img, int(m.group(1)[1:], 16), 120)
                break
        for q in range(len(ins) - len(mns)):
            if [i.mn for i in ins[q:q + len(mns)]] == mns and (first_imm is None or val(ins[q]) == first_imm):
                found.append(ins[q:q + len(mns)])
                break
    return found


def check_spark(img, eq, src):
    ref = find_seq(img, src, r"^\s+LDAA\s+#\$8A\b", ["LDAA", "SUBA", "LDAB", "MUL", "LDE", "EMUL", "ADCE"], 0x8A)
    again = find_seq(img, src, r"^\s+LDE\s+#\$1C71\b",
                     ["LDD", "LDE", "EMUL", "ASLE", "ASLE", "LDAA", "SUBA", "LBLE", "LDAB", "MUL", "ASLD", "ASLB",
                      "ADCA", "CLRB", "EMUL", "ADCE"])
    res = {}
    for kind, seqs, base_angle in (("reference edge", ref, 0x8A), ("set again", again, 0x62)):
        if len(seqs) != 1:
            res[kind] = {"found": len(seqs)}
            continue
        seq = seqs[0]
        adv_off, period_off, add_off = val(seq[1 if kind == "reference edge" else 6]), \
            val(seq[4] if kind == "reference edge" else seq[0]), val(seq[-1])
        worst = worst_hi = 0.0
        for p in range(4000, 40001, 997):
            for adv in range(0, base_angle, 3):
                c = cpu(img)
                c.mem[RAM + adv_off] = adv
                c.mem[RAM + period_off], c.mem[RAM + period_off + 1] = p >> 8, p & 0xFF
                c.mem[RAM + add_off] = c.mem[RAM + add_off + 1] = 0
                c.jump(seq[0].addr)
                stop = seq[-1].addr + seq[-1].size
                while (c.pk << 16) | c.pc != stop:
                    c.step((c.pk << 16) | c.pc)
                if kind == "reference edge":
                    exact = (0x8A - adv) * 0xB6 * p / 65536
                    hi = (0x8A - adv) * 0xB6 * (p & 0xFF00) / 65536
                else:
                    t16 = (p * 0x1C71 >> 16) << 2
                    exact = p * 0x1C71 * 4 / 65536 * (0x62 - adv) * 0xCD * 2 / 65536
                    hi = (t16 & 0xFF00) * (0x62 - adv) * 0xCD * 2 / 65536
                # RefPeriodLow is the time of 180 degrees of crank
                worst = max(worst, abs(c.e - exact) * 180 / p)
                worst_hi = max(worst_hi, abs(hi - exact) * 180 / p)
        res[kind] = {"at": "$%05X" % seq[0].addr, "time_operand_bits": 16,
                     "share_operand_bits": 16 if kind == "reference edge" else 8,
                     "exchange_before_multiply": any(i.mn.startswith("XG") for i in seq),
                     "worst_error_deg": round(worst, 3), "with_time_high_byte_only_deg": round(worst_hi, 2)}
    bad = any(r.get("found", 1) != 1 or r.get("exchange_before_multiply") or r.get("worst_error_deg", 0) > 0.3
              for r in res.values())
    return {"calculations": res, "same_error_as_fcc": bad}


CHECKS = [("scan14", check_scan14), ("ccd_a4", check_ccd_a4), ("freeze", check_freeze),
          ("knock", check_knock), ("zbase", check_zbase), ("surge", check_surge), ("spark", check_spark)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("parts", nargs="*")
    ap.add_argument("--json")
    a = ap.parse_args()
    res = {}
    for pn in a.parts or IMAGES:
        img, eq, src = load(pn)
        res[pn] = {name: f(img, eq, src) for name, f in CHECKS}
        r = res[pn]
        kept = r["freeze"]["pending_frame_kept_by"]
        print("%-10s $14: %s  $A4 byte 2 bit 7: %s  freeze frame: unrelated erased by %d records, own pending "
              "kept by %d%s  knock: step %d lost at %d of %d boundaries  Z: %s  surge maps: %s  spark time: %s" % (
                  pn, "ok" if not r["scan14"]["same_error_as_fcc"] else "ERROR",
                  "; ".join(sorted(set(r["ccd_a4"]["second_byte_bit7"]))),
                  len(r["freeze"]["unrelated_frame_erased_by"]), len(kept),
                  " (%s)" % ", ".join(sorted(kept)) if 0 < len(kept) <= 2 else "",
                  r["knock"]["step_of_knock_retard"], r["knock"]["boundaries_losing_the_step"],
                  r["knock"]["instructions_in_loop"],
                  "ok" if not r["zbase"]["same_error_as_fcc"] else "ERROR",
                  "ok" if not r["surge"]["same_error_as_fcc"] else "ERROR",
                  ", ".join("%s %s" % (k, "%.2f deg" % v["worst_error_deg"] if "worst_error_deg" in v
                                       else "not found") for k, v in r["spark"]["calculations"].items())))
    if a.json:
        json.dump(res, open(a.json, "w"), indent=1)


if __name__ == "__main__":
    main()

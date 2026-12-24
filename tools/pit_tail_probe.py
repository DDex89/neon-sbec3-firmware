#!/usr/bin/env python3
"""Directed full-firmware model run of the PIT tail at IPL 0 (ReCore stack/nesting gate input).

Isr_PIT calls ChargeControl on one PIT tick in four; ChargeControl calls IacChargeStepCalc, and when the
idle air charge step applies, IacSetTarget ends with ANDP #$FF1F: the rest of that PIT invocation runs
at IP 0, so a level-3 interrupt (GPT IC1, SCI or the next PIT) can nest into it (ReCore
patches/spark/v2/RESOURCE_GATE.md, "PIT mask drop and the stack envelope"). In the plain model runs the
step never applies: it needs a fault-free charge system, a battery voltage below ChargeTargetVolts
that has dropped faster than ChargeDeficitAvg follows, the coast idle flag (IdleFlags bit 7) and no
rolling idle control.

This probe forces those conditions at every PIT entry (FieldFlags bits 0-2, the charge fault bits,
IacStepFlags bit 0 and ChargeDeficitAvg cleared; IdleFlags bit 7 set; ChargeTargetVolts $FF), so the
step applies at every ChargeControl call, against once per IacChargeStepWait + IacChargeStepRest in
the firmware. It is a worst-case schedule of the tail, not a driving scenario. Reported per image and
speed (CPU16RM timing, tools/cpu16_timing.py):

- the PIT tails at IP 0: count, time from PIT entry to the mask drop, tail time without nested
  handlers, longest PIT invocation with nested time;
- interrupts nested into a tail (IC1, PIT), and how often a second PIT nested;
- the lowest SP and the stack depth below the reset SP $F87FE.

    python3 tools/pit_tail_probe.py [--rpm 800,3000,6000,7200] [--cycles 12] [--json out.json]
"""
import argparse
import json
import os
import sys
from multiprocessing import Pool

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import crank_cam_fixture as ccf
from cpu16 import decode
from cpu16sim import RAM_BASE

IMAGES = ("04887050", "05293013AC")
FSYS = ccf.FSYS
# Forced state at every PIT entry: name -> (and mask, or mask); the charge fault bits differ by image.
FORCE = {"FieldFlags": (0xF8, 0x00), "IdleFlags": (0xFF, 0x80), "IacStepFlags": (0xFE, 0x00),
         "ChargeDeficitAvg": (0x00, 0x00), "ChargeTargetVolts": (0x00, 0xFF), "FaultSet05": (0x07, 0x00)}
FAULTS = {"04887050": {"FaultSet11": (0x7F, 0x00)}, "05293013AC": {"FaultSet06": (0xEF, 0x00)}}


class Probe(ccf.Bench):
    """Bench with the charge-step conditions forced at every PIT entry and the PIT tails measured."""

    def setup_probe(self, pn):
        self.force = [(RAM_BASE + self.eq[n], a, o) for n, (a, o) in dict(FORCE, **FAULTS[pn]).items()]
        self.tail_at = {}                   # PIT entry clock -> clock of the mask drop
        self.tails = []                     # (entry to drop, drop to RTI with nested time, PIT total time)
        self.in_tail = {}                   # (outer, inner) -> count, for interrupts accepted in a tail
        self.sp_at_min = None

    @property
    def pit_vec(self):
        return self.mem[0xFFA23]           # PICR vector, programmed by Reset

    def enter_accepted_irq(self, handler, lev):
        super().enter_accepted_irq(handler, lev)
        st = self.isr_stack
        if len(st) > 1 and st[-2][0] == self.pit_vec and st[-2][1] in self.tail_at:
            k = (st[-2][0], st[-1][0])
            self.in_tail[k] = self.in_tail.get(k, 0) + 1
        if st and st[-1][0] == self.pit_vec:
            for a, andm, orm in self.force:
                self.mem[a] = (self.mem[a] & andm) | orm

    def mask_track(self, ip, pc):
        super().mask_track(ip, pc)
        if ip < 3 and self.isr_stack and self.isr_stack[-1][0] == self.pit_vec:
            t0 = self.isr_stack[-1][1]
            if t0 not in self.tail_at:
                self.tail_at[t0] = (self.clk, self.isr_stack[-1][2])

    def snapshot(self, t0):
        super().snapshot(t0)
        v, dur, n = self.isr_log[-1]
        if v == self.pit_vec and t0 in self.tail_at:
            drop, _ = self.tail_at.pop(t0)
            self.tails.append((drop - t0, self.clk - drop, dur))


def charge_tables(image, pn):
    """(IacStepBaroFactor, IacChargeStep) addresses: the two LDX immediates of IacChargeStepCalc."""
    src = open(os.path.join(ROOT, "src", pn, "bank0.asm")).read()
    a = int(src.split("; IacChargeStepCalc ($")[1][:5], 16)
    ldx = []
    while len(ldx) < 2:
        ins = decode(image, a)
        if ins.mn == "LDX" and dict(ins.vals).get("jjkk") is not None:
            ldx.append(dict(ins.vals)["jjkk"])
        if ins.mn == "RTS":
            raise SystemExit("%s: IacChargeStepCalc tables not found" % pn)
        a += ins.size
    return ldx


def job(args):
    pn, rpm, start, cycles, step = args
    prof = json.load(open(ccf.DEFAULT_PROFILE))
    image = bytearray(open(os.path.join(ROOT, "build", pn + ".bin"), "rb").read())
    ccf.identify_image(bytes(image), pn, True)                          # exact stock image before any edit
    baro_t, step_t = charge_tables(image, pn)
    stock = (image[step_t], image[step_t + 2], image[step_t + 3])     # points, x, y of the first point
    if step is not None:
        assert image[step_t] == 1, "IacChargeStep is not a one-point table"
        image[step_t + 3] = step                                     # model memory only; nothing is written out
    eq = ccf.labels(pn)
    tl = ccf.Timeline([(0, rpm), (cycles * 720, rpm)], FSYS)
    init, edges = ccf.edges_from_profile(prof, 1, 1, 0, tl, start, cycles, ())
    cpu = Probe(image, eq, init, edges, tl, start, {}, FSYS, 1.0, "rm")
    cpu.setup_probe(pn)
    res = dict(pn=pn, rpm=rpm, start=start, step_table="$%04X" % step_t, stock_step=stock, step=step)
    try:
        cpu.boot(int(0.5 * FSYS))
        cpu.run(cpu.t0 + int(tl.clk(cycles * 720)))
    except Exception as e:
        res["error"] = "%s: %s" % (type(e).__name__, e)
        return res
    us = lambda c: c / FSYS * 1e6
    pit = [d for v, d, n in cpu.isr_log if v == cpu.pit_vec]
    res.update(pit_calls=len(pit), tails=len(cpu.tails),
               drop_us=[round(us(min(t[0] for t in cpu.tails)), 1), round(us(max(t[0] for t in cpu.tails)), 1)] if cpu.tails else None,
               pit_max_us=round(us(max(pit)), 1) if pit else None,
               tail_total_max_us=round(us(max(t[2] for t in cpu.tails)), 1) if cpu.tails else None,
               in_tail={"$%02X in $%02X" % (b, a): n for (a, b), n in cpu.in_tail.items()},
               nested={"$%02X in $%02X" % (b, a): n for (a, b), n in cpu.nested.items()},
               nest_max=cpu.nest_max, min_sp="$F%04X" % cpu.min_sp, depth=0x87FE - cpu.min_sp,
               ic1_overruns=cpu.ic1_overruns, ic1_latency_max_us=round(us(cpu.ic1_lat_max), 1))
    return res


def build(rows, step, cycles):
    out = {}
    for lang in ("en", "ru"):
        en = lang == "en"
        T = ["# PIT tail at IP 0 in the full-firmware model (system clock 16.000 MHz)" if en else
             "# Хвост PIT с IP 0 в модели всей прошивки (тактовая частота 16,000 МГц)", ""]
        T += [("Generated by `tools/pit_tail_probe.py`. Isr_PIT calls ChargeControl on one PIT tick in four; when the idle "
               "air charge step applies, IacChargeStepCalc calls IacSetTarget, which ends with ANDP #$FF1F, and the rest of "
               "that PIT invocation runs at IP 0, so IC1, the PAI edge, SCI or the next PIT can nest into it. On the stock "
               "calibrations IacChargeStep is a one-point table with y = 0 (04887050 $1FBB, 05293013AC $1FE1; also "
               "05007038, 05293148AA, 05269854 and 05293190AC), the product IacChargeStepCalc tests is 0 and the step never "
               "applies: the stock rows below have no tail. The edited rows set y = %d in the model memory and force the "
               "other conditions at every PIT entry (FieldFlags bits 0-2, the charge fault bits, IacStepFlags bit 0 and "
               "ChargeDeficitAvg cleared, IdleFlags bit 7 set, ChargeTargetVolts $FF), so the tail comes at every "
               "ChargeControl call; with IacChargeStepWait and IacChargeStepRest of 0 the firmware would apply it on every "
               "third call at most, and only after a fast voltage drop while coasting. A worst-case schedule for timing, "
               "not a driving scenario. CPU16RM timing (tools/cpu16_timing.py), %d engine cycles, two start angles.") % (step, cycles)
              if en else
              ("Сгенерировано `tools/pit_tail_probe.py`. Isr_PIT вызывает ChargeControl на одном такте PIT из четырёх; когда "
               "срабатывает шаг холостого хода по зарядке, IacChargeStepCalc вызывает IacSetTarget, который кончается ANDP "
               "#$FF1F, и остаток этого вызова PIT идёт с IP 0: в него могут вложиться IC1, фронт PAI, SCI или следующий "
               "PIT. В стоковых калибровках IacChargeStep — таблица из одной точки с y = 0 (04887050 $1FBB, 05293013AC "
               "$1FE1; также 05007038, 05293148AA, 05269854 и 05293190AC), произведение, которое проверяет "
               "IacChargeStepCalc, равно 0, и шаг никогда не срабатывает: в стоковых строках ниже хвоста нет. В правленых "
               "строках в памяти модели y = %d, а остальные условия навязываются на каждом входе в PIT (биты 0-2 "
               "FieldFlags, биты неисправностей зарядки, бит 0 IacStepFlags и ChargeDeficitAvg сброшены, бит 7 IdleFlags "
               "установлен, ChargeTargetVolts $FF), поэтому хвост бывает при каждом вызове ChargeControl; при "
               "IacChargeStepWait и IacChargeStepRest, равных 0, прошивка применяла бы шаг не чаще чем на каждом третьем "
               "вызове и только после быстрого падения напряжения в режиме наката. Это худшее расписание для оценки "
               "времени, а не сценарий езды. Время команд по CPU16RM (tools/cpu16_timing.py), %d циклов двигателя, два "
               "угла старта.") % (step, cycles), ""]
        T += ["| Image | Table | rpm | PIT calls | Tails at IP 0 | Entry to mask drop, us | PIT max (nested included), us | "
              "Nested into a tail | Second PIT nested | Lowest SP (depth) |" if en else
              "| Образ | Таблица | об/мин | Вызовов PIT | Хвостов с IP 0 | От входа до снятия маски, мкс | PIT макс. (с вложенными), "
              "мкс | Вложено в хвост | Вложен второй PIT | Мин. SP (глубина) |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for pn in IMAGES:
            for edited in (False, True):
                for rpm in sorted({r["rpm"] for r in rows if r["pn"] == pn and (r["step"] is not None) == edited}):
                    rs = [r for r in rows if r["pn"] == pn and r["rpm"] == rpm and (r["step"] is not None) == edited]
                    bad = [r for r in rs if "error" in r]
                    if bad:
                        T.append("| %s | | %d | ERROR %s |||||||" % (pn, rpm, bad[0]["error"]))
                        continue
                    nest = {}
                    for r in rs:
                        for k, v in r["in_tail"].items():
                            nest[k] = nest.get(k, 0) + v
                    drops = [d for r in rs if r["drop_us"] for d in r["drop_us"]]
                    sp = min(rs, key=lambda r: r["min_sp"])
                    T.append(("| %s | %s | %d | %d | %d | %s | %.1f | %s | %d | %s (%d bytes) |" if en else
                              "| %s | %s | %d | %d | %d | %s | %.1f | %s | %d | %s (%d байт) |") % (
                        pn, ("y = %d" % rs[0]["step"]) if edited else ("stock" if en else "сток"), rpm,
                        sum(r["pit_calls"] for r in rs), sum(r["tails"] for r in rs),
                        ("%.1f-%.1f" % (min(drops), max(drops))) if drops else "-",
                        max(r["pit_max_us"] or 0 for r in rs),
                        ", ".join("%s: %d" % (k, v) for k, v in sorted(nest.items())) or "-",
                        nest.get("$38 in $38", 0), sp["min_sp"], sp["depth"]))
        T += ["", ("The PIT period is about 896 us (PITR $0007, 7 x 4 cycles of the 31.25 kHz reference). A second PIT nests only if a PIT invocation, with what nests "
                   "into its tail, runs past the next PIT request while still at IP 0; the static envelope for that case is "
                   "202/204 bytes (ReCore patches/spark/v2/RESOURCE_GATE.md). Depth is counted from the reset SP $F87FE.") if en else
              ("Период PIT около 896 мкс (PITR $0007, 7 x 4 такта опорной частоты 31,25 кГц). Второй PIT вкладывается, только если вызов PIT вместе с тем, что "
               "вложилось в его хвост, идёт дольше следующего запроса PIT и всё ещё с IP 0; статическая оценка для этого "
               "случая 202/204 байта (ReCore patches/spark/v2/RESOURCE_GATE.md). Глубина считается от SP после сброса $F87FE."), "",
              "```sh", "python3 tools/pit_tail_probe.py --step %d --cycles %d" % (step, cycles), "```", ""]
        out[lang] = "\n".join(T)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--images", default=",".join(IMAGES))
    ap.add_argument("--rpm", default="800,3000,6000,7200")
    ap.add_argument("--stock-rpm", default="3000", help="speeds of the stock (unedited) control runs")
    ap.add_argument("--starts", default="0,250")
    ap.add_argument("--cycles", type=int, default=12)
    ap.add_argument("--step", type=lambda v: int(v, 0), default=8,
                    help="y of the one-point IacChargeStep table in the model memory for the edited runs (stock: 0)")
    ap.add_argument("--json")
    ap.add_argument("--no-doc", action="store_true", help="do not write docs/en|ru/pit-tail.md")
    ap.add_argument("--from-json", help="write the docs from an earlier --json file instead of running")
    ap.add_argument("-j", type=int, default=os.cpu_count())
    a = ap.parse_args()
    if a.from_json:
        rows = json.load(open(a.from_json))
        for lang, text in build(rows, a.step, a.cycles).items():
            open(os.path.join(ROOT, "docs", lang, "pit-tail.md"), "w").write(text)
        return
    jobs = []
    for pn in a.images.split(","):
        for s in a.starts.split(","):
            jobs += [(pn, int(r), int(s), a.cycles, None) for r in a.stock_rpm.split(",")]
            jobs += [(pn, int(r), int(s), a.cycles, a.step) for r in a.rpm.split(",")]
    with Pool(a.j) as p:
        rows = p.map(job, jobs)
    if a.json:
        json.dump(rows, open(a.json, "w"), indent=1)
    if not a.no_doc:
        for lang, text in build(rows, a.step, a.cycles).items():
            open(os.path.join(ROOT, "docs", lang, "pit-tail.md"), "w").write(text)
        print("wrote docs/en/pit-tail.md and docs/ru/pit-tail.md: %d runs, %d errors" % (len(rows), sum("error" in r for r in rows)))
    else:
        for r in rows:
            print(json.dumps(r))


if __name__ == "__main__":
    main()

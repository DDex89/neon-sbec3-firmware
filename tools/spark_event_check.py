#!/usr/bin/env python3
"""End-to-end spark events of the stock code in the full-firmware model (ReCore gate e input).

Runs the image from Reset with its main loop, PIT and GPT interrupts (tools/crank_cam_fixture.py,
CPU16RM timing) on the vendored crank/cam profile and compares every coil output edge with the
angle the firmware commanded:

- the commanded angle is SparkAdvanceD11, the final signed angle byte of SparkEventCalc (half
  degrees before TDC, after the AfterStartSparkMin and $7F clamps and the SparkStartRamp limit),
  as last written before the spark edge;
- the spark is the falling edge of OC3/OC4 (coil 1/4 and 2/3, wasted spark); the TDC is the profile's
  candidate TDC nearest to the edge (0/180/360/540, see crank_cam_fixture.py);
- the timer arithmetic of Isr_GPT_IC1 (delay ($8A - angle) x $B6 x RefPeriodLow, plus the capture,
  minus $3C timer counts) puts the spark a fixed 60 counts early: expected advance = angle / 2 +
  60 counts at the GPT clock, in degrees at the current speed;
- the dwell is the time from the rising edge to the spark on the same pin; the firmware schedules
  $109A + 8 x SparkOcTime[n] counts (DwellCalc is off on these images: Options0323 bit 6 clear).

Load points: the stock inputs (closed throttle), part throttle and wide open throttle, each with the
stock maps and with every cell of PartThrottleSpark and WotSpark set to $7F, to the bottom ($00 /
$80) and PartThrottleSpark to $80 (edit_maps; model memory only, with the checksum corrected as
tools/fixsum.py does; nothing is written out), so that both clamps and the sign of SparkTermBase are
reached; constant speeds and
linear speed ramps. Reports per run: sparks, the commanded range, the largest edge error against the
expected advance, dwell, missing or extra sparks. The speed ramps report the error from the period
prediction separately (the firmware converts the angle with the last reference period).

    python3 tools/spark_event_check.py [--rpm 800,3000,6000,7200] [--json out.json] [-j 2]
"""
import argparse
import json
import os
import sys
from multiprocessing import Pool

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import crank_cam_fixture as ccf
from cpu16sim import RAM_BASE

IMAGES = ("04887050", "05293013AC")
FSYS = ccf.FSYS
LEAD_COUNTS = 0x3C
DWELL_COUNTS = 0x109A
LOADS = {"closed": {}, "part": {"ThrottleRaw": 100, "MapRaw": 150}, "wot": {"ThrottleRaw": 230, "MapRaw": 240}}
MAPS = ("stock", "max", "min", "wrap")
TDCS = (0, 180, 360, 540, 720)


def spark_tables(pn):
    """(PartThrottleSpark, WotSpark) addresses from the source headers."""
    src = open(os.path.join(ROOT, "src", pn, "bank0.asm")).read()
    return [int(src.split("; %s ($" % n)[1][:4], 16) for n in ("PartThrottleSpark", "WotSpark")]


def edit_maps(image, pn, how):
    """Set every cell of the two spark maps: "max" $7F (63.5 degrees, the top of the signed range the
    sum uses), "min" PT $00 and WOT $80, "wrap" PT $80 (unsigned in the table, but CalcSpark
    sign-extends SparkTermBase: -64 degrees), "pt=N" PT only."""
    if how == "stock":
        return
    for a in spark_tables(pn):
        rows, cols, signed = image[a], image[a + 1], image[a + 2]
        v = {"max": 0x7F, "min": 0x80 if signed else 0x00, "wrap": None if signed else 0x80}.get(how, -1)
        if v == -1:
            v = None if signed else int(how.split("=")[1], 0)
        if v is None:
            continue
        cells = a + 3 + cols
        for i in range(rows * cols):
            image[cells + i] = v
    hdr = (image[0x202] << 8) | image[0x203]                  # checksum correction byte (tools/fixsum.py)
    image[hdr + 13] = (image[hdr + 13] + image[hdr + 3] - sum(image)) & 0xFF
    assert sum(image) & 0xFF == image[hdr + 3]


class Probe(ccf.Bench):
    def wb(self, a, v):
        if a == self.d11_addr:
            self.d11.append((self.clk, v - 256 if v >= 128 else v))
        return super().wb(a, v)


def job(args):
    pn, points, start, cycles, load, maps = args[:6]
    image_path = args[6] if len(args) > 6 else None
    prof = json.load(open(ccf.DEFAULT_PROFILE))
    if image_path:                                                      # --image: an unqualified image (e.g. a ReCore
        image = bytearray(open(image_path, "rb").read())                # prototype), labels of the part number given
    else:
        image = bytearray(open(os.path.join(ROOT, "build", pn + ".bin"), "rb").read())
        ccf.identify_image(bytes(image), pn, True)                      # exact stock image before any edit
    edit_maps(image, pn, maps)
    eq = ccf.labels(pn)
    tl = ccf.Timeline(points, FSYS)
    init, edges = ccf.edges_from_profile(prof, 1, 1, 0, tl, start, cycles, ())
    cpu = Probe(image, eq, init, edges, tl, start, dict(LOADS[load]), FSYS, 1.0, "rm")
    cpu.d11_addr, cpu.d11 = RAM_BASE + eq["SparkAdvanceD11"], []
    res = dict(pn=pn, rpm=[points[0][1], points[-1][1]], start=start, load=load, maps=maps)
    if image_path:
        res["image"] = os.path.basename(image_path)
    try:
        cpu.boot(int(0.5 * FSYS))
        cpu.run(cpu.t0 + int(tl.clk(cycles * 720)))
    except Exception as e:
        res["error"] = "%s: %s" % (type(e).__name__, e)
        return res
    settle = cpu.t0 + int(tl.clk(4 * 720))
    tick = cpu.tdiv() / FSYS
    rise, sparks, errs, dwell, cmd, pins = {}, 0, [], [], [], {}
    pred = []
    for t, pin, v, src in cpu.oc_log:
        if pin not in (3, 4):
            continue
        if v == 1:
            rise[pin] = t
            continue
        if t < settle:
            continue
        ang = cpu.angle(t) - start
        tdc = min(TDCS, key=lambda x: abs(((ang % 720) - x)))
        meas = tdc - (ang % 720)
        d = [v for tt, v in cpu.d11 if tt < t]
        if not d:
            continue
        a = d[-1]
        rpm = tl.rpm_at(cpu.angle(t) - start)
        exp = a / 2 + LEAD_COUNTS * tick * rpm * 6
        sparks += 1
        cmd.append(a)
        pins.setdefault(pin, []).append(tdc % 360)
        e = meas - exp
        (pred if points[0][1] != points[-1][1] else errs).append(e)
        if pin in rise:
            dwell.append((t - rise[pin]) / FSYS * 1e3)
    res.update(sparks=sparks, per_cycle=round(sparks / (cycles - 4), 2), cmd=[min(cmd), max(cmd)] if cmd else None,
               err_deg=[round(min(errs), 3), round(max(errs), 3)] if errs else None,
               ramp_err_deg=[round(min(pred), 3), round(max(pred), 3)] if pred else None,
               dwell_ms=[round(min(dwell), 3), round(max(dwell), 3)] if dwell else None,
               coil_tdc={str(p): sorted(set(v)) for p, v in pins.items()},
               dwell_expected_ms=round(DWELL_COUNTS * tick * 1e3, 3), lead_us=round(LEAD_COUNTS * tick * 1e6, 1),
               edges=[[pin, v, round((cpu.angle(t) - start) % 720, 2)] for t, pin, v, src in cpu.oc_log
                      if pin in (3, 4) and t >= settle])
    return res


# Isr_GPT_IC1 reaches the dwell-start store $04A06 about this many system clocks after the reference edge
# (traced with --timing rm on 04887050: high speed / 800 rpm).
CLK_TO_04A06 = (1963, 3188)


def facts(rows):
    """Figures the page text quotes, taken from the results and the sweep file."""
    const = [r for r in rows if "error" not in r and r["rpm"][0] == r["rpm"][1]]
    ramps = [r for r in rows if "error" not in r and r["rpm"][0] != r["rpm"][1] and r.get("ramp_err_deg")]
    stock = [e for r in const if r["maps"] == "stock" for e in r["err_deg"]]
    top = lambda rpm: [r for r in const if r["maps"] == "max" and r["rpm"][0] == rpm]
    cut = [d for r in top(800) for d in r["dwell_ms"]]
    late = [-e for r in top(7200) for e in r["err_deg"]]
    pulse = [d for r in top(6000) for d in r["dwell_ms"]]
    us = lambda c: int(round(c / FSYS * 1e6))
    lim = json.load(open(os.path.join(ROOT, "annotations", "spark_scheduler_limits.json")))["limits"]
    pick = [k for k in ("3000", "6000", "7200") if k in lim]
    return {"stock": (min(stock), max(stock)) if stock else (0, 0),
            "cut800": (min(cut), max(cut)) if cut else (0, 0),
            "late7200": (min(late), max(late)) if late else (0, 0),
            "pulse6000_us": int(round(min(pulse) * 1000)) if pulse else 0,
            "t04a06_high": us(CLK_TO_04A06[0]), "t04a06_low": us(CLK_TO_04A06[1]),
            "deg6000": CLK_TO_04A06[0] / FSYS * 6000 * 6, "deg7200": CLK_TO_04A06[0] / FSYS * 7200 * 6,
            "limits_en": ", ".join("%s degrees at %s rpm" % (("%.1f" % lim[k][0]).rstrip("0").rstrip("."), k) for k in pick),
            "limits_ru": ", ".join("%s градуса на %s об/мин" % (("%.1f" % lim[k][0]).rstrip("0").rstrip(".").replace(".", ","), k) for k in pick),
            "full800": ("%.1f" % lim["800"][1]).rstrip("0").rstrip(".") if "800" in lim else "-",
            "ramp_late": max((-min(r["ramp_err_deg"]) for r in ramps if r["rpm"][0] < r["rpm"][1]), default=0),
            "ramp_early": max((max(r["ramp_err_deg"]) for r in ramps if r["rpm"][0] > r["rpm"][1]), default=0),
            "ramp_dwell": (min(r["dwell_ms"][0] for r in ramps), max(r["dwell_ms"][1] for r in ramps)) if ramps else (0, 0)}


def build(rows, cycles, ramp_cycles):
    out = {}
    names = {"stock": ("stock maps", "стоковые карты"), "max": ("maps $7F", "карты $7F"),
             "min": ("maps at the bottom", "карты в минимуме"), "wrap": ("PT $80", "PT $80")}
    loads = {"closed": ("closed throttle", "дроссель закрыт"), "part": ("part throttle", "частичный дроссель"),
             "wot": ("WOT", "полный дроссель")}
    lead = next((r["lead_us"] for r in rows if "lead_us" in r), None)
    dw = next((r["dwell_expected_ms"] for r in rows if "dwell_expected_ms" in r), None)
    F = facts(rows)
    for lang in ("en", "ru"):
        en = lang == "en"
        L = 0 if en else 1
        n = (lambda x, d=1: ("%%.%df" % d) % x) if en else (lambda x, d=1: (("%%.%df" % d) % x).replace(".", ","))
        sn = lambda x: ("%+.2f" % x) if en else ("%+.2f" % x).replace(".", ",")
        T = ["# Spark events end to end in the full-firmware model (system clock %s MHz)" % n(FSYS / 1e6, 3) if en else
             "# События искры от начала до конца в модели всей прошивки (тактовая частота %s МГц)" % n(FSYS / 1e6, 3), ""]
        T += [("Generated by `tools/spark_event_check.py`: the stock image runs from Reset with its main loop, PIT and GPT "
               "interrupts (`tools/crank_cam_fixture.py`, CPU16RM timing) on the vendored crank/cam profile. Every falling "
               "edge of OC3/OC4 (the coil outputs, wasted spark: OC3 fires at the profile's TDC 0/360, OC4 at 180/540) is "
               "compared with SparkAdvanceD11, the final angle byte of SparkEventCalc last written before it (half "
               "degrees; after the AfterStartSparkMin and $7F clamps and the SparkStartRamp limit). The IC1 timer arithmetic "
               "(delay ($8A - angle) x $B6 x RefPeriodLow, plus the capture, minus $3C) fires the spark 60 GPT counts "
               "(%.1f us) before the commanded angle, so expected advance = angle / 2 + 60 counts at the current speed. "
               "Dwell: rising to falling edge; the firmware schedules $109A + 8 x SparkOcTime[n] counts (%.3f ms with "
               "SparkOcTime 0; DwellCalc is off on these images, Options0323 bit 6 clear). Edited maps are changed in the "
               "model memory only, with the checksum corrected; nothing is written out. %d engine cycles per constant "
               "speed (figures from cycle 5), %d per ramp.") % (lead, dw, cycles, ramp_cycles) if en else
              ("Сгенерировано `tools/spark_event_check.py`: стоковый образ работает от Reset с главным циклом, прерываниями "
               "PIT и GPT (`tools/crank_cam_fixture.py`, время команд по CPU16RM) на профиле коленвала/распредвала. Каждый "
               "спад OC3/OC4 (выходы катушек, парная искра: OC3 искрит у ВМТ профиля 0/360, OC4 у 180/540) сравнивается с "
               "SparkAdvanceD11 — последним до него значением итогового байта угла SparkEventCalc (полуградусы; после "
               "ограничений AfterStartSparkMin и $7F и предела SparkStartRamp). Арифметика таймера в IC1 (задержка ($8A - "
               "угол) x $B6 x RefPeriodLow, плюс захват, минус $3C) даёт искру на 60 отсчётов GPT (%.1f мкс) раньше "
               "заданного угла, поэтому ожидаемое опережение = угол / 2 + 60 отсчётов при текущих оборотах. Накопление: от "
               "фронта до спада; прошивка задаёт $109A + 8 x SparkOcTime[n] отсчётов (%.3f мс при SparkOcTime 0; DwellCalc "
               "на этих образах выключен, бит 6 Options0323 сброшен). Правленые карты меняются только в памяти модели, с "
               "исправленной контрольной суммой; ничего не записывается. %d циклов двигателя на постоянных оборотах "
               "(значения с 5-го цикла), %d на разгоне/сбросе.") % (lead, dw, cycles, ramp_cycles), ""]
        T += ["| Image | Load | Maps | rpm | Coil falling edges per cycle | Commanded, deg | Edge error, deg | Dwell, ms |" if en else
              "| Образ | Нагрузка | Карты | об/мин | Спадов на катушках за цикл | Задано, град | Ошибка фронта, град | Накопление, мс |",
              "|---|---|---|---|---|---|---|---|"]
        for r in rows:
            if r["rpm"][0] != r["rpm"][1]:
                continue
            if "error" in r:
                T.append("| %s | %s | %s | %d | ERROR %s |||" % (r["pn"], loads[r["load"]][L], names[r["maps"]][L], r["rpm"][0], r["error"]))
                continue
            T.append("| %s | %s | %s | %d | %.2f | %s | %s | %s |" % (
                r["pn"], loads[r["load"]][L], names[r["maps"]][L], r["rpm"][0], r["per_cycle"],
                "%.1f..%.1f" % (r["cmd"][0] / 2, r["cmd"][1] / 2) if r["cmd"] else "-",
                "%+.3f..%+.3f" % tuple(r["err_deg"]) if r["err_deg"] else "-",
                "%.3f..%.3f" % tuple(r["dwell_ms"]) if r["dwell_ms"] else "-"))
        T += ["", "## Speed ramps" if en else "## Разгон и сброс", "",
              ("Part throttle, stock maps, linear in crank angle from cycle 4 to the last cycle. The firmware converts the "
               "angle to time with the last reference period, so while the engine speeds up the spark comes later (more "
               "negative error) and while it slows down earlier than the expected advance at the actual speed.") if en else
              ("Частичный дроссель, стоковые карты, линейно по углу коленвала от 4-го цикла до последнего. Прошивка переводит "
               "угол во время по последнему периоду опорных, поэтому при разгоне искра приходит позже (ошибка "
               "отрицательнее), а при сбросе раньше ожидаемого опережения на фактических оборотах."), "",
              "| Image | rpm | Coil falling edges per cycle | Commanded, deg | Edge error, deg | Dwell, ms |" if en else
              "| Образ | об/мин | Спадов на катушках за цикл | Задано, град | Ошибка фронта, град | Накопление, мс |",
              "|---|---|---|---|---|---|"]
        for r in rows:
            if r["rpm"][0] == r["rpm"][1]:
                continue
            if "error" in r:
                T.append("| %s | %d-%d | ERROR %s |||" % (r["pn"], r["rpm"][0], r["rpm"][1], r["error"]))
                continue
            T.append("| %s | %d-%d | %.2f | %s | %s | %s |" % (
                r["pn"], r["rpm"][0], r["rpm"][1], r["per_cycle"],
                "%.1f..%.1f" % (r["cmd"][0] / 2, r["cmd"][1] / 2) if r["cmd"] else "-",
                "%+.3f..%+.3f" % tuple(r["ramp_err_deg"]) if r["ramp_err_deg"] else "-",
                "%.3f..%.3f" % tuple(r["dwell_ms"]) if r["dwell_ms"] else "-"))
        T += ["", "## Reading" if en else "## Как читать", "",
              ("- Stock maps, every load and speed: the edge follows the commanded byte within %s..%s degrees; "
               "the angle-to-timer arithmetic, the scheduling reference and the $3C lead are as decoded. Four falling "
               "edges per 720 degrees, dwell %.3f ms.\n"
               "- Maps at $7F end at the $7F clamp (63.5 degrees); maps at the bottom and PT $80 end at "
               "AfterStartSparkMin (9 degrees here).\n"
               "- PartThrottleSpark is an unsigned table, but CalcSpark sign-extends SparkTermBase (LDAB, SXT) before the "
               "sum: a cell of $80 or more is a negative angle and the result ends at the lower clamp (rows \"PT $80\"; WOT "
               "is a signed table and unaffected). Usable PT cells are $00-$7F (0-63.5 degrees); between a cell below $80 "
               "and one above it the stock result jumps from the top to the bottom.\n"
               "- Traced (04887050 $049E8-$04A5C, the same code on 05293013AC): Isr_GPT_IC1 builds each event at the "
               "reference 69 degrees before TDC ($8A half degrees). At $04A06 it writes the dwell start into TOC3/TOC4; "
               "if that time is past or less than $7F counts ahead it forces the output on (CFORC at $04A34), then loads "
               "the spark time, and if that is past too it forces the spark at once (CFORC at $04A5C). The handler "
               "reaches $04A06 about %d us after the edge at high speed (about %d us at 800 rpm). Nothing in this path "
               "checks whether the event has already fired.\n"
               "- High advance at low speed cuts the dwell: at 800 rpm and 59.5-63.5 degrees the dwell start would be "
               "about 79 degrees before TDC, before the reference, so it is forced on at the IC1 service ($04A34) and "
               "lasts %s-%s ms instead of %.3f ms; the spark comes on time from the compare.\n"
               "- At 6000 rpm and 63.5 degrees the event was armed from the previous reference (dwell started on the "
               "compare, then Isr_GPT_OC3/OC4 armed the spark) and fires on time; the IC1 service of the scheduling "
               "reference (%s degrees after the edge) builds the same event again with both times past: forced on at "
               "$04A34 and off at $04A5C, a second pulse of about %d us.\n"
               "- At 7200 rpm and 63.5 degrees the dwell was forced on (CFORC at $04AFC); a forced compare sets no flag, "
               "so no OC interrupt arms the spark, and only the IC1 of the scheduling reference fires it, about %s "
               "degrees after the edge, by force at $04A5C: %s-%s degrees late.\n"
               "- Stock limit: the commanded spark comes on time only while advance + the 60-count lead + the IC1 "
               "service time stays below the 69-degree reference. Largest advance tested on time and once (--sweep, "
               "annotations/spark_scheduler_limits.json): %s; a full dwell at 800 rpm up to %s degrees. The $7F clamp "
               "(63.5 degrees) is above these at high speed. Spark V2 replaces this scheduling (ReCore TODO).\n"
               "- Speed ramps: the angle is converted with the last reference period, so the spark comes up to %s "
               "degrees late while accelerating and up to %s degrees early while slowing down; the dwell varies "
               "%s-%s ms.\n"
               "- For the bench: measure the coil edge against the crank signal and compare with angle / 2 + the 60-count "
               "lead at that speed. Dwell: %.3f ms wherever SparkOcTime stays 0 (it did at every constant speed in the model; "
               "Isr_GPT_OC3/OC4 add it and SparkOcTimeRamp takes 4 off per call when the speed is steady); the battery "
               "voltage does not enter on these calibrations (DwellCalc off).") % (
                  sn(F["stock"][0]), sn(F["stock"][1]), dw, F["t04a06_high"], F["t04a06_low"], n(F["cut800"][0], 2),
                  n(F["cut800"][1], 2), dw, n(F["deg6000"]), F["pulse6000_us"], n(F["deg7200"]), n(F["late7200"][0]),
                  n(F["late7200"][1]), F["limits_en"], F["full800"], n(F["ramp_late"]), n(F["ramp_early"]),
                  n(F["ramp_dwell"][0]), n(F["ramp_dwell"][1]), dw) if en else
              ("- Стоковые карты, любая нагрузка и обороты: фронт следует за заданным байтом в пределах %s..%s "
               "градуса; арифметика угол-таймер, опорный для планирования и опережение $3C такие, как разобраны. Четыре "
               "спада на 720 градусов, накопление %.3f мс.\n"
               "- Карты $7F упираются в ограничение $7F (63,5 градуса); карты в минимуме и PT $80 — в AfterStartSparkMin "
               "(здесь 9 градусов).\n"
               "- PartThrottleSpark — беззнаковая таблица, но CalcSpark расширяет знак SparkTermBase (LDAB, SXT) перед "
               "суммой: ячейка $80 и выше — отрицательный угол, и результат упирается в нижнее ограничение (строки "
               "«PT $80»; WOT — знаковая таблица, её это не касается). Рабочие ячейки PT — $00-$7F (0-63,5 градуса); между "
               "ячейкой ниже $80 и ячейкой выше стоковый результат прыгает сверху вниз.\n"
               "- Прослежено (04887050 $049E8-$04A5C, тот же код на 05293013AC): Isr_GPT_IC1 строит каждое событие на "
               "опорном за 69 градусов до ВМТ ($8A полуградусов). На $04A06 он пишет начало накопления в TOC3/TOC4; если "
               "это время прошло или до него меньше $7F отсчётов, он включает выход принудительно (CFORC на $04A34), "
               "затем ставит время искры, и если прошло и оно, сразу даёт искру принудительно (CFORC на $04A5C). "
               "Обработчик доходит до $04A06 примерно через %d мкс после фронта на высоких оборотах (около %d мкс на "
               "800 об/мин). Ничто на этом пути не проверяет, не прошло ли событие уже.\n"
               "- Большое опережение на малых оборотах укорачивает накопление: при 800 об/мин и 59,5-63,5 градуса начало "
               "накопления пришлось бы на 79 градусов до ВМТ, раньше опорного, поэтому оно включается принудительно в "
               "обслуживании IC1 ($04A34) и длится %s-%s мс вместо %.3f мс; искра приходит вовремя по сравнению.\n"
               "- При 6000 об/мин и 63,5 градуса событие было взведено с предыдущего опорного (накопление по сравнению, "
               "затем Isr_GPT_OC3/OC4 взвёл искру) и срабатывает вовремя; обслуживание IC1 своего опорного (%s градуса "
               "после фронта) строит то же событие заново с обоими временами в прошлом: принудительно включает на $04A34 "
               "и выключает на $04A5C, второй импульс около %d мкс.\n"
               "- При 7200 об/мин и 63,5 градуса накопление включено принудительно (CFORC на $04AFC); принудительное "
               "сравнение флаг не ставит, прерывания OC нет и искру никто не взводит, её даёт только IC1 своего опорного, "
               "примерно через %s градуса после фронта, принудительно на $04A5C: запаздывание %s-%s градуса.\n"
               "- Предел стока: заданная искра приходит вовремя, только пока опережение + 60 отсчётов + время обслуживания "
               "IC1 не выходят за опорный 69 градусов. Наибольшее опережение, проверенное вовремя и один раз (--sweep, "
               "annotations/spark_scheduler_limits.json): %s; полное накопление на 800 об/мин — до %s градусов. "
               "Ограничение $7F (63,5 градуса) на высоких оборотах выше этого. Spark V2 заменяет это планирование (TODO ReCore).\n"
               "- Разгон и сброс: угол переводится во время по последнему периоду опорных, поэтому при разгоне искра "
               "запаздывает до %s градуса, при сбросе опережает до %s градуса; накопление %s-%s мс.\n"
               "- Для стенда: мерить фронт катушки относительно сигнала коленвала и сравнивать с угол / 2 + опережение 60 "
               "отсчётов на этих оборотах. Накопление: %.3f мс, пока SparkOcTime равен 0 (в модели — на всех постоянных "
               "оборотах; Isr_GPT_OC3/OC4 его добавляют, SparkOcTimeRamp снимает по 4 за вызов при ровных оборотах); "
               "напряжение бортсети на этих калибровках не участвует (DwellCalc выключен).") % (
                  sn(F["stock"][0]), sn(F["stock"][1]), dw, F["t04a06_high"], F["t04a06_low"], n(F["cut800"][0], 2),
                  n(F["cut800"][1], 2), dw, n(F["deg6000"]), F["pulse6000_us"], n(F["deg7200"]), n(F["late7200"][0]),
                  n(F["late7200"][1]), F["limits_ru"], F["full800"], n(F["ramp_late"]), n(F["ramp_early"]),
                  n(F["ramp_dwell"][0]), n(F["ramp_dwell"][1]), dw), "",
              "```sh", "python3 tools/spark_event_check.py --cycles %d --ramp-cycles %d" % (cycles, ramp_cycles), "```", ""]
        out[lang] = "\n".join(T)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--images", default=",".join(IMAGES))
    ap.add_argument("--rpm", default="800,3000,6000,7200")
    ap.add_argument("--ramps", default="1500-6000,6000-1500,800-7200")
    ap.add_argument("--cycles", type=int, default=8)
    ap.add_argument("--ramp-cycles", type=int, default=24)
    ap.add_argument("--json")
    ap.add_argument("--from-json", help="write the docs from an earlier --json file instead of running")
    ap.add_argument("--sweep", action="store_true",
                    help="scheduler limits: part throttle with PartThrottleSpark set to one value, 800-7200 rpm; "
                         "writes annotations/spark_scheduler_limits.json for tools/calcheck.py")
    ap.add_argument("--image", help="run this image instead of build/<pn>.bin (unqualified: no identity check, no docs); "
                                     "needs --images with one part number for the labels")
    ap.add_argument("--no-docs", action="store_true", help="do not write docs/en|ru/spark-events.md (a partial selection)")
    ap.add_argument("--loads", default=",".join(LOADS))
    ap.add_argument("--maps", default=",".join(MAPS), help="map cases: stock, max, min, wrap, pt=N")
    ap.add_argument("-j", type=int, default=os.cpu_count())
    a = ap.parse_args()
    if a.from_json:
        rows = json.load(open(a.from_json))
        write_docs(rows, a)
        return
    if a.sweep:
        sweep(a)
        return
    jobs = []
    img = (os.path.abspath(a.image),) if a.image else ()
    for pn in a.images.split(","):
        for load in a.loads.split(","):
            for maps in a.maps.split(",") if load != "closed" else ("stock",):   # closed throttle: idle spark, maps unused
                for r in a.rpm.split(",") if a.rpm else ():
                    r = int(r)
                    jobs.append((pn, [(0, r), (a.cycles * 720, r)], 0, a.cycles, load, maps) + img)
        for rr in a.ramps.split(",") if a.ramps else ():
            r0, r1 = map(int, rr.split("-"))
            jobs.append((pn, [(0, r0), (4 * 720, r0), (a.ramp_cycles * 720, r1)], 0, a.ramp_cycles, "part", "stock") + img)
    with Pool(a.j) as p:
        rows = p.map(job, jobs)
    if a.json:
        json.dump(rows, open(a.json, "w"), indent=1)
    if not a.image and not a.no_docs:
        write_docs(rows, a)


SWEEP_RPM = (800, 1200, 1600, 2000, 2500, 3000, 4500, 6000, 7200)
SWEEP_DEG = (40, 48, 52, 56, 60, 63)


def sweep(a):
    """Largest commanded advance per speed with the spark on time and once (4 falling edges per cycle, edge
    error within 0.2 degree) and with the full dwell (at least 4.0 ms), for tools/calcheck.py."""
    jobs = [("04887050", [(0, r), (a.cycles * 720, r)], 0, a.cycles, "part", "pt=%d" % (2 * d))
            for r in SWEEP_RPM for d in SWEEP_DEG]
    with Pool(a.j) as p:
        rows = p.map(job, jobs)
    if a.json:
        json.dump(rows, open(a.json, "w"), indent=1)
    lim = {}
    for r in SWEEP_RPM:
        rs = [x for x in rows if x["rpm"][0] == r and "error" not in x and x["cmd"]]
        on = [x["cmd"][1] / 2 for x in rs if x["per_cycle"] == 4 and max(abs(e) for e in x["err_deg"]) <= 0.2]
        dw = [x["cmd"][1] / 2 for x in rs if x["per_cycle"] == 4 and max(abs(e) for e in x["err_deg"]) <= 0.2
              and x["dwell_ms"][0] >= 4.0]
        lim[str(r)] = [max(on) if on else 0, max(dw) if dw else 0]
        print("%5d rpm: on time and once up to %.1f deg, full dwell up to %.1f deg (largest tested that passed)" % (
            r, lim[str(r)][0], lim[str(r)][1]))
    out = {"_comment": "Stock spark scheduler limits from tools/spark_event_check.py --sweep (04887050, part throttle, "
                       "PartThrottleSpark set to %s degrees, %d cycles; the same Isr_GPT_IC1 event code on 05293013AC): "
                       "rpm -> [largest commanded advance (SparkAdvanceD11 / 2) tested with the spark on time and once, "
                       "largest tested with the full dwell]. The true limit lies between that and the next tested value; "
                       "tools/calcheck.py uses the lower of the two neighbouring speeds. docs/en/spark-events.md"
                       % ("/".join(map(str, SWEEP_DEG)), a.cycles),
           "images": ["04887050", "04887051", "05293013AC", "05293014AC"], "limits": lim}
    p = os.path.join(ROOT, "annotations", "spark_scheduler_limits.json")
    json.dump(out, open(p, "w"), indent=1)
    open(p, "a").write("\n")
    print("wrote", p)


def write_docs(rows, a):
    for lang, text in build(rows, a.cycles, a.ramp_cycles).items():
        open(os.path.join(ROOT, "docs", lang, "spark-events.md"), "w").write(text)
    print("wrote docs/en/spark-events.md and docs/ru/spark-events.md: %d runs, %d errors" % (len(rows), sum("error" in r for r in rows)))


if __name__ == "__main__":
    main()

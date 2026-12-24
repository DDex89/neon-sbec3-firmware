#!/usr/bin/env python3
"""Interrupt timing and stack of the stock code in the full-firmware model (ReCore gates a-c input).

Runs tools/crank_cam_fixture.py with Reset and the stock main loop (--main), the CPU16RM instruction
timing with the SBEC3 wait states (--timing rm, tools/cpu16_timing.py) and the vendored crank/cam
profile, at fixed speeds, and reports per image and speed:

- the IC1 (crank reference) period of the profile: 16 references per 720 degrees;
- the longest Isr_GPT_IC1 and PIT invocations (model time, entry to RTI, nested time included);
- the longest window with IP >= 3 (GPT, PIT and SCI are all level 3) per context: an interrupt
  handler, or the foreground address where the mask was raised, marked "stopped" when CalcEngineRpm's
  engine-stopped test (RefPeriod >= $7F00) holds;
- the longest delay from an IC1 edge to the start of its handler, and IC1 edges that came while the
  previous one was still pending (overrun);
- the lowest SP, the deepest interrupt nesting and how often a handler ran below IP 3.

The model has no knock, SCI or QSPI traffic, fixed analog inputs and one crank/cam pattern; its
peripherals are only what crank_cam_fixture.py models. Figures are model observations for these
inputs, not bounds. Writes docs/en/irq-timing.md and docs/ru/irq-timing.md.

    python3 tools/irq_timing_survey.py [--rpm 800,3000,6000] [--cycles 24] [-j 2] [--json out.json]
    python3 tools/irq_timing_survey.py --from-json out.json      # docs only
"""
import argparse
import json
import os
import sys
from multiprocessing import Pool

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import crank_cam_fixture as ccf

IMAGES = ("04887050", "05293013AC")
FSYS = ccf.FSYS


class SurveyBench(ccf.Bench):
    """Bench that records, for every accepted Isr_GPT_IC1, the profile angle of the edge it serves."""

    def apply_edge(self, t, pin, nl, ang):
        pending = self.ic1_set_t
        super().apply_edge(t, pin, nl, ang)
        if self.ic1_set_t is not None and self.ic1_set_t != pending:
            self.ic1_edge_ang = ang

    def enter_accepted_irq(self, handler, lev):
        super().enter_accepted_irq(handler, lev)
        if self.isr_stack[-1][0] == 0x41:
            self.ic1_refs.append(getattr(self, "ic1_edge_ang", None))


def job(args):
    """One model run; the summary of crank_cam_fixture.one_run plus the Isr_GPT_IC1 time per reference
    (by the profile angle of the reference edge, modulo 180 degrees: the four references of a group)
    after the first four cycles (sync settled), and the masked windows of the first four cycles."""
    pn, rpm, start, cycles, timing = args
    prof = json.load(open(ccf.DEFAULT_PROFILE))
    image = open(os.path.join(ROOT, "build", pn + ".bin"), "rb").read()
    ccf.identify_image(image, pn, True)                                 # exact stock image (roms/README.md)
    eq = ccf.labels(pn)
    tl = ccf.Timeline([(0, rpm), (cycles * 720, rpm)], FSYS)
    init, edges = ccf.edges_from_profile(prof, 1, 1, 0, tl, start, cycles, ())
    cpu = SurveyBench(image, eq, init, edges, tl, start, {}, FSYS, 1.0, timing)
    cpu.ic1_refs = []
    res = dict(pn=pn, rpm=rpm, start=start)
    try:
        cpu.boot(int(0.5 * FSYS))
        cpu.ic1_refs = []
        settle = cpu.t0 + int(tl.clk(4 * 720))
        cpu.run(settle)
        early_overruns, early_mask = cpu.ic1_overruns, dict(cpu.mask_max)
        if cpu.mask_since is not None:                                   # a window still open at the settle point
            k = cpu.mask_ctx
            early_mask[k] = max(early_mask.get(k, 0), cpu.clk - cpu.mask_since)
        cpu.ic1_overruns, cpu.ic1_lat_max, cpu.mask_max = 0, 0, {}      # from here on: sync settled
        n0 = len(cpu.isr_log)
        e0 = sum(1 for v, d, n in cpu.isr_log if v == 0x41)              # IC1 entries line up with completed IC1
        cpu.run(cpu.t0 + int(tl.clk(cycles * 720)))
    except Exception as e:                                               # a model halt is a result, not a crash
        res["error"] = "%s: %s" % (type(e).__name__, e)
        return res
    ent = cpu.ic1_refs[e0:]
    dur = [d for v, d, n in cpu.isr_log[n0:] if v == 0x41]
    per_ref = {}
    for ang, d in zip(ent, dur):
        k = int(round(ang)) % 180
        per_ref[k] = max(per_ref.get(k, 0), d)
    res.update(early_overruns=early_overruns, early_mask_us={k: v / FSYS * 1e6 for k, v in early_mask.items()}, ic1_overruns=cpu.ic1_overruns,
               ic1_latency_max_us=cpu.ic1_lat_max / FSYS * 1e6, min_sp="$F%04X" % cpu.min_sp, nest_max=cpu.nest_max,
               nested={"$%02X in $%02X" % (b, a): n for (a, b), n in cpu.nested.items()},
               isr_unmasked={"$%02X" % v: n for v, n in cpu.isr_unmasked.items()},
               mask_max_us={k: v / FSYS * 1e6 for k, v in cpu.mask_max.items()},
               isr_max_us={"$%02X" % v: max(d for vv, d, n in cpu.isr_log[n0:] if vv == v) / FSYS * 1e6
                           for v in {x[0] for x in cpu.isr_log[n0:]}},
               per_ref_us={k: v / FSYS * 1e6 for k, v in sorted(per_ref.items())})
    return res


ENTRY_US = 22 / FSYS * 1e6


def chain(per_ref, rpm, block):
    """IC1 service chain over one group of references. per_ref: handler max (us) by the reference angle
    modulo 180. A reference that comes while the CPU is outside IC1 may first wait for the longest other
    level-3 window (block: the PIT handler or a running-engine foreground window); one that comes while
    the previous IC1 still runs is taken right after it (GPT before PIT at the same level). Returns per
    reference: (angle, gap to the next in degrees, edge time, start, finish, margin = next edge - start:
    the time left before the next edge would overwrite the capture of a reference not yet taken)."""
    angs = sorted(per_ref)
    us = lambda deg: deg / (rpm * 6) * 1e6
    out, e, fin = [], 0.0, None
    for i, a in enumerate(angs):
        gap = (angs[(i + 1) % len(angs)] - a) % 180 or 180
        if fin is not None and fin > e:
            st = fin + ENTRY_US
        else:
            st = e + block + ENTRY_US
        fin = st + per_ref[a]
        out.append((a, gap, e, st, fin, e + us(gap) - st))
        e += us(gap)
    return out


def refs_of(rs):
    """Longest handler per reference angle (mod 180) over the runs rs."""
    out = {}
    for r in rs:
        for k, v in r["per_ref_us"].items():
            out[int(k)] = max(out.get(int(k), 0), v)
    return out


def blocker(rows, pn):
    """Longest other level-3 window of an image over all speeds: the PIT handler or a running-engine
    foreground window (sync settled)."""
    rs = [r for r in rows if r["pn"] == pn and "error" not in r]
    return max([r["isr_max_us"].get("$38", 0) for r in rs] +
               [v for r in rs for k, v in r["mask_max_us"].items() if k.startswith("fg") and "stopped" not in k])


def build(rows, rpms, cycles):
    out = {}
    for lang in ("en", "ru"):
        en = lang == "en"
        T = ["# Interrupt timing and stack in the full-firmware model (system clock 16.000 MHz)" if en else
             "# Время прерываний и стек в модели всей прошивки (тактовая частота 16,000 МГц)", ""]
        T += [("Generated by `tools/irq_timing_survey.py`: the stock image runs from Reset with its main loop, PIT and GPT "
               "interrupts in `tools/crank_cam_fixture.py`, with CPU16RM instruction timing and the SBEC3 wait states "
               "(`tools/cpu16_timing.py`: Table 6-36 cycles, one wait state on the flash and on CS2, interrupt entry 22 "
               "clocks, system clock 16.000 MHz), the vendored crank/cam profile (16 references per 720 degrees) at fixed "
               "speeds, %d engine cycles, two start angles per speed. Model observations for these inputs: no knock, SCI or "
               "QSPI traffic, fixed analog inputs; not bounds.") % cycles if en else
              ("Сгенерировано `tools/irq_timing_survey.py`: стоковый образ работает от Reset с главным циклом, прерываниями "
               "PIT и GPT в `tools/crank_cam_fixture.py`, со временем команд по CPU16RM и тактами ожидания SBEC3 "
               "(`tools/cpu16_timing.py`: циклы таблицы 6-36, один такт ожидания на флеш и на CS2, вход в прерывание 22 "
               "такта, системная частота 16,000 МГц), на профиле коленвала/распредвала (16 опорных импульсов на 720 "
               "градусов) при постоянных оборотах, %d циклов двигателя, два угла старта на обороты. Наблюдения модели при "
               "этих входах: без детонации, SCI и QSPI, с постоянными аналоговыми входами; это не границы.") % cycles, ""]
        hdr = ("| Image | rpm | IC1 period, us | Isr_GPT_IC1 max, us | PIT max, us | IC1 delay max, us | IC1 overruns | "
               "Lowest SP | Nesting | Handler below IP 3 |") if en else \
              ("| Образ | об/мин | Период IC1, мкс | Isr_GPT_IC1 макс., мкс | PIT макс., мкс | Задержка IC1 макс., мкс | "
               "Пропуски IC1 | Мин. SP | Вложенность | Обработчик ниже IP 3 |")
        T += [("IC1 period is the mean (16 references per 720 degrees); the references come in groups 20 degrees apart, see the "
               "budget below. Figures from cycle 5 on (sync settled); IC1 overruns in the first four cycles (sync "
               "acquisition) are given in brackets.") if en else
              ("Период IC1 — средний (16 опорных на 720 градусов); опорные идут группами через 20 градусов, см. бюджет ниже. "
               "Значения с 5-го цикла (синхронизация установилась); пропуски IC1 в первые четыре цикла (захват "
               "синхронизации) — в скобках."), ""]
        hdr = hdr.replace(" Lowest SP |", " Capture margin min, us | Lowest SP |") if en else \
            hdr.replace(" Мин. SP |", " Мин. запас захвата, мкс | Мин. SP |")
        T += [hdr, "|---|---|---|---|---|---|---|---|---|---|---|"]
        for pn in IMAGES:
            for rpm in rpms:
                rs = [r for r in rows if r["pn"] == pn and r["rpm"] == rpm]
                bad = [r for r in rs if "error" in r]
                if bad:
                    T.append("| %s | %d | ERROR %s |||||||" % (pn, rpm, bad[0]["error"]))
                    continue
                per = 720 / 16 / (rpm * 6) * 1e6
                isr = lambda v: max(r["isr_max_us"].get(v, 0) for r in rs)
                margin = min(c[5] for c in chain(refs_of(rs), rpm, blocker(rows, pn)))
                T.append("| %s | %d | %.0f | %.1f | %.1f | %.1f | %d (%d) | %.0f | %s | %d | %s |" % (
                    pn, rpm, per, isr("$41"), isr("$38"), max(r["ic1_latency_max_us"] for r in rs),
                    sum(r["ic1_overruns"] for r in rs), sum(r["early_overruns"] for r in rs), margin, min(r["min_sp"] for r in rs),
                    max(r["nest_max"] for r in rs), ", ".join(sorted({k for r in rs for k in r["isr_unmasked"]})) or "-"))
        T += ["", "## IC1 service chain per group of references" if en else "## Цепочка обслуживания IC1 по группе опорных", "",
              (("The 16 references come in four groups of four, 20 degrees apart, with 120 degrees to the next group. A "
               "reference that comes while the CPU is outside IC1 may first wait for the longest other level-3 window "
               "(the PIT handler or a running-engine foreground window: %s); one that comes while the previous "
               "Isr_GPT_IC1 still runs is taken right after it (the GPT is taken before the PIT at the same level). Start = "
               "edge plus that wait plus one interrupt entry (22 clocks); finish = start plus the longest handler time "
               "observed for that reference. Margin = next edge minus start: the time left before the next edge would "
               "overwrite the capture of a reference not yet taken (TIC1 holds one value). A handler may run past the "
               "next edge (that edge then waits): only a negative margin loses a capture. Times in us from the first "
               "edge of the group.") if en else
              ("16 опорных идут четырьмя группами по четыре через 20 градусов, до следующей группы 120 градусов. Опорный, "
               "пришедший вне IC1, может сначала ждать самое длинное другое окно уровня 3 (обработчик PIT или окно фона "
               "на работающем двигателе: %s); пришедший во время предыдущего Isr_GPT_IC1 берётся сразу после него (на "
               "одном уровне GPT берётся раньше PIT). Начало = фронт плюс это ожидание плюс один вход в прерывание (22 "
               "такта); конец = начало плюс наибольшее наблюдённое время обработчика этого опорного. Запас = следующий "
               "фронт минус начало: время до того, как следующий фронт перезапишет захват ещё не взятого опорного (TIC1 "
               "хранит одно значение). Обработчик может идти дольше следующего фронта (тот фронт ждёт): захват теряется "
               "только при отрицательном запасе. Время в мкс от первого фронта группы.")) %
              ", ".join("%s %.1f us" % (pn, blocker(rows, pn)) if en else "%s %.1f мкс" % (pn, blocker(rows, pn)) for pn in IMAGES), ""]
        T += ["| Image | rpm | Reference (mod 180), deg | Next after, deg | Edge | Handler max | Start | Finish | Margin |" if en else
              "| Образ | об/мин | Опорный (mod 180), град | Следующий через, град | Фронт | Обработчик макс. | Начало | Конец | Запас |",
              "|---|---|---|---|---|---|---|---|---|"]
        for rpm in sorted({min(rpms), 6000 if 6000 in rpms else rpms[len(rpms) // 2], max(rpms)}):
            for pn in IMAGES:
                rs = [r for r in rows if r["pn"] == pn and r["rpm"] == rpm and "error" not in r]
                if not rs:
                    continue
                pr = refs_of(rs)
                for a, gap, e, st, fin, m in chain(pr, rpm, blocker(rows, pn)):
                    T.append("| %s | %d | %d | %d | %.0f | %.1f | %.0f | %.0f | %.0f |" % (pn, rpm, a, gap, e, pr[a], st, fin, m))
        T += ["", "## Masked windows during sync acquisition" if en else "## Окна с маской при захвате синхронизации", "",
              ("The first four engine cycles (from the first crank edge after Reset to settled sync), longest window per "
               "context over all runs of an image. These are not in the figures above.") if en else
              ("Первые четыре цикла двигателя (от первого фронта коленвала после Reset до установившейся синхронизации), "
               "самое длинное окно по каждому месту за все прогоны образа. В цифры выше они не входят."), "",
              "| Image | Context | Longest, us | at rpm |" if en else "| Образ | Где | Макс., мкс | при об/мин |",
              "|---|---|---|---|"]
        for pn in IMAGES:
            best = {}
            for r in rows:
                if r["pn"] != pn or "error" in r:
                    continue
                for k, v in r.get("early_mask_us", {}).items():
                    if v > best.get(k, (0, 0))[0]:
                        best[k] = (v, r["rpm"])
            for k, (v, rpm) in sorted(best.items(), key=lambda x: -x[1][0])[:5]:
                k2 = k if en else k.replace("stopped", "двигатель стоит")
                T.append("| %s | %s | %.1f | %d |" % (pn, k2, v, rpm))
        T += ["", "## Longest windows with IP >= 3" if en else "## Самые длинные окна с IP >= 3", ""]
        T += ["| Image | Context | Longest, us | at rpm |" if en else "| Образ | Где | Макс., мкс | при об/мин |",
              "|---|---|---|---|"]
        for pn in IMAGES:
            best = {}
            for r in rows:
                if r["pn"] != pn or "error" in r:
                    continue
                for k, v in r["mask_max_us"].items():
                    if v > best.get(k, (0, 0))[0]:
                        best[k] = (v, r["rpm"])
            for k, (v, rpm) in sorted(best.items(), key=lambda x: -x[1][0])[:8]:
                k2 = k if en else k.replace("stopped", "двигатель стоит")
                T.append("| %s | %s | %.1f | %d |" % (pn, k2, v, rpm))
        T += ["", ("Reading: every IC1 edge is serviced after at most the longest window that was open when it came, so the "
                   "IC1 delay stays below the longest running-engine window plus one interrupt entry. A window marked "
                   "\"stopped\" belongs to CalcEngineRpm's engine-stopped path, which skips its ANDP and leaves the mask "
                   "at 7 until the main loop lowers it; it only occurs while RefPeriod is at its stopped value (cranking "
                   "start, stall; see the sync acquisition table above). Isr_GPT_IC1 has to end before the next reference edge, or the next one waits (an "
                   "overrun when two edges pile up).") if en else
              ("Как читать: каждый фронт IC1 обслуживается не позже, чем закончится самое длинное окно, открытое в момент "
               "его прихода, поэтому задержка IC1 не больше самого длинного окна на работающем двигателе плюс один вход в "
               "прерывание. Окно с пометкой «двигатель стоит» — путь CalcEngineRpm для остановленного двигателя: он "
               "пропускает ANDP и оставляет маску 7, пока её не опустит главный цикл; бывает только при значении RefPeriod "
               "для остановленного двигателя (начало прокрутки, заглохание; таблица захвата синхронизации выше). Isr_GPT_IC1 должен закончиться до "
               "следующего опорного фронта, иначе следующий ждёт (пропуск, если два фронта накладываются)."), ""]
        T += ["```sh", "python3 tools/irq_timing_survey.py --rpm %s --cycles %d" % (",".join(map(str, rpms)), cycles), "```", ""]
        out[lang] = "\n".join(T)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--rpm", default="800,2000,3500,5000,6000,6800,7200")
    ap.add_argument("--starts", default="0,250")
    ap.add_argument("--cycles", type=int, default=24)
    ap.add_argument("-j", type=int, default=os.cpu_count() or 2)
    ap.add_argument("--json")
    ap.add_argument("--from-json", help="write the docs from an earlier --json file instead of running")
    a = ap.parse_args()
    rpms = [int(x) for x in a.rpm.split(",")]
    if a.from_json:
        res = json.load(open(a.from_json))
        rpms = sorted({r["rpm"] for r in res})
    else:
        jobs = [(pn, rpm, int(st), a.cycles, "rm") for pn in IMAGES for rpm in rpms for st in a.starts.split(",")]
        with Pool(a.j) as p:
            res = p.map(job, jobs)
    if a.json:
        json.dump(res, open(a.json, "w"), indent=1)
    for lang, txt in build(res, rpms, a.cycles).items():
        open(os.path.join(ROOT, "docs", lang, "irq-timing.md"), "w", encoding="utf-8").write(txt)
    print("wrote docs/en/irq-timing.md and docs/ru/irq-timing.md: %d runs, %d errors" %
          (len(res), sum(1 for r in res if "error" in r)))


if __name__ == "__main__":
    main()

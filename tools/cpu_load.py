#!/usr/bin/env python3
"""Processor share of an SBEC3 image at steady engine speed.

Runs the image in the full-firmware model of tools/crank_cam_fixture.py (Reset, main loop, PIT,
GPT, CPU16RM timing, 16.000 MHz, the vendored crank/cam profile, constant sensors, no knock and no
serial traffic) and splits the clock into three parts:

  irq   an interrupt service routine is running (nested ones included);
  main  the main loop is working;
  wait  the main loop waits for its next pass: the loop at the end of the pass
        (LDAA LoopTickCounter / CMPA #$0E / BCS back; in the 256 KiB code with a JSR
        MeasureLoopTime inside, which counts as waiting), found by its instructions.

It also reports the main loop pass (from one exit of the wait loop to the next): mean and longest.
The first 6 engine cycles after the boot are not counted.

The image can be any build of a supported part number, a stock image or a modified one (the labels
of --pn are used for LoopTickCounter, and the wait loop is searched in the image itself).

usage:
  python3 tools/cpu_load.py --pn 04887050 --rpm 800 3000 6000 7000
  python3 tools/cpu_load.py --pn 05269854 --image my.bin --rpm 6000 6800 --json out.json
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import crank_cam_fixture as ccf  # noqa: E402

FSYS = ccf.FSYS


def wait_loops(image):
    """(start, end) of every 'CMPA #$0E / BCS back' loop of at most 16 bytes."""
    hits = []
    for a in range(0, len(image) - 16, 2):
        ins = ccf.decode(image, a)
        if ins is None or ins.mn != "CMPA" or dict(ins.vals).get("ii") != 0x0E:
            continue
        nxt = ccf.decode(image, a + ins.size)
        if nxt is None or nxt.mn != "BCS":
            continue
        t = nxt.target()
        if a - 16 <= t < a:
            hits.append((t, a + ins.size + nxt.size))
    return hits


class LoadBench(ccf.Bench):
    """Bench that adds every clock it spends to irq, main or wait."""

    def advance(self, n):
        pc = (self.pk << 16) | self.pc
        if self.isr_stack:
            self.acc["irq"] += n
        else:
            if pc == self.w0:
                self.in_wait = True
            elif pc == self.w1 and self.in_wait:
                self.in_wait = False
                self.pass_ends.append(self.clk)
            self.acc["wait" if self.in_wait else "main"] += n
        return super().advance(n)


def run(image, pn, rpm, cycles, settle=6):
    eq = ccf.labels(pn)
    hits = wait_loops(image)
    if len(hits) != 1:
        raise SystemExit("%s: %d wait loops found, expected 1: %s" % (pn, len(hits), hits))
    w0, w1 = hits[0]
    prof = json.load(open(ccf.DEFAULT_PROFILE))
    total = settle + cycles
    tl = ccf.Timeline([(0, rpm), (total * 720, rpm)], FSYS)
    init, edges = ccf.edges_from_profile(prof, 1, 1, 0, tl, 0, total, ())
    cpu = LoadBench(image, eq, init, edges, tl, 0, {}, FSYS, 1.0, "rm")
    cpu.w0, cpu.w1, cpu.in_wait, cpu.pass_ends = w0, w1, False, []
    cpu.acc = dict(irq=0, main=0, wait=0)
    cpu.boot(int(0.5 * FSYS))
    cpu.run(cpu.t0 + int(tl.clk(settle * 720)))
    cpu.acc = dict(irq=0, main=0, wait=0)
    cpu.pass_ends = []
    cpu.run(cpu.t0 + int(tl.clk(total * 720)))
    tot = sum(cpu.acc.values())
    ends = cpu.pass_ends
    d = [(b - a) / FSYS * 1e3 for a, b in zip(ends, ends[1:])]
    pct = {k: round(100.0 * v / tot, 1) for k, v in cpu.acc.items()}
    return dict(pn=pn, rpm=rpm, cycles=cycles, wait_loop="$%05X-$%05X" % (w0, w1),
                irq_pct=pct["irq"], main_pct=pct["main"], wait_pct=pct["wait"],
                passes=len(d), pass_mean_ms=round(sum(d) / len(d), 2) if d else None,
                pass_max_ms=round(max(d), 2) if d else None)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--pn", required=True, help="part number whose labels are used")
    ap.add_argument("--image", help="image file (default build/<pn>.bin)")
    ap.add_argument("--rpm", type=int, nargs="+", default=[800, 3000, 6000, 7000])
    ap.add_argument("--cycles", type=int, default=40, help="engine cycles counted per speed")
    ap.add_argument("--json", help="write the rows to this file")
    a = ap.parse_args()
    path = a.image or os.path.join(ROOT, "build", a.pn + ".bin")
    image = open(path, "rb").read()
    rows = []
    print("%-12s %5s  %6s %6s %6s   %s" % ("pn", "rpm", "irq %", "main %", "wait %", "pass mean / max ms"))
    for r in a.rpm:
        row = run(image, a.pn, r, a.cycles)
        row["image"] = os.path.basename(path)
        rows.append(row)
        print("%-12s %5d  %6.1f %6.1f %6.1f   %s / %s" % (a.pn, r, row["irq_pct"], row["main_pct"],
              row["wait_pct"], row["pass_mean_ms"], row["pass_max_ms"]), flush=True)
    if a.json:
        json.dump(rows, open(a.json, "w"), indent=1)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""SYNC-MONITOR-01 ordinary predecessor on 05269854 (exact image, full firmware with the main loop).

    python3 tools/sync_monitor_predecessor.py build/05269854.bin [--cycles 160] [-j 2] [--json out.json]

Runs the stock image in tools/crank_cam_fixture.py with --main (Reset, the main loop and every
interrupt the stock code enables) and watches, without changing anything:

- CamCrankSyncMonitor's publication pass: the load of CamCrankSyncCount at $1B78A and the
  publication that follows ($1B796 store below 50, $1B79A bit set at 50 or more);
- IC1 entries ($0482A) while that publication window is open (the race of the accepted-IRQ
  regression in tools/stock_05269854_irq_audit.py);
- the IC1 mismatch clear of the count at $048E6 and the mismatch entries at $048C6.

Scenarios: steady 3000 rpm without faults, and a cam pulse in the low gap every cycle (the cam pin
against the expected phase, which reaches $048C6). The publication pass is due when CamCrank68B
wraps (every 256 main-loop passes) and runs once per reset: it sets CamCrankFlags bit 4, which only
the Reset clear loop zeroes. The runs are long. This shows that the predecessor of the
regression is the ordinary foreground order and how often the two paths meet in these runs; it is
not a probability for the vehicle.
"""
import argparse
import json
import sys
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crank_cam_fixture as fx  # noqa: E402

LOAD, STORE_DONE, SET_DONE = 0x1B78A, 0x1B798, 0x1B79E
IC1, MISMATCH, CLEAR = 0x0482A, 0x048C6, 0x048E6


class Probe(fx.Bench):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.window = None
        self.passes = []          # (ms, count loaded, IC1 entries inside the window, end pc)
        self.mismatch = self.clears = 0

    def step(self, pc):
        if pc == LOAD and self.window is None:
            self.window = [self.clk, self.mem[fx.RAM_BASE + 0x0010], 0]
        elif pc == IC1 and self.window is not None:
            self.window[2] += 1
        elif pc in (STORE_DONE, SET_DONE) and self.window is not None:
            t, count, ic1 = self.window
            self.passes.append((round((t - self.t0) / self.fsys * 1e3, 2), count, ic1, "$%05X" % pc))
            self.window = None
        if pc == MISMATCH:
            self.mismatch += 1
        elif pc == CLEAR:
            self.clears += 1
        return super().step(pc)


def run(args):
    image_path, prof, scen, cycles = args
    image = open(image_path, "rb").read()
    pn = "05269854"
    eq = fx.labels(pn)
    tl = fx.Timeline(scen["rpm"], fx.FSYS)
    init, edges = fx.edges_from_profile(prof, 1, 1, 0, tl, 0, cycles, scen["faults"])
    cpu = Probe(image, eq, init, edges, tl, 0, {}, fx.FSYS, 1.0, "rough")
    out = dict(scenario=scen["name"], cycles=cycles)
    try:
        cpu.boot(int(0.5 * fx.FSYS))
        cpu.run(cpu.t0 + int(tl.clk(cycles * 720)))
    except Exception as e:  # report, do not hide
        out["error"] = "%s: %s" % (type(e).__name__, e)
    out.update(passes=cpu.passes, mismatch_entries=cpu.mismatch, count_clears=cpu.clears,
               final_count=cpu.mem[fx.RAM_BASE + 0x0010], final_flag=cpu.mem[fx.RAM_BASE + 0x03A2] & 1,
               seconds=round((cpu.clk - cpu.t0) / fx.FSYS, 3), min_sp="$F%04X" % cpu.min_sp)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("image")
    ap.add_argument("--profile", default=fx.DEFAULT_PROFILE)
    ap.add_argument("--cycles", type=int, default=160)
    ap.add_argument("-j", type=int, default=2)
    ap.add_argument("--json")
    a = ap.parse_args()
    image = open(a.image, "rb").read()
    assert fx.identify_image(image, "05269854") == "05269854"
    prof = json.loads(open(a.profile, "rb").read())
    C = 720
    scen = [dict(name="3000 rpm steady", rpm=[(0, 3000), (1, 3000)], faults=[]),
            dict(name="3000 rpm, cam pulse 300 us in the low gap every cycle", rpm=[(0, 3000), (1, 3000)],
                 faults=[("glitch", "cam", c * C + 300, 300) for c in range(1, a.cycles)])]
    with Pool(min(a.j, len(scen))) as p:
        res = p.map(run, [(a.image, prof, s, a.cycles) for s in scen])
    for r in res:
        raced = sum(1 for x in r["passes"] if x[2])
        print("%-55s %s s: %d publication passes (%d with IC1 inside), mismatch entries %d, count clears %d, "
              "final count %d flag %d, SP low %s%s" % (r["scenario"], r["seconds"], len(r["passes"]), raced,
              r["mismatch_entries"], r["count_clears"], r["final_count"], r["final_flag"], r["min_sp"],
              ", ERROR " + r["error"] if "error" in r else ""))
        for x in r["passes"]:
            print("    pass at %8.2f ms: loaded %3d, IC1 inside %d, ended %s" % x)
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1))
    return 1 if any("error" in r for r in res) else 0


if __name__ == "__main__":
    sys.exit(main())

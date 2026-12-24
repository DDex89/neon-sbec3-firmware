#!/usr/bin/env python3
"""At which steady speed error does the stock idle loop move the idle air valve?

Runs the real routine IdleRpmLoop of an image in the CPU16 interpreter (tools/cpu16frames.py): warm engine, steady speed, no
load change, one call per reference event as in the car. For speed errors from -160 to +160 rpm it counts the steps that
reach IacTarget in 150 events (4.5 s at 1000 rpm) and reads the spark term, which the 256 KiB images calculate elsewhere. An error at which nothing moves is inside the dead band of the valve
control; there the spark term is the only correction. Nothing else of the engine control runs, so this is a property of the
tables, not a prediction of the idle quality.

    python3 tools/build.py && python3 tools/idle_deadband.py [--list] [PART ...]
"""
import argparse
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from cpu16frames import RawFrameCPU  # noqa: E402

IMAGES = ["04887050", "05269854", "05293013AC", "05007038", "05293148AA", "05032017AA", "05269833AH", "05293190AC"]
RAM = 0xF8000
TARGET, EVENTS, MID = 800 * 8, 150, 80


def symbols(pn):
    d = os.path.join(ROOT, "src", pn)
    eq = {n: int(v, 16) for n, v in re.findall(r"^(\w+)\s+equ\s+\$([0-9A-Fa-f]+)", open(os.path.join(d, "00_equates.asm")).read(), re.M)}
    for f in sorted(os.listdir(d)):
        if f.endswith(".asm"):
            eq.update({n: int(a, 16) for n, a in re.findall(r"^; (IdleRpmLoop) \(\$([0-9A-F]+)\)", open(os.path.join(d, f)).read(), re.M)})
    return eq


def probe(pn, eq, image, err, drive, coolant=90, kpa=35):
    """(valve steps, spark term) of 150 reference events at a steady error in rpm."""
    c = RawFrameCPU(image)
    c.reset_regs(); c.iz, c.zk, c.sk, c.sp, c.ek = 0x8000, 0xF, 0xF, 0x87F0, 0

    def put(n, v, k=1):
        for i in range(k):
            c.mem[RAM + eq[n] + i] = v >> 8 * (k - 1 - i) & 255
    speed = TARGET + int(err * 8)
    put("IdleTarget", TARGET, 2); put("CoolantTemp", coolant + 128); put("Map", round(kpa * 2.428)); put("DriveFlags", 0x20 if drive else 0)
    put("IacTarget", MID); total = 0; spark = 0
    for _ in range(EVENTS):
        put("SegmentRpm", speed, 2); put("MisfireRpmRef", speed, 2); put("IdleFlags3", 0x40); put("IdleFlags7", 0x60); put("MainLoopPhaseMask", 0)
        if "RefPeriod" in eq:
            put("RefPeriod", 0)
        c.call(eq["IdleRpmLoop"])
        total += c.mem[RAM + eq["IacTarget"]] - MID; put("IacTarget", MID); spark = c.mem[RAM + eq["IdleRpmSparkTerm"]] if "IdleRpmSparkTerm" in eq else 0
    return total, spark - 256 if spark > 127 else spark


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("parts", nargs="*"); ap.add_argument("--list", action="store_true", help="print every error, not only the limits")
    a = ap.parse_args()
    for pn in a.parts or IMAGES:
        eq, image = symbols(pn), open(os.path.join(ROOT, "build", pn + ".bin"), "rb").read()
        for drive in (False, True):
            r = {e: probe(pn, eq, image, e, drive) for e in range(-160, 161, 8)}
            quiet = [e for e in r if r[e][0] == 0]
            lo = max((e for e in r if e < 0 and r[e][0]), default=None); hi = min((e for e in r if e > 0 and r[e][0]), default=None)
            print("%-11s %-4s valve moves from %s / +%s rpm; steps in 150 events at -160 / -80 / +80 / +160: %s%s" % (
                pn, "D" if drive else "P/N", lo, hi, " / ".join("%+d" % r[e][0] for e in (-160, -80, 80, 160)), "; spark term at -48 / -16 / 0 / +16 / +48: " + " / ".join("%+d" % r[e][1] for e in (-48, -16, 0, 16, 48)) if "IdleRpmSparkTerm" in eq else ""))
            if a.list:
                print("   " + " ".join("%+d:%+d(%+d)" % (e, *r[e]) for e in sorted(r)))


if __name__ == "__main__":
    main()

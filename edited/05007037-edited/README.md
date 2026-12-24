# 05007037-edited — approximation of Mopar Performance P5007037 (R&D)

[Русский](README.ru.md)

**R&D, not an original Mopar file, not tested on an engine. Do not flash a vehicle.**

P5007037 is the Mopar Performance controller for the 1997–99 Neon 2.0 SOHC
([CARB EO D-265-18](https://ww2.arb.ca.gov/sites/default/files/aftermarket/devices/eo/d-265-18.pdf):
SOHC P5007037, DOHC P5007038). We do not have its image, so two candidates are built from the two
family C images we have (05007038 = Mopar DOHC, 05293148AA = stock SOHC, same code) and from the
four 1995 FCC calibrations: stock SOHC 4874157, Mopar SOHC 5007033, stock DOHC 4874164 / 5269718,
Mopar DOHC 5007034.

## What the FCC calibrations show

- Mopar DOHC 5007034 differs from stock DOHC 5269718 in 99 bytes: WOT spark, knock, rev and speed
  limiters, fan temperatures, tip-in step. The fuel maps are untouched. Mopar SOHC 5007033 against
  stock SOHC 4874157: fuel within ±3 %, WOT spark +3.3° on average.
- The SOHC/DOHC fuel ratio is the same for the Mopar pair and the stock pair: it belongs to the
  engine, not to the tuning.
- Moving that difference from FCC onto SBEC3 was checked by rebuilding the real stock SOHC 05293148AA
  from 05007038. Part throttle improves (fuel 7.6 % → 4.9 %, spark 4.1° → 1.6° mean error), WOT gets
  worse (fuel 7.6 % → 11.2 %, spark 4.1° → 4.5°).

## The two variants

| | A | B |
|---|---|---|
| Base | 05007038 (Mopar DOHC) | 05293148AA (stock SOHC) |
| Part-throttle fuel | moved by 5007033 / 5007034 | stock SOHC |
| Part-throttle spark | moved by 5007033 − 5007034 | stock SOHC |
| WOT fuel | 05007038 | stock SOHC |
| WOT spark | 05007038 | stock SOHC + (5007033 − 4874157), +3.25° mean, max +6.5° |
| Rev limit (in gear and park/neutral) | cut 7200, restore 7168 rpm | cut 7200, restore 7168 rpm |
| EGR | off (as 05007038) | off (`EgrMapMinRpm` back to one point, as 05007038 and 5007033) |
| Taken from 05007038 | everything else | WOT time enrichment, tip-in fuel, knock enrichment, knock retard limits and threshold, tip-in spark retard |
| Bytes changed | 550 | 233 |
| Header part number | 05007038 (unchanged) | 05293148AA (unchanged) |

Both stay manual transmission, like the real P5007037. Equipment bits (LDP, purge flow test) are
those of the base image. The 5007033 rev limit is taken as cut 7200 / restore 7168 rpm; in the
SBEC3 code `FuelCutControl` cuts above $161F / $1621 and restores below `RevLimit` $161E /
`RevLimitAlt` $1620. The checksum is corrected with the byte at header + 13, as `tools/fixsum.py`
does.

## Simulation

`simulate.py` runs the stock `CalcFuelPulse` and the stock `Lookup2D` / `Lookup3D` spark path of
the family C code on all four images (729 part-throttle and 432 WOT points; warm engine, no
transient, temperature, knock, closed-loop, WOT time enrichment or baro corrections). Mean
difference, in base fuel pulse and base spark:

| Comparison | PT fuel | PT spark | WOT fuel | WOT spark |
|---|---|---|---|---|
| A vs 05007038 | +5.0 % | −5.4° | 0 | 0 |
| B vs 05293148AA | 0 | 0 | 0 | +3.25° |
| A vs B | −3.6 % (mean abs 7.2 %) | −1.4° (2.4°) | −7.8 % (8.7 %) | −1.7° (4.1°) |

The A–B spread is the uncertainty of the estimate: about 7–9 % in fuel and 2–4° in spark. Full
numbers: [simulation.txt](simulation.txt), [simulation.json](simulation.json).

**WOT time enrichment** is off in all four images. `CalcFuelPulse` only adds the RAM byte
`WotTimeEnrich`; `WotEnrichControl` ($0817E, main loop) builds it up after a delay at sustained WOT,
using the `WotEnrich` counter that `EventCounters` (IC1) raises once per crank event. The check runs
`WotEnrichControl` pass after pass for about 45 s of WOT (3,584 passes at 12.5 ms) at 4800, 5760 and 6976 rpm with the crank
events added between passes. It never switches on: the entry thresholds are $FF / $FF in
05293148AA and $FE / $FE (coolant 126 °C, 8128 rpm) in 05007038, A and B, above the 7200 rpm cut.
Mopar filled in the parameters (step 5, every 50 events, delay 6, a 4-point `WotTimeEnrichMax`)
but left the function unreachable. With both thresholds opened in a copy of B (control) it starts
after about 16 s and adds +0.8 / +4.7 / +5.9 % fuel at those speeds.

## Build

The ROMs and FCC images are not in the repository.

```sh
FCC_BINS=<folder with 5007033 5007034 5269718 4874157 4874164 .bin> \
    python3 build_variants.py ../../roms <output folder>
python3 simulate.py <output folder>        # needs 05007038.bin and 05293148AA.bin there too
python3 ../../tools/fixsum.py <output folder>/05007037-edited-B.bin
```

The script checks the SHA-256 of every input. `patch-A.json` and `patch-B.json` list every changed
byte as address → [original, new].

## Open

- Which variant to keep; neither is tested on a running engine.
- Whether the family C code fits the 1996 ECU in the car: its part number is not known yet.
- Automatic transmission: there is no automatic family C image to take its tables from.
- The real P5007037 image, if one turns up, replaces both.

Later possible improvements are in [edited/TODO.md](../TODO.md).

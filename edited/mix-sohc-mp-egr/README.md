# MIX-SOHC-MP-EGR — stock Neon SOHC + Mopar recipe + EGR, MT and ATX (R&D)

[Русский](README.ru.md)

**R&D test calibrations, built from files only, not tested on an engine. Do not flash a vehicle.**

Base: 05293148AA, the stock 1998–99 Neon 2.0 SOHC (family C), the only factory Neon SOHC image we
have; EGR works in it as shipped. No code is changed: both images run the stock family C program.

| | MT | ATX |
|---|---|---|
| Fuel maps | stock SOHC | stock SOHC |
| Part-throttle spark | stock SOHC | stock SOHC + the factory automatic difference (mean +0.14°, −4…+3°) |
| WOT spark | stock + Mopar (5007033 vs 4874157): +3.25° mean, max +6.5° | same as MT |
| Mopar items from 05007038 | WOT time enrichment (left unreachable, as Mopar did), tip-in fuel, knock enrichment, knock retard limits and threshold, tip-in spark retard | same |
| Rev limit in gear | cut 7200, restore 7168 rpm | same |
| Rev limit park/neutral | cut 7200, restore 7168 rpm | cut 6464, restore 6048 rpm (05293014AC) |
| EGR | on (`EgrMapMinRpm` 2 points, stock) | on |
| Transmission bits | manual (Options0324 bit 3) | automatic: Options0324 bit 1 on, bit 3 off; Options032E bit 4 (surge spark control) off; Options032E bit 7 (per-event spark) on; Options032F bit 6 (GearStateUpdate branch) on |
| Bytes changed from 05293148AA | 232 | 524 |

MT is 05007037-edited variant B with EGR left on.

## EGR on and off

The family C program has no option bit for EGR: `EgrEnable` runs every main loop, and the
calibration table `EgrMapMinRpm` ($0550) decides. Its first byte (number of points) works as the
switch: **2 = EGR on** (stock SOHC: above about 1250 rpm the MAP must exceed $55), **1 = EGR off**
(the single point needs MAP above $FF, as in 05007038). After changing it, correct the checksum
(`tools/fixsum.py <image> --fix`).

## How the automatic was made

Family C has no automatic image. Family B has both: 05293013AC (manual) and 05293014AC
(automatic), 955 bytes apart. `build_mix.py` carries that factory difference over to family C:

- **Addresses** through the instructions that read each value: same-named routines in B and C,
  calibration operands in the same order (`calmap.py`; 186 routines, 988 targets).
- **Constants:** C equal to B manual → B automatic value (high); B value is a disable/limit
  value → the B automatic value (medium); otherwise scaled by the B automatic/manual ratio, or for
  temperatures the difference is added (low).
- **Tables:** C equal to B manual → copied; otherwise the B automatic-minus-manual curve or map is
  evaluated at the C axis points and added (medium).
- **Not carried over:** values set by the Mopar recipe, surge control (switched off by the bit),
  option and header bytes, tables whose kind differs (`SurgeJerkLimit`, `IacCoastSpeedRpm`,
  `IacFieldDutyRpm`, `IacBaseBaroTarget`), 5 tables and 29 constants with no counterpart found,
  and 213 differing bytes that no instruction reads directly.

Every item, with its rule and confidence: [atx_review.md](atx_review.md) (178 entries: 22 high,
48 medium, 34 low, 74 not carried over or only reported).

**Important: 05293014AC has a different automatic.** The application table in
[docs/en/calibration.md](../../docs/en/calibration.md) lists 05293013AC as a 1997 Talon manual and
05293014AC as a 1997 Eclipse automatic calibration. It enables the transmission fault
codes P0700, P1698, P1899, P0703 and P1487, and the family B program reads a transmission status
message from the CCD bus ($A1). That points to an electronically controlled transmission with
its own module, not the 3-speed 31TH of the Neon. So only the engine side of the automatic is
carried over (idle and IAC, A/C, after-start spark, decel and fuel cut, closed-loop timing).
These five fault codes stay as in 05293148AA (off), and the torque converter clutch calibration
of a 31TH is not covered by this difference.

## Simulation

`simulate_mix.py` (stock `CalcFuelPulse`, `Lookup2D`/`Lookup3D` spark and `WotEnrichControl` in
the CPU16 simulator; warm engine):

| Comparison | PT fuel | PT spark | WOT fuel | WOT spark |
|---|---|---|---|---|
| MT vs 05007037-edited B | 0 | 0 | 0 | 0 |
| MT vs 05293148AA | 0 | 0 | 0 | +3.25° (max +6.5°) |
| ATX vs MT | 0 | +0.14° mean (−4…+3°) | 0 | 0 |

WOT time enrichment never switches on in either image. The idle, IAC and A/C changes of the
automatic are not exercised by this simulation. Full numbers:
[simulation_mix.txt](simulation_mix.txt).

## Build

```sh
FCC_BINS=<folder with 5007033 5007034 5269718 4874157 4874164 .bin> \
    python3 build_mix.py ../../roms <output folder>     # also needs 05293013AC and 05293014AC there
python3 simulate_mix.py <output folder>                 # plus 05293148AA, 05007038, 05007037-edited-B
python3 make_review.py
```

The `.bin` files are not committed; `patch-MT.json` and `patch-ATX.json` list every changed byte.

## Open

- Review the 34 low-confidence ATX items in [atx_review.md](atx_review.md), mostly idle/IAC
  timing and decel fuel cut scaled by the B ratio.
- Torque converter clutch for the 31TH: find where the family C program drives it and what its
  calibration is in 05293148AA.
- Which of the five transmission fault codes apply to a Neon with a 31TH.
- Whether the family C program fits the 1996 ECU in the car (its part number is not known yet).

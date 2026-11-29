# MIX-SOHC-MP-EGR — stock Neon SOHC + Mopar recipe + EGR, MT and ATX (R&D)

[Русский](README.ru.md)

**R&D test calibrations, built from files only, not tested on an engine. Do not flash a vehicle.**

Base: 05293148AA, the stock 1998–99 Neon 2.0 SOHC (family C), the only factory Neon SOHC image we
have; EGR works in it as shipped. No code is changed: both images run the stock family C program.

| | MT | ATX (3-speed 31TH, lock-up by the PCM) |
|---|---|---|
| Part-throttle fuel | stock SOHC | + FCC automatic − manual difference: mean −1.3 % (−11.6…+5.2 %) |
| Part-throttle spark | stock SOHC | + FCC difference: mean −1.5° (−9…+4°) |
| WOT fuel | stock SOHC | + FCC difference, richer side only: mean +1.0 % (0…+8.3 %) |
| WOT spark | stock + Mopar (5007033 vs 4874157): +3.25° mean, max +6.5° | MT + FCC difference, retard only: mean −0.5° (−3.5…0°) |
| Mopar items from 05007038 | WOT time enrichment (left unreachable, as Mopar did), tip-in fuel, knock enrichment, knock retard limits and threshold, tip-in spark retard | same |
| Rev limit in gear | cut 7200, restore 7168 rpm | cut 7008, restore 6880 rpm |
| Rev limit park/neutral | cut 7200, restore 7168 rpm | cut 6720, restore 6048 rpm (FCC 4874156) |
| EGR | on (`EgrMapMinRpm` 2 points, stock) | on |
| Transmission bits | manual: Options0324 bit 3 | Options0324 bits 1 and 3 clear, Options032C bit 5 set (lock-up control on), Options032E bit 4 (surge spark control) clear |
| Torque converter lock-up | off | on: `TccEnableUpdate` / `TccLockupControl`, stock 31TH calibration of 05293148AA |
| Fault codes | as stock | P0740 (lock-up) and P1899 (P/N switch) enabled |
| Decel fuel cut-off | stock | MAP entry / resume $2D / $61 (FCC 4874156; stock $A1 / $A8) |
| Idle target P/N | stock | 1200 / 1120 / 952 / 904 / 840 rpm (stock … / 1040 / 936 / 840); in gear stock |
| Bytes changed from 05293148AA | 232 | 718 |

MT is 05007037-edited variant B with EGR left on.

## EGR on and off

The family C program has no option bit for EGR: `EgrEnable` runs every main loop, and the
calibration table `EgrMapMinRpm` ($0550) decides. Its first byte (number of points) works as the
switch: **2 = EGR on** (stock SOHC: above about 1250 rpm the MAP must exceed $55), **1 = EGR off**
(the single point needs MAP above $FF, as in 05007038). After changing it, correct the checksum
(`tools/fixsum.py <image> --fix`).

## The automatic

Family C supports three transmission set-ups, chosen by option bits (see
[docs/en/open-questions.md](../../docs/en/open-questions.md)):

- **manual** — Options0324 bit 3;
- **automatic with a transmission module on the CCD bus** (Eclipse-type electronic transmission) —
  Options0324 bit 1 sets `EquipmentFlags` bit 5; the PCM lock-up control is then off;
- **3-speed automatic with the lock-up run by the PCM** (Neon 31TH) — neither bit; `TccEnableUpdate`
  sets `EquipmentFlags` bit 4 from Options032C bit 5 (or when no module answers on the bus), and
  `TccLockupControl` drives the lock-up solenoid output (`FanBusFlags` bit 7, set = off).

The first ATX of this folder used the second set-up, taken over from the Eclipse automatic
05293014AC: it switched the lock-up off. This ATX uses the third set-up and no longer takes
anything from family B.

The automatic calibration:

- **Lock-up:** the family C image already has it ($0426–$045F); its four throttle-against-speed
  tables equal the PTU tables of the FCC 31TH SOHC automatic 4874156. Kept as is.
- **In-gear idle and the other automatic paths** (P/N switch, starter cut, in-gear idle target
  `IdleTargetRpmDrive`, `IacDriveAdder`) are in the image and run once Options0324 bit 3 is clear.
- **Maps:** the FCC SOHC automatic 4874156 and manual 4874154 (the manual has the same fuel as the
  stock 4874157 used for the Mopar recipe) are evaluated at the same rpm and MAP, and their
  difference is added to the four main maps. At WOT only the safe side is taken: retard, richer.
- **Rev limit:** in gear cut 7008, restore 6880 rpm (lower than the Mopar 7200 of MT, as the FCC
  automatic also lowers it); park/neutral as 4874156 (restore 6048, cut 6720 rpm).
- **FCC targets** ([fcc_targets.md](fcc_targets.md)): the sensors are the same, so the targets of
  FCC and SBEC3 compare raw. Where 05293148AA still has the FCC manual value, the parameter came
  over unchanged from FCC and takes the FCC automatic value: the decel cut-off MAP pair. Where it
  differs (idle targets, the other cut-off values), Chrysler recalibrated it for 1998–99 and it
  stays. The P/N idle target was then lowered during warm-up by decision (cold points stock).
- **Faults:** P0740 and P1899 enabled. P0700/P1698 (transmission module) and P0703 (brake switch)
  stay off; the brake switch contact for the ECU is normally closed, so an open circuit releases
  the lock-up.

The two FCC calibrations differ in 1839 bytes in 248 items; they are separate calibrations, so
the rest is not carried over item by item. Every applied change, what was kept and the decisions
to check: [atx_review.md](atx_review.md).

## Simulation

`simulate_mix.py` (stock `CalcFuelPulse`, `Lookup2D`/`Lookup3D` spark and `WotEnrichControl` in
the CPU16 simulator; warm engine):

| Comparison | PT fuel | PT spark | WOT fuel | WOT spark |
|---|---|---|---|---|
| MT vs 05007037-edited B | 0 | 0 | 0 | 0 |
| MT vs 05293148AA | 0 | 0 | 0 | +3.25° (max +6.5°) |
| ATX vs MT | −1.33 % (−11.6…+5.2) | −1.47° (−9…+4) | +1.04 % (0…+8.3) | −0.48° (−3.5…0) |

WOT time enrichment never switches on in either image. Full numbers:
[simulation_mix.txt](simulation_mix.txt).

`simulate_tcc.py` runs the stock `TccEnableUpdate` and `TccLockupControl` (one call per main loop
pass, inputs written to RAM):

- MT: lock-up control off. Previous ATX (Options0324 bit 1): off. This ATX: `EquipmentFlags` $10,
  `TransmissionType` 3, lock-up control on.
- Steady cruise (speed 120, throttle 40, MAP 60, warm, in gear): locks after 37 passes.
- Released by: brake, closed throttle, WOT, P/N, cold engine, MAP sensor fault, low speed with
  that throttle; locks again 38 passes after cruise returns. A MAP rise of 60 at low speed keeps
  it locked (the stock limit is $E5).

Full output: [simulation_tcc.txt](simulation_tcc.txt).

## Build

```sh
FCC_BINS=<folder with 5007033 5007034 5269718 4874157 4874164 4874154 4874156 .bin> \
    python3 build_mix.py ../../roms <output folder>     # 05293148AA and 05007038
python3 simulate_mix.py <output folder>                 # plus 05293148AA, 05007038, 05007037-edited-B
python3 simulate_tcc.py <output folder>
FCC_BINS=<...> python3 fcc_targets.py ../../roms
python3 make_review.py
```

The `.bin` files are not committed; `patch-MT.json` and `patch-ATX.json` list every changed byte,
`atx_log.json` every ATX change with its source.

## Open

- Whether the family C program fits the 1996 ECU in the car (its part number is not known yet),
  and whether the car's harness has the lock-up solenoid and P/N switch on the pins family C uses.

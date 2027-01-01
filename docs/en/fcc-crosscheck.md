# What the FCC analysis says about the SBEC3

[Русская версия](../ru/fcc-crosscheck.md)

Four peculiarities were found in the 1995 controller ([neon-fcc-firmware, findings](https://github.com/DDex89/neon-fcc-firmware/blob/main/docs/en/stock_findings.md)).
This page answers whether the 1996 SBEC3 has them too. On the way the assumed system clock turned out to be wrong.

Evidence: **[code]** read in the stock images, **[model]** run in the CPU16 model of this repository. Nothing was measured on a controller.

## The system clock is 16.000 MHz, not 16.777 MHz

`SYNCR = $7F80` gives 512 times the reference. The documents here assume a 32.768 kHz reference and so 16.777 MHz. Three groups of constants
only make sense with exactly **16.000 MHz** (reference 31.25 kHz, for example a 4.000 MHz crystal divided by 128). The serial rates and the rpm constant are the same in all nine stock images of `src/`, the segment dividend in eight
(05032017AA has another one): [code]

| Constant | With 16.000 MHz | With 16.777 MHz |
|---|---|---|
| `SCCR0` = `$0040`, `$0008`, `$0200`: SCI rates | 7812.5, 62500, 976.6 baud, the Chrysler rates | 8192, 65536, 1024 baud |
| `SCCR0` = `$0030`: ISO 9141 | 10417 baud (standard: 10400) | 10923 baud, 5 % off |
| `RpmPeriodConstant` × 256 = 240,000,000, divided by the time of 180° | exactly 8 × rpm, the unit of `EngineRpm` | 4.6 % too low |
| Dividend of the misfire segment = 53,333,333, divided by the time of 40° | exactly 8 × rpm | 4.6 % too low |

The model confirms it: with the crank at 800 rpm the stock code of 04887050 calculates 763 rpm at 16.777 MHz and 800 rpm at 16.000 MHz; at 7000 rpm it calculates 7000. [model]

What follows:

| Quantity | Until now | Correct |
|---|---|---|
| One TCNT count | 0.954 µs | 1.000 µs |
| Half wrap of TCNT (`RefHalfWraps`) | 31.25 ms | 32.77 ms |
| PIT period (PITR = 7) | 0.854 ms | 0.896 ms |
| Main loop pass (14 PIT periods) | 11.96 ms | 12.54 ms |
| CPU time per degree of crank | — | 4.6 % less than in the timing tables |

The frequency on the board has not been measured yet; the first bench run with a stock 128 KiB ECU settles it (coil dwell at
constant speed 4.250 ms at 16.000 MHz, 4.053 ms at 16.777 MHz; see [TODO.md](../../TODO.md)). Since 2026-12-24 the model uses 16.000 MHz: the default `--fsys` of
`tools/crank_cam_fixture.py` (with the PIT period now taken from the reference, system clock / 512), `irq_timing_survey.py`,
`pit_tail_probe.py` and `spark_event_check.py`; the timing pages ([irq-timing.md](irq-timing.md), [pit-tail.md](pit-tail.md),
[spark-events.md](spark-events.md)), the stock scheduler limits used by `tools/calcheck.py`
(`annotations/spark_scheduler_limits.json`), the recorded relay timelines of `crank_cam_fixture.py --relays` and the
pre-bench expectations ([sbec3-bench-validation.md](sbec3-bench-validation.md)) were regenerated. What changed: times in
microseconds of code run are 4.9 % longer, so margins at a given speed are a little smaller (IC1 capture margin at 7200 rpm
262 instead of 276 us; the stock scheduler keeps the spark on time up to about 56 degrees at 7200 rpm instead of 60); the
engine speed the code calculates now matches the crank (800 rpm instead of 763), so some operating points pick other map
cells; the ASD shut-off times are 4.9 % longer. The recorded crank/cam lock and scenario verdicts did not change.

A second pass on the same day updated the times quoted in text: the main-loop phases of `MainLoopPhaseMask`
(25, 50, 100, 201, 401, 803 ms, 1.6 s, 3.2 s) and the descriptions built on them (A/C cut-out steps, `BrakeOnTime`,
`Count3s`, `WotDelayTimer`, `FanWarmupTimer`, the O2 offset timer), the PIT work phases in the routine notes, the
relay times in [bench-io-128k.md](bench-io-128k.md) and `research/profiles/NEON_SBEC3_RELAY_SEQUENCE.md`, the SCI
answer time in [sci-obd-128k.md](sci-obd-128k.md) and the edited 05007037 WOT simulation; the sources, XDFs and the
catalogue were regenerated from the annotations. The description of `CamFaultClearSwitch` said "every 0.19 s"; the
code clears on the pass in 256 (`MainLoopPhaseMask` bit 7), about 3.2 s, and the description now says so. The dated
qualification scripts in `tools/qualification/` and the records made with them keep 16.777216 MHz, the clock they
were run with.

## Uneven crank tooth

In the FCC the first slot edge after the wide reference slot comes 1.13° early, and the firmware corrects it with a constant of its own (61.13° instead of 60°).

The SBEC3 has no such constant, because it does not use this edge for time measurement: [code]

- `RefPeriod`, the base of `EngineRpm`, is taken once per 180° at the second reference (49° before TDC), always from the same slot.
- `SegmentRpm` (idle control, misfire) measures the 40° between the second and the fourth reference (49° and 9°). For one pair of cylinders the dividend is a RAM value, `SegmentTimePair2`, so the
  code is prepared to learn differences of the wheel.
- The first reference (69°) only starts the spark event. An early edge there would show as spark advance, not as speed; this needs a scope on a car.

For a crank simulator: a wheel with equal spacing is fine for the SBEC3 and wrong for the FCC.

## Processor reserve

In the FCC the main loop needs 35 to 47 ms instead of 10.75 ms at 6000 rpm. The SBEC3 keeps its
schedule of 14 PIT periods (12.54 ms): [model, `tools/cpu_load.py`, 16.000 MHz, PIT 0.896 ms,
sensors constant, no knock, no serial traffic; 40 engine cycles after 6 to settle]

| rpm | Main loop pass, mean / longest | In interrupts | Main program | Waiting for the next pass |
|---|---|---|---|---|
| 800 | 12.54 / 12.95 ms | 8 % | 36 % | 57 % |
| 3000 | 12.54 / 13.29 ms | 16 % | 38 % | 46 % |
| 6000 | 12.54 / 13.27 ms | 28 % | 37 % | 35 % |
| 7000 | 12.55 / 12.95 ms | 27 % | 37 % | 37 % |

That is 04887050. At 6000 rpm the other 128 KiB images are close to it: 05293013AC 28 / 37 / 35 %,
05269854 27 / 40 / 33 %, 05007038 31 / 40 / 29 %, 05293148AA 31 / 40 / 29 %. So about a third of
the processor is free at the rev limit. The 256 KiB code (1998 and later, more OBD monitors) has
much less:

| rpm | 05293190AC: pass, mean / longest | In interrupts | Main program | Waiting |
|---|---|---|---|---|
| 800 | 12.54 / 12.93 ms | 9 % | 47 % | 45 % |
| 3000 | 12.54 / 13.32 ms | 20 % | 58 % | 22 % |
| 6000 | 12.54 / 13.28 ms | 34 % | 56 % | 10 % |
| 7000 | 12.56 / 13.11 ms | 39 % | 55 % | 6 % |

05269833AH and 05269833AI at 6000 rpm: 34 / 55 / 12 % and 34 / 56 / 10 %. 05032017AA uses `PSHMAC`,
which the model does not execute. Even at 7000 rpm the 256 KiB code keeps its pass. These are
observations for one set of inputs, not a bound: diagnostic traffic, knock and OBD monitors add to
them.

So the faster routines of FCC OEM Fast (neon-fcc-firmware `enhanced/oem-fast`) are not needed here:
the pass length is fixed by the PIT, faster code would only wait longer, and results and timing
stay the same. No crank reference is lost at these speeds (IC1 overruns 0 after synchronisation,
[irq-timing.md](irq-timing.md)). Run `tools/cpu_load.py` again after adding a function to an image:
that is where the reserve is spent.

## Dead band of the idle control

The FCC does not move the idle valve for a steady error of 8 to 24 rpm (manuals) or 40 rpm and more (automatics). `tools/idle_deadband.py` runs the stock routine `IdleRpmLoop` with a steady speed on a warm engine and
counts the valve steps in 150 reference events: [model]

| Image | P/N: valve moves from | In gear: valve moves from |
|---|---|---|
| 04887050 | -56 / +40 rpm | -24 / +40 rpm |
| 05269854 | -16 / +24 rpm | -24 / +24 rpm |
| 05293013AC | -40 / +40 rpm | the same |
| 05007038, 05293148AA | -16 / +24 rpm | the same |
| 05032017AA | -72 / +32 rpm | -40 / +40 rpm |
| 05269833AH, 05293190AC | -40 / +40 rpm | the same |

So the dead band exists here as well and has the same size. Inside it the spark term is the only correction, and on families A and B it is also zero within 16 rpm. The width comes from `IdleErrorTermCoarse`
(16 rpm per count) together with `IdleStepOpenScale` and `IdleStepCloseScale`, which give no step for a small net error. In 04887050 `IdleErrorCoarseMin` is 0, so the finer curve
`IdleErrorTermFine` (2 rpm per count) is never used. An engine that sits 30 rpm beside its target is therefore not a fault. The routine for the MAP target (`IdleMapTargetCalc`) can also move the valve; it did not run here.

## Repeat it

```sh
python3 tools/build.py
python3 tools/idle_deadband.py            # all images, about 5 minutes
python3 tools/cpu_load.py --pn 04887050   # processor share, about 2 minutes per speed
python3 tools/crank_cam_fixture.py --help # --fsys 16000000 sets the clock
```

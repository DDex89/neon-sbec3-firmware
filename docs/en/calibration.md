# Calibration

Russian version: [../ru/calibration.md](../ru/calibration.md).

How the calibration of the reference image **05293190AC** is organised: where it lies, the table
formats and the lookup routines that read them, the units, and how the fuel pulse width is built.
The full list of tables is in the generated catalogue
[docs/catalogue/05293190AC.md](../catalogue/05293190AC.md); in the source every table is laid out as
a commented block (header, axis, one line per row).

## Where the calibration lies

The calibration is in bank 0, between the header at $00202 and the start of the code at $08000. The
reset code sets EK = 0, so the code reads it with plain extended addresses (`CMPA $19DC`). Nothing
in the code writes there: the area is read-only.

The code refers to it in two ways:

- **Tables**, passed in X to one of four lookup routines (`LDX #table`, `JSR Lookup2D`). The lookup
  routines force XK = 0, so every table is in bank 0. 410 tables are found this way, between $0398
  and $ABD7 (two small ones lie among the bank 0 code).
- **Constants**, read directly: 1,449 different addresses, mostly with `CMPA`/`CMPB` (thresholds),
  `LDAA`/`LDAB` and `LDD`/`CPD` (16-bit values). Configuration bits at $0328-$0340 are tested
  with `BRSET`/`BRCLR`. See [constants and option bits](#constants-and-option-bits).

## Table formats

All values are bytes. The formats follow from the lookup routines:

| Format | Routine | Layout | 2GNT type |
|---|---|---|---|
| 2D | `Lookup2D` ($0C08E) | n, flags, then n pairs (x, y), x ascending | C |
| 2D (y, x) | `Lookup2DRev` ($0C36A) | n, unused, then n pairs (y, x) | |
| 3D | `Lookup3D` ($0C214) | rows, columns, signed flag, column axis (one byte per column), values row by row | A |
| 3D, no axis | `Lookup3DNorm` ($0C28C) | rows, columns, signed flag, values row by row | B |
| Word steps (128 KiB) | `LookupWordStep` | n, then n entries (key, word high, word low), keys descending | |

Fault table: see below (2GNT type D).

**2D.** The input is compared with the x values; between two points the result is interpolated
linearly, outside the range it is the first or last y. The flags byte selects the arithmetic: $80
unsigned (320 of the 353 tables), $20 signed y, $10 steps without interpolation, $40 a zero y counts
as 256. Many 2D tables are followed by unused bytes up to a 12-byte slot (five points); whether a
table may be lengthened into that space has to be checked per table.

**3D.** The row input is a *position* 0-255 spread evenly over the rows (row = position x (rows-1)
/ 256). It usually comes from a 2D scale table that converts MAP into that position: the part-throttle
tables use `PartThrottleMapScale`, the WOT tables `WotMapScale`. The column input is searched on the
stored column axis (`Lookup3D`) or is also a position 0-255 (`Lookup3DNorm`). The result is
interpolated in both directions. Sizes in this image: 17 x 17, 9 x 17, 9 x 9, 5 x 9 and 5 x 5.

**Word steps.** In the 128 KiB images EventCorrections reads five lists with `LookupWordStep`: the
first entry whose key is at or below the input (rpm above IdleTarget) gives a word, the last entry
otherwise; the two bytes go to EventCorrWork1/2. The XDFs show each entry as a row of three bytes.
The 256 KiB images use a version with 2-byte keys and 4-byte entries, not described as a table here.

**Tables reached indirectly.** `tools/caltables.py` also follows the table address when it is not
loaded right before the lookup call: through calls that keep X, from a descriptor (`LDX ff,Y` with Y
set by `LDY #base` in a loop or passed by the caller), or stored by the caller (`STX ff,Y`). Such
candidates are kept only when the bytes look like a 2D table header (1-32 points, flags $00, $20 or
$80, clear of code). Inputs then show as `?`.

A table can also be passed in Y and moved to X by `TYX` right before the lookup. 05032017AA does this for
its four base spark maps (`LDX #map; TXY; LDX #scale; ...; LDY #map2; JSR Lookup2D; ...; TYX; JSR Lookup3D`).
The walk follows Y back through calls to the lookup routines, which keep Y.

**05032017AA (2.4 turbo): vacuum and boost tables.** Almost every MAP-indexed fuel and spark lookup
compares Map with `MapBoostSplit` ($13DB). Below it, the code uses the table that matches 05293190AC.
At or above it, the code uses a second scale and table, named with the suffix `Boost`. The boost
control (`BoostControl`) builds the target `BoostTargetMap` from Baro plus a base and the smallest
`BoostAllow...` value. It then sets the wastegate solenoid duty from `BoostDuty`/`BoostDutyWot` with
air temperature and Baro factors.

The signed flag ($FF) makes the values two's complement; the source shows them as negative decimals.

## Units

The unit names in `annotations/tables.json` and in the source comments:

| Unit | Conversion |
|---|---|
| rpm32 | rpm = x * 32 |
| rpm8 | rpm = x * 8 |
| kpa | kPa = x / 2.428 (2GNT: torr = x / 0.3237); the ChryslerScanner GUI converts the live Map byte the same way (checked 2026-12-27) |
| spark | degrees BTDC = x / 2 |
| tempc | deg C = x - 128 (deg F = (x - 128) * 1.8 + 32); the ChryslerScanner GUI converts the live CoolantTemp and AirTemp bytes the same way (checked 2026-12-27) |
| tempdiff | deg C = x, a difference of two temperatures |
| sparks | degrees BTDC = x / 2, x signed (compared with signed branches) |
| volt16 | volts = x / 16.19 |
| volt51 | volts = x / 51 |
| pwus32 | microseconds = x * 32 |
| mult256 | factor = x / 256 |
| pos256 | position 0-255 over the rows of a 3D table |
| fuelcorr | fuel factor = 1 + x / 256, x signed: -128 gives 0.5, +127 gives 1.496 |
| corr128 | % change = (x - 128) * 100 / 256, x unsigned centred on 128 (factor (x + 128) / 256): 0 gives -50 %, 128 gives 0, 255 gives +49.6 % |

These are the same as in the 1995 FCC controller and as on the 2GNT pages.

## Known tables and constants

| Address | Name | Content |
|---|---|---|
| $08F8 | PartThrottleMapScale | MAP to row position, part throttle (spark and fuel) |
| $0904 | WotMapScale | MAP to row position, WOT (spark and fuel) |
| $1BFA | PartThrottleSpark | 17 x 17, rpm x MAP, spark |
| $1FAF | WotSpark | 9 x 17, signed |
| $0BF6 | PartThrottleFuel | 17 x 17, signed, fuel correction |
| $0F6C | WotFuel | 9 x 17, signed, fuel correction |
| $0B92, $0B93 | PartThrottleFuelK, PartThrottleFuelMapOffset | base pulse width constants, part throttle |
| $0B94, $0B95 | WotFuelK, WotFuelMapOffset | the same for WOT |
| $0B76 | InjectorDeadTime | battery voltage to dead time |
| $0B9E | ReturnlessFuelScale | fuel multiplier of the returnless fuel system |
| $24AB | KnockThreshold | knock sensor threshold against rpm |
| $2684 | IdleTargetRpm | target idle speed against coolant temperature |
| $19DC–$19DF | RevLimit, RevLimitActive, RevLimitAlt, RevLimitActiveAlt | resume and fuel cut thresholds for each state of `DriveFlags.5` |
| $19E1, $19E3 | SpeedLimit, SpeedLimitMinRpm | speed limiter, enabled by calibration bit $0337.5 |
| $4052 | FaultTable | 256 fault rows |

The reference rev limiter uses four consecutive bytes beginning at $19DC.
$19DB contains $FF and lies outside the rev limiter comparisons.
The 2GNT page calls the fuel tables "msec"; the code shows that they are corrections applied to a
pulse width computed from MAP (next section).

## Rev limiter thresholds by ROM

`FuelCutControl` compares the high byte of `EngineRpm`. The XDF displays
each raw byte as RPM using `X*32`. The rev limiter enters cut strictly
above the cut threshold and resumes strictly below the resume threshold.
`DriveFlags.5` selects the pair within a ROM. The application column gives
separately sourced engine or transmission information.
[ROM identification](images.md) · [FCA and Mopar application evidence](emissions-calibrations.md)

| ROM | ROM addresses | Bit 5 set, resume / cut (rpm) | Bit 5 clear, resume / cut (rpm) | Application evidence |
|---|---|---:|---:|---|
| `04887050` | $10F8–$10FB | 6048 / 6464 | 6048 / 6464 | 1996 FJ DOHC automatic |
| `04887051` | $10F8–$10FB | 6048 / 6464 | 7008 / 7200 | 1996 FJ DOHC manual |
| `05293013AC` | $110B–$110E | 6048 / 6464 | 7008 / 7200 | 1997 Talon, manual calibration |
| `05293014AC` | $110B–$110E | 6048 / 6464 | 6048 / 6464 | 1997 Eclipse, automatic calibration |
| `05007038` | $161E–$1621 | 7328 / 7424 | 7552 / 7520 | Matches Mopar Performance P5007038, DOHC manual |
| `05293148AA` | $161E–$1621 | 6560 / 6752 | 6560 / 6752 | 1998–99 Neon SOHC manual |
| `05269833AH` | $1950–$1953 | 6048 / 6464 | 7008 / 7200 | 1998 FJ, manual |
| `05269833AI` | $1950–$1953 | 6048 / 6464 | 7008 / 7200 | 1998 FJ, manual |
| `05269834AJ` | $1950–$1953 | 6048 / 6464 | 6048 / 6464 | 1998 FJ, automatic |
| `05293190AC` | $19DC–$19DF | 6048 / 6464 | 7008 / 7200 | 1999 Eclipse, manual (archive attribution) |
| `05032017AA` | $1E7B–$1E7E | 6016 / 6240 | 4128 / 4256 | Application unknown |

The bytes in each address range are ordered resume/cut for bit 5 set,
then resume/cut for bit 5 clear. `RevLimit` and `RevLimitAlt` are the
resume bytes and also have a load-calculation use. The existing ASM
symbols `RevLimitActive` and `RevLimitActiveAlt` denote the cut bytes.

On 05007038 with bit 5 clear, the stock cut byte is $EB and the
resume byte is $EC. With the strict comparisons, the first raw count
that enters cut and the minimum count that retains it are both $EC.
The comparison keeps the original bytes for every ROM.

The exact-ROM regression runs the full `FuelCutControl` routine
with both drive states, both starting limiter states, all 256 high
bytes and two low-byte values. With the speed and deceleration paths
kept inactive, 22,528 cases verified the selected address, both
published limiter bits and balanced SP. Run `python tools/rev_limit_audit.py`
with the archived ROMs. The comparison covers the 11 pinned images.
TOC/UHC have no verified image identifier in this set. The archive
includes the P5007038 match. A genuine P5007037 image is still missing.

## Table names

All 410 tables of the reference image are named by hand from the code (and checked against 2GNT
where it has them). The name says what the table does; the description in
`annotations/tables.json` (and in the catalogue and the XDF) says which routine reads it, its inputs
and where the result goes. Where the meaning of a RAM variable is still open, the name keeps its
address (`FlexLearnLimitPurgeTrim`), and readings that rest only on how the code uses a value say
"probably".

| Category | Tables | Main prefixes |
|---|---|---|
| Fuel | 115 | `Fuel`, `PartThrottleFuel`, `AccelFuel`, `AfterStartFuel`, `CrankFuel`, `FuelCut`, `Flex`, `FlexLearn` |
| Idle | 92 | `IdleTarget`, `Idle`, `Iac`, `IdleMap`, `ShiftIdle`, `ThrottleClose` |
| Spark | 78 | `Spark`, `Surge`, `TipInRetard`, `SpeedDamp`, `AcSpark`, `EgrSpark`, `Dwell` |
| Diagnostics | 36 | `Misfire`, `ExpectedMap`, `LimpRpm`, `FuelSys`, `Diag` |
| Sensors | 20 | sensor curves, `BattTemp`, `ChargeVolts`, `MapHigh`, `BaroUpdate` |
| EVAP purge | 15 | `Purge` (probable) |
| Knock | 11 | `Knock` |
| Speed control | 11 | `SpeedCtl` (probable) |
| EGR | 8 | `Egr` |
| Closed loop | 7 | `O2` |
| Cooling fan | 6 | `Fan` |
| Transmission | 4 | `TccHoldThrottle`, `TccApplyThrottle` (torque converter lock-up) |
| Other | 4 | `FieldRampFactor`, `RpmFilterAboveIdle`, `EventTimingLimit`, ... |
| Startup | 3 | `ResetCoolant` |

`tools/autoname.py` merges the hand names (`python3 tools/autoname.py hand.json`) and still gives a
**structural name** to any table found later without a hand name: the subsystem prefix (taken from
the routine that reads the table and the scheduled routine above it), then the inputs (`Coolant`,
`Rpm`, `Map`, `V0A91` for an unnamed RAM variable, ...) and a number when the name repeats. Such
entries are marked `"auto": true` and get a * in the catalogue.

## Idle and spark control

The idle air valve is driven by several routines that all end in the step routine `IacSetTarget`:

| Routine | What it does | Tables |
|---|---|---|
| `IdleRpmTarget` | idle target (`IdleTarget` ($0300,Z)): coolant table (P/N variant), additions for an rpm dip in gear, hot intake air, and a ramped target against battery temperature and run time | `IdleTargetRpm*`, `IdleTargetDip*`, `IdleTargetHotAirAdder`, `IdleBattTemp*` |
| `IdleRpmLoop` | closed loop on rpm: error term (coarse/fine, P/N), rate filter, deadband from MAP and coolant, integrator that takes opening or closing IAC steps | `IdleErrorTerm*`, `IdleRateFilterCoolant`, `IdleDeadband*`, `IdleStep*` |
| `IdleMapTargetCalc` | closed loop on MAP: idle MAP target ($031E,Z) from base, time, coolant, rpm and baro, then IAC steps against the MAP error | `IdleMap*`, `IacMap*Step*` |
| `IacBaseCalc` | base IAC position against baro and idle target, coasting target, generator field duty, A/C engagement | `IacBase*`, `IacCoast*`, `IacFieldDuty*`, `IacAcEngageAdder` |
| `IdleTargetControl`, `GearStateUpdate` | events: gear change (delay, duration, step; A/C and P/N variants), rpm droop and dip kicks, A/C clutch kick, rolling target | `IacGear*`, `IacDroop*`, `IacDipKick*`, `IacAcKick*`, `IacRoll*`, `ShiftIdle*` |
| `IacChargeStepCalc` | extra air when the battery voltage stays below the charging target | `IacChargeStep` |
| `IacCrankControl` | IAC position while cranking and in start mode | `IacCrankCoolant`, `IacRunUpCoolant` |

Spark corrections besides the base tables:

| Routine | What it does | Tables |
|---|---|---|
| `SurgeControl`, `SurgeFilters` | driveline surge: a staged retard from rpm acceleration and jerk (band-passed segment rpm), weighted by gear (rpm/speed ratio), MAP rise and coolant | `Surge*` |
| `TipInSparkControl` | tip-in retard near idle against throttle rise and air temperature | `TipInRetard*` |
| `SpeedDampControl` | low-speed surge damping: P, D and I terms on the deviation of rpm from an expected rpm for the vehicle speed | `SpeedRpmRef*`, `SpeedDamp*` |
| `IdleSparkCalc` | idle spark against the idle rpm error | `IdleSpark*` |
| `AcSparkRate`, `AcClutchSpark` | spark compensation around A/C clutch engagement | `AcEngageSpark*`, `AcClutchSpark*`, `AcSpark*` |
| `O2SparkTrimCalc` | spark change against the short-term fuel trim deviation | `O2SparkTrim*` |
| `EgrSparkCalc` | addition with EGR active (17x17) | `EgrSpark` |
| `DwellLookup` | coil dwell against battery voltage | `DwellBattery*` |

Knock control learns a noise level per rpm band (`KnockNoise*`), runs above a MAP threshold
(`KnockMapThreshold*`) and limits the retard by rpm and MAP (`KnockRetardMax*`, `KnockRetardLimit`).

Several of these readings rest on how the code uses a variable rather than on a document: the
battery temperature (`BatteryTemp` ($0A5A,Z), used for the charging target), the generator field duty (`FieldDuty` ($032E,Z),
a duty count of CS2 input $106E bit 5) and the A/C sensor (`AcSensor` ($0A88,Z), probably A/C
pressure) are inferred this way.

## Constants and option bits

`tools/constants.py` finds every byte or word the code reads directly with extended addressing and
that is not part of a table: 1,449 of them in 05293190AC (1,264 bytes, 181 words, 4 longs; two more,
the row counts after `FaultStatusMap`, are named by hand because the code reaches them through X), among
them 21 option bytes tested with `BRSET`/`BRCLR` (120 bits used). They are kept with the tables in
the `scalars` of `annotations/tables.json`, so the sources show `CMPA >IdleCoolantMin` instead of
`CMPA $2853`, the catalogue lists them with value and physical value, the XDF has them as constants
(and every option bit as a flag), and the port carries them to the other images (from 239 in family
A to 1,404 in family E).

All 120 used option bits are described in `annotations/bits.json`. The polarity was read from the
code: most bits switch a function on (`BRCLR` skips it when the bit is clear), a few switch it off
(for example $033A.7 skips the idle flare check, $0328.0 the SKIM handling). Bits that only pick one
of two code paths without a clear purpose are described as "selects a branch in ...". Settled ones
include $032C.7 closed loop off, $032C.6 flex fuel, $032E.6 manual transmission, $032E.2 PCI bus
instead of CCD, $032F.7-4 the O2 sensors fitted (upstream 1 and 2, downstream 1 and 2) and
$033F.7-4 the matching heater monitors. The XDF puts the text in the description of each flag.

For each constant the script looks at how it is used: what the register held before the compare,
add or subtract (`LDAA >CoolantTemp,Z` then `CMPA $2853`), or what a loaded value is compared with
or stored into. That gives the unit (temperature, rpm, kPa, volts) and a structural name: the
prefix of the tables of the same routine or the subsystem, the variable, and the role (`Thresh` for
a compare, `Adder`, `Offset`, `Factor`, `Init` for a value stored into RAM, `Value` otherwise),
numbered when repeated. All 1,451 constants now have hand names from the code that reads them;
where the purpose is not certain the description says "probably". The structural name and the *
in the catalogue remain only for constants found in a new image and not yet named. Word rpm values use the unit `rpmw` (rpm = x / 8).

The option bytes at $0328-$0340 are global configuration. The bits identified so far, with their
state in 05293190AC:

| Byte | Bit | Name | Set |
|---|---|---|---|
| $032B | $20 | `SparkCalcHookOn` | 0 |
| $032B | $40 | `DwellBatteryOn` | 0 |
| $032C | $40 | `FlexFuelOn` | 0 |
| $032D | $20 | `AcClutchLogicOn` | 1 |
| $032E | $40 | `ManualTransmission` | 1 |
| $0330 | $01 | `BattTempModelOn` | 0 |
| $0330 | $04 | `BattTempCurveAlt` | 0 |
| $0330 | $20 | `TipInAirTempCheck` | 1 |
| $0331 | $80 | `AcPressureSensor` | 0 |
| $0335 | $04 | `EgrSparkScaled` | 0 |
| $0337 | $01 | `IdleDipKickMode` | 0 |
| $0337 | $10 | `SurgeSparkOn` | 1 |
| $0337 | $20 | `SpeedLimitOn` | 0 |
| $0337 | $40 | `SpeedDampOn` | 0 |
| $0337 | $80 | `EventSparkOn` | 0 |
| $0338 | $02 | `FieldControlAlt` | 0 |
| $0338 | $04 | `FuelEventOffsetAlt` | 0 |
| $0339 | $01 | `TipInRetardHold` | 0 |
| $0339 | $04 | `PurgeDutyAltClosed` | 0 |
| $0339 | $08 | `PurgeDutyAltOther` | 1 |
| $033A | $10 | `AcSparkOn` | 0 |
| $033D | $08 | `IacCoastOff` | 0 |

`ManualTransmission` set means the P/N switch is ignored (the idle and spark P/N variants are never
used), which fits the manual 05293190AC.

## Fuel pulse width

`CalcFuelPulse` ($11F40) runs from the input-capture 1 interrupt, that is on every reference
event:

1. Part throttle or WOT is chosen by `FuelModeFlags` ($0771,Z) bit 5; this selects the constants, the scale table
   and the fuel table.
2. Base pulse width = (Map - MapOffset) x (256 + K) / 16, or zero if MAP is below the offset. With
   calibration bit $0337.2 set, MAP is first raised to the lowest point of the part-throttle scale.
3. The fuel table gives a signed value v (rows by MAP through the scale table, columns by
   `EngineRpm`, whose high byte is rpm / 32); the base is multiplied by 1 + v / 256.
4. `BaroFuelAdder` ($080E,Z) is added and the result is stored in `FuelPulse` ($07E2,Z) and `Temp4F6` ($04F6,Z).

So the fuel tables work like a volumetric-efficiency correction on a linear MAP model, with the
two constants setting the slope and the zero point. Dead time, temperature and other corrections
are applied elsewhere (stage 5).

`InjectorDeadTime` is looked up with `BatteryVolts2` ($0A51,Z) as input. 2GNT lists a fix that changes this to
`BatteryVolts` ($0A50,Z) (`BatteryVolts`); who writes $0A51 has not been checked yet.

Units (2026-12-27): `FuelPulse` and `BaroFuelAdder` count half a count of the injector timer;
`FinishFuelPulse` halves the product of `FuelPulse` and the fuel factor (8.8, $0100 = 1.0) into
`FuelPulseBank1`, and `StartInjectorPulse` writes that plus the dead time into the timer of the CS2
chip. The timer count is taken as 4 µs (inferred from the FCC, whose dead time table on 5007033 gives
the same counts as `InjectorDeadTime` on 05269854); the `pwus32` unit above follows from it. Details and
the scope check that is still open: [fuel-logging.md, Scales](fuel-logging.md#scales).

## Fuel corrections

Besides the base pulse, the code builds these corrections (names as in the source):

| Part | Routine | Tables | Result |
|---|---|---|---|
| Warm-up enrichment | `WarmupFuel` | `WarmupMapCoolant` (MAP x coolant), `WarmupMapCoolantLowSpeed` (below a vehicle speed), `WarmupRpmCoolantIdle` (throttle closed), `WarmupCoolantAdder` (WOT), factors for baro, run time and rpm | `WarmupFuelFactor` ($07E4,Z) |
| After-start decay | `WarmupFuel` | `AfterStartTimeScale`, `AfterStartDecay` (time since start x cranking coolant) | part of the warm-up factor |
| Cold-soak | `WarmupFuel` | `ColdSoakMapCoolant`, used when the coolant at start is close to `BatteryTempStart` ($0A5E,Z) | `ColdSoakMap` ($07E7,Z) |
| Cranking | `CrankFuel` | `CrankBasePulse` (ethanol x cranking coolant), reductions against rpm, `CrankDecayIndex` ($0769,Z) and baro, each weighted by coolant; `CrankVacuumFactor` | `CrankPulse` ($0766,Z) |
| Throttle tip-in | `TipInFuelControl` | `TipInMatrix` (9 x 9, rows by throttle opening, columns by throttle step), coolant, air temperature and baro factors | `TipInFuel` ($07C6,Z) |
| MAP-rate and throttle-rate enrichment | `AccelEnrichFactors` | `AccelMapGainCoolant`, `AccelTpsRateLimit`, `AccelTpsCoolantFactor`, baro terms, `AccelRpmFactor` | `AccelMapGain`, `AccelTpsFuel`, `AccelFactor` |
| Deceleration enleanment | `DecelLeanControl` | `DecelLeanAirflow` (rpm x throttle), coolant, time, rpm, MAP and baro factors | `DecelLeanFuel` ($07C2,Z) |
| Deceleration fuel cut-off | `FuelCutControl` | `DecelCutMapThreshold`, `DecelCutDelay`, minimum rpm against coolant; rev and speed limits | `FuelModeFlags2` ($0770,Z) flags, `DecelCutRpmFactor` |
| Deceleration fuel reduction | `DecelFuelRampControl` | `DecelMapRpmLimit` (MAP x rpm) | `DecelFuelFactor` ($077A,Z) |
| WOT enrichment over time | `WotEnrichControl` | `WotTimeEnrichMax` | `WotTimeEnrich` ($07AA,Z) |
| Idle enrichment | `IdleEnrichment` | run time, ethanol x start air temperature, engine-off time | `IdleEnrichFactor` ($07DA,Z) |
| Hot-engine enrichment | `HotEngineEnrichCalc` | `HotEngineEnrich` | `HotEnrich` ($0811,Z) |
| Air temperature | `FuelCorrections` | `FuelAirTempCorr` with rpm and MAP weights | multiplies the fuel |
| MAP and throttle filters | `MapTpsFilters` | filter coefficients for rising and falling MAP and throttle against start coolant | `MapFilterCoef`, `TpsFilterCoef` |

**Flex fuel.** The program supports flexible-fuel vehicles: `FlexSensorCheck` checks the fuel composition
sensor (`FlexSensorRaw`, $0A8E,Z) and the flex-fuel learning code (`FlexLearn...`, around
`FlexLearnMain`) learns the ethanol content from the oxygen-sensor trims (`FlexEthanolLearned` $0197,Z,
0-170, and `FlexEthanol` $0198,Z). The ethanol content then selects rows in the `Flex...` fuel and
spark tables and in the cranking table. Calibration bit $032C.6 enables it; in 05293190AC (a
gasoline car) the flex tables are neutral.

## Fault monitors

Monitors report through two routines: `ReportFault` ($245CC) counts a failed test and sets the
fault bit, `ReportPass` ($24160) counts a passed one and clears it; both take in Y the row of
`FaultTable`. Following `LDY #row` before these calls gives the code each routine reports
(`tools/constants.py` adds it to the descriptions of the constants the routine reads):

| Routine | Codes | Test |
|---|---|---|
| `Reset` | P1602 | PCM not programmed |
| `BusTimeoutCheck` | P1687, P1695 | no cluster / body bus messages |
| `ChecksumCheck` | P0601 | checksum |
| `VacuumLeakMonitor` | P1299 | vacuum leak (expected MAP against throttle and rpm) |
| `MapKeyOnCheck, MapCircuitCheck` | P0106, P0107, P0108 | MAP rationality, low, high |
| `O2ShortHighCheck` | P0132, P0152 | upstream O2 high, banks 1 and 2 |
| `PurgeSolenoidCheck` | P0443 | purge solenoid circuit |
| `EgrPositionMonitor, EgrSolenoidCheck` | P0405, P0406, P0403 | EGR position sensor low and high, EGR solenoid circuit |
| `WotLeanMonitor` | P1298 | lean at WOT |
| `FlexFaultReport` | P1496 | 5 V supply low |
| `TransMilRequest` | P0700 | transmission control |
| `TccMonitor` | P0740 | torque converter clutch (rpm/speed ratio does not drop at lock-up) |
| `O2DownCircuitCheck` | P0137, P0138, P0157, P0158 | downstream O2 low/high, banks 1 and 2 |
| `FuelSenderMonitor` | P0460, P0462, P0463 | fuel level sender stuck, low, high (analog $0A92) |
| `BrakeSwitchMonitor` | P0703 | brake switch performance |
| `PnSwitchMonitor` | P1899 | P/N switch stuck |
| `O2NoActivityCold` | P0131, P0151, P0137, P0157 | low O2 signal after a cold soak |
| `O2ActivityWarm` | P0134, P0154, P0140, P0160 | inactive O2 sensors in the warm check |
| `PspSwitchMonitor` | P0551 | power steering pressure switch |
| `MapIdleChangeCheck` | P1297 | no MAP change between start and idle |
| `TpsMapRationality, ProcessThrottle` | P0121, P0122, P0123 | throttle sensor rationality, low, high |
| `VssMonitor` | P0500 | vehicle speed sensor (load without speed) |
| `CamSensorMonitor, CamCrankSyncMonitor` | P0340, P1391 | cam sensor, intermittent cam/crank |
| `CamCrankRelation, CamCrankMeasure` | P1390 | cam/crank relation (timing belt skipped) |
| `LdpSolenoidCheck` | P1495 | leak detection pump solenoid |
| `ProcessCoolantTemp, ProcessAirTemp` | P0117, P0118, P0112, P0113 | coolant and air temperature sensors low/high |
| `BatteryTempSensorCheck` | P1492, P1493 | battery temperature sensor high/low |
| `FlexSensorCheck` | P0176, P0178, P0179 | fuel composition sensor |
| `SriMileageStore, EepromWriteService` | P1697, P1696 | SRI mileage not stored, EEPROM write denied |
| `CatTempMonitor` | P1482, P1483, P1484 | catalyst temperature sensor low/high, catalyst overheat (input $0A8E, shared with the flex sensor) |
| `MtvCheck` | P1289 | manifold tune valve |
| `CcdReceive, PciReceive` | P1685 | SKIM invalid key |

Misfire, catalyst, O2-sensor, EVAP-leak and purge-flow monitors report through their own state
machines; their constants are named after the monitor (`Misfire...`, `CatMon...`, `O2Mon...`,
`Ldp...`, `PurgeMon...`).

The P0176 test of `FlexSensorCheck` changes one earlier reading: `FlexSensorRaw` ($0A8E,Z), read as the fuel level,
is the fuel composition sensor input (now `FlexSensorRaw`), and the P1697 test shows that the
word at `SriMileage` ($000D,Z) is the SRI (service reminder) mileage (`SriMileage`).

## Fault table

`FaultTable` ($4052) has 256 rows of 10 bytes:

| Byte | Content |
|---|---|
| 0 | row number |
| 1 | trigger count |
| 2 | blink code (BCD, as flashed by the check-engine lamp) |
| 3 | attribute bits |
| 4, 5 | mask and byte offset of the fault bit in the fault bit array |
| 6, 7 | P-code (BCD): $03 $40 = P0340 |
| 8, 9 | unused (zero) |

83 rows carry a P-code; the list is in the catalogue. Codes for cylinders 5 and 6 (P0205, P0206,
P0355) are present, so the program also covers six-cylinder engines.

## OBD monitor table and condition lists

`ObdMonitorTable` ($20000, in the code area) has 16 rows of 20 bytes, one per OBD monitor, read by
`ObdMonitorMain`: the record offset, the monitor status byte (`MonStatus*`), the run period (low
six bits of byte 5, tested against `MainLoopCounter`), the fault table row of the monitor's P-code,
the addresses of three condition lists, and the result byte and bit. The rows show which status
byte belongs to which code: `MonStatusCatBank1/2` are the catalyst monitors (P0420, P0432),
`MonStatusO2Resp1/2` the O2 response monitors (P0133, P0153), `MonStatusO2Sensor1-4` the heater
monitors (P0135, P0155, P0141, P0161), and the fuel system monitors give P0171/P0174 for "too lean"
(adaptive at its upper limit) and P0172/P0175 for "too rich". The fuel system routines and
constants were renamed after this (`FuelSysTooLean*`, `FuelSysTooRich*`).

`ConditionTable` ($20B1C) checks such a list: a count, then 4-byte entries of RAM offset, test and
mask or threshold. Test 0 needs all masked bits clear, test 2 needs all masked bits set,
test 4 needs the unsigned value strictly above the threshold, and test 6 strictly below it.
Equality fails both numeric comparisons. The check returns CCR Z=1 if every entry holds (including
an empty list), and Z=0 on the first failure; callers branch on BEQ/BNE. The four dispatch
slots are 0, 6, 12, 18 bytes, indexed by test codes 0, 2, 4, 6. The fourth slot is a JSR
into the previously undecoded `CMPA $03,Y; BCC` sequence (bytes 58 03 B4 00).
Entry addresses (ConditionTable / ConditionBelow): 04887050 $1F90C/$1F976,
05293013AC $1F9DA/$1FA44, reference 05293190AC $20B1C/$20B86.
Legacy labels `ConditionBitSet` and `ConditionBitsClear` actually implement all-clear and
all-set respectively; canonical names are `ConditionBitsClear` and
`ConditionBitsAllSet`. This is a naming correction, not a change in firmware behavior. The 48 lists lie in bank 0
between $33CA and $4015 and are laid out in the source with each entry decoded, for example
`CatBank1Conds1`: the catalyst monitor runs only while none of 19 bytes of stored faults (`FaultMem*`,
about 70 P-codes) are set. These lists are calibration: changing them changes which faults suspend
which monitor.

Two more data blocks of bank 0 are laid out with their entries decoded. `FaultStatusMap` ($758C,
44 rows of 10 bytes) ties a fault table row to a monitor status byte and bit, and for the 22
two-failure descriptors (rows 11–32 starting at $75FA), `ObdFaultReport` uses a second pair.
`FaultTwoTripRows` at $7746 stores the count ($16). `ObdPriorFailSwitch`, `ObdPriorFailO2` and
`ObdPriorFailMisc` hold prior-failure flags. `SwitchMonFlags`, `O2MonFlags` and `ObdResultMisc` hold
monitor results (set = failed). The bits have P-code annotations (P0740,
P1899, P0703, P0500, P1294, P0125, P1281, P0551, the O2 and fuel level codes). `BitCollectMaps`
($713B, 29 maps of 32 bytes) are the input of `CollectBits`: eight entries of RAM offset, mask and
output bit build one byte, for the switch inputs and for the status bytes the SCI and bus messages
send.

Lists of RAM addresses in the code banks are laid out with each word named: the EEPROM map
(`EepromShadowMap`, $38448: EEPROM word and the RAM copy), the descriptors of the O2, O2 heater,
downstream O2 and catalyst monitors, the OBD record pointers, the CCD transmit rotation and eight
lists the SCI diagnostic service probably sends from (`DiagDataList1-8`).

## Tools

```sh
python3 tools/caltables.py roms/05293190AC.bin        # list the tables found
python3 tools/catalogue.py roms/05293190AC.bin docs/catalogue/05293190AC.md
```

`tools/caltables.py` finds the lookup routines by the bytes of their code, so it also works on the
other 256 KB images: 397 tables in 05269833AH, 404 in 05269833AI and 05269834AJ, 462 in
05032017AA. The 128 KB families use different
lookup code and are a stage 5 topic. Names and units come from `annotations/tables.json`, which
applies only to the reference image.

## Open points

- Some table names rest only on how the code uses a value (battery temperature, generator field
  duty, the A/C sensor, `FuelLevelScaled` ($019C,Z) as probably the fuel level; purge, EGR and speed control as
  subsystems). Checking them on a running car would settle them.
- Every RAM offset the code reaches through Z has a name (1,809 offsets), and so do the 62 used
  registers of the CS2 chip. About 1,140 of the RAM names were given by reading the code, including
  the fault bit arrays FaultSet00-1B and FaultMem00-1B, the stored fault list and the monitor status
  and freeze-frame bytes; flag bytes whose bits serve several subsystems have neutral names, and
  1,192 bits of 214 bytes are described in `annotations/bits.json`. The other offsets (about 670),
  each used only a few times, carry a name made of the routine group that uses them and the offset,
  for example `PurgeFlow5B4` or `ClosedLoop724`: a work variable of that code whose exact purpose is
  not pinned down. The `ObdRec` names mark bytes of the OBD record area that only the code-clearing
  routine touches.
- The seven lookups whose table address comes from a pointer, not from `LDX #` (for example at
  $146E4 and $1974A), are not followed yet.


## Separate Family A SOHC calibration 05269854

See [854 catalogue](../catalogue/05269854.md), [option branch inventory](05269854-option-xrefs.md), [additional option readers](05269854-option-readers.md), [descriptor masks](05269854-option-descriptors.md) and [ADC/CCD input trace](05269854-adc-ccd.md). The reference-image addresses and units above are not automatically applicable to 854.

## Rolling deceleration reference RPM

On the eleven checked stock ROMs, the rolling update selects the greater of `IacDecelTargetMax` and `IdleTarget` as the lower bound for the deceleration reference RPM. The legacy symbol remains in the catalogue and XDF. [Stock MAIN-74](https://github.com/DDex89/neon-sbec3-firmware/blob/65ce3c1/docs/en/main73-adaptation-admission-cadence.md)

## Documentation audit checklist (TODO 118-120)

Cross-project quick pass, 2026-12-20 (ReCore dinofuel-128k, neon-sbec3-firmware, turbonator-wiki 9b60711). Scripts were run locally and not committed; generated catalogues are excluded because they are produced from the annotations.

| Check | Scope | Result | Status |
|---|---|---|---|
| Spark, dwell and timing names followed by a $ address in prose | Markdown of all three repositories, DokuWiki pages | 9 pairs flagged; all are write sites of SparkValueD0F/SparkAdvanceD11 in a table of write sites, or 05269854 notes. No wrong address. | done |
| Idle, IAC and dashpot names followed by a $ address in prose | same | 7 pairs flagged; all are instruction or jump-table addresses in race and integration notes (for example the corrected 1996 IacTestToggle note). No wrong address. | done |
| Spark and idle names in prose missing from the annotations | same | only family wildcards (IacGear*, IdleMap*, IacCoast*) and documented old names in rename notes (IdleMapAcAdder -> IdleMapPsAdder, IdleTargetRpmPN -> IdleTargetRpmDrive, IacAcRequestAdder -> IacPsSwitchAdder) | done |
| Units and bit meanings of spark and idle items | tables and flags | not checked in this pass (part of the full per-bit review) | open |
| Spark table names and axis units (2026-12-20) | every Lookup2D/Lookup3D read in the 22 spark routines of 05007038 and 21 of 04887050 (05293013AC the same as A), compared in order with 05293190AC; units compared with the reference where the input is the same | Wrong names: on A, B and C the table read in TipInSparkControl with ThrottleRise is named `TipInRetardAirScale` (A $19B8, B $19D0, C $1C7E) but is the tip-in retard itself (these families have no air-temperature row scale; 2D against ThrottleRise instead of the reference 3D), and the unnamed table read instead of it while a knock retard is active (A $19D5, B $19ED, C $1C9B) is TipInRetardKnock; on A/B the knock table is chosen while KnockRetard bit 7 is set, on C while KnockRetard is non-zero as in the reference. Units: same input as the reference but x raw on A/B $1A1F AfterStartSparkCoolantWeight and C $19DC CoolantSparkMap, $1A82 AfterStartSparkCoolant, $1A98 AfterStartSparkCoolantWeight, $1D6A SurgeRetardCoolantFactor (tempc) and C $42D3 DwellVoltsScale (volt16). Not errors: A/B read MisfireCoolantLoadScale in SurgeControl where the reference has its own SurgeMapScale (one shared table on A/B); A/B have no KnockRetardCalc, O2SparkTrimCalc or SpeedDampControl lookups; C has no EventSparkControl or FlexSparkCalc. Owner decision 2026-12-21: fixed in neon-sbec3-firmware 062ce46 and mirrored here: A $19B8 / B $19D0 / C $1C7E TipInRetard (y spark), A $19D5 / B $19ED / C $1C9B TipInRetardKnock, x units set on the six tables; sources, XDF (0 errors), catalogues and diff reports regenerated; 9 images byte-identical in neon, 8 here. The 05269854 calibration research files of group 03 still name A-code $19B8 TipInRetardAirScale (ECU-Test-Bench task). | done |
| Idle table names and axis units (2026-12-21) | every Lookup2D/Lookup3D read in the 13 idle routines of 05007038 and 14 of 04887050 (05293013AC the same as A), compared in order with 05293190AC; inputs of the port-flagged tables read by hand | Unnamed tables with a clear match: GearStateUpdate chooses with DriveFlags bit 5 (and on C EquipmentFlags bit 5) exactly as the reference ShiftIdleRateCoolant group: C $22D0/$22D8/$2284/$228C are ShiftIdleRateCoolantPN/PNAtx/ShiftIdleRateCoolant/Atx, A $1F9C/$1F76 and B $1FC1/$1F9B are ShiftIdleRateCoolantPN/ShiftIdleRateCoolant (no Atx split); C $20EF is IacCrankCoolant (cranking branch, CoolantTemp; the run-up branch uses a constant $20EC instead of IacRunUpCoolant). Family tables with no reference counterpart (left unnamed, described here): the IdleRpmTarget adder against Count3s (A $1E00, B $1E1B, only while EngineStateFlags bit 7 is clear) or RunTime (C $2120), added to the target where the reference compares IdleTargetDipLimit; C $2090/$20A8/$209C/$20B4 (IdleErrorNet to $01B5), A $1D70 (to $0696), A $2174 (IdleTarget to Scratch4), A $2206 (Baro, IdleTargetControl). Units: 28 family C idle tables are flagged by the port as "read here with another input" and carry x raw, but each is read with the same RAM variable as the reference (CoolantTemp, BatteryTemp, SegmentRpm, Baro, Map, IacAcKickMapLatch); the port compares inputs through its automatic reference-to-image RAM pairing, which does not give the hand-named addresses (for example C CoolantTemp $000C), so the flag is false. The same cause explains the raw units fixed by hand on fuel and spark. Owner decision 2026-12-21, done in neon-sbec3-firmware b9a5857/ddaa616 and mirrored here: the ShiftIdleRateCoolant group and C IacCrankCoolant are named; `tools/port.py` now rechecks every 'another input' flag against the final RAM names (hand names included) and restores the reference x unit when the input has the reference input's name, or when the table has one input and every one-input 2D reference table reading a variable of that name uses that unit. Restored units: 43 on each family C image, 3 to 5 per A/B image, 30 on 05032017AA, 2 on 05269834AJ; no other field changed. Still flagged and correct: A/B ResetCoolantInit/ResetCoolantInit2 (battery-temperature and charge tables, outside idle). All ports, sources, XDF (0 errors), catalogues and diff reports regenerated; 9 images byte-identical in neon, 8 here. | done |
| Tables in structurally different routines and the purge duty names (2026-12-21) | Routines whose table reads differ from the reference (25 on A, 24 on B, 22 on C): every table still generic was read in its code and named by role; purge duty selection checked on every image | Fixed in neon-sbec3-firmware 22c9a2a and mirrored: A/B/C/05269854 named (flex, fuel sender, misfire, speed control, TCC hold/apply by ControlFlags943 bit 5, idle run-time adder, drive baro factor, reset coolant, lean purge limit); the reference had PurgeDutyPart/PurgeDutyClosed swapped (corrected, all images); O2SparkTrimCalc raw address left, not a table | done |
| Units against readers (2026-12-23) | `tools/xdf_limits.py --units` on all 11 generated images: every item compared with or stored to a RAM variable, grouped by that variable, against the unit most of the group carries (scratch bytes left out); each finding then read in the code | Units added where the item is compared with a variable of a known unit and the reference or the other items agree: A and B (04887050/051, 05293013AC/014AC) EgrMapMinRpm y kpa (compared with Map), CoastRpmThrottle y rpm32 (SegmentRpm), BatteryTempAlternateCurve/BatteryTempDefaultCurve y tempc (stored to BatteryTemp), EgrMonVacuumMin kpa, O2HeaterVoltsMin volt16 (BatteryVolts2), FieldRampRpmMin rpm32, FanAfterRunCoolantMin tempc; C O2HeaterVoltsMin volt16. Reference fixes that reach every port: VssCheckVacuumRpm y kpa; IacStartBaro y kpa with a corrected description (its result is the learned idle MAP IdleMapLearned, checked against IdleMapLearnedMin/Max, not an idle air position). One wrong name: 05269833AH $1B61 was ported as AfterStartSparkBaroMin, but AfterStartSparkCapCalc compares CoolantTemp with it (AH has no barometric check there); renamed AfterStartSparkCoolantMin, tempc (05269833AI and 05032017AA have both constants, read correctly). After the fixes the check finds no mismatch and no raw item on any image; the report lists it per image in [xdf-limits.md](xdf-limits.md). All ports, sources, XDF (0 errors) and catalogues regenerated; 9 images byte-identical; entry limits unchanged. | done |
| Derived limit findings read by hand (2026-12-23) | the 12 items whose `tools/xdf_limits.py` findings come after arithmetic or are mixed, on all 11 images, read in the code (CPU16RM for the division instructions) | Hand limits: RevLimit/RevLimitAlt 1..255 (CalcLoadValue divides by Baro*RevLimit with EDIV, which takes the divide-by-zero exception; FDIV and IDIV give IX = $FFFF instead), SpeedCtlCancelStep and SpeedCtlTapUpPulse 0..127 (the servo command SpeedCtlServoCmd is sign-magnitude, bit 7 vent), ChargeVoltsBattTemp 216..255 on B (cut after ChargeVoltsOffset, now named at B $0666, volt16), CoolantSlowOffset signed with unit tempdiff (BITB #$80/NEGB). No limit needed: IacRollFactorAcSensor/BattTemp (offset-binary factor; new unit corr128), O2VoltageScale, PurgeFuelBase, EgrExhaustPressRef, PurgeFlow. Decisions in `annotations/xdf_limits.json` (hand, reviewed) and in [xdf-limits.md](xdf-limits.md); [tunerpro.md](tunerpro.md#entry-limits). Regenerated as above; 9 images byte-identical; automatic limits unchanged. | done |
| Entry limits for 05269854 (2026-12-24) | `tools/xdf_limits.py` on the 12th image; its derived findings checked against the hand review (same code addresses as 04887050); calcheck on stock and on an edit with RevLimit 0 | 33 automatic limits in `annotations/xdf_limits.json`; the hand limits apply by name; calcheck rejects the RevLimit 0 edit. Not in the published `xdf/05269854.xdf` (pinned) nor in the generated research candidate: the candidate's full-geometry check compares z-axis type flags, and 12 tables limited to 0..127 are shown signed (open, owner decision, [TODO](../../TODO.md)). [xdf-limits.md](xdf-limits.md#05269854) | done (XDF part open) |
| Display of items read signed (2026-12-24) | owner decision of 2026-12-24 after the 05269854 geometry check failed on the signed display of tables limited to 0..127; tools/xdf.py signed_override | An item read signed is shown signed only when its range includes negative values; tables limited to 0..127 keep the stock type (9-12 per image, [tunerpro.md](tunerpro.md#display-of-items-read-signed-2026-12-24)); limits, calcheck and the one-sign check unchanged; 11 XDFs regenerated, xdfcheck 0 errors. The 05269854 research candidate regenerated with the limits then still fails its geometry check on 3 tables that need a sign (HighSpeedSparkRpm, SurgeJerkRetardOpen, IacGearStepCoolantPNAtx), so it stayed as committed until the manifest corrections of the next row. | done |
| 05269854 research XDFs: corrections and current check (2026-12-24) | owner approval 2026-12-24; the three tables whose range needs a sign, read in the code; the research identity test of 2026-12-12 | Manifest corrections recorded next to the discovery-24 manifest (which stays unchanged) for HighSpeedSparkRpm, SurgeJerkRetardOpen and IacGearStepCoolantPNAtx (type signed); the geometry tools apply them and refuse a correction that does not match its manifest or old value. The generated candidate regenerated with the entry limits passes the full geometry check (347 of 347), the 30 mutation cases, envelope and xdfcheck (765 elements, 0 errors). New `tools/test_research_xdf_current_05269854.py` in CI (pins, corrections, candidate equals `tools/xdf.py` output, geometry, envelope, xdfcheck; 12 checks); the identity test is marked as the historical record of 2026-12-12. [05269854-generated-xdf-candidate.md](05269854-generated-xdf-candidate.md#files-entry-limits-and-checks-2026-12-24) | done |
| 05269854 units against readers (2026-12-24) | `tools/xdf_limits.py --units` on 05269854; each finding checked against the items of 05269854 already in that unit | 8 units added in `annotations/ports/05269854/tables.json`: BatteryTempDefaultCurve/AlternateCurve y tempc (BatteryTemp $0315 is compared with EgrBattTempMin and PurgeTestBattTempMin, already tempc here; replaces the note "not separately qualified"), EgrMapMinRpm y kpa (Map, 6 kpa items), EgrMonVacuumMin kpa and VssCheckVacuumRpm y kpa (ManifoldVacuum, as LdpVacuumMin and MapCheckVacuumMinAlt), IacStartBaro y kpa with the description of the reference (IdleMapLearnedMin/Max are kpa), FieldRampRpmMin rpm32, FanAfterRunCoolantMin tempc. The unit check now finds nothing on 05269854; source regenerated byte-identical; generated candidate regenerated (current check 12/12). | done |
| Live scales against ChryslerScanner (2026-12-27) | the conversions the ChryslerScanner GUI applies to the SCI `$14` answers of the stock 05269854, read off its Diagnostics table | ChryslerScanner GUI v0.16.8 (FW v0.8.9, HW v2.1.0) on the owner's stock 05269854, 2026-12-27, SCI engine `$14` table: `$14 0B` (Map `$032B`) = `$5C` shown as 37.9 kPa (92 / 2.428 = 37.89); `$14 05` (CoolantTemp `$0333`) = `$DF` shown as 95 °C (223 − 128); `$14 1B` (AirTemp `$0311`) = `$ED` shown as 109 °C (237 − 128); the raw channels as volts = x × 5 / 255: `$14 06` CoolantRaw `$7B` = 2.411 V, `$14 1C` AirTempRaw `$5D` = 1.823 V, MAP sensor voltage (`$14 40`, a special routine) `$4D` = 1.509 V. Map, CoolantTemp and AirTemp use the kpa and tempc conversions of this table. These are the scanner's formulas, not a measurement on the sensors: the raw bytes are the ones the scanner converts, and its conversions match ours. FuelPulse (ms) is not shown by the scanner and stays open. | done |
| Fuel pulse units (2026-12-27) | 05269854 code: `StartInjectorPulse` (timer write), `FinishFuelPulse` (`TED`, `RORD`, `ADDE Temp4F4`, `RORE` at $07A22; same code on 04887050 and 05293013AC), `CalcDeadTime` (× 8); CPU16 model run of `FinishFuelPulse`; dead time tables of 05269854 and FCC 5007033 | FuelPulse 1000 with the factor $0100 gives FuelPulseBank1 500 in the model, so FuelPulse is in half timer counts. Dead time counts at 6.1/8.9/12.1/14.2/15.9 V: 05269854 808/376/216/160/120, FCC 5007033 804/376/216/160/120: the same unit as the FCC injector timer, taken there as 4 µs. Result: `fuel_pulse` ms ≈ raw × 0.002, `bank1_pulse` ms ≈ raw × 0.004 (`sci_peek.py log` writes both `_ms` columns). The ChryslerScanner GUI uses raw / 256 ms for Injector pulse width 1 (3.906 µs per count). The µs per count is not measured: scope on an injector output (bench). | done (units from the code); µs per count open |

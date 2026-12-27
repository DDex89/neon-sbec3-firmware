# TunerPro definitions

Russian version: [../ru/tunerpro.md](../ru/tunerpro.md).

`xdf/<part number>.xdf` is a TunerPro definition for the original eleven images, generated from
the annotations by `tools/xdf.py`. Open the matching `.bin` in TunerPro and select the XDF of the
same part number: addresses differ between families, and the row labels are computed from that
image.

**Status: generated, not yet tried in TunerPro.** The files are well-formed XML (checked by CI) and
follow the XDF 1.60 layout that other generators use, but the layout of the 2D tables (interleaved
x/y pairs, read with a 16-bit stride) and the category numbering have not been checked in the
program yet. Please report what does not open or shows wrong values.

## Additional SOHC image 05269854

The [854 definition](../../xdf/05269854.xdf) now contains 37 entries: six tables, four limiter thresholds and 27 reviewed option flags at 11 ROM addresses. [OPTIONS-XDF-10](../catalogue/05269854.md) integrates the ROM-specific port dictionary into stock_xdf_options.py. The original ten item nodes are unchanged. Source-mask, identifier and metadata checks were completed; the expanded file has not yet passed the exact-ROM xdfcheck.py or a TunerPro session. The earlier 314-item coverage warning describes the original ten-entry XDF, not a newly measured residual.

## What is in it

| Category | Content |
|---|---|
| Fuel | main and WOT fuel tables (as % change of the MAP-based pulse width), MAP scales, dead time, baro and air-temperature corrections, acceleration, after-start and cranking enrichment, fuel cut-off |
| Spark | main and WOT spark (degrees), corrections, dwell |
| Knock | knock control |
| Idle | idle speed control, including `IdleTargetRpm` |
| Closed loop | oxygen-sensor feedback |
| Sensors | thermistor curves, throttle limp-in, sensor processing |
| Diagnostics | misfire monitor and other OBD monitors |
| Speed control | cruise control (probable) |
| Cooling fan | radiator fan, relay and PWM variants |
| EGR | EGR control (probable) |
| A/C | A/C clutch control (probable) |
| EVAP purge | purge control and vapour learning (probable) |
| Startup | values set at reset |
| Options | option bytes $0328-$0340, one flag per bit used |
| Faults | `FaultTable`: one row per fault, P-code in the row label |
| Other | tables of subsystems not identified yet |

In the reference image every table has a name given by hand from the code (see
[calibration.md](calibration.md#table-names)); the description of each says which routine
reads it, its inputs and where the result goes. The other images get the names that the port can
carry over (from 131 tables in family A to 403 in family E); the rest keep their generated `Tab...`
name. Units come from the annotations or from the inputs where those are known (rpm, deg C, kPa,
volts).

The XDF also holds the 1,451 constants of the reference image (thresholds, limits,
times, gains) as XDFCONSTANT, with the unit where it is known, and each used bit of the option bytes
as an XDFFLAG (see [calibration.md](calibration.md#constants-and-option-bits)); the other images get
the constants the port carries over (239 in family A to 1,404 in family E).

`tools/xdfcheck.py` checks a generated XDF against its image: every element must lie inside the
table or constant of the same name, table sizes must match the table headers, flag masks must be
bits the code tests, no two elements may share bytes, and the unit formulas must give plausible
values (rpm, deg C, kPa, volts, degrees) for the values stored in the image. It needs the image
files, which are held in the local ROM archive. The check passed on all eleven stock XDFs.
The five warnings and the corresponding stock `Lookup2D` behavior are recorded in
[the exact-ROM follow-up](#exact-rom-validation-follow-up).

`tools/edittest.py` (run in CI, no image needed) edits a copy of the source: a cell of
`PartThrottleFuelMain`, the constant `RevLimit` and bit 5 of `Options0337`. It rebuilds, checks that
exactly those three bytes changed and that they are the cells the XDF points at, then runs
`tools/fixsum.py --fix` and checks that only the correction byte at $0030F was added and the sum
is right.

The condition lists of the OBD monitors (see calibration.md) are in the XDF as small tables under
Diagnostics, with the RAM variable and test named on each row.

## Axes

- 3D tables with a stored column axis: the axis is read from the image and editable (usually rpm).
- Rows of 3D tables are not stored: the row comes from a MAP scale table (`PartThrottleMapScale`,
  `WotMapScale`). The XDF labels each row with the MAP value that selects it, computed from the scale
  table **at generation time**. If you change a scale table, the row labels stay old until the XDF is
  generated again (`python3 tools/xdf.py roms/<PN>.bin xdf/<PN>.xdf`).
- 3D tables without a stored axis show positions 0-255.
- 2D tables: the x values are an editable axis, the y values the data column.

## Units

As in [calibration.md](calibration.md): rpm = x * 32, kPa = x / 2.428, spark = x / 2 degrees,
deg C = x - 128, volts = x / 16.19 (battery) or x / 51 (knock), dead time in microseconds = x * 32.
Fuel tables are shown as the percentage change they apply, (x / 256) * 100, signed.

## Entry limits

The XDFs limit what can be typed to the range in which the firmware uses each item as its unit says
(`annotations/xdf_limits.json`, applied by `tools/xdf.py`). TunerPro clamps an edited value to the
range: a constant carries `rangelow`/`rangehigh` with flags `0xC`, a table the z-axis `min`/`max` with
flags `0x30` (the encoding TunerPro-compatible writers use; check once in your TunerPro version that a
locked cell cannot be changed). The description of every limited item ends with "Entry limited to ...",
the reason and the code that sets it. TunerPro only guards its own editor: check an edited image with
`tools/calcheck.py` before flashing as well (it also checks axes, the checksum and the spark maps against
the stock scheduler).

Most limits come from `tools/xdf_limits.py`, which follows the code that reads each table and constant
([xdf-limits.md](xdf-limits.md); all 11 generated XDFs. For 05269854 the generated research candidate
carries them since 2026-12-24 and `tools/calcheck.py` checks an edited 05269854 image against them; the
published hand-made `xdf/05269854.xdf` is pinned by the research checks and does not, though of its
entries PartThrottleSpark, RevLimit and RevLimitAlt are limited
([05269854-generated-xdf-candidate.md](05269854-generated-xdf-candidate.md#files-entry-limits-and-checks-2026-12-24))):

- read as a signed byte (SXT, signed branches, signed overflow tests): the XDF shows it signed. Example:
  `IacCoastOffsetDown` is stored as $F0 and used as -16, which the XDF showed as 240;
- a table interpolated unsigned but read signed: kept on the side of zero the stock cells are on ($00-$7F,
  or -128..-1 when all stock cells are negative; when they are all 0 either side is allowed and calcheck
  checks that all cells keep one sign, because a sign change between cells breaks the unsigned
  interpolation). It is shown signed only when its range includes negative values (see "Display of items
  read signed" below). Example: `PartThrottleSpark` 0-63.5 degrees; a cell of $80 or more would be a
  negative angle in CalcSpark. A table interpolated signed but read unsigned: $00-$7F;
- cut by the code after every read: limited to the cut. Example: `TipInRateIndex` 0-9;
- a divisor: at least 1.

Locked items:

| Item | Images | Value | Why |
|---|---|---|---|
| `IacChargeStep` | every XDF that has it (11 images; 0 on all of them) | 0 | A non-zero step makes Isr_PIT -> ChargeControl -> IacChargeStepCalc call IacSetTarget, which ends with `ANDP #$FF1F` (04887050 $0B4F4, 05293013AC $0B5EE): the rest of that PIT invocation runs at IP 0, so IC1 and a second PIT can nest into it; in the model at 16.000 MHz the PIT then runs up to 885 us, 11 us short of the next PIT request (period 896 us; at the 16.777 MHz assumed until 2026-12-24 it ran past it and the stack reached the 202/204-byte case), so that case stays possible ([pit-tail.md](pit-tail.md)). Unlocking needs a firmware fix of IacSetTarget (ReCore TODO) |

### Display of items read signed (2026-12-24)

An item the firmware reads signed is shown signed only when its allowed range includes negative values.
When the range is $00-$7F (stock cells 0 or more), signed and unsigned give the same numbers, so the item
keeps the type it has without the limit; until 2026-12-24 these items were shown signed as well. The
limit itself, `calcheck` and the one-sign check are unchanged. Why: the sign adds nothing to the entry
check there (a cell of $80 or more is outside 0..127 either way), such a cell does not mean a negative
value anyway (the interpolation runs unsigned), and the stock type keeps the research geometry check of
05269854 satisfied for these tables.

Tables that went back to the stock type: 10 on 04887050/04887051 and 05293013AC/05293014AC, 9 on
05007038/05293148AA, 05269833AH/AI and 05269834AJ, 12 on 05293190AC and 05032017AA (for example
`PartThrottleSpark`, `EgrSpark`, `SurgeJerkRetardOpen` where its stock cells are not all 0,
`SpeedCtlErrorGain`, `IacAcOnSteps`, `IdleDeadbandCoolant`). Still shown signed: items whose range
includes negative values (all stock cells negative, all 0, or a signed constant such as
`IacCoastOffsetDown`).

Limits from the hand review of the findings the automatic pass does not apply (2026-12-23; the reasons and
code addresses are in `annotations/xdf_limits.json`, "hand" and "reviewed", and in the decision column of
[xdf-limits.md](xdf-limits.md)):

| Item | Images | Range (raw) | Why |
|---|---|---|---|
| `RevLimit`, `RevLimitAlt` | all | 1..255 | divisor in CalcLoadValue (EDIV); an EDIV by zero takes the divide-by-zero exception, which reinitialises the controller |
| `SpeedCtlCancelStep` | all | 0..127 | ORed with $80 into the sign-magnitude servo command; bit 7 has no effect |
| `SpeedCtlTapUpPulse` | all | 0..127 | apply pulse in the sign-magnitude servo command; with a vent command active it replaces it as it is, so $80 and up would vent |
| `ChargeVoltsBattTemp` | 05293013AC, 05293014AC | 216..255 | every read subtracts ChargeVoltsOffset and cuts at 216 (13.34 V), as on A |
| `CoolantSlowOffset` | 05293190AC and the 256 KiB images | -128..127, shown signed | read as a signed byte (BITB #$80, NEGB); unit deg C difference |

The other reviewed findings need no limit (IacRollFactorAcSensor/BattTemp, O2VoltageScale, PurgeFuelBase,
EgrExhaustPressRef, PurgeFlow). IacRollFactorAcSensor and IacRollFactorBattTemp now carry the unit
corr128 (% change around 128, [calibration.md](calibration.md)).

## Checksum

TunerPro does not correct the SBEC3 checksum. After saving an edited image run

```sh
python3 tools/fixsum.py edited.bin --fix
```

which sets the correction byte (header + 13) so that the 8-bit sum of the image equals the last byte
of the part number again. Without `--fix` it only checks.

## Stock option metadata correction (2026-11-25)

The six stock family A/B/C definitions now follow their own reviewed hand option-bit
annotations, rather than the reference-family names inherited by scalar porting.
For A/B, FlexFuel is $0324 mask $01, not $40; manual transmission is $0325 mask $20,
not $40. For C, manual transmission is $0324 mask $08. The 62 reviewed bits per
A/B ROM and 87 per C ROM are exposed individually. Retained inherited masks
without a reviewed meaning are explicitly marked unverified, not safe switches.
The generator applies the same correction and CI checks it with
`python3 tools/stock_xdf_options.py --check`. The other five definitions were
compared with their existing per-ROM bit annotations: 101 single-bit option
descriptions per image match; three composite masks per image are not independently
reviewed here. No changes to those five, unrelated tables, ROM bytes or historical
DinoFuel XDFs. No new RAM symbol is made editable in a stock ROM XDF.

Synced from [ReCore stock metadata commit 7ea74e5](https://github.com/DDex89/recore-sbec3/commit/7ea74e5ae66f9f1e39f16069705a929bb426816f) (private ReCore repository);
ReCore CI [45701378266](https://github.com/DDex89/recore-sbec3/actions/runs/45701378266) (private ReCore repository)
build job 139512178237 passed byte-identical build, XML parsing, stock option
metadata and edit regression. This does not establish full XDF semantics or TunerPro GUI validation.
This repository remains the stock reference; experimental ReCore code is not imported.

## Exact-ROM validation follow-up

tools/xdfcheck.py reported zero errors for all eleven stock definitions against their matching ROMs. Five non-monotonic-axis warnings remain in those stock data. Every unsigned byte input was run through the stock Lookup2D entry for each affected ROM and for 05007038 as a family C control.

- 04887050, 04887051, 05293013AC and 05293014AC use ExpectedMapThrottleScale with x values [10, 61, 77, 0, 0]. All 256 inputs returned 0 on each ROM.
- 05293148AA has LimpRpmThrottle x values [0, 10, 26, 13]. The stock output is 99 at input 13 and 141 at every input from 14 to 255. In 05007038 the corresponding one-point table returns 125 for every input.

The warnings describe real ROM data and remain visible. The checker covers layout and raw values. TunerPro GUI behavior and the intent of the stock calibration were outside this test.

The 2026-11-29 local recheck synchronized 13 table and constant descriptions in each A/B XDF. The formulas, addresses, masks and axes compare equal. Both repositories generated the reviewed wording from the current annotations.

# Logging fuel and spark parameters from the PCM over SCI

Russian version: [../ru/fuel-logging.md](../ru/fuel-logging.md).

`tools/sci_peek.py log` reads named RAM values from a running stock 128 KiB SBEC3 PCM (or one with
a ReCore image) through a ChryslerScanner, V1 or V2. It writes one CSV row per sweep. It sends only
the stock read command `$26` (one byte of memory per request); it writes nothing to the PCM and
needs no unlock. See the program header and [tools.md](tools.md).

The default parameter set has two named parts, `fuel` and `ignition` (`--params fuel,ignition`):

- `fuel`: the inputs and the output of `CalcFuelPulse` (the base pulse that DinoFuel V2 replaces),
  the closed-loop trims, the upstream O2 sensor and coolant temperature;
- `ignition`: the final spark angle and the terms behind it that matter for knock and for power
  with a warm engine (base table, EGR adder, coolant and intake air terms, knock retard), the EGR
  output bit, throttle and intake air temperature.

A third named set, `wot` (`--params wot`, not in the default), is for full-throttle pulls logged
beside a wideband: `rpm`, `map`, `fuel_mode` (bit 5 = WOT mode), `tps` and `ltft`, five single-byte
reads.

With these, a log can be checked against the CPU16 model row by row: the ReCore script
`patches/dinofuel/v2/compare_logs.py` does that, on branch port/05269854.

## Parameters

`python3 tools/sci_peek.py log --list --pn 05269854` prints the list with the RAM addresses of that
image. The addresses come from the labels of `src/<image>`, so the same names work on 04887050,
05269854 and 05293013AC.

| Name | Label (05269854) | Size | Meaning | Scale |
|---|---|---|---|---|
| `rpm` | `EngineRpm` `$F8306` | byte | high byte of EngineRpm, the fuel and spark axis input | × 32 rpm (XDF axes) |
| `map` | `Map` `$F832B` | byte | MAP byte, the fuel table row input | raw; kPa = raw / 2.428 (ChryslerScanner conversion) |
| `fuel_mode` | `FuelModeFlags` `$F855B` | byte | bit 0 WOT enrichment on, bit 1 decel fuel cut, bit 5 WOT mode | bits |
| `wot_enrich` | `WotTimeEnrich` `$F85B3` | byte | WOT time enrichment (used with bit 0) | raw |
| `baro_adder` | `BaroFuelAdder` `$F8596` | word | BARO adder added to the base pulse | counts |
| `fuel_pulse` | `FuelPulse` `$F85BA` | word | base pulse from CalcFuelPulse, before trims and corrections | counts; ms ≈ raw × 0.002 (`fuel_pulse_ms`, see Scales) |
| `stft` | `ShortTermTrim1` `$F8500` | signed byte | short-term trim, bank 1 | % = value × 100/512 |
| `ltft` | `O2AdaptValue1` `$F8561` | signed byte | adaptive (long-term) value of the active cell, bank 1 | % = value × 100/512 |
| `o2` | `O2UpBank1Raw` `$F8501` | byte | upstream O2 sensor, raw | raw |
| `coolant` | `CoolantTemp` `$F8333` | byte | coolant temperature | raw; °C = raw − 128 (calibration axes, ChryslerScanner conversion) |

These ten are the `fuel` set. The `ignition` set adds:

| Name | Label (05269854) | Size | Meaning | Scale |
|---|---|---|---|---|
| `tps` | `ThrottleRaw` `$F831A` | byte | throttle position | raw ADC |
| `iat` | `AirTemp` `$F8311` | byte | intake air temperature; the coolant value is substituted on an IAT sensor fault (`ProcessAirTemp`) | raw; °C = raw − 128 (calibration axes, ChryslerScanner conversion) |
| `spark` | `SparkAdvanceD11` `$F8612` | signed byte | final spark angle, what the spark timer gets | ° BTDC = value / 2 |
| `spark_base` | `SparkTermBase` `$F8603` | signed byte | `PartThrottleSpark`, or `WotSpark` in WOT mode | ° = value / 2 |
| `spark_egr` | `SparkTermEgr` `$F8609` | signed byte | `EgrSpark` adder while the EGR output is on | ° = value / 2 |
| `spark_coolant` | `SparkTermCoolant` `$F8608` | signed byte | `CoolantSparkMap`: extra advance with a cold engine | ° = value / 2 |
| `spark_iat` | `SparkTermHook` `$F860A` | signed byte | `SparkHook`: retard with hot intake air | ° = value / 2 |
| `knock_retard` | `KnockRetard` `$F8604` | signed byte | knock retard, negative = retard | ° = value / 2 |
| `egr_flags` | `ControlFlags944` `$F847F` | byte | bit 2 = EGR output on | bits |

Each scaled column also gets a second column in degrees (`spark_deg` and so on). `CalcSpark` adds
the terms as signed bytes; `SparkAdvanceD11` is the sum after the start ramp limit, and diagnostic
PID 0E reports it with the same half-degree scale.

Optional parameters (`--params`, by name):

- `cell` (`O2MemCell`, the active adaptive cell);
- `o2_flags` (`O2Bank1Flags`);
- `bank1_pulse` (`FuelPulseBank1`, the bank 1 pulse after the fuel factor, without the injector dead
  time; ms ≈ raw × 0.004 in `bank1_pulse_ms`, see Scales);
- `tip_in` (`TipIn802`);
- `knock_signal` (`KnockSignal`, the knock sensor value of the last cylinder event) and
  `knock_threshold` (`KnockThresholdNow`). One sample per sweep, so a short knock can be missed.

**How the trim scale is derived.** `FuelCorrections` (05269854 `$07288`–`$072B0`; the same code in
04887050 and 05293013AC) loads each trim, shifts it right by one (`ASRA`) and multiplies the fuel
factor by 1 + A/256: through `ScaleByFraction` for a positive value, or by `EMUL` with the byte as
the fraction for a negative one. That gives 1 + value/512, so one count is about 0.195 % fuel. The
result feeds `FinishFuelPulse`, which multiplies `FuelPulse` into `FuelPulseBank1`.

## How a sweep is read

- **One byte per request.** Each byte is one `$26` request. The PCM answers in its main loop, about
  four passes or 50 ms per byte.
- **Words.** A 16-bit value is read high, low, high. If the two high bytes differ, the word is read
  again (up to three times), so a row never holds a torn word. A word that keeps changing is
  marked `unstable` in the `problems` column.
- **Speed.** The default set (`fuel,ignition`, 19 names) is 23 reads; `--params fuel` alone is 14.
  On the first real run (stock 05269854 in the owner's car, ChryslerScanner V2, 2026-12-26) a
  default row took about 2.5 s, about 110 ms per read, so `--params fuel` gives about 1.5 s. That
  is enough for steady states (idle, cruise), not for transients. `--params wot` is 5 reads,
  about 0.55 s a row: a pull from 2000 rpm to the cut gives a handful of rows, so several pulls are
  needed to cover the rpm columns.
- **Row timing.** The values of one row are read over that time, not at one instant. For an exact
  comparison, use rows whose inputs did not change since the previous row (`compare_logs.py` calls
  them steady).
- **One program on the port.** The ChryslerScanner GUI must be closed while `sci_peek.py` runs. Set
  the SCI bus to the PCM at 7812.5 baud once in the GUI, or pass `--set-sci A|B`.
  The script checks the scanner's confirmation and says so if it does not come. Until 2026-12-28 this
  option sent a V1 the settings byte of the 2020 protocol document, which the V1 firmware of 2024 reads
  as "transmission controller", so the PCM could not answer there (from the scanner's source,
  not tried on a V1). The V2 was not affected.
- **Port.** By default (`--port auto`) the script finds the scanner itself. It opens each serial
  port in turn, USB adapters of the kinds a ChryslerScanner uses first (CP210x, CH340, FTDI,
  Arduino, Espressif), and keeps the first one that answers the ChryslerScanner handshake. It
  prints the port it found. It sends the handshake request to every port it tries, so with other
  serial devices attached (the bench, another board) give the port: `--port COM5`.
- **Port settings.** The port is opened at 250000 baud with DTR and RTS off, as the GUI opens it.
  With RTS on, the auto-reset circuit of the V2 (ESP32) holds the chip in reset and the scanner never
  answers; DTR would reset a V1 (Arduino). If the scanner's USB baud rate was changed to 115200 in
  the GUI, give `--baud 115200`. `--debug` prints the raw USB bytes.
- **Start-up.** Opening the port can still restart a V2 (ESP32): it prints its boot log on the same
  port, restores its settings and then announces the restart (Reset, mode 01). The script sends
  nothing until that announcement, or until the port has been quiet for 1.5 s, because a request
  that arrives while the scanner starts can crash it (seen with firmware v0.8.9: an assert in
  `xQueueGenericSend`, a restart, and again for every new request). Then it sends one handshake and,
  if that gets no answer within 1 s, one hardware/firmware information request (the GUI's first
  request). Connecting takes 2–4 s.

## CSV

Columns:

- `time` (with milliseconds), `pn`, `scenario`, `sweep`;
- `elapsed_s` (since the start of the session), `sweep_s` (duration of the sweep);
- one column per parameter (raw value, trims signed);
- a scaled column where the scale is known: `rpm_rpm`, `stft_pct`, `ltft_pct`, the spark columns in
  degrees (`spark_deg` and the other `_deg` columns), `fuel_pulse_ms` and `bank1_pulse_ms` (inferred
  unit, see Scales);
- `problems`: reads not answered or unstable.

Rows are appended. A file written with another parameter set is refused, so use a new file for a
new set. The file is written in the folder the command runs from; the script prints its full path
when it starts and again when it stops. Each row is flushed as soon as it is read, so Ctrl+C ends a
log without a traceback and loses at most the sweep in progress.

## Scales

`map` kPa = raw / 2.428, `coolant` and `iat` °C = raw − 128. These are the conversions of the
calibration axes (kpa, tempc in [calibration.md](calibration.md)), and the ChryslerScanner GUI applies the
same ones to the same bytes: ChryslerScanner GUI v0.16.8 (FW v0.8.9, HW v2.1.0) on the owner's stock 05269854, 2026-12-27, SCI engine `$14` table: `$14 0B` (Map `$032B`) = `$5C` shown as 37.9 kPa (92 / 2.428 = 37.89); `$14 05` (CoolantTemp `$0333`) = `$DF` shown as 95 °C (223 − 128); `$14 1B` (AirTemp `$0311`) = `$ED` shown as 109 °C (237 − 128); the raw channels as volts = x × 5 / 255: `$14 06` CoolantRaw `$7B` = 2.411 V, `$14 1C` AirTempRaw `$5D` = 1.823 V, MAP sensor voltage (`$14 40`, a special routine) `$4D` = 1.509 V.
They are the scanner's formulas, not a measurement on the sensors.

**Fuel pulse in milliseconds (2026-12-27).** Three facts come from the code; the length of one
count is inferred:

1. `StartInjectorPulse` writes `FuelPulseBank1` plus the dead time `InjectorFuel80A` into an injector
   timer of the CS2 chip ($F8824-$F8830, at the same register offsets $24/$28/$2C/$30 as the I/O
   device of the 1995 FCC). The bank pulse is counted in counts of that timer.
2. `FinishFuelPulse` makes the bank pulse (FuelPulse × fuel factor + acceleration fuel) / 2: `TED`,
   `RORD`, `ADDE Temp4F4`, `RORE` at $07A22 on 05269854, the same code on 04887050 and 05293013AC.
   The fuel factor is 8.8 fixed point ($0100 = 1.0, the warm-up factor starts at $0100). In the CPU16
   model FuelPulse 1000 with the factor $0100 gives FuelPulseBank1 500. One count of FuelPulse (and of
   `BaroFuelAdder`, which is added to it) is half a timer count.
3. `CalcDeadTime` stores `InjectorDeadTime` × 8 counts. On 05269854 the table holds 101, 47, 27, 20, 15
   at 6.1, 8.9, 12.1, 14.2, 15.9 V: 808, 376, 216, 160, 120 counts. The 1995 FCC image 5007033 holds
   `BATOFF` 201, 94, 54, 40, 30 at the same voltages, used × 4 counts: 804, 376, 216, 160, 120 counts.
   The same injectors get the same counts, so both timers count in the same unit.
4. Inferred, not measured: 4 µs per timer count, the unit the FCC analysis gives its injector
   registers ([neon-fcc-firmware io_map.md](https://github.com/DDex89/neon-fcc-firmware/blob/main/docs/en/io_map.md)).
   The dead time is then 0.64 ms at 14.2 V (the `pwus32` unit of [calibration.md](calibration.md) gives the
   same), and the warm idle of the first logs (FuelPulse about 1700 at 42 kPa and 830 rpm) is a base pulse
   of about 3.4 ms before the corrections.

So `fuel_pulse` ms ≈ raw × 0.002 (base, before the fuel factor), `bank1_pulse` ms ≈ raw × 0.004 (after
the factor, without the dead time), and the injector is open for about (bank pulse + dead time
counts) × 0.004 ms. With a fuel factor of 1.0 both columns give the same milliseconds. The
ChryslerScanner GUI shows Injector pulse width 1 (`FuelPulseBank1`) as raw / 256 ms, 3.906 µs per
count, 2.3 % less than 4 µs. The exact length of a count needs a scope on an injector output with a
known count (bench); until then the `_ms` columns carry this inferred unit.

## Reading the spark columns (05269854 stock calibration)

What the code and the stock tables do, as a guide for two common complaints. MAP is given raw with
its kPa value (raw / 2.428, the conversion the ChryslerScanner GUI also applies; see "Scales" below).

**Knock at light throttle.**

- `spark_egr`: while the EGR output is on (`egr_flags` bit 2), `EgrSpark` adds +8° up to MAP raw
  about 121 (≈ 50 kPa), falling to about +6° at raw 170 (≈ 70 kPa). With it the part-throttle angle
  is 42–45° at 2500–4000 rpm instead of 34–37°.
- The adder follows the command, not the flow: the EGR flow monitor is off in this calibration
  (`Options0325` bit 6 clear), so a clogged passage sets no P0401 and the adder stays.
- `knock_retard`: `KnockLearn` returns 0 with coolant below `KnockLearnCoolantMin` ($A6, 38 °C) or
  MAP below `KnockMapThreshold` (raw 129, ≈ 53 kPa). Above that the limit (`KnockRetardMaxMap`) is
  3° up to raw 162 (≈ 67 kPa) and 6° from raw 178 (≈ 73 kPa). At light throttle the PCM does not
  answer knock at all.
- What a row at the moment of the knock shows if this is the cause: `map` below 129, `egr_flags`
  bit 2 set, `spark_egr_deg` about 8, `knock_retard` 0.

**Less power with a warm engine.**

- `spark_coolant`: `CoolantSparkMap` adds +3 to +8.5° from MAP raw about 121 up while the coolant is
  at or below 38 °C, and 0 from 49 °C. At 110 °C it gives −2° at high load. A cold engine runs with
  more advance at mid and high load than a warm one.
- `spark_iat`: `SparkHook` (enabled, `Options0324` bit 5) has three cases.
  - Throttle open: `AirTempSparkMapRpm` × `AirTempSparkFactor`. The weight is 0 at 32 °C intake air
    (raw 160) and full at 82 °C (raw 210). Full values from MAP raw about 178 (≈ 73 kPa): −3 to −5°
    at most speeds, −8.5° near 5000 rpm. Below about raw 146 (≈ 60 kPa) only the column under
    900 rpm is non-zero (−11°).
  - Throttle closed, vehicle standing (speed below `IdleRollSpeed`): `AirTempSparkMap` ×
    `AirTempSparkFactor2`: −8° up to MAP raw 146, −11° from raw 162, weight 0 at 49 °C (raw 177)
    and full at 77 °C (raw 205). This is the idle retard with hot intake air.
  - Throttle closed and rolling: 0.
- A reading that is too hot also takes fuel away. `FuelAirTempCorr` adds about +20 % at 32 °C and
  +10 % at 104 °C intake air (full rpm and MAP weights; less below 1216 rpm and MAP raw 227), so
  a reading of 104 °C where the air is really about 30–40 °C gives 7–8 % less fuel at load. The
  closed loop adds it back, which shows as positive adaptive values in the load cells.
- First real log (owner's car, stock 05269854, 2026-12-26, night, about 16 °C outside): `iat`
  228–236, higher than `coolant` 217–229 and rising while driving; `spark_iat` −16 (−8°) at idle
  standing and −5 to −9 (−2.5 to −4.5°) at 70–90 kPa; `ltft` +25 to +41 (+5 to +8 %) in the load
  cells. Intake air cannot be hotter than the coolant there, so the sensor or its wiring is
  suspected of reading hot.
- If the intake air temperature sensor reports a fault, `ProcessAirTemp` puts the coolant value
  into `AirTemp`, so a warm engine gets the full retard.
- Together at full load: +4.5° with coolant from 1 to 38 °C (+8.5° below 0 °C) and cool intake air
  becomes −3 to −8.5° with intake air at 82 °C or an IAT fault, 2° more at 110 °C coolant.

## Logging a comparison (stock against a changed image)

Use the same scenarios and the same order on both images, one file per image, each scenario with its
own `--scenario` label:

```sh
python3 tools/sci_peek.py log --pn 05269854 --scenario cold_start --csv stock.csv
python3 tools/sci_peek.py log --pn 05269854 --scenario idle_warm  --csv stock.csv
...
```

Stop each scenario with Ctrl+C. Suggested scenarios:

1. `cold_start` — the first 2–3 minutes from a cold engine.
2. `idle_warm` — 2–3 minutes at warm idle (a second run with A/C on: `idle_ac`).
3. `cruise_2000` and `cruise_3000` — about a minute each at steady speed.
4. `part_load` — gentle acceleration.
5. `wot` — one full-throttle pull, where it is safe. Open loop; at one row per 0.6 s it shows only
   a few rows.
6. `decel` — closed throttle from speed (fuel cut, `fuel_mode` bit 1).
7. `hot_restart`.

Read the fault codes before and after, with the ChryslerScanner GUI.

## ChryslerScanner GUI (Engine tools) on 05269854

The ChryslerScanner GUI (Engine tools, Diagnostic data, Repeat, CSV) logs live values through two
other stock requests:

- `$14 nn` at 7812.5 baud: one byte per request, answered by the main loop like `$26`.
- RAM table `F4`/`F5`: the GUI switches the PCM to 62500 baud with `$12`, selects the table with
  `$F4` or `$F5` and sends indices. `SciLogReceive` answers each index from the PIT interrupt, so
  this is much faster than `$26`.

In the GUI source published up to November 2023, the CSV goes to `LOG/PCM/pcmlog_<date>.csv`. Later
GUI versions (v0.16.8) are not published and may differ.

What each request number reads on 05269854 is fixed by tables in the PCM, not by the names in the
GUI. [sci-data-tables-05269854.md](sci-data-tables-05269854.md) lists every entry. It is generated
from the code by `tools/sci_tables.py 05269854 --check`, and all 557 requests were checked through
the stock receive code in the CPU16 model.

The items useful for a fuel comparison, all in table `F4`:

| GUI item | RAM | What it is |
|---|---|---|
| `F40A0B` Engine speed | `EngineRpm` (word) | engine speed |
| `F418` Intake manifold absolute pressure | `Map` | MAP byte, the fuel table row input |
| `F416` Engine coolant temperature | `CoolantTemp` | coolant |
| `F41B` Upstream O2 1/1 sensor voltage | `O2UpBank1Raw` | upstream O2, raw |
| `F444` Short term fuel trim 1 | `ShortTermTrim1` | short-term trim, % = value × 100/512 |
| `F42B` Long term fuel trim 1 | `O2AdaptValue1` | adaptive value of the active cell, same scale |
| `F443` Current adaptive cell ID | `O2MemCell` | active adaptive cell |
| `F42728` Injector pulse width 1 | `FuelPulseBank1` (word) | bank 1 pulse after `FinishFuelPulse`; see below |
| `F42F` Spark advance | `SparkAdvanceD11` | spark advance |
| `F431`–`F434` Cylinder 1–4 retard | `KnockRetardSlot0`–`3` | knock retard per cylinder |
| `F412` TPS voltage | `ThrottleRaw` | throttle, raw |

**Injector pulse width 1 is not `FuelPulse`.** It is the base pulse multiplied by the whole fuel
factor of `FuelCorrections` and `FinishFuelPulse`: trims, purge vapour, hot enrichment and the other corrections. It is
in timer counts and `FuelPulse` in half counts (Scales), so in raw numbers it is about half of `fuel_pulse` when the
factor is near 1.0. A stage 1 change in the base pulse therefore shows in
it together with the trims, so compare it together with `F444` and `F42B`. The base `FuelPulse`
and the inputs of `CalcFuelPulse` (`FuelModeFlags`, `WotTimeEnrich`, `BaroFuelAdder`) are in
neither table. For the row-by-row model check, use `sci_peek.py log`.

**GUI names that do not fit 05269854.**

- `F430` (total knock retard), `F4A9`–`F4B4` (OBD copies of speed, MAP and trims) and other empty
  entries have no table entry here. The PCM answers them with `$F0`/`$0F`, so the GUI shows
  invalid values.
- `F410`/`F411` "Ambient temperature" are the battery temperature sensor here.

**`$14` list.** Usable items:

- `1405` coolant;
- `140B` MAP;
- `140E` LTFT 1;
- `1411` engine speed (high byte only);
- `1415` spark advance;
- `1402` O2.

Do not tick `1410` "Minimum air flow test": besides reading the speed, it sets or clears a
diagnostic hold bit in the PCM.

**One mode at a time.** In high-speed mode the PCM answers only the table bytes; `$26` and `$14`
are not served until `$FE` or ignition off. After a GUI RAM table log, switch the ignition off and
on before running `sci_peek.py`.

The self-test (`python3 tools/sci_peek.py selftest`) runs the stock firmware of 04887050, 05293013AC
and 05269854 in the CPU16 model behind a simulated scanner:

- one full log sweep and two CSV rows;
- a word that changes between its reads.

The log mode has not been run on a PCM yet.

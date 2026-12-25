# Logging fuel parameters from the PCM over SCI

Russian version: [../ru/fuel-logging.md](../ru/fuel-logging.md).

`tools/sci_peek.py log` reads named RAM values from a running stock 128 KiB SBEC3 PCM (or one with
a ReCore image) through a ChryslerScanner, V1 or V2. It writes one CSV row per sweep. It sends only
the stock read command `$26` (one byte of memory per request); it writes nothing to the PCM and
needs no unlock. See the program header and [tools.md](tools.md).

The default parameter set is what a fuel comparison needs:

- the inputs and the output of `CalcFuelPulse` (the base pulse that DinoFuel V2 replaces);
- the closed-loop trims;
- the upstream O2 sensor;
- coolant temperature.

With these, a log can be checked against the CPU16 model row by row: the ReCore script
`patches/dinofuel/v2/compare_logs.py` does that, on branch port/05269854.

## Parameters

`python3 tools/sci_peek.py log --list --pn 05269854` prints the list with the RAM addresses of that
image. The addresses come from the labels of `src/<image>`, so the same names work on 04887050,
05269854 and 05293013AC.

| Name | Label (05269854) | Size | Meaning | Scale |
|---|---|---|---|---|
| `rpm` | `EngineRpm` `$F8306` | byte | high byte of EngineRpm, the fuel and spark axis input | × 32 rpm (XDF axes) |
| `map` | `Map` `$F832B` | byte | MAP byte, the fuel table row input | raw; kPa not confirmed |
| `fuel_mode` | `FuelModeFlags` `$F855B` | byte | bit 0 WOT enrichment on, bit 1 decel fuel cut, bit 5 WOT mode | bits |
| `wot_enrich` | `WotTimeEnrich` `$F85B3` | byte | WOT time enrichment (used with bit 0) | raw |
| `baro_adder` | `BaroFuelAdder` `$F8596` | word | BARO adder added to the base pulse | counts |
| `fuel_pulse` | `FuelPulse` `$F85BA` | word | base pulse from CalcFuelPulse, before trims and corrections | counts; ms not confirmed |
| `stft` | `ShortTermTrim1` `$F8500` | signed byte | short-term trim, bank 1 | % = value × 100/512 |
| `ltft` | `O2AdaptValue1` `$F8561` | signed byte | adaptive (long-term) value of the active cell, bank 1 | % = value × 100/512 |
| `o2` | `O2UpBank1Raw` `$F8501` | byte | upstream O2 sensor, raw | raw |
| `coolant` | `CoolantTemp` `$F8333` | byte | coolant temperature | raw; °C not confirmed |

The first ten form the default set.

Optional parameters (`--params`):

- `cell` (`O2MemCell`, the active adaptive cell);
- `o2_flags` (`O2Bank1Flags`);
- `bank1_pulse` (`FuelPulseBank1`, the bank 1 pulse after the fuel factor);
- `tps` (`ThrottleRaw`);
- `iat` (`AirTemp`);
- `tip_in` (`TipIn802`).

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
- **Speed.** The default set is 12 to 14 reads, about 0.6–0.7 s per row. That is enough for steady
  states (idle, cruise), not for transients.
- **Row timing.** The values of one row are read over that time, not at one instant. For an exact
  comparison, use rows whose inputs did not change since the previous row (`compare_logs.py` calls
  them steady).
- **One program on the port.** The ChryslerScanner GUI must be closed while `sci_peek.py` runs. Set
  the SCI bus to the PCM at 7812.5 baud once in the GUI, or pass `--set-sci A|B`.

## CSV

Columns:

- `time` (with milliseconds), `pn`, `scenario`, `sweep`;
- `elapsed_s` (since the start of the session), `sweep_s` (duration of the sweep);
- one column per parameter (raw value, trims signed);
- a scaled column where the scale is known: `rpm_rpm`, `stft_pct`, `ltft_pct`;
- `problems`: reads not answered or unstable.

Rows are appended. A file written with another parameter set is refused, so use a new file for a
new set.

## Logging a comparison (stock against a changed image)

Use the same scenarios and the same order on both images, one file per image, each scenario with its
own `--scenario` label:

```sh
python3 tools/sci_peek.py log --port COM5 --pn 05269854 --scenario cold_start --csv stock.csv
python3 tools/sci_peek.py log --port COM5 --pn 05269854 --scenario idle_warm  --csv stock.csv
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

The self-test (`python3 tools/sci_peek.py selftest`) runs the stock firmware of 04887050, 05293013AC
and 05269854 in the CPU16 model behind a simulated scanner:

- one full log sweep and two CSV rows;
- a word that changes between its reads.

The log mode has not been run on a PCM yet.

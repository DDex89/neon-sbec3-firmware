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
- **Port.** By default (`--port auto`) the script finds the scanner itself. It opens each serial
  port in turn, USB adapters of the kinds a ChryslerScanner uses first (CP210x, CH340, FTDI,
  Arduino, Espressif), and keeps the first one that answers the ChryslerScanner handshake. It
  prints the port it found. It sends the handshake request to every port it tries, so with other
  serial devices attached (the bench, another board) give the port: `--port COM5`.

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
factor of `FuelCorrections` and `FinishFuelPulse`: trims, purge vapour, hot enrichment and the other corrections. A stage 1 change in the base pulse therefore shows in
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

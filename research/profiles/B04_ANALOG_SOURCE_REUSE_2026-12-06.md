# B04 — analog source representation and reuse matrix

Date: 2026-12-06. Scope: ordinary sensor measurement/interface documentation; not a native runtime qualification.

## Verified current evidence

- Stock shutdown audit blob 2ffacf4abe3a4ca681c1659cc13f5c6d833e0b56: existing MAIN-31/32/33/34/35 and B04 temperature-source records. No repeat execution.
- Stock [TCC-18](https://github.com/DDex89/neon-sbec3-firmware/blob/main/docs/en/tcc-stock-reconciliation-18.md) blob 5dbc4d9aa56430db3a66b512059103314bff4a4b; TCC-19 registered in current common register (blob 1153a6f7211f4a8ac196ec68124aaf8cf8a0b39b at initial read). TPS filter and catalogue evidence reused; learning and producer integration remain open.
- Bench [MAP uncertainty](https://github.com/DDex89/ECU-Test-Bench/blob/main/validation/nominal_2026-12-05/map_uncertainty/README.md) blob 4ef21cf3c3254bad884bf9ddbbad543c78d0822d; [S02 matrix](https://github.com/DDex89/ECU-Test-Bench/blob/main/validation/nominal_2026-12-05/S02_analog_verification_matrix.md) blob 127018529fbdb4da7bf6e2e879c80b2d36f78fe3. Synthetic MAP curve is not a physical sensor curve.
- Bench [WIRING](https://github.com/DDex89/ECU-Test-Bench/blob/main/firmware/WIRING.md) blob 085f2697970596c5c3096cc840c9c6ff6fc03659 and [SensorProfile](https://github.com/DDex89/ECU-Test-Bench/blob/main/studio/Studio/SensorProfile.cs) blob 56798729a8b886394eb08ab20a919d2f7a8d6755. Eight external observation channels, four optional engineering-unit curves, explicit measured/draft distinction and no extrapolation. These are bench-side representations, not stock internal ADC channel assignments.
- Bench [FCC F02](https://github.com/DDex89/ECU-Test-Bench/blob/main/profiles/FCC_STOCK_F02_SENSOR_REPRESENTATION_2026-12-06.md) blob 4c4dc01fc5041548c115887b501597be7bd4aa3a. Reuse measurement vocabulary only, not FCC calibration or CPU-specific semantics. Targeted ReCore search did not locate additional matching results; not exhaustive absence.
- Stock bench-io-128k blob 44e021e93ae159e3969eaeb00abe3e2425713fb1 is a 128K reference, not 256K physical equivalence.

## Source contract (documentary proposal)

| Quantity | External bench observation | Engineering representation | Open boundary |
| --- | --- | --- | --- |
| MAP | mV | absolute kPa with explicit curve | physical transfer, variant applicability |
| BARO | no dedicated Rev A observation | independent ambient absolute pressure | reference pressure and variant applicability |
| TPS | mV | percent only with explicit measured curve | mechanical travel, learned closed position and normalization |
| ECT | mV | temperature; resistance source for switched range | physical curve/pull-ups, range selection |
| IAT | mV | temperature; independent from ECT | physical curve/pull-ups, range selection |
| VBAT | mV at external battery node | supply voltage; bench nominal divider separate | actual divider, reference and stock conversion |
| VREF | mV at external reference node | reference voltage; bench nominal divider separate | actual reference, measurement uncertainty |
| O2 upstream | mV | voltage | physical sensor/interface and full functional validation |
| O2 downstream | mV | voltage | physical sensor/interface and full functional validation |

The eight external observations exclude BARO. A source quantity, its electrical representation, an ADC code and a processed engineering value are separate layers. Use explicit per-variant calibration identity, physical/nominal basis and acquisition timestamp; leave unavailable values unknown rather than substituting zero or another quantity. No measured curves or stock wiring/ADC assignments inferred.

## Disposition

Documentary source inventory complete for this scope, not an implementation. Existing ADC/timer/temperature arithmetic, MAIN-64, TPS and S02 results reused; no new native or synthetic execution and no count increment. Remaining ordinary source-model compatibility and variant-specific validation open; physical tests deferred. The expected firmware/src/analog_config.h path returned 404; WIRING and SensorProfile were read directly instead. B03/B04/S01 OPEN. No firmware, calibration, existing emulator, CI or hardware changes.

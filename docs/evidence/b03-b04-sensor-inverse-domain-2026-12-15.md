# B03/B04 — sensor reference inverse-domain qualification

Evidence ID B03-B04-SENSOR-INVERSE-DOMAIN-20261215. Group 04. Baseline c5b38c5a0b8220a32c23f2f5c54bdce07064e503. Independent read-only mathematical test; no CPU execution.

Reopened local owner archive SBEC3-S01-RING-IRQ-evidence.zip. All seven original FLASH hashes match the existing inventory. Re-read the five previously qualified stock sensor tables in all seven ROMs: all 35 table hashes match their established per-curve identities. No new credit for the earlier table comparison. For the new inverse-domain check used exact AH image SHA-256 91cb7e264c3cc657153ccab9c8137ef2ae12d96ce5dae670ed29a4a3ed6af9da. Evaluated the previously qualified abstract model using Python Fraction arithmetic, endpoint clamping and directional truncation. All five 256-byte output-vector SHA-256 values match [prior evidence](b03-b04-sensor-curve-cross-family-2026-12-15.md).

New check: for each possible output code (0..255) compare the complete preimage obtained by exhaustive scan with the interval obtained using independent binary searches on the monotonic forward vector (reversing descending vectors). Empty preimages included. Exact agreement 1280/1280. All five input partitions contain exactly 256 codes.

| Curve | Reachable outputs | Unreachable outputs (full byte domain) | Single-input outputs | Multiple-input outputs | Largest preimage | Inputs sharing output |
|---|---:|---:|---:|---:|---:|---:|
| ThermistorCold | 126 | 130 | 29 | 97 | 3 | 227 |
| ThermistorHot | 115 | 141 | 40 | 75 | 68 | 216 |
| Thermistor3Curve | 140 | 116 | 61 | 79 | 3 | 195 |
| Thermistor3CurveAlt | 130 | 126 | 51 | 79 | 24 | 205 |
| AcSensorCurve | 232 | 24 | 230 | 2 | 16 | 26 |
| Sum across independent curves | 743 | 537 | 411 | 332 | — | 869 |

For bench reference design, an output code often does not uniquely identify its originating input. Keep original raw samples and range selection in fixtures; do not infer a single prior ADC value from a derived code. Use the abstract domain only for this interpolation model: it is not a complete stock caller, diagnostic fallback, ADC or physical sensor model. The 1280 inverse comparisons are new mathematical assertions only; 0 CPU executions and 0 new native trajectories. No physical calibration inferred.

## Shared-model dependency update

Read Bench group-05 HEAD 201608cc8f3c0c1ae15e79bc204f194f949f4813, validation/nominal_2026-12-15/cpu16_device_event_consumer01/RESULT.md, blob 3f6e467e3336e155c967357ef72acca313e9100d. DEVICE_EVENT_CONSUMER01 reports 6 synthetic producer fixtures, 1080 histories/prefix observations and 46795 assertions; actual CPU/device executions 0/0. Its own scope excludes real peripheral callbacks, CPU/MMIO scheduling and physical timing. No new E2.4 acceptance established by that report. Existing E2.1–3 selected 16-case continuity retained; E2.4 completion OPEN, E2.5–6 OPEN. B03 natural producer/fault/ring composition and full shutdown OPEN. Paired EEPROM missing. No firmware, common model, CI, main, central register or other group changes.

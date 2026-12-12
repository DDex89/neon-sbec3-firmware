# TCC-ECT-01 — owner evidence admission (2026-12-12)

**Scoped NATIVE ECT INPUT PASS**: two distinct owner RESET/MAIN trajectories using the exact-image thermistor profile, no repeated execution or additive global count.

Source c1c27611af370f5a1e6a0342215c2caac6e066d6; runner revision e0096cbfb490b565853eb0033dde163a2ca7f593. Owner WSL Python 3.14.4; fixture blob 095e72114092887429cb8c0abbbee068cd15514f. Nine dependency pins and exact 05269854 ROM SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38 PASS in owner log, underlying files absent from ZIP and not independently rehashed.

## Evidence

07_TCC_ECT_01_20261212_022025_270971.zip SHA-256 5ea2c8cf62efd4f3aa379d91294b576c40663a2c87dfc4aa2a5adb82fe3d8cc9, CRC 5/5 PASS.

| Member | Independently computed SHA-256 |
|---|---|
| summary.json | 5df4361d41dbd6af4b9ae546f1fbf3ef7474c4144cfa2d021e616cd6c7ddce4e |
| full.log | c21e4eea5f6938dcb231e962247e584c8f30c3fb107efbf5aac665b3fe9f8528 |
| trace.csv | d7e466c171d388d95d693f8e0ebab3736af97f4082750fb36837ccf537a86577 |
| run.py | abf69a575f763d01807fe5ff232a5f5e122a161dcbad1fc10bc062f92defe164 |
| run_07_tcc_main_observation_01.py | 6714997a4edafd6586d2bd9e46989ab678a2ecfcbac060237f5d1c1a43afab7a |

Runner/support Git blobs 280835f23d797acb21144b7b1f5fd1470c49535a and de790eccdbe5f472991e1d3540c50c1940f8d662 independently match repository pins. FINAL log equals summary. Offline review log 07_TCC_ECT_01_REVIEW_20261212.log SHA-256 d3ef3a6e02388e0e0a6c86116c4aa26828f5ac47ed0aeb0e6b881a9f797726b3.

## Trace review

608 rows, monotonic clocks within each case. Independently recomputed inverse thermistor inputs and forward integer table interpolation at all 608 observations; raw, range, processed code and numerical gate match; no ECT fault bits or sampled command-on states. Owner reports 18/18 criteria PASS, no cam errors or division overflows, unchanged FLASH.

| Constant input | Range | ADC code | Processed ECT | TCC coolant gate | Control entries | ECT process entries |
|---|---|---:|---:|---|---:|---:|
| 25 C | Cold | 130 | 153 | 0 | 268 | 34 |
| 90 C | Hot | 129 | 219 | 1 | 268 | 34 |

84 settled samples per case, 168 total. Numeric gate is RAM 0333 >= ROM 036B (185). Both trajectories already show the listed range and processed value at BOOT, and hold them throughout the sampled MAIN intervals. No dynamic warmup or range transition proven. Prior generic ADC run code 154 not a qualified 90 C result; this exact-image profile observation supersedes that interpretation without invalidating prior VSS or call-order results.

Two new owner trajectories, 536 TCC entries and 68 ECT process entries; offline review does not add native executions or global unique coverage. Speed zero, logical Release at all sampled control entries. P/N input and moving Apply/Hold/Release OPEN, phase-reset provenance OPEN, physical calibration DEFERRED. No firmware, calibration, common emulator, hardware or CI changes.

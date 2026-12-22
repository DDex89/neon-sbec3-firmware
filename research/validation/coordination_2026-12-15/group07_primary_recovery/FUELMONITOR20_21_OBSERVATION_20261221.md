# Group 07 — FuelSenderMonitor20/21 evidence intake (2026-12-21)

Status: OBSERVATION_ONLY; independent archive integrity and trace recount completed for FM21, not independent CPU execution or hardware qualification. Additive global coverage: 0.

Stock ROM 05269854 SHA256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38; source revision ad00ed9cdadcbedd02a4c4e3d37b2f8486296159.

FM20: 3136 MAIN passes, ADC 255, filtered final 255, 48 rejected and 1 admitted monitor checks, high ReportFault at 0x18C4C row $3AE1. Archive SHA256 adef5fa6e3fc8badce43e33218192d4d5eb3de67840765fa626bebf93694d162. Prior observation, no new coverage.

FM21: continuous ADC schedule 255/128/0/128/255, 9280 completed MAIN passes, 3137 diagnostic trace records, 97 admitted and 48 rejected checks, zero CAM errors and division overflows.

| Stage | Index range inclusive | ADC | Final filtered | High calls 0x18C4C | Low calls 0x18C58 |
|---|---|---:|---:|---:|---:|
| A | 0–3135 | 255 | 255 | 1 | 0 |
| B | 3136–4671 | 128 | 130 | 2 | 0 |
| C | 4672–6207 | 0 | 2 | 0 | 2 |
| D | 6208–7743 | 128 | 126 | 0 | 1 |
| E | 7744–9279 | 255 | 253 | 12 | 0 |

Total high calls 15, low calls 3. Counter_hi ends at 36, counter_lo 64. Fault_flags $0146 equals 4 at each stage endpoint. Signal normalization and repeated fault reporting observed; active fault clearing and stored DTC erasure not established. No inference of physical sensor voltage from ADC code.

Evidence identifiers:
- G07_FUELMONITOR21_RUN_20261221_201636.zip SHA256 3f45e4e20c8f5ac895ee52787fa6af63537883a1663dc900057bb60e5ac625e5
- 07_FUELMONITOR21_CLR_20261221_210020_171281.zip SHA256 42155651543c5a2ca0b8ea37d5b588f5049daa6bec1f56315a9dbf24d403bded
- FUELMONITOR21_CLR_PREFIX.zip SHA256 3ce22fcf135e2680ef219e522e38f6d75a196382e0709781ac6a87e41ac2792d
- runner SHA256 817d832059dac4b0b9c4e8d00aa6b1d8337d2db19e82bc7f50987de1f867bd3f

Archive CRC and internal SHA256 manifests verified; summary equals embedded observation summary; prefix 9216 bounds and 3107 events exactly matches full trace prefix. Counts independently recomputed from archived records. Binary evidence remains in owner-provided archive; this commit publishes the documentary receipt only.

Next: FM22 static DTC row structure and clearing semantics, then separately scoped native test. Hardware DEFERRED. No main merge.

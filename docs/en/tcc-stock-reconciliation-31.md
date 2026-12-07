# TCC-31 — cross-project nominal sensor observation boundary
2026-12-07 (Asia/Jerusalem). Owner Stock SBEC3/main. Technical PARTIAL; physical DEFERRED.

Preflight central JSON blob b37a5484825c80196a5fd163f89394e440ce095c, 519 entries, TCC-29 and TCC-30 present, TCC-31 absent. Canonical report path absent before creation. Current MAIN-74 report blob e7671662777635af2a8b1fb89ccec3df29a4df94.

## Reused observations
- [TCC-29](https://github.com/DDex89/neon-sbec3-firmware/blob/0f05127ef512d7392e0a890f77712e1c71d4e2ac/docs/en/tcc-stock-reconciliation-29.md) and [TCC-30](https://github.com/DDex89/neon-sbec3-firmware/blob/01ac50e6896b8d254fb4911e08d1e6c1aaad3415/docs/en/tcc-stock-reconciliation-30.md): variable input, constant observed state flags; field identity distinguished from numerical TPS.
- [MAIN-74-PROCESSED-SENSOR-OBSERVATION](https://github.com/DDex89/neon-sbec3-firmware/blob/de520ce4c22cddbdb25a9c3c634d5309a0803da4/docs/en/main73-adaptation-admission-cadence.md#main-74-processed-sensor-observation-20261207): report describes 168 manager observations, 59/59/50 by stage, input MAP 77/55/95 and steady observed MAP 95/74/112, sampled delays 27.659941/33.510303 modeled ms. ThrottleState 144 throughout with TPS requested 40 and 65; no numerical processed TPS or closed-throttle transition. The report identifies its ADC CSV digest as identical to MAIN-74-ADC-INPUT-TRANSFER; 168 TPS and 274 MAP ADC samples are not new evidence in this review. Original MAIN74_SENSOR archive not accessible in this chat's file search; source is the published report, not independently re-parsed CSV.

## New cross-project interpretation
The reported MAP response is a selected positive control for ordinary acquisition/processing observation, not a proof of equivalent TPS processing, accuracy, or full analog model correctness. TCC-29 and MAIN-74 both observed a state flag rather than a numeric TPS value. Neither tests learned closed position or relative opening. Use existing reports as shared evidence; do not count duplicate ADC rows or reclassify the prior constant state flag as a numeric conversion failure.

## Remaining evidence
A new ordinary observation must separately identify numeric acquisition, processed opening, learned baseline and state flags with aligned sampling and provenance. First valid acquisition, baseline learning/retention, exact 854 bit semantics and TPS/TCC functional integration remain OPEN. Do not infer a stock defect or repeat unchanged inputs merely to reproduce prior flag observations. No new native/model execution, no new unique test count, no executable, firmware, calibration, XDF, CI or hardware changes.

# CAL-DISCOVERY-74 — physical evidence reuse and missing-only dependencies

2026-12-05. Re-read current Stock consolidated status, Bench RESEARCH_REGISTER.md and STOCK_S01_WORKLIST.md (pre-update blobs 191186e7281234cd4ee4ad590925bdfae340f555, 43d9a7f7c02ec5ca65414becb76d8d43aea704a2, e025f844f2f50cffab04e7f45c8d32f3aeedf21d). Apply MAIN-62 missing-only reuse gate. Parallel MAIN-63/64 already cover external logger timestamp quality and nominal ADC/display conversion. No rerun.

## Evidence checked

- CAL22 sensor-domain report (48285269d1b4f0afe4af05c28ca129e10d1a4628), CAL24 existing stationary bench plan (d3ee322d7423893c8e0dbb48e3a326314aed64c9), CAL47 nominal arithmetic review.
- MAIN-62 (f2b52be58eb7019653afea8d6ce79b62b3a96fc3), MAIN-63 (151e0836f931cd5b0fed34045e8c2d45a83ceeec), MAIN-64 (a05b1802292c0e484ddd95c2e3ace3c3cea60efc).
- Targeted indexed searches across Stock, Bench, FCC, ReCore, Wiki and Arduino automotive logger; results include model and metadata evidence, not independently calibrated physical SBEC3 captures. Targeted Library searches for calibrated pressure and battery-voltage measurements returned handoff documents rather than primary paired observations. Search is bounded, not proof of global absence.

The logger's nominal pressure is a derived display field, not an independent pressure reference; its timestamp is row-generation time, not internal ECU acquisition identity. FCC and experimental ReCore results cannot establish Stock SBEC3 physical scale. Retain CAL24 measurement plan and existing Bench voltage-basis work rather than creating duplicate tests.

## Missing-only dependency mapping

Read exact CAL23 manifest blob 363d54ed236c20c253d69147d2cfa6936b5ef393. JavaScript partition of its 50 physical-open records by the 18 declared domains, seven planning groups, no unassigned rows:

| Group | Records | Missing evidence / dependency |
|---|---:|---|
| P1 | 18 | Independently calibrated absolute pressure correlated with the relevant MAP observation; separate live and diagnostic paths; derived/learned limits retain their semantics. |
| P2 | 5 | Independent ambient pressure reference and separately identified BARO estimate; distinguish initialization and subsequent updates. |
| P3 | 17 | Difference, margin and offset semantics remain distinct; reuse P1/P2 physical evidence where applicable, no universal absolute conversion. |
| V1 | 5 | Independent calibrated terminal-voltage reference correlated with corrected-voltage observation. |
| V2 | 3 | Separate filtered/target voltage and margin semantics; reuse V1 reference, no direct inference from nominal display. |
| X1 | 1 | Signed-branch delta; no nominal physical formula admitted. |
| X2 | 1 | Pre-normalization offset; no nominal physical formula admitted. |

Counts 18+5+17+5+3+1+1=50; 48 nominal references remain existing evidence, two absent. This is a planning partition, not physical qualification or new calibration admission. Prior 194/194 digital inventory and 50 physical-open dispositions unchanged. Physical measurements TODO; do not create further nominal matrices merely to increase counts. Next independent software/documentation item: review adaptation evidence ownership and current S01 closure dependencies, using existing work and avoiding duplicate execution.

Native Windows/TunerPro remain DEFERRED_POST_S01; full geometry strict FAIL and Lookup2D BLOCKED_PROVENANCE retained. B03/B04/S01 OPEN. No new execution, physical capture, calibration edit, ASM/FLASH/core/XDF/generator/CI/hardware changes.

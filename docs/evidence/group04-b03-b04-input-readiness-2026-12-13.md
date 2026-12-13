# Group 04 — B03/B04 input readiness and remaining evidence gates

Evidence ID: GROUP04-INPUT-READINESS-20261213. Baseline 89b09004ba4a8ee682bfe532f5dfc750a0deca35. Documentary review only; no new CPU executions.

## B03 Family C

Pinned source: [Family C reset/shutdown reconciliation](../en/s01-family-c-reset-shutdown.md), Git blob 5d88c5ecdef49ad4cac63e593ab3759a51c2fd7a. The 2026-12-05 selected dynamic baseline reports 32 reset-marker, 89 modeled QSPI restore, 2048 shutdown-admission and one early-to-Main fixture execution per ROM, 4340 total repeated fixture executions. Preserve these historical results without adding them again. Full producer/fault/RING/interrupt composition and continuous shutdown remain OPEN. The report explicitly limits the historical interpreter's peripheral and interrupt model; do not assume this limitation describes the current shared model.

Original 128 KiB inputs 05007038 and 05293148AA are not present as named standalone files in the current local input directory. The historical private SBEC3-S01-RING-IRQ-evidence.zip (SHA-256 3377e7a52cd9e51bcbefa98cac34df98d3c1317bccebc0cd1574cef6ce2b4f54) is also absent as a named local file. Exact-name conversation/Library search found an XDF and task documents, not the required original payloads. This is not proof of global loss. Request the original archive or both exact images; matched EEPROM remains a separate missing input. No substitution with B04 images.

## B04

Current local original AI/AJ/F/G FLASH files independently rehashed, 4/4 matches to the prior identity gate. No additional coverage credit. The latest numerical audit establishes a limitation of the reference expression beyond the observed sample; no new native qualification. The remaining full lifecycle gate cannot be inferred by combining independent slice counts. [Reset retention](../en/b04-four-reset-retention-2026-12-10.md) and [initial composition](../en/b04-four-initial-composition-2026-12-10.md) expressly distinguish synthetic initial RAM from actual shutdown snapshots and modeled peripheral responses from physical observations. Paired EEPROM and continuous lifecycle remain OPEN. The prior 276 histories remain historical evidence, not new executions.

Local B04_EVENT_ARITHMETIC_20261213.zip and B04_EVENT_NUMERIC_REFERENCE_AUDIT_20261213.zip rechecked for archive SHA-256, size and CRC: both match the recorded archive identity and CRC clean. This is input verification, not a replay or independent verification of the numerical result. Raw archive publication still OPEN.

No changes to firmware, calibration, common model, CI, main, or shared registry. Group 01 owns central integration. Group 05 owns shared model fixes. B03/B04/S01 OPEN; physical DEFERRED.

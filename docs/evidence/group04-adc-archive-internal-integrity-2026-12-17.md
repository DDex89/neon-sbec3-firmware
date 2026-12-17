# Group 04 — ADC boundary archive internal integrity

Evidence ID GROUP04-ADC-ARCHIVE-INTERNAL-INTEGRITY-20261217. Input a0da4740e2db8744cb5a451e46e61ebd5c635fd1. Complements [remote evidence audit](group04-remote-evidence-dependency-audit-2026-12-17.md). All three exact published ZIPs fetched at this immutable input revision via GitHub contents API; decoded in JavaScript, parsed central directory/local headers and decompressed members (stored/DEFLATE). Independently recomputed CRC32 and uncompressed lengths, checked duplicate member names, computed SHA-256 of each payload and checked exact SHA256SUMS.txt membership. SHA-256 self-test abc and CRC32 self-test 123456789 passed. Archived Python code was not executed.

| Archive | Bytes | Container SHA-256 | CRC/size | Manifest hashes |
|---|---:|---|---:|---:|
| [Warm ADC entry](b04-warm-reset-adc-entry-2026-12-17/B04_WARM_RESET_ADC_ENTRY_20261217.zip) | 4227 | 2625c42f725b642ef47e785b02ecd89fb70109f4437d947de2bbe2c4856ae8ab | 5/5 | 4/4 |
| [Warm ADC admission](b04-warm-reset-adc-admission-2026-12-17/B04_WARM_RESET_ADC_ADMISSION_20261217.zip) | 5247 | 45f500daeaf6f077325ffab6dc7fe61e06d9902b21cac9738ee57ef4c1e20fa2 | 5/5 | 4/4 |
| [E2 stage 4 admission](b04-e2-stage4-admission-2026-12-13/B04_E2_STAGE4_ADMISSION_20261213.zip) | 7055 | c411efacb301f4f2f8267cc67769f8d34312e19dfa1042be271ee46dfc149507 | 5/5 | 4/4 |
| Total | 16529 | all three match prior declarations | 15/15 | 12/12 |

Exact manifest membership 3/3. All archives contain the observer/check source, run log, row JSON, summary JSON and manifest. The archive integrity checks are newly performed; embedded numerical summaries are historical and are not independently reproduced CPU results. Internal summary and first row of each archive inspected. The ADC admission summary references the verified entry ZIP hash. Initial composition archive referenced by admission was not independently reopened in this pass. No new CPU execution or coverage.

## Dependency acceptance boundaries (separate cohorts)

- Retained warm Reset: 32/32 historical arrivals at ADC entry; first data access stops 32/32 on an unadmitted read at the same ADC result address, across two instruction sites (24 common-family, 8 G). 144 completed instructions and 176 attempted steps in the admission segment; difference 32 interrupted attempts, not retirement. Complete ADC 0/32. Preserve actual producer state and fixture guard; admit only qualified initial sample provenance, data validity and conversion lifecycle.
- Separately seeded historical ADC -> E2 stages 1–3: 16 selected completed histories. Stage 4 admission reports first peripheral read rejected 16/16, no peripheral dispatch, 0/16 completion. The historical row field retired_delta refers to the model counter, not proven retirement at the rejected operation. QSPI contract and paired EEPROM provenance remain separate gates. Do not sum these 16 with the 32 retained-reset histories as a single lifecycle denominator.

Group 05 HEAD 0262ef4d471056922ae2cbb7f320495cc5fda417 unchanged relative to previous dependency audit. No newly applicable peripheral qualification identified. This pass verifies archive integrity, not silicon behavior, physical timing, code correctness, full ZIP security compliance or historical log authenticity. No firmware, calibration, model, CI, main, central registry or other-group writes. Registration candidate for group 01. Full lifecycle OPEN.

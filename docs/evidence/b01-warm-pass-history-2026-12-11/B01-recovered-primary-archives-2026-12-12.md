# B01 primary archive recovery V2 — 2026-12-12

Group 03; inspection HEAD b3391eea3f2557b8c03cdfcd8f106453ae39375e. Owner uploaded B01_EVIDENCE_RECOVERY_V2_20261212_143841_985717.zip, 275882 bytes, SHA-256 e5c32d8a0a2c9966e75a6976298a87a7b57bb9b54a167535e912162ae18be2c7. All seven exact historical originals recovered; the collector reported a directory/time limit but no target is missing. Raw package opened in the current review. No execution of archived Python or firmware.

| Historical task | Original archive SHA-256 | PASS | Structured log records |
|---|---|---:|---:|
| B01-AB-WARM-PASS-09B | 31633f4f56064b355b1223041f5e1685f0953b1d67c508850cf2a431b7465357 | 8/8 | 8 |
| B01-AB-PRIMARY-WARM-PASS-10A | d11d92b660082d0b44f2db83a2d6517822fa2c9142762e6dad2c5aa1931d214d | 4/4 | 4 |
| B01-WARM-DTC-PROVENANCE-11B | 512a8a533469da64ad7b74d5f12d18c47d0bedadd4680b4fd2ecd7b5fc09d6de | 2/2 | 4 |
| B01-WARM-DTC-PROVENANCE-11C | b1960ff8b37f4d50b206330ba558062d4027fb538d7c327f8f1900ddab1fce19 | 2/2 | 4 |
| B01-DTC-LIFECYCLE-12A | ddc174c5906868543875e5a839741883e25661290c1a6543737f684c03031163 | 2/2 | 268 |
| B01-DTC-LIFECYCLE-12B | 17ebd010349b1b08ba4168e50bed3a7c02861f2d1328dd9b1434bbf1aac868c1 | 2/2 | 2129 |
| B01-DTC-LIFECYCLE-12C | 1827f0d719b50e2457816d58d6c0dac0008ce34e08c56b733bf9607d38265952 | 2/2 | 2129 |

Outer CRC PASS; seven nested CRC PASS; 29 inner members SHA-256 calculated; 22 declared log/runner/base/observer digests match; 15 Python AST parses pass. 4732 log lines read. All 4546 structured records match the corresponding JSON case/report/sample/write/decision/rekey projections; 7 PASS summaries consistent. 22 historical PASS executions/observations, not 22 additive independent cases. 09B covers 04887051 and 05293014AC; 10A covers 05293013AC; 11B/12A/12B cover 04887050 and 05293013AC; 11C/12C cover 04887051 and 05293014AC.

All seven reported source maps identical, 122 paths each, stock pin 804af3afbc053940aba680dd3c234df2c558ce55; canonical source-map SHA-256 b5efc25ecb7a5edd4ddcbc695c43578df5c1e3095236e20bf371476d33d40975 matches prior published pin. This is not a fresh checkout or ROM-byte verification.

Cross-archive audit: initial report objects match 11B->12A/12B and 11C->12C. Baselines match exactly except 12A fault dictionary extends the two original fault entries by seven later observations per ROM; original entries and all other baseline fields match. 12A/12B pre-rekey samples, reports, decisions, writes and final objects exactly equal for both ROMs. Preserve this distinction rather than count repeated observations as independent scenarios. 11C reports exact 09B archive match; 09B raw archive now verified. 12B/12C each contain 10 matched rekey boundaries, 1847 events and 4 reports. External EEPROM persistence explicitly not qualified. New native executions 0, additive global credit 0; historical series 148 B01 + 269 B02 = 417 unchanged, no new coverage inferred.

## Handoff
All seven requested originals independently reopened in group 03. Group 01 may reconcile prior entries to raw-archive-verified provenance; do not label this as coordinator execution or add coverage. Common register/worklist not modified. No further recovery script required for these seven. Remaining B01/B02/S01 open: exact profile qualification, model-dependent aging/expiry and physical retention, natural admission and outstanding producer coverage; assess existing evidence before proposing new execution. Raw archives and full member-digest audit retained outside Git.

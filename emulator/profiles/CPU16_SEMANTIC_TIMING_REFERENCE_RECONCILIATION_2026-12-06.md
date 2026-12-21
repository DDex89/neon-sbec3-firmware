# CPU16 semantic / nominal timing reference reconciliation — 2026-12-06

Documentary data reconciliation, no runtime timing qualification. [Joined evidence matrix](https://github.com/DDex89/ECU-Test-Bench/blob/24919dd7eb45c3ed9340a94ee7d277d9dc1a050f/profiles/CPU16_SEMANTIC_TIMING_REFERENCE_MATRIX_2026-12-06.csv), blob 27309ffd8cdf965194bd5b1c0f3ac9f238263fa4. Sources: [consolidated CCR matrix](https://github.com/DDex89/ECU-Test-Bench/blob/15d9c7eaceb613eb66ae523fb898ab5e4abef2a5/profiles/CPU16_CCR_CONSOLIDATED_MATRIX_2026-12-06.csv), blob 455473646a15d7905839744b288a3b412ecd030d; [independent reference v1](https://github.com/DDex89/neon-sbec3-firmware/blob/6f97cc22f0b00ac8c9cd21c15f5dfc1bd760270f/docs/en/cpu16-timing-reference-v1.json), blob 5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14; [pinned ISA](https://github.com/DDex89/neon-sbec3-firmware/blob/aa1984f1721dd60c5e3ed302baf710b3c7124658/tools/cpu16_isa.json), blob 63f0b9ba88564ec65ea8768e58d8545180a14047.

## Executed documentary checks

All three datasets contain 842 distinct form identities. Compared opcode, mnemonic, mode and size for each row; zero mismatches. Compared historical nominal text with corrected reference text: exactly three known STD corrections (278A, 279A, 27AA: 4 to 6 CLT). No additional corrections inferred. All fixed entries have positive integer scalar matching the reference text; all 49 other entries retain null scalar. No fallback values.

| Reference kind | Forms |
|---|---:|
| Fixed | 793 |
| Conditional reference | 30 |
| Parameterized reference | 2 |
| Entry-only reference | 1 |
| Restricted source order | 14 |
| Restricted iteration | 1 |
| Not applicable | 1 |
| Total | 842 |

Four columns added to the semantic matrix for current reference kind, scalar, reference text, and documentary evidence level. Historical timing columns are retained solely for provenance, not the current timing authority. Readback exact for all 842 joined rows. The independent reference remains authoritative for documentary CLT data. No new runtime timing observations; no reuse of historical nominal subtotal as actual execution time. Existing reference accounting and cross-project studies are not rerun or double-counted.

## Remaining qualification

793 fixed entries are the ordinary nominal reference inventory, not a measured-cycle PASS. The 33 nonfixed nominal entries retain their source-specific scope and the 16 restricted/N/A entries remain separate. Actual timing integration and independent measurement remain OPEN. Full exact-catalogue owner replay of existing accounting helper is pending per [ACCOUNTING-02](https://github.com/DDex89/neon-sbec3-firmware/blob/c9434d2ac4e5d926e9d593cbc41052bae7a01913/docs/en/cpu16-nominal-reference-accounting-02.md); no duplicate runner needed. No new CPU/firmware execution, no source, CI, calibration or hardware changes. S01/B03/B04 remain OPEN.

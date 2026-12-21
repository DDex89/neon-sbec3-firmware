# CPU16 nominal integration — historical regression reuse inventory (2026-12-06)

Static evidence routing following [consolidated plan](https://github.com/DDex89/ECU-Test-Bench/blob/b1c64a61254fc6fc4ab12ba9f44b5f7a87705eeb/profiles/CPU16_TIMING_REUSE_PLAN_2026-12-06.md). No new CPU execution.

## Pinned inputs and checks

- [Q01 executed manifest](https://github.com/DDex89/neon-sbec3-firmware/blob/aa1984f1721dd60c5e3ed302baf710b3c7124658/docs/en/cpu16-qualification-01-manifest.json), blob 2c4fd09038e22f70fd58418e37c90f563c1611a7. Current default-branch path returned 404; historical pinned commit remains readable.
- [Reference v1](https://github.com/DDex89/neon-sbec3-firmware/blob/main/docs/en/cpu16-timing-reference-v1.json), blob 5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14.
- [Joined matrix](https://github.com/DDex89/ECU-Test-Bench/blob/main/profiles/CPU16_SEMANTIC_TIMING_REFERENCE_MATRIX_2026-12-06.csv), blob 27309ffd8cdf965194bd5b1c0f3ac9f238263fa4.
- Owner nominal trace baseline: 41 distinct forms, 88 completed steps, 248 nominal CLT, no observed CLT.

Connector JavaScript metadata reconciliation: 1287 Q01 checks + 346 Q02/Q03 checks + 44 byte/unary checks = 1677 PASS. Checks cover pinned identities, recorded exit/status, key membership, positive recorded counts in selected Q01 suites, partition/union invariants and reported dependency identities in later manifests. These are documentary checks, not simulator assertions.

## Q01 selected ordinary regression records

| Suite | Distinct fixed forms in completed records | Historical completed step records |
|---|---:|---:|
| ALU | 17 | 531548 |
| ALU8 exhaustive | 16 | 4194304 |
| ALU forms | 361 | 235328 |
| Memory | 132 | 53584 |
| RMW / half carry | 26 | 44736 |
| Shift / multiply | 28 | 151168 |
| Register transfer | 34 | 27200 |
| Transfer / exchange | 12 | 196608 |
| Gap data | 9 | 45040 |
| Sum of recorded steps, overlapping | — | 5479516 |

Deduplicated Q01 fixed completed form identities: 586; overlap with previously nominally integrated 41 forms: 40; additional historical candidates: 546. Union including prior nominal forms: 587. Six raised-step records in Gap Data kept outside completed counts. Completed step records can include auxiliary steps and outputs not independently asserted; per-form semantic evidence and timing suitability must retain original fixture limitations.

## Additional pinned historical manifests

| Manifest | Forms | New fixed IDs in this routing union | Cumulative union |
|---|---:|---:|---:|
| [Q02 RMW](https://github.com/DDex89/neon-sbec3-firmware/blob/7954ff98bd3b6c87aa641644e4c4d75cb6a2d9be/docs/en/cpu16-qualification-02-rmw-manifest.json) | 99 | 99 | 686 |
| [Q02 arithmetic](https://github.com/DDex89/neon-sbec3-firmware/blob/ced5c406592117760944265bd35d31d53a8c8258/docs/en/cpu16-qualification-02-arithmetic-manifest.json) | 22 | 22 | 708 |
| [Q03 RMW CCR](https://github.com/DDex89/neon-sbec3-firmware/blob/b56678e55a8fee28e8fa92152e681eef5945cb78/docs/en/cpu16-qualification-03-rmw-ccr-manifest.json) | 141 | 20 | 728 |
| [Q03 transfer/integer CCR](https://github.com/DDex89/neon-sbec3-firmware/blob/332d05a3fb41b5b32a46389c476d8acf87d8708c/docs/en/cpu16-qualification-03-transfer-integer-ccr-manifest.json) | 50 | 0 | 728 |
| [Q02 byte/unary](https://github.com/DDex89/neon-sbec3-firmware/blob/e2520c2c2110d0c3bf85e21bc0862d630c0f3234/docs/en/cpu16-qualification-02-byte-unary-manifest.json) | 34 | 14 | 742 |

All five records report PASS and matching common candidate dependencies against Q01. Blob identities respectively ab0c87050d8177feef2621158fd9d62416bed469, d738cb14cd2c817262ed3df6c69ddbac64e242e7, dfb1f2b1a01f29cd3231cdb39c0b884fa076e6d5, 15bb297b2a9522e0af993c730ac6b41fc215b103, 4fdb7a4983048991cee9511f27e90c9c793b7277. Q02 unary 20 already included by Q03; not counted again.

Final union: 742/793 fixed catalogue IDs (93.57%), comprising 41 prior nominal integrations and 701 additional historical candidates. Remaining outside selected union: 51. These are not proven untested; other historical suites and specialized classes remain outside this selection. This union is not a new timing pass, not proof of nominal trace integration, and not an independent timing observation. Confirmed nominal integration remains 41/793. No historical steps added to global counts.

Next gate: consolidate ordinary fixture reuse by compatibility and coverage rather than reimplementing equivalent test scenarios. Separate restricted, conditional, device-dependent and special semantics. Keep actual timing and physical qualification OPEN. No changes to core, firmware, calibration, CI or hardware.

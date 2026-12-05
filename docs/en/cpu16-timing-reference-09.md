# CPU16-TIMING-REFERENCE-09 — Q03 synchronization and residual reference-data screen

2026-12-05. Documentary evidence only; no new CPU execution.

## Cross-repository reconciliation

Reviewed the latest two commit summaries in all 17 accessible DDex89 repositories and the six additional researchDeltas since REFERENCE-08 (283 to 289 at initial read). All six concern FCC ADC evidence; they do not provide CPU16 timing evidence. HC11 nominal timer rollover preparation and replay are architecture-scoped and are not CPU16 evidence. This was a commit-summary and registry review, not an exhaustive review of every branch or changed file.

The SBEC3 candidate has advanced to [Q03](https://github.com/DDex89/neon-sbec3-firmware/tree/136d0ecc936036a99c825054f12b746162805665). [Owner execution manifest](https://github.com/DDex89/neon-sbec3-firmware/blob/136d0ecc936036a99c825054f12b746162805665/docs/en/cpu16-qualification-03-transfer-integer-ccr-manifest.json), blob 15bb297b2a9522e0af993c730ac6b41fc215b103: 50 forms, 9472 steps, reported PASS, no independent rerun. Matrix independently counted 842 unique forms with targeted observations, 805 with selected whole-CCR comparisons and 37 remaining whole-CCR forms. These are reused semantic results, not timing evidence.

## Correction propagation

The new [Q03 matrix](https://github.com/DDex89/neon-sbec3-firmware/blob/136d0ecc936036a99c825054f12b746162805665/docs/en/cpu16-qualification-03-transfer-integer-ccr-opcodes.csv), blob 900e7c4a089c8a457adcec6c5d56ed2fd773d170, was compared against the corrected Q02 reference across all 842 opcode identities, mnemonics, modes, lengths and timing fields. Exactly three nominal timing values differed, corresponding to the already documented STD corrections. No new reference defect is counted.

[Corrected Q03 matrix](https://github.com/DDex89/neon-sbec3-firmware/blob/afa7bdb4043e2b3341a329a5c1bcca48dba3304e/docs/en/cpu16-qualification-03-transfer-integer-ccr-timing-corrected-opcodes.csv), blob c8371d442d55ce718b83ecb1982f5ecef29f0187, published separately. Exactly three rows changed, 839 unchanged; readback content exact. Future matrix revisions should use the corrected timing data as an independent reference and preserve all new semantic evidence. Do not revert the three STD E-indexed values to the earlier transcription. See [REFERENCE-08](https://github.com/DDex89/neon-sbec3-firmware/blob/5da333763efb1a5737d7faae662f3ff0e259411c/docs/en/cpu16-timing-reference-08.md) for prior manual evidence.

## Residual reference-data screen

The 85 forms outside the historical estimated-access arithmetic screen were classified; 69 nominal entries were checked for positive even integral values and consistency with the nominal aligned instruction-fetch lower bound. This was a basic data sanity screen against the existing reference, not a fresh manual review or independent bus-timing model.

| Type | Forms | Numeric alternatives or bases |
|---|---:|---:|
| Scalar | 36 | 36 |
| Conditional | 30 | 60 |
| Entry-only | 1 | 2 |
| Parameterized base only | 2 | 2 |
| Total | 69 | 100 |

Zero failures of the stated checks. The 16 restricted entries remain excluded (14 source conflicts, RMAC iteration semantics, BGND no scalar). Historical estimated-access arithmetic screen remains 757/842, plus this separate basic screen of 69 forms; do not claim equivalent operand/bus verification across all 826. Full timing implementation and hardware validation are open.

No new native executions, no new firmware cases, no changes to emulator or firmware. Historical files remain intact. S01/B03/B04 OPEN.

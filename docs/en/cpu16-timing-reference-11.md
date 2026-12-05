# CPU16-TIMING-REFERENCE-11 — ordinary instruction access-rule reconciliation

2026-12-06. Documentary review and arithmetic only; no native execution.

Candidate HEAD at inspection afa7bdb4043e2b3341a329a5c1bcca48dba3304e; corrected Q03 matrix blob c8371d442d55ce718b83ecb1982f5ecef29f0187 unchanged. Common registry 311 entries at initial read, two new entries concern TCC and FCC ADC, not CPU16 timing. No new candidate revision found.

Primary source: [Motorola CPU16RM](https://www.nxp.com/docs/en/reference-manual/CPU16RM.pdf). Visually inspected printed pp. 8-1, 8-2 (sections 8.1, 8.2.1, 8.2.2.1–2 and table 8-1), 5-7 (tables 5-13 and 5-14), 6-277, 6-201, 6-283. The three previously published STD corrections remain confirmed.

Recomputed residuals for the historical 637-form ordinary-instruction screen against the corrected Q03 matrix, using nominal aligned 16-bit transfers and manufacturer general access rules. Immediate operands are included in program fetch. This is a rule-based documentary consistency check, not independently observed bus transactions.

| Group | Forms | Zero residual | Two-clock residual |
|---|---:|---:|---:|
| ALU | 360 | 192 | 168 |
| Load | 71 | 41 | 30 |
| Store | 63 | 60 | 3 |
| RMW explicitly enumerated | 110 | 86 | 24 |
| Clear | 11 | 11 | 0 |
| Test | 11 | 8 | 3 |
| INC/INCW, inferred RMW | 11 | 8 | 3 |
| Total | 637 | 406 | 231 |

All 637 residuals are nonnegative even integers. Section 8.2.2.2 does not explicitly enumerate INC/INCW among the examples; table 5-13 documents their memory read/modify/write semantics, and table 6-36 p. 6-277 gives 8 CLT for all eleven forms. The two-access interpretation for these eleven forms is inferred from documented operation, not a separately measured bus trace. Keep this qualification explicit.

This reuses the same 637 forms from REFERENCE-05, not additional unique coverage. Remaining prior 120 forms still need a separate access-rule evidence review. Combined historical arithmetic scope remains 826/842, with 16 restricted entries unchanged. No new confirmed discrepancies or native executions; no change to candidate core, firmware, calibration, CI, hardware or global firmware case counts. S01/B03/B04 OPEN.

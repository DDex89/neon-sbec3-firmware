# CPU16-TIMING-REFERENCE-10 — remaining nominal-access arithmetic

Date: 2026-12-06. Documentary reference arithmetic only; no native CPU execution.

## Synchronization before work

Candidate HEAD at inspection: afa7bdb4043e2b3341a329a5c1bcca48dba3304e. The corrected Q03 matrix is still present, blob c8371d442d55ce718b83ecb1982f5ecef29f0187; no newer candidate revision found in this pass. Common registry had 308 researchDeltas, 18 more than the previous pass. In particular CPU16-OWNER-ALU-RMW-ISA-REPRODUCTION-20261205 reports 5,005,916 replayed ALU/RMW checks and the existing ISA inventory. Reuse as owner reproduction, not additional unique semantic forms or timing evidence. Other new entries are architecture-specific or unrelated to this timing scope. No all-branch exhaustive review claimed.

## New arithmetic check

[Corrected Q03 reference matrix](https://github.com/DDex89/neon-sbec3-firmware/blob/afa7bdb4043e2b3341a329a5c1bcca48dba3304e/docs/en/cpu16-qualification-03-transfer-integer-ccr-timing-corrected-opcodes.csv). Visually inspected [CPU16RM](https://www.nxp.com/docs/en/reference-manual/CPU16RM.pdf), printed pages 8-2 through 8-5 (PDF pages 376–379), tables 8-1 through 8-4 and section 8.3. Used tabulated nominal totals from the pinned matrix and the manufacturer access-count rules for aligned 16-bit transfers with two clocks per bus cycle. Checked nonnegative even residuals after deducting the documented program and operand access costs. For affine costs, checked constant and variable coefficients separately; for conditional and entry-only costs, evaluated each documented alternative. No actual memory-access measurement or hardware cycle validation.

| Group | Forms | Arithmetic checks | Failures |
|---|---:|---:|---:|
| Ordinary register/immediate | 12 | 12 | 0 |
| Conditional flow | 30 | 60 | 0 |
| Other flow | 17 | 17 | 0 |
| Fixed stack operations | 6 | 6 | 0 |
| Affine stack operations | 2 | 4 | 0 |
| Stop/wait entry | 2 | 3 | 0 |
| Total | 69 | 102 | 0 |

This replaces the need to repeat the 69-form basic sanity screen in REFERENCE-09. The new 69-form manufacturer-access-based screen is separate from the historical 757-form estimated-access screen. Together they cover 826/842 forms at their stated evidence levels; do not upgrade the historical estimated accesses to independently verified per-form bus counts. 16 forms remain excluded: 14 bit-branch source-order conflicts, RMAC iteration semantics and BGND without scalar. No claim that source conflicts have been resolved.

No candidate core, firmware, calibration, CI or hardware changes. No new native executions, unique semantic forms or firmware cases. S01/B03/B04 remain OPEN. Next: document remaining source restrictions and separately review historical estimated-access assumptions against manufacturer rules before integration.

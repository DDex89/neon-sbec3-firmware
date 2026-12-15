# Group 04 — per-ROM lifecycle acceptance matrix

Evidence ID GROUP04-LIFECYCLE-MATRIX-20261215. Input a0c18282ca5a9dbc94c3cb7a1c6be15e01332a12; stock main a12746d82580438387eb2fbb419f24ff79db10bb. Documentary consolidation requested by the group 04 acceptance criteria, not new functional qualification.

## Inputs

Local Python reopened the owner archive SBEC3-S01-RING-IRQ-evidence.zip (3188299 bytes, SHA-256 3377e7a52cd9e51bcbefa98cac34df98d3c1317bccebc0cd1574cef6ce2b4f54), CRC clean, 64 unique members, 63/63 manifest hashes. All seven FLASH payloads independently rehashed in this pass.

| Family | ROM | Bytes | SHA-256 |
|---|---|---:|---|
| C | 05007038 | 131072 | 82581758ea9cfbe3f45e01e27b425a1569caa99b6170c1f88fd6cdab9694f651 |
| C | 05293148AA | 131072 | 1c39aaef1f4702d2c4aeb1c35612083495a25a243705c62e99df11ba4ecb3951 |
| D | 05269833AH | 262144 | 91cb7e264c3cc657153ccab9c8137ef2ae12d96ce5dae670ed29a4a3ed6af9da |
| E | 05269833AI | 262144 | 37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd |
| E | 05269834AJ | 262144 | 936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3 |
| F | 05293190AC | 262144 | f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea |
| G | 05032017AA | 262144 | 0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4 |

FLASH admission 7/7. Paired EEPROM admission 0/7: no paired image qualified, not proof none exists. Private binary publication OPEN.

## Selected historical evidence, not additive unique coverage

| ROM | Selected shutdown/rekey | Selected Reset | Selected subsequent startup | Complete lifecycle |
|---|---|---|---|---|
| 05007038 | 2048 admission fixtures; 1 early rekey | 32 marker fixtures, 89 modeled restore fixtures | 1 selected early-rekey trajectory through first Main, per historical report | OPEN |
| 05293148AA | 2048 admission fixtures; 1 early rekey | 32 marker fixtures, 89 modeled restore fixtures | 1 selected early-rekey trajectory through first Main, per historical report | OPEN |
| 05269833AH | 3 selected compositions to guarded Reset (index) | 8 warm + 4 cold-prefix (index) | 528 selected Crank/Purge compositions; separate 48 MainLoop-entry observations + 8 waits | OPEN |
| 05269833AI | 69 selected rekey histories | 24 isolated retention; 8 warm + 8 cold-prefix compositions | 4 selected ADC-to-E2.3 joins; 1 ADC wait; E2.4 completion 0/4 | OPEN |
| 05269834AJ | 69 selected rekey histories | 24 isolated retention; 8 warm + 8 cold-prefix compositions | 4 selected ADC-to-E2.3 joins; 1 ADC wait; E2.4 completion 0/4 | OPEN |
| 05293190AC | 69 selected rekey histories | 24 isolated retention; 8 warm + 8 cold-prefix compositions | 4 selected ADC-to-E2.3 joins; 1 ADC wait; E2.4 completion 0/4 | OPEN |
| 05032017AA | 69 selected rekey histories | 24 isolated retention; 8 warm + 8 cold-prefix compositions | 4 selected ADC-to-E2.3 joins; 1 ADC wait; E2.4 completion 0/4 | OPEN |

Rows contain distinct scopes and may overlap; do not add columns. The C early-rekey cases are repeated descriptions of the same two observations, not four. The AH final-tail entry checkpoints are not First Main execution. Synthetic initial RAM is not a prior shutdown snapshot. All four E2 stage summaries re-opened from local ZIPs: 16 completed selected joins, 4 bounded waits excluded, 3444 incremental retired instructions across the same 16 trajectories; 0/16 stage4 completion. No newly qualified trajectory.

Sources at input revision: [Family C dynamic baseline](../en/s01-family-c-reset-shutdown.md), blob 5d88c5ecdef49ad4cac63e593ab3759a51c2fd7a; [four-ROM shutdown](../en/shutdown-256k-audit.md), b4889900d77fc2ec2b7b0f810b25ed791bff7003; [retention](../en/b04-four-reset-retention-2026-12-10.md), 471814318c5abf7d9b2b6c351cbca070d87547bd; [initial composition](../en/b04-four-initial-composition-2026-12-10.md), 40430f3d2b12bfff6d460ee834c5767fca0ee2a4; [AH index](../en/b04-ah-group04-evidence-index-2026-12-10.md), ef7ef9fc55147aee7ffdc033f90118cbe0e68eaa; [E2 admission reconciliation](b04-e2-stage4-admission-2026-12-13/README.md), 39bc0ce9ba7ce07363d962d848cacd7eb1dc6b6a.

## AH intake delta

Reopened local Crank/Purge primary log; all 528 rows parsed, 528 distinct printed keys, 744870 steps, each row's segment sum consistent. Delay categories 512/8/8. The previous intake arithmetic (86512 reported cases and 2937065 steps) now includes the recovered 528 cases and 744870 steps: 87040 reported cases / 3681935 steps. This is an arithmetic sum of historical records, not unique trajectories. [Exact report/log recovery](b04-ah-crank-purge-recovery-2026-12-15/README.md), b7f6484983b0bb59a177572c5e0282749140366b. Runner remains missing. Supersedes missing FLASH and missing Crank/Purge report/log statements in [earlier handoff](group04-ah-continuity-handoff-2026-12-15.md).

## Acceptance gates

All seven full lifecycles OPEN. B03 natural producer/fault composition and complete shutdown OPEN. AH startup continuity OPEN. AI/AJ/F/G E2.4–6 OPEN. Group 05 latest observed HEAD 201608cc8f3c0c1ae15e79bc204f194f949f4813 unchanged from preceding review; no new applicable peripheral acceptance demonstrated. Need owner-supplied paired EEPROM or explicit scope exclusion, and applicable qualified common peripheral model from group 05. Physical DEFERRED. Registration candidate for group 01; no central registry write or direct message delivery asserted. No firmware, calibration, model, CI, main or other group modifications. No CPU execution in this pass.

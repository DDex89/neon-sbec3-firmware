# CPU16 selected CCR evidence consolidation — 2026-12-06

[Consolidated matrix](https://github.com/DDex89/ECU-Test-Bench/blob/15d9c7eaceb613eb66ae523fb898ab5e4abef2a5/profiles/CPU16_CCR_CONSOLIDATED_MATRIX_2026-12-06.csv), Git blob 455473646a15d7905839744b288a3b412ecd030d. Derived from the immutable Q03 transfer/integer matrix at 136d0ecc936036a99c825054f12b746162805665 (blob 900e7c4a089c8a457adcec6c5d56ed2fd773d170). The original columns and all 842 rows are preserved exactly; four evidence columns appended. Historical Q03 is not overwritten.

| Evidence class | Forms |
|---|---:|
| Prior selected whole modeled CCR | 805 |
| Historical assertion reconciliations, whole modeled CCR | 32 |
| Owner NOP and ordinary call regressions | 4 |
| DAA defined fields only | 1 |
| Total | 842 |

Selected whole modeled CCR: 841/842. Combined selected modeled CCR and separate DAA defined-field assertion scope: 842/842. Every residual row has a pinned source and limit. The 32 historical whole-CCR forms and one DAA form are not new executions. NOP owner 8192 and ordinary call owner 24576 primary plus 24576 supporting RTS steps were previously registered; no additional dynamic count in this consolidation. All selected model assertions retain their original scope; undefined states and manual-policy restrictions are not architecture-wide conformance.

Readback validation: 842 unique opcode rows, 805 original selected whole-CCR rows, 33 historically reconciled rows including DAA, 4 owner-tested rows; 841 whole modeled CCR and one defined-only. All original row prefixes and original header preserved. This is the consolidated evidence view in ECU-Test-Bench, not a modification of the stock repository historical Q03 matrix. No changes to simulator source, firmware, calibration, CI or hardware. Architecture-wide, timing and physical qualification remain open.

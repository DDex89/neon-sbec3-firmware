# CPU16-TIMING-REFERENCE-12 — remaining ordinary access-rule reconciliation

2026-12-06. Documentary arithmetic only; no CPU execution.

Candidate HEAD at inspection afa7bdb4043e2b3341a329a5c1bcca48dba3304e. Common registry 315 entries at initial read; one new entry, HC11-120, records architecture-specific replay preparation rather than CPU16 timing evidence. Corrected Q03 matrix blob c8371d442d55ce718b83ecb1982f5ecef29f0187 remains unchanged. Independently counted 842 targeted semantic forms, 805 selected whole-CCR forms; three STD values remain 6.

## Reconciliation of REFERENCE-07

Compared the same 120 previously screened forms with manufacturer access rules from [CPU16RM](https://www.nxp.com/docs/en/reference-manual/CPU16RM.pdf), printed pp. 8-2, 8-4, 8-5 (tables 8-1, 8-5, 8-6 and section 8.3), and LDHI glossary p. 6-142. Page images inspected in this pass. Used the pinned [corrected Q03 matrix](https://github.com/DDex89/neon-sbec3-firmware/blob/afa7bdb4043e2b3341a329a5c1bcca48dba3304e/docs/en/cpu16-qualification-03-transfer-integer-ccr-timing-corrected-opcodes.csv). Nominal aligned 16-bit bus, two system clocks per bus access. Computed the residual from documented program and operand access counts, including zero external operand accesses for register/immediate operations.

| Group | Forms | Arithmetic failures |
|---|---:|---:|
| Register/inherent (excluding LDHI) | 103 | 0 |
| Immediate (excluding MAC) | 9 | 0 |
| MOVB/MOVW | 6 | 0 |
| MAC | 1 | 0 |
| LDHI | 1 | 0 |
| Total | 120 | 0 |

Residual distribution (system clocks: count): 0:102; 2:7; 4:2; 6:3; 8:2; 20:2; 22:1; 36:1. All 120 nonnegative and even, all program access counts agree with the encoded lengths in this scope. No new unique coverage: this rechecks REFERENCE-07.

LDHI documentation inconsistency: individual glossary p. 6-142 labels the mode EXT while summary p. 6-279 labels INH. Both specify the same two-byte opcode without an explicit operand, 8 CLT and two implicit word reads. Q03 records INH, two bytes, 8 CLT. No decoder modification or timing correction warranted by this label discrepancy. LDHI's operand count derives from its operation description rather than a dedicated table 8-6 row.

## Consolidated evidence

637 forms rechecked in REFERENCE-11, 69 in REFERENCE-10, 120 in this pass: 826/842 distinct nominal entries have a manufacturer-rule-based documentary arithmetic screen. This includes 11 inferred INC/INCW RMW access counts and the explicitly described LDHI reads. It is not independent physical measurement, and does not validate the emulator's actual cycle count or bus behavior. Remaining 16 restrictions unchanged: 14 bit-branch source-order conflicts, RMAC iteration semantics, BGND no scalar. No new native executions or firmware cases. No core, firmware, calibration, CI, Family G or hardware changes. S01/B03/B04 OPEN.

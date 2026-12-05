# CPU16-TIMING-REFERENCE-13 — documentary closure with explicit restrictions

2026-12-06. Documentary reference inventory CLOSED WITH RESTRICTIONS; native timing implementation and physical qualification OPEN.

## Baseline and synchronization

Candidate HEAD inspected: afa7bdb4043e2b3341a329a5c1bcca48dba3304e. [Corrected Q03 matrix](https://github.com/DDex89/neon-sbec3-firmware/blob/afa7bdb4043e2b3341a329a5c1bcca48dba3304e/docs/en/cpu16-qualification-03-transfer-integer-ccr-timing-corrected-opcodes.csv), blob c8371d442d55ce718b83ecb1982f5ecef29f0187: 842 rows, all three STD corrected values retained. Registry at initial inspection: 318 researchDeltas; the two additions since REFERENCE-12 concern FCC ADC and add no CPU16 timing evidence.

## Final disposition of the restricted entries

Primary source: [Motorola CPU16RM](https://www.nxp.com/docs/en/reference-manual/CPU16RM.pdf), visually inspected printed pp. 6-53, 6-65, 6-67, 6-179–180, 6-273–274, 6-286, 8-3, 8-5 and 11-8. Targeted search found no authoritative erratum resolving the conflicts; an earlier 1991 edition could not be opened.

The 14 bit-condition branch entries are fully catalogued, with the source-order conflict retained rather than silently assigning a value. Under the manual's nominal bus-cost formula, all eight long forms contradict the literal ordering; reversing the pair eliminates the negative residual. The six short forms admit both orderings mathematically, so the reversal cannot be established uniquely by that test. Both orderings were checked for each form (28 comparisons); eight literal-order failures and zero reversed-order failures. The consistent interpretation is a provisional model choice, not silicon evidence. Keep all 14 entries marked restricted in the canonical reference until independent confirmation. Source: Table 6-36 and note 2, Table 8-2 and section 8.3.

RMAC: formula in glossary and the iteration-dependent access rules in Table 8-6 are compatible as functions of the iteration count. The glossary and section 11.7.3.2 disagree by one iteration at the documented boundary, hence by 12 nominal system clocks. Preserve this explicit source conflict; do not change the existing emulator policy or claim measured timing.

BGND: the glossary expressly supplies no nominal scalar. Classify as NOT APPLICABLE for a fixed ordinary instruction duration, not as an unfinished transcription. Debug-mode and exception behavior remain separate implementation/qualification requirements.

## Documentary exit gate

| Evidence | Forms |
|---|---:|
| Reference entries inventoried and disposition assigned | 842/842 |
| Nominal entries with prior rule-based arithmetic screen (REFERENCE-10–12) | 826 |
| Bit-condition branch source-order restrictions | 14 |
| RMAC iteration-count restriction | 1 |
| BGND scalar not applicable | 1 |

The 826 prior screens retain their documented operation-based inferences. The final 16 dispositions are not additional independent native coverage. No further repetition of the same document checks is required unless an authoritative new source appears. Preserve the corrected matrix and the restrictions; distinguish documentary completion from actual cycle accuracy.

Remaining acceptance gates: timing integration into the emulator; independent nominal execution validation; physical/bus timing and hardware resolution of source conflicts; remaining architectural/CCR and system-level qualification as tracked by Work. No new native executions, no firmware cases, no changes to core, stock firmware, calibration, CI, Family G or hardware. S01/B03/B04 remain OPEN.

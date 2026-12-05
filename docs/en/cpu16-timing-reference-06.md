# CPU16-TIMING-REFERENCE-06 — cross-matrix reconciliation

2026-12-05. Documentary verification; no native execution.

Compared all 842 rows of the [Q02 branch opcode matrix](https://github.com/DDex89/neon-sbec3-firmware/blob/6aa78e39ce5df4b31e3b179a04dab2d20959024f/docs/en/cpu16-qualification-02-branch-opcodes.csv) (blob ae7cfd9084c55f3612534d0504e87bac8d58fdb3) against the pinned ISA blob 63f0b9ba88564ec65ea8768e58d8545180a14047. 842 unique opcode identities; zero mnemonic/mode/length mismatches. Compared the 637 forms previously screened in [TIMING-REFERENCE-01–05](https://github.com/DDex89/neon-sbec3-firmware/blob/182bd85afaebea1b3dbad0798dd8b6549720ece8/docs/en/cpu16-timing-reference-01-05.md): 634 match, three discrepancies.

## Confirmed reference transcription corrections

| Opcode | Form | Q02 matrix | Correct reference (CLT) |
|---|---|---:|---:|
| 278A | STD E,X | 4 | 6 |
| 279A | STD E,Y | 4 | 6 |
| 27AA | STD E,Z | 4 | 6 |

[CPU16RM glossary p. 6-201 (PDF page 269)](https://www.nxp.com/docs/en/reference-manual/CPU16RM.pdf#page=269) and [Table 6-36, p. 6-283 (PDF page 351)](https://www.nxp.com/docs/en/reference-manual/CPU16RM.pdf#page=351) both explicitly give 6 CLT. Both page images independently reviewed. These are reference-data discrepancies, not evidence of an execution defect. Correction was previously identified in chat but did not propagate into this published matrix.

The matrix contains 826 nominal-reference forms, 14 source-order conflicts, one no-scalar form and one open iteration-semantics form. Of the 205 forms outside the previous arithmetic screen, 189 have nominal-reference status, 14 have source-order conflicts, one has no scalar and one has unresolved iteration semantics. This classification is not a new timing validation.

Parallel Q02 branch evidence now reports 801/842 targeted semantic forms, 561 selected whole-CCR comparisons and 41 dispatch-only forms. Reuse existing evidence without additional count. The matrix remains historical evidence: preserve it and apply the three timing corrections in the next current reference revision, without modifying semantic fields. No candidate edits or native run in this pass. Independent per-form timing validation and timing implementation remain OPEN; 205-form arithmetic screen remains outstanding. No firmware or hardware changes; S01/B03/B04 OPEN.

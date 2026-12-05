# CPU16-TIMING-REFERENCE-08 — remaining reference comparison and matrix correction

2026-12-05. Documentary evidence only.

## Published correction

Latest inspected candidate at f300e31d29d99d1aba39424343a8f36674cbd97e contained the Q02 arithmetic matrix (blob 8265c19a2109a3166f540df00395adecd606cca3), with 823 targeted semantic forms and 19 open. The three STD E-indexed timing values still read 4. Both CPU16RM p. 6-201 and table 6-36 p. 6-283 were visually rechecked; they give 6 CLT.

[Corrected matrix](https://github.com/DDex89/neon-sbec3-firmware/blob/53c4d1f79fc15adc24ec32ac97ee38ec5abc8bce/docs/en/cpu16-qualification-02-arithmetic-timing-corrected-opcodes.csv), blob 0777b3e66999307191e9f4335d25dadebac72237, published as a new candidate document. Exactly three rows differ from the source and only the nominal time field was changed; 839 rows unchanged. Readback exact. Historical matrix retained. Semantic coverage and execution counts unchanged.

## Remaining reference inventory

Compared the remaining 85 forms outside REFERENCE-01–07 using CPU16RM table 6-36 pages 6-273, 6-274, 6-277–279, 6-281–283, 6-285–286 and LPSTOP glossary p. 6-147. The displayed reference entries agree for 85/85; this includes explicitly unresolved entries and does not resolve their meaning.

- 69 forms have unambiguous nominal reference entries (including conditional and parameterized entries).
- 14 bit-branch forms retain the source-order conflict.
- RMAC: formula transcribed; iteration semantics still open.
- BGND: no nominal scalar specified.
- LPSTOP: glossary explicitly confirms 4 for S=1 and 20 for S=0; entry only, not elapsed stopped time.

Source: [Motorola CPU16RM](https://www.nxp.com/docs/en/reference-manual/CPU16RM.pdf).

Cumulative documentary comparison scope 842/842, of which 826 are nominal-reference entries and 16 retain the stated restrictions. The previous estimated-access arithmetic screen remains 757/842; this pass compared reference entries rather than performing a new detailed bus-access arithmetic screen. No new native executions, firmware counts, timing implementation or hardware qualification. No historical semantic evidence overwritten. S01/B03/B04 OPEN.

Next: reconcile remaining reference ambiguities against authoritative evidence; do not repeat already recorded table comparisons. Detailed timing implementation and physical validation remain distinct gates.

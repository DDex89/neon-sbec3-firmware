# TCC-04 — Family B stock functional identification (2026-12-05)

Scope: documentary identification and static structural comparison of ordinary TCC behavior. No new CPU execution, firmware or calibration modification, CI or hardware activity.

Before this pass checked the shared registry (blob 77b51dd1576181cb4fb316ad08aed1823741bf35), TCC-03 and current SBEC3 revision 7b6900c15a3e80c7260bdac999b3641f31630b87.

## Identification

The 05293013AC catalogue already documents eight TCC monitor calibration items, and the generated equates include TCC-specific state names. The bank1 source contains an unnamed routine immediately before the named TccMonitor. The reference Family A TccLockupControl span is used as a structural comparator. Within the searched preceding region, one candidate has exactly the reference ordered mnemonic sequence and instruction count.

Pinned source references:
- [04887050 bank1](https://github.com/DDex89/neon-sbec3-firmware/blob/7b6900c15a3e80c7260bdac999b3641f31630b87/src/04887050/bank1.asm), blob acb4b0098910df5926d04e63c2bb121c0c3bfc66.
- [05293013AC bank1](https://github.com/DDex89/neon-sbec3-firmware/blob/7b6900c15a3e80c7260bdac999b3641f31630b87/src/05293013AC/bank1.asm#L5420-L5529), blob c40f669dd32dcec886a14ce53d43b35a8b41d49b.
- [Family B catalogue](../catalogue/05293013AC.md), blob 4c9d3cc7393e9d9ae5293b8741ca4a4ea6b69dd0.

## Structural results
Remove comments and empty lines, normalize whitespace, and replace local label definitions and references by their ordinal within the selected span.

| Metric | Family A | Family B |
|---|---:|---:|
| Statements | 105 | 105 |
| Instructions | 86 | 86 |
| Label definitions | 19 | 19 |
| Lookup call sites | 2 | 2 |

Ordered mnemonic sequences and local label reference patterns match exactly. 81/105 normalized statements equal, 24 differ. Among those 24, 22 preserve the textual hexadecimal immediate-literal pattern and two differ; this is a textual metric, not a resolved functional difference. Operand semantics remain OPEN.

## Disposition

The previously missing Family B routine identity is supported by independent structural and naming-context evidence. Treat Family A/B as a common structural group for documentation reuse; do not infer configuration, calibration or runtime equivalence. Existing AC sibling report records zero code differences, so no repeated sibling analysis was performed. No bulk symbol rename or original source changes. Other structural groups C and D/E/F/G retain TCC-03 evidence. Full functional and physical qualification remains OPEN. 

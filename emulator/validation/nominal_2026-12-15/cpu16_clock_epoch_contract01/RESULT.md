# CLOCK_EPOCH_CONTRACT01 — connector UNIT PASS / primary publication COMPLETE

Group 05. Prior epoch_evidence.json at 7ca10b6debed2ad35849eac865a8d76434455479 (blob 1b63b484b63ee6017a53cc59e79948f7cca94fb1) already reconciles MMIO reset evidence: 14 tagged and 28 untagged decisions, four explicit epochs, two warm transitions, zero clock anchors. No original CPU fixture reruns. RESET_EPOCHS01 is lifecycle evidence, not clock validation.

New pure nominal accounting contract: unique epoch ID and optional supplied nominal anchor at explicit begin; separate subtotal, unknown and completion counts. Reset identity alone supplies no anchor. Unknown duration invalidates subsequent nominal coordinates within that epoch while preserving the known subtotal. A new epoch with an explicit supplied nominal anchor does not repair previous unknown time or establish a global timeline. Mid-epoch reanchoring, foreign/stale IDs, duplicate IDs, invalid duration and overflow rejected. Denial contributes zero duration by abstract contract only. No observed or physical coordinates.

Actual synchronous JavaScript execution in connector: generated histories up to five records, three supplied nominal anchors (0, 17, safe-integer limit minus 30), independent BigInt prefix oracle scoped by latest begin.

| Metric | Count |
|---|---:|
| Histories | 16809 |
| Prefix observations | 81234 |
| Assertions | 819968 |
| Epoch starts across prefixes | 35214 |
| Unanchored starts | 17607 |
| Unknown-coordinate prefixes | 53709 |
| Unknown-duration prefixes | 26184 |
| Multi-epoch histories | 12120 |
| Rejection controls | 19 |
| Actual CPU executions | 0 |

Publication ae81ab84d492318cf6c1f8b643af49ba7dbf01e5. Source blob 07a24a851500c3af3e3e4ad49dc36a9e87ee1d60, stdout 95644e4346afbe5b63f1af34dfc363bbaa75df93, report b25ae4fe5c85df7c4b7f4b3a940dc5ee9c4385ce. Published source retrieved and replayed in connector; stdout byte-for-byte matches log and report counters. Repeated assertions not counted twice. No standalone Node replay, ZIP, native CPU run, or independent device-clock observation.

Next candidate: isolated nominal device-tick delivery at known boundaries only, preserving unknown epochs. Actual CPU/MMIO/peripheral scheduler binding remains OPEN. Fixed domain 793/793 and all 842 dispositions unchanged. Main a4c99e614dd7d69fbaa5a2050acb9d56919884c7; no central register, main, firmware, core or other-group modifications.

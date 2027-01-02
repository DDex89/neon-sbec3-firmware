# B04 AH — historical O2/OBD log reconciliation, 2026-12-14

Evidence ID B04-AH-O2-OBD-RECOUNT-20261214. Group 04. Input revision 359ffba957a3c1a914107a4820542a8b68a8c3ec. Independent documentary recount of an existing isolated diagnostic sample; no additional native execution, coverage credit, or modification of diagnostic behavior.

The [AH evidence index](../en/b04-ah-group04-evidence-index-2026-12-10.md) reports 1584 cases under B04-AH-STARTUP-O2-OBD-20261210 and notes an initial oracle correction. Retrieved every rendered line of three owner Library logs, not their raw bytes:

| Historical log | Lines | PASS rows | Recomputed steps |
|---|---:|---:|---:|
| B04_AH_STARTUP_O2_OBD_INITIAL_2026-12-10.log | 1037 | 1024 | 232476 |
| B04_AH_STARTUP_O2_CONTROLS_2026-12-10.log | 55 | 48 | 8156 |
| B04_AH_STARTUP_OBD_2026-12-10.log | 519 | 512 | 415232 |
| Total | 1611 | 1584 | 655864 |

Two independent parser passes verified row formats and grouped records by source and input-case key. 1584/1584 unique keys across the three logs; zero overlap between initial O2 and extra O2 controls. All three rendered headers agree on ROM and historical CPU model identities. The O2 control and later OBD summaries agree with recomputed counts and step sums. The first log has a traceback and assertion error after the 1024 successful O2 rows, not a complete successful O2/OBD process. No failed case credited; the subsequent OBD log is a distinct historical execution. No explicit EXIT line in the retrieved logs. Raw-byte archive identity, corrected runner and original process exit codes are not independently verified by this review. No claim of a new semantic oracle, complete diagnostic coverage, physical emissions validation or continuous startup.

Recount PASS; the previously reported 1584 historical outcomes are substantiated by the rendered primary logs. The 1072 O2 and 512 OBD reported outcomes are separate selected slices, not full lifecycle trajectories. Preserve initial failed run in provenance rather than treating all three as exit-0. Do not add the 655864 reported steps again to existing coverage totals.

Next acceptance gate for AH: original source/report and log byte identity, then upstream-to-downstream continuity using unmodified offline model and properly documented inputs. Registration by Group 01. Group 05 peripheral qualification dependency for the separate AI/AJ/F/G E2.4 composition remains unconfirmed in this review. AH First Main, B03/B04/S01 OPEN; physical DEFERRED. No firmware, core, calibration, CI, main, other group, or registry changes.

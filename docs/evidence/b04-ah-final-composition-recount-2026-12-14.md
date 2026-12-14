# B04 AH — primary final-tail log reconciliation, 2026-12-14

Evidence ID B04-AH-FINAL-COMPOSITION-RECOUNT-20261214. Group 04. Baseline 306eb1d69f28e3b7a01aa651a2a4f017f889d3e4. Independent recount of the historical final-tail log, not a new CPU execution.

Source: B04_AH_FINAL_COMPOSITION_2026-12-10.log, owner Library file, reported size 4986 bytes. All 61 rendered lines retrieved. Raw-byte materialization was attempted but unavailable for this Project file; no independently verified raw SHA-256 or byte-identical primary-log publication is claimed. The displayed header reports Python 3.13.5, 05269833AH ROM SHA-256 91cb7e264c3cc657153ccab9c8137ef2ae12d96ce5dae670ed29a4a3ed6af9da, and the three historical CPU model pins matching the [AH evidence index](../en/b04-ah-group04-evidence-index-2026-12-10.md). Header identity is a historical assertion, not a new ROM rehash.

An independent JavaScript parser accepted all 56 PASS lines, found 56 unique scenario keys, and grouped reported outcomes by completed entry versus the two distinct wait classes. All four RAM seed categories have 14 records each. Recomputed per-row step sums and category counts agree with the log TOTAL.

| Reported outcome | Cases | Summed steps |
|---|---:|---:|
| MainLoop-entry checkpoint reached | 48 | 68236 |
| First bounded wait | 4 | 5006 |
| Second bounded wait | 4 | 8614 |
| Total | 56 | 81856 |

No explicit EXIT line exists in the retrieved 61 lines. The historical record supports the 56 reported PASS outcomes and their totals; process exit status is not independently established by this log. The 48 entry observations are not evidence of executing First Main. The eight waits must not be counted as completed entries. No additional trajectory, instruction, hardware or lifecycle credit.

The historical original evidence ID B04-AH-FINAL-COMPOSITION-20261210 remains absent as an exact string in both ECU-Test-Bench RESEARCH_REGISTER.md (blob ca51aa5815e2236ff1b496f9a375d74fa2863c54) and STOCK_S01_WORKLIST.md (blob d5fe528044eb8ca539c67a7c1b11d344330835cb), inspected at main a4c99e614dd7d69fbaa5a2050acb9d56919884c7. Exact-ID absence is not proof of missing equivalent coverage. Group 01 registration candidate: register/reconcile the original ID and the present independent recount, preserving historical counts only; no central registry changes by group 04.

Recount PASS. Primary raw-log archival, original runner/report identity and continuous upstream state provenance remain OPEN. Full AH Reset-to-First-Main and B03/B04 lifecycle remain OPEN. E2.4 model dependency remains unchanged; no model or admission changes. No firmware, calibration, common core, CI, main, hardware or other group changes.

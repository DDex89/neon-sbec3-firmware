# TCC-10 — 05269854 SOHC ATX source table reconciliation

Date: 2026-12-06. Read-only nominal calibration comparison. Predecessor TCC-09 (73feae9fe140bb2a8a9e2426717a802e08be6a79); shared registry preflight blob fce1854c2a2416b24c009ccf6d7b39dde9ac1826.

## Evidence

Fetched the same two pinned bank0 source blobs used by TCC-02: 05269854 a29905d26d99f79d36cf41ae991b0f764dea5b11; 04887050 601d59d4e39ce5623a2b7960d8de913c3d9b0c11. Automatically parsed the two numeric dc.b directives immediately after each of the four previously identified table labels. Checked byte range, active record length (2+2*n), header equality and strictly ascending axes for 05269854. Compared the active records independently of padding.

| Record in catalogue order | Points | Active bytes | Header match | Axis bytes different | Value bytes different |
|---|---:|---:|---|---:|---:|
| 1 | 5 | 12 | yes | 3 | 2 |
| 2 | 1 | 4 | yes | 0 | 0 |
| 3 | 5 | 12 | yes | 3 | 1 |
| 4 | 1 | 4 | yes | 0 | 0 |
| Total | 12 | 32 | 4/4 | 6 | 3 |

Four unsigned-format records valid; 23/32 active bytes equal; 2/4 complete records equal. Nine active differences reconcile the table portion of the historical TCC-02/05 15/58 region difference (the historical scalar portion contains six differences; padding is not newly verified here). These are source-derived results, not a new original-image or physical-unit validation. The published 05269854 catalogue documents a historical byte-identical rebuild, not independently rerun here.

## Disposition

The distinct SOHC ATX table set forms a fourth source-supported content group, with the other three groups retained from TCC-09. Do not infer actual clutch engagement, calibration interchangeability or exact functional naming from content equality alone. Original 05269854 not recovered from available library search in this pass; original-ROM count remains the previously reported 11/12, not independently revalidated in this cycle. Exact per-table functional naming and residual A/B diagnostic correspondence remain OPEN. Source table comparison complete; overall TCC-10 PARTIAL pending direct original-image verification and semantic qualification. No new CPU16/HC11 execution, firmware, ASM, FLASH, XDF, calibration, CI or hardware edits.

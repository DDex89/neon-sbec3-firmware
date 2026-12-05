# TCC-02 — Family A stock operand and calibration reconciliation (2026-12-05)

Scope: documentary comparison, ordinary stock TCC functionality. No new CPU execution, firmware or calibration modification, CI or hardware activity.

Reused TCC-01 and the same historical source pin bf99a7d59eed86b9a377d3c978234457a6d1174d. Source blobs: 04887050 bank1 acb4b0098910df5926d04e63c2bb121c0c3bfc66; 05269854 bank1 d52ae25c07425b84b3b70d4dba4e6aa60cfc4d26; 04887050 equates cedff41fb8b96f4d65f51382d6d3362b3626e269; bank0 601d59d4e39ce5623a2b7960d8de913c3d9b0c11 and a29905d26d99f79d36cf41ae991b0f764dea5b11 respectively.

## Operand reconciliation
The previous 30 textual differences across 15 symbols resolve to matching numeric operands: 29 occurrences through the historical EQU definitions, one ROM label through sequential data-directive accounting from bank origin. The unchanged ordered mnemonic/label structure is retained. All 30 differences are representation-only; naming cleanup is deferred. No full linked-binary or dynamic equivalence claim.

## Stock applicability and calibration comparison
Data-directive accounting confirms that the factory TCC option differs in the two images: 04887050 has the relevant option clear; 05269854 has it set. This is a functional configuration distinction, not a naming issue.

Compared the corresponding 58-byte calibration region in the two pinned source files. All bytes were numerically resolved. Counts include table headers and reserved/padding bytes, not only active cells.

| Region | Compared bytes | Differing bytes |
|---|---:|---:|
| Scalar block | 10 | 6 |
| Table region 1 | 12 | 5 |
| Table region 2 | 12 | 0 |
| Table region 3 | 12 | 4 |
| Table region 4 | 12 | 0 |
| Total | 58 | 15 |

43/58 equal; 15/58 different. All four table header pairs match (point count and format). This is static byte comparison, not a physical scaling or functional validation result.

## Disposition
TCC-01 residual operand reconciliation complete for these two Family A images. Distinct stock configuration and calibration require separate evidence for actual operating behavior. Other families, remaining exact-ROM functional coverage and physical validation remain OPEN. No repetition of existing diagnostic-monitor results. Preserve existing Stock-first order.

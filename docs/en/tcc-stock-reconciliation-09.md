# TCC-09 — A/B catalogue mapping and original-ROM nominal table comparison

Date: 2026-12-05. Scope: static ordinary stock calibration evidence only. Predecessors TCC-02/03/04/05/06/07/08; shared register preflight blob 9492d4e16d2ea4847d9bb7601f8a022a7a0784e5.

## Catalogue mapping

04887050 catalogue blob 106a820d475e06020e5e89ce50fa949ceb21a342 contains four unnamed 2D records (Tab2D_0375, Tab2D_0381, Tab2D_038D, Tab2D_0399), all read by TccLockupControl with VehicleSpeed input. 05293013AC catalogue blob 4c9d3cc7393e9d9ae5293b8741ca4a4ea6b69dd0 contains the corresponding unnamed records Tab2D_0387, Tab2D_0393, Tab2D_039F, Tab2D_03AB, read by the structurally identified routine in TCC-04. Both have point counts 5/1/5/1. Existing TCC-04 found two shared lookup sites in A/B versus four in C and D/E/F/G; site count is not table count. Do not infer exact functional labels solely from order or content.

## New direct original-image evidence

Four owner-library DOHC originals independently read, SHA-256 recomputed and matched roms/README.md (4/4). The 05293013AC input is two identical 128-KiB halves; normalized first half matches manifest. For all four ROMs read the corresponding four active 2D records in catalogue order. Checked declared counts, record length, unsigned flag, strictly ascending multi-point axes. All 16 records valid, 48 points, 128 active bytes. Complete records compared by direct byte equality excluding slot padding.

| ROM | Family | Exact active records vs 04887050 | Exact active records vs AH |
|---|---|---:|---:|
| 04887050 | A | 4/4 | 4/4 |
| 04887051 | A | 4/4 | 4/4 |
| 05293013AC | B | 4/4 | 4/4 |
| 05293014AC | B | 4/4 | 4/4 |

Also independently reread original C–G inputs already retained from TCC-07/08. Whole-image hashes of all seven distinct normalized inputs match manifest. All 28 historical table comparisons reproduced: C pair matches D in records 2 and 4 only; D/E/F match all four; G matches none. Across the eleven direct original images: 44 records, 124 point pairs, 336 active bytes, all structurally valid. Eight ROMs share all four active records: 04887050, 04887051, 05293013AC, 05293014AC, AH, AI, AJ, F. C contains two ROMs and G one. Geometry/content equality does not establish option configuration, vehicle applicability or behavior.

## Monitor catalogue comparison

Eight common named monitor parameters compared across representative A/B/C/D/G catalogues (40 observations). Match vs A: A 8/8, B 8/8, C 2/8, D 5/8, G 0/8. C/D/G each additionally list two monitor parameters not matched by name in A/B; missing name is not proof of absent behavior. This is catalogue comparison only; no new monitor execution. C/D/G catalogue blobs are the TCC-06 pins. D/E/F catalogue equality already documented, not counted as new.

## 05269854 SOHC ATX

Reuse TCC-02/05 historical source-region comparison (15/58 differing bytes versus 04887050 and B reference; includes padding; six scalar bytes and differences in records 1/3). Its stock applicability and calibration remain distinct. Original 05269854 was not independently reread in this pass; exclude it from the 11-ROM direct totals. A/B remaining diagnostic annotation distinction, exact functional per-table naming, actual physical units, G application and dynamic/physical qualification remain OPEN. Naming cleanup deferred. No new CPU16/HC11 execution, no firmware/ASM/FLASH/calibration/XDF/CI/hardware edits or binary publication.

# MAIN-72 — direct nominal delay argument coverage reconciliation

2026-12-05. MAIN62 missing-only gate applied. Reviewed recent Stock, ECU-Test-Bench, ReCore, FCC and DinoFuel commit summaries. CAL81, HC11-102 and the separate B04 local preflight remain independently owned; no duplicate tests selected.

Used actual local Python CLI to read the owner-supplied aa1984f1721dd60c5e3ed302baf710b3c7124658 ZIP. Computed Git blob SHA-1 of all 26 bank ASM files in nine relevant source sets, compared against the complete remote tree of that exact revision: 26/26 match. Source review counts named direct DelayLoop calls and immediately preceding LDE immediate values, not executable reachability. No binary addresses or new routine bodies inferred.

| Source set | Named calls | Distinct immediate values |
|---|---:|---|
| 04887050 | 10 | 5,16,30,32,80,3000,5000 |
| 05293013AC | 10 | 5,16,30,32,80,3000,5000 |
| 05269854 | 10 | 5,16,30,32,80,3000,5000 |
| 05007038 | 8 | 5,16,30,32,80,3000,5000 |
| 05293148AA | 8 | 5,16,30,32,80,3000,5000 |
| 05269833AH | 10 | 5,16,30,32,80,3000,10000,15000 |
| 05269833AI | 10 | 5,16,30,32,80,3000,10000,15000 |
| 05293190AC | 10 | 5,16,30,32,80,3000,10000,15000 |
| 05032017AA | 0 | none under this name |

Totals 46 named 128-KB calls and 30 named 256-KB calls, all immediately preceded by a recognized immediate argument. The 30 larger-image source calls corroborate the prior MAIN71 argument inventory, not new coverage. CAL55 fixture set includes all seven listed smaller-image values. MAIN67/71 include all eight listed larger-image values on representative AH. MAIN70 short branch is complementary, not required by the observed direct immediate argument census. Prior MAIN67 byte-equivalence findings support scoped reuse for sibling images, not complete caller equivalence. No additional ordinary delay cases identified by this source-limited review. Family G zero named calls does not prove absence of another implementation; no new G exact-pattern search or execution. No full dynamic caller, timing or physical-duration qualification.

CAL53 report re-read: original bounded-step and normalization tests remain isolated nominal evidence. No further repeat of their completed domains. The current review does not independently verify the bounded-step fragment provenance.

No new CPU16 execution or unique stock execution count. Prior reported aggregate remains 1149950; not independently rerun. Remaining ordinary auxiliary contracts, adaptation lifecycle, Family G and physical duration remain OPEN/TODO, Lookup2D deferred, Windows/TunerPro DEFERRED_POST_S01. No firmware, ASM, FLASH, calibration, XDF, emulator, CI or hardware changes. B03/B04/S01 OPEN.

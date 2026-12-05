# MAIN-66 — auxiliary evidence disposition and overlap reconciliation

2026-12-05. Missing-only gate MAIN-62 applied. Reviewed recent Stock, Bench, FCC, ReCore and DinoFuel commit summaries, current central worklist, CAL74, CAL51–57 consolidated status, MAIN54, MAIN61 and MAIN62. CAL74 owns the physical evidence dependency mapping; HC11-96 owns separate HC11 peripheral reconciliation. Neither is rerun here.

## Correct historical coverage interpretation

MAIN54 reported three of 12 scoped CAL51 helpers with partial nominal instruction-level evidence based on CAL53/55/56. CAL63 subsequently established a provenance discrepancy for the Lookup2D historical excerpt. As of this review, the three historical entries must be separated: RawScaleF4 and DelayLoop have reported partial isolated evidence without an identified provenance dispute in their respective scopes; Lookup2D remains historical evidence only, with stock correspondence BLOCKED_PROVENANCE. Nine other helpers lack comparable confirmation in the reviewed consolidated report. This is an evidence-status partition, not a global census of every branch, a claim of complete qualification of the two helpers, or proof of the absence of other evidence. DelayLoop excerpt provenance was not independently rehashed in this pass.

## Reuse and overlap

MAIN61 reports 4352 routine/ROM/input combinations, 87040 calls across repeated initial register patterns, frame modes and five core revisions. CAL53 reports all 256 normalization inputs for 05269854. At the routine/ROM/input projection, 256 RawScaleF4 combinations overlap MAIN61; exact fixture identity is not implied because historical initialization and observation scope may differ. Of MAIN61's 4352 projected combinations, 4096 are outside that specific CAL53 normalization projection; they are NOT asserted globally unique against MAIN39–43 or other reports. Do not add CAL53 and MAIN61 as unique coverage totals. MAIN61 corroborates the CAL53 normalization fragment hash according to its published report; no fresh ROM read or independent hash in MAIN66.

CAL55 reports 2565 distinct nominal fixture combinations, 5130 calls, excluding an unqualified short-delay branch. Reuse scoped evidence without repeating its matrix; do not treat modeled instruction counts as physical delay. MAIN59 and MAIN60 are synthetic mathematical evidence, not actual adaptation lifecycle observations. MAIN63–65 external/display evidence and CAL74 physical dependency mapping do not resolve physical sample identity. No further arithmetic-only matrices required for these closed mathematical scopes.

## Published artifact readback

At Stock revision 740919a5ece71c689a5a0abb73aebacc7e0b29e3 fetched four published runner blobs and compared with existing pins: stock_05269854_delay_nominal.py 854b3cbd38e63eafbebde237f36f5fc85f90b9b2; stock_main61_scale_nominal.py b54953896fe6183ad81d5f7a8228c287ca65b275; adaptation_unit_step_reference.mjs a6570f09769ab099a53417478a1a1bae8ac260f4; adaptation_tracking_reference.mjs a111541b0e1c3265ebb17340d052207fef0b8d7c. Four of four remote blob matches. No runner execution or new local file digest claimed.

Disposition: use existing evidence and preserve unresolved categories, not historical headline percentages. Remaining auxiliary contracts, ordinary adaptation lifecycle and physical qualification are open; Lookup2D deferred and Windows/TunerPro DEFERRED_POST_S01. No new CPU16 execution, unique stock coverage, firmware, ASM, FLASH, calibration, XDF, core, CI or hardware changes. B03/B04/S01 OPEN.
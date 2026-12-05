# MAIN-54 — adaptation evidence reconciliation

2026-12-05. Documentation-only review pinned to 7f257809c593d2de883d93167c81c76ff7d7fb07. Reviewed consolidated CAL status, CAL60/62 reports and the selected post-hold audit at 4a64c68a08ea9d84292cf708e8dd1fb222421ad3. No new source or firmware execution, ROM access, physical measurement or memory-access testing.

## Reconcile existing coverage categories

| Evidence class | Recorded scope | Disposition |
|---|---|---|
| CAL48 retained-storage classification | 16 candidate bytes | Static classification only; no physical persistence claim |
| CAL50/52 lexical census | 5501 explicit write sites, 5081 fixed and 420 computed | Source inventory, not runtime ownership |
| CAL52 section grouping | 98 named sections | Lexical grouping only |
| CAL51/52 startup helper scope | 12 helpers | Local abstract consistency; not complete startup execution |
| CAL53/55/56 nominal isolated evidence | Three of the 12 helpers have partial instruction-level evidence | Nine others lack comparable evidence in this consolidated report; the three are not fully qualified |
| Selected post-hold fixture report | 276/276 reported PASS | Separate scoped model evidence; physical retention not established |
| CAL59–62 signed interpolation | Numerical disagreement remains unresolved | Signed contract remains OPEN; do not promote signed results or use them as qualified evidence |
| MAIN-53 physical measurement review | No verified physical reference capture located | Physical qualification TODO |

Independently checked four arithmetic reconciliation identities in JavaScript against the reported totals: fixed plus computed equals overall census; width, addressing-class and bank partitions each sum to the computed-site population. Four of four checks agree. Fixed fraction 92.3650%, computed fraction 7.6350%, and partial isolated helper evidence 3/12 = 25%. These are inventory proportions, NOT percentages of memory ownership or complete lifecycle qualification. Do not subtract the scoped CAL51 reviewed sites and present the remainder as a proven unresolved-runtime-destination count.

## Qualification gates

Track distinct evidence for ordinary numerical calculation, initialization and observed retained values, and independently measured persistence. A successful modeled fixture does not establish retained supply or EEPROM durability. A stored-value equality after a cycle is an observation, not by itself proof of its origin. Physical records, if available later, should retain instrument identity, conditions, calibration provenance and uncertainty; unobserved conditions remain unknown. Do not infer adaptation values, storage safety, or physical behavior from aggregate counters. No changes to firmware or calibration artifacts authorized by this review.

MAIN-54 closes only the documentary reconciliation of these evidence categories; computed ownership and adaptation lifecycle remain OPEN. The published historical MAIN replay/replacement count remains 1,057,600, not independently rerun here. No new CPU16 calls, hardware measurements, DNS probes, ASM, FLASH, XDF, emulator, CI or hardware changes. B03/B04/S01 OPEN.

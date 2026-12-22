# GROUP07 — IAC07 recorded digital driver continuity and target visibility

2026-12-15. **SCOPED RETROSPECTIVE PASS; original BLOCKED_OR_FAIL unchanged.** Exact SBEC3 05269854. Bench inspection 4b1d96a70410816d4d53bd76457a28a3827e21f7. This extends the IAC07 intake to the completed digital driver pairs and publication visibility, not active regulation qualification.

## Primary evidence
Read actual mounted 07_IAC_REGULATION07_20261215_013759_672101(1).zip using Python zipfile/csv/hashlib/statistics. CRC PASS. Recomputed archive SHA-256 673ab37eeccb4620fdf45b50f03e675374fde5ae6c0bfee5f229e2ecdfac1b3a and trace.csv SHA-256 f1f1836927aa6faf59cc443cd2f359a09aa2297495eb5ce6a21d21c140911996. 3445 CSV rows. Original archive published in Bench 30af14362253f370ffda1c8494b92b17fa3a0fc6. Summary remains BLOCKED_OR_FAIL, no physical qualification. Source pin and original ROM identity retained from IAC07 intake (Stock blob 8e6f7df9f51bee73c7429db7559d5073dfc9efb6); no fresh ROM/dependency rehash. No executable archive member run.

## Paired driver observations
Pair DRIVER_IN/OUT by ordinal. All 715/715 ordered, target unchanged within all 715. All 714/714 consecutive pairs strictly nonoverlapping. Return-to-next-entry continuity of position, phase and command_code each 714/714. This is sampled continuity only, not proof of every intervening store.

| Target relative to entry position | Positive unit change | Negative unit change | Unchanged |
|---|---:|---:|---:|
| Above |174|0|13|
| Below |0|24|12|
| Equal |0|0|492|

All 198 movement observations are one code toward target; phase delta modulo four matches position delta in all 715 pairs. Command code changes in 198/198 movement pairs and one additional stationary pair; other 516 stationary pairs have unchanged command. Pair spans 882 clocks for each positive movement, 888 for each negative movement, 52..886 for unchanged position (median 52). No inference of physical step duration or motor movement.

## Sampled target visibility
180 target-change rows; 179/179 consecutive previous-target relationships match. Link every driver entry to most recent target-change row in CSV order: 715/715 target values agree. 111 publications have at least one associated entry; 69 are replaced before any driver entry (all target118). First linked entry delay for the 111 sampled publications min/median/max 200/59944/125972 model clocks. Unsampled publication lifetimes min/median/max 4322/4322/16914 clocks. Last publication sampled. No claim of actual first instruction reading a value. The 180 publication count, 111/69 visibility partition, movement counts and timing statistics match those already reported for REG04 in Stock blob aee2d07d855708a7fba8f5aa6f416700ec63a2b1; do not count as independent startup coverage. A raw REG04 trace comparison was not performed in this cycle.

## Post-startup boundary
All movement in stage0. First recorded target150 at 1996.506810 ms from BOOT, first position150 at 2028.419375 ms, final target change at 2451.094985 ms. First subsequent RPM-profile change at 3000 ms. Driver pairs by stage 390,43,240,38,4. All 325 pairs after stage0 hold target=position=150. At 209 MAP routine entries after stage0, target remains150 and adjusted candidate50, while recorded segment and error codes vary. In stage3 the observed error word includes positive 100 and several negative signed representations; target remains unchanged. This is not proof of regulation admission, physical engine response or stability. Prior 453 RPM/MAP arithmetic comparisons not repeated for credit. Last observed row 5501.746297 model ms from BOOT; original division overflow and halt remain unresolved.

## Coordination
Bench main advanced from a4c99e614dd7d69fbaa5a2050acb9d56919884c7 to b68a5eec27c1502da015d8f129cda9d704bdd664 by one commit (11 hardware/firmware wiring documentation or graphics paths). Group07 before this report +22/-1 against main; no overlap with this new report path. Keep existing fixed base; no merge or rebase. Group03 HEAD 41076aa1abf737339d49bcb5e78d49bd5d54b8df and group05 HEAD 695cd15631ad7a252e3e1252c38cada8da057434 unchanged since previous review. No new dependency qualification inferred. Active IAC regulation still OPEN; do not repeat interrupted profile without new evidence. No new native execution, additive global coverage, firmware, calibration, emulator, CI, hardware, other group or registry changes.

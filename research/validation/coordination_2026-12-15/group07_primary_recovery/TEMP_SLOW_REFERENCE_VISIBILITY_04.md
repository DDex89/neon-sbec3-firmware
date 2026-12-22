# GROUP07 — TEMP-SLOW-REFERENCE-VISIBILITY-04

2026-12-15. **RETROSPECTIVE FIVE-FIELD SNAPSHOT ASSOCIATION PASS. Actual consumer use and acquisition identity OPEN.** Exact 05269854 only. Inspection Bench 212b11345fd7760b3536224dd13b37b9d6c11c69, Stock reference 4c69df90ea8633547ed569cc3fdbd00758d8c186. This extends TEMP03/04/05 and the prior thermal crosswalk, which addressed the working temperature pair rather than the full slow-reference tuple.

## Primary source and method
Read both actual restored attachment ZIPs locally in Python using zipfile, csv, hashlib and statistics. CRC PASS; archive and trace digests independently recomputed:
- TEMP04: c250f8098add1f75ff1b85f31b47722a4b3e6c6749a9a379c49ceea67f748417, trace af4a5196de0ecf26f49fec5ff70c5e72db6877cf8cd58400a4f0093d15b6cf8d; 3118 rows.
- TEMP05: b2444ce763d5dd7484d853c51c3e9c1c0bec9c0cddccd07c088eaad7a4bdedca, trace df3415234da4db3acb453582cc57815b032f27619e77d1c99c45cbf13a67b267; 3063 rows.

No archived executable run. Historical image and source identities retained from TEMP04 (6bb20ba8d2c10cd576e3f754cc842b5b0cc96e51) and TEMP05 (a6e762c020d1807fec0a67dcd6caab6dfa9d85a6); underlying ROM/dependencies not rehashed. TEMP03 (35d7648f266c8900cc56ab031987fbec2348bfc8) already distinguishes the evolving first coolant reference from the second starting copy. No new source attribution asserted.

In each independent trajectory, initialize reference snapshot at BOOT, update it at every INPUT_FILTER_OUT, then compare the five recorded fields start_ect, start_ect_fraction, start_ect2, start_iat and start_ect_coefficient jointly at each IAC_MANAGER_IN, TCC_CONTROL_IN and TEMP_PROCESS_IN. No joining between separate sessions.

| Profile | IAC | TCC | Temperature process | Total |
|---|---:|---:|---:|---:|
|TEMP04|720/720|719/719|90/90|1529/1529|
|TEMP05|720/720|719/719|90/90|1529/1529|
|Combined|1440/1440|1438/1438|180/180|3058/3058|

Two initial observations in each profile (one IAC and one TCC) match BOOT, the other 3054 match the most recent input-filter return. No tuple mismatches. Five fields jointly counted once per snapshot, not five independent cases.

## Changed reference visibility
Four already-qualified full-word changes (two descending and two rising) observed at the first subsequent entry of each of the three procedures, before the next reference change. 12/12 joint visibility associations. Relative delays from INPUT_FILTER_OUT, model ms (16777216 clocks/s):

| Profile/change | IAC | TCC | Temperature process |
|---|---:|---:|---:|
|TEMP04 first|9.569049|11.976957|35.933018|
|TEMP04 second|9.565353|11.720181|11.915922|
|TEMP05 first|9.629250|11.976957|35.929918|
|TEMP05 second|9.415507|11.719465|11.916041|

All snapshots preserve the separate second ECT and IAT copies in these two profiles. No implication of global immutability, actual reads by these procedures, causal impact on their outputs, actual MAP/TPS coefficient selection, physical timing or persistence.

Latest sampled filter-return age (including unchanged returns, excluding BOOT), min/median/max model ms:
|Profile|IAC (719)|TCC (718)|Temperature process (90)|
|---|---|---|---|
|TEMP04|0.486970 / 9.570837 / 22.792220|0.495434 / 11.731267 / 24.544239|0.617623 / 11.813641 / 12.239695|
|TEMP05|0.432849 / 9.572029 / 22.430778|0.478506 / 11.727035 / 24.627805|0.843883 / 11.806071 / 12.187481|

## Dependencies and disposition
Group05 advanced to eb7e2a6c0ec2250544b49836e35a451136599396. New CPU16 epoch transition contract c6e488bfacd68c5d8d22046d7511ea65b7a45886 is scoped in-memory synthetic evidence with zero CPU/device executions; no IAC07 halt diagnosis in that report. Keep original BLOCKED_OR_FAIL and active regulation OPEN. Do not treat this as lifecycle/retention qualification.

At inspection HEAD the complete remote tree still lacks all nine intended original archive paths. Local primary analysis is possible; remote publication remains pending. Prior publication package not rerun; no remote binary transfer claimed. This pass adds a distinct retrospective tuple/visibility comparison only, not new native trajectories or additive global coverage. No firmware, calibration, XDF, emulator, CI, hardware, other-group or registry edits.

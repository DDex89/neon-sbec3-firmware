# GROUP07 — TEMP-SLOW-COUNTER-CADENCE-05

2026-12-15. **RETROSPECTIVE COUNTER CONTINUITY PASS, 1176/1176; observed counter progression and invocation cadence distinguished.** Exact 05269854 only. Bench inspection c7997e4fabd7a5bfc64ba6cf920c8db0baa6f5fb; Stock 4c69df90ea8633547ed569cc3fdbd00758d8c186. Reuse TEMP03/04/05/06 and TEMP_SLOW_REFERENCE_VISIBILITY_04; no new native execution.

## Primary data and procedure
Actual restored TEMP_HISTORY04 and TEMP_HISTORY05 ZIPs read locally using Python zipfile/csv/hashlib/statistics. Both CRC PASS. Independently recomputed archive and trace SHA-256:
- TEMP04: c250f8098add1f75ff1b85f31b47722a4b3e6c6749a9a379c49ceea67f748417, trace af4a5196de0ecf26f49fec5ff70c5e72db6877cf8cd58400a4f0093d15b6cf8d.
- TEMP05: b2444ce763d5dd7484d853c51c3e9c1c0bec9c0cddccd07c088eaad7a4bdedca, trace df3415234da4db3acb453582cc57815b032f27619e77d1c99c45cbf13a67b267.

No archived code executed. Historical image/source identity per existing intake; no fresh underlying ROM/dependency rehash. For each trace independently pair INPUT_FILTER_IN and INPUT_FILTER_OUT in ordinal order. Classify the observed slow_counter transition as increment, hold, reset or other. Compare each return counter to the next entry counter. Check strict nonoverlap of consecutive entry/return pairs. Distinguish observed counter advances from all invocations; do not infer unrecorded qualification predicates.

| Profile | Pairs | Increments | Holds | Resets | Other | Consecutive continuity | Nonoverlap |
|---|---:|---:|---:|---:|---:|---:|---:|
| TEMP04 |589|358|229|2|0|588/588|588/588|
| TEMP05 |589|358|229|2|0|588/588|588/588|
| Combined |1178|716|458|4|0|1176/1176|1176/1176|

Both begin at observed counter0 and finish at102. The resets already reported at total invocation ordinals210 and421 occur at counter-advancing ordinals129 and258 respectively in both traces. Of 359 intervals between successive advancing invocations per trace, 131 have no intervening hold and 228 have exactly one. First advancing invocation ordinal1, last588, final invocation589 is a hold. These counts reconcile all 589 invocations without conflating them with eligible-call counts. The four resets and reference changes are historical observations, not four new independent cases.

## Observed timing
Clock differences converted at 16777216 model clocks/s. Min/median/max in model ms, no measured physical timing:

| Profile | All entry spacings (588) | Advancing entry spacings (359) |
|---|---|---|
| TEMP04 |0.236630 / 15.291333 / 24.666429|11.974812 / 23.917437 / 36.513090|
| TEMP05 |0.142574 / 15.287101 / 24.725676|11.973143 / 23.923516 / 36.421180|

Reset-return spacing reproduces 3086.432815 and 3086.642504 model ms respectively. Prior TEMP03 conditional nominal spacing is 3086.42578125 ms under uninterrupted eligible scheduling; do not replace observed individual gaps with that average or use an all-invocation median as a counter-advance period. The advancing-interval extrema are scoped observations only, not schedule guarantees. Counter equality at consecutive sampled boundaries does not rule out unobserved intermediate writes.

## Disposition
New comparisons concern recorded counter continuity, nonoverlap and distinction of invocation and advance cadence. Previous arithmetic, visibility and reset counts not credited again. The earlier full-word convergence reference remains conditional on fixed input and admitted updates, not a measured long-duration result. Actual MAP/TPS coefficient observation, consumer instruction use, retention and physical behavior remain OPEN/DEFERRED. No changes to firmware, calibration, XDF, emulator, CI, hardware, other groups or shared registry. No new native executions or additive global independent coverage. Original binary remote publication still unverified; this report does not change that status.

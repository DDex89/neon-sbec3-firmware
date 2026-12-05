# MAIN-57 — variable-coefficient FilterWord mathematical reference

2026-12-05. Independent mathematical work, continuing MAIN-56 while disputed Lookup2D provenance remains deferred at owner direction. No ECU, ROM, emulator, actual scheduler or hardware execution.

The recurrence is w'=w+c(t-floor(w/256)) for positive coefficient c and constant byte target t. A positive distance d to the target byte interval decreases to max(0,d-ceil(d/256)c). Integer translations and reflection about the target interval give the equivalent rising and falling cases. Checked 33,292,800 rising/falling transitions (all 65,280 positive distances and 255 positive coefficients, twice) and 65,280 fixed-state combinations at a representative target. Zero range, monotonic-bracket, strict-progress, distance or fixed-state discrepancies. These invariants also hold stepwise for a changing target; they do not imply settling for an arbitrary changing target.

For a constant target and variable coefficient c in [m,255], compute T(0)=0 and T(d)=1+max(T(max(0,d-ceil(d/256)c))) over allowed c. Every successor is smaller than d. This enumerates all allowed choices at each state and yields an exact worst-case step count for the mathematical model. Eight minimum coefficients tested, 522,240 positive-distance DP states and 88,650,240 successor comparisons.

| Minimum coefficient | Maximum constant steps | Maximum variable steps | Distances with greater variable count |
|---:|---:|---:|---:|
| 1 | 1564 | 1564 | 0 |
| 2 | 781 | 781 | 0 |
| 16 | 96 | 96 | 0 |
| 32 | 46 | 46 | 0 |
| 64 | 22 | 22 | 0 |
| 128 | 9 | 9 | 0 |
| 192 | 5 | 5 | 20712 |
| 255 | 2 | 2 | 0 |

The global maxima agree for these eight tested minima only. At m=192, the variable-coefficient maximum exceeds the constant-coefficient count by one update for 20,712 distances. First counterexample d=1217: constant c=192 gives 1217 -> 257 -> 0, while coefficients 193,192,192 give 1217 -> 252 -> 60 -> 0. This refutes pointwise use of constant-minimum settling time as a universal bound for changing coefficients. It is a quantized-model property, not a proven stock fault. The zero-coefficient case is an immediate reset to the target word in the defined model, and is not included in these positive-coefficient counts.

The standalone JavaScript reference function was executed in the tool runtime and the same function serialized into tools/filter_variable_coefficient_reference.mjs, commit 45592b042329740f0f642440b35bb929fd5a9b61. The remote file was fetched after publication. No separate Node CLI execution or local file hash claimed. Exploratory calculations and final repeated computation are not double-counted. No new CPU16 executions; previously reported MAIN count remains 1,057,600, not independently rerun. No time conversion without qualified call cadence. Actual scheduling, adaptation lifecycle, physical retention, full instruction semantics and B03/B04/S01 remain OPEN. Lookup2D remains deferred; no changes to firmware, ASM, FLASH, calibration, XDF, emulator, CI or hardware.

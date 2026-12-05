# MAIN-73 — nominal adaptation admission and local update cadence

2026-12-05. Read CAL31/49/53 and reviewed the ordinary functional path in source revision 6a128c3eb135f90bfbaf6e77cb61612e8c0db0f5, bank0 blob a29905d26d99f79d36cf41ae991b0f764dea5b11, lines 12540–12600 and 12920–13110. No new full ROM retrieval or digest.

## New source-level observations

- The caller conditionally invokes the adaptation routine; a main-loop iteration alone is not evidence of an adaptation update.
- The routine separates qualification of learning, selection of a drive-state-dependent value, and actual updating. A countdown and threshold/flag checks precede learning admission.
- The local learning counter increments while admission holds until the configured comparison threshold is reached. The subsequent admitted invocation clears the counter and takes the update path. Calls not admitted take the read-only selection path without incrementing or clearing this local counter in this routine. No assertion about other producers or reset initialization.
- The array-option gate selects between individual scalar adaptive values and indexed array values in both update and read paths. CAL49 reports this option inactive in the original 05269854 ROM. Thus the ordinary stock path in this routine is scalar adaptation, not evidence of active indexed-array learning. Do not equate the disabled array option with disabled adaptation as a whole.

## Independent abstract counter check

Tool JavaScript runtime evaluated the recurrence for every threshold N in 0..255 and every initial counter c in 0..N, under uninterrupted admission: 32896 threshold/start pairs, zero disagreements with N-c+1 admitted calls until the update and counter clear. This is a new abstract cadence relation, not stock instruction execution, a physical timing result or proof that all values occur in service. The exact stock threshold value was not independently retrieved in this pass. No conversion to milliseconds without qualified scheduling.

## Disposition

Local cadence relation and stock scalar/array path distinction: STATIC + ABSTRACT MODEL PASS, scoped to the reviewed source. Actual caller frequency, admission frequency, named physical meaning of unresolved predicates, scalar retention, and array lifecycle remain OPEN. CAL31/48/49 and MAIN59/60 retained; no repeated arithmetic matrix. O2, CAM and FCC results remain separate. B04 owns parallel reset work. Naming cleanup deferred per POST-DECODE-NAMING-01. No new CPU16 calls; historical MAIN count 1149950. No ASM, FLASH, calibration, XDF, emulator, CI configuration or hardware changes. B03/B04/S01 OPEN.

## Stock calibration readback — follow-up

Re-fetched the original 05269854 image through ReCore at revision 93e9658ba48077c5a859d703110e9eca15de09ad, references/05269854/original/flash.bin. Returned blob e61e8c99813e95d2cfb4c8327c58bb2922fd01d0 matches the prior CAL31/49 pin; base64 decoded length 131072 bytes. Read the two ordinary calibration bytes referenced by the reviewed routine: local update comparison threshold 239 and qualification countdown reload 10. No independent full-image digest recalculation. Applying the already qualified abstract counter relation gives 240 admitted calls per update from a cleared counter. This is not 240 main-loop iterations or a time in seconds; actual admission and scheduler cadence remain OPEN. The countdown reload is not by itself a physical startup delay. No new CPU16 executions or calibration changes.

## Foreground scheduler and qualification countdown — follow-up

Re-read both source banks at 6a128c3eb135f90bfbaf6e77cb61612e8c0db0f5; blobs a29905d26d99f79d36cf41ae991b0f764dea5b11 and d52ae25c07425b84b3b70d4dba4e6aa60cfc4d26 match earlier pins. Ordinary foreground Main calls the adaptation manager once per pass, before the rotating task dispatch; the actual adaptation routine is conditional inside the manager. MainLoopCounters advances its byte phase before this call. Its phase mask is mathematically equivalent to setting the low k bits, where k counts the trailing one bits of the incremented phase byte. The countdown decrement uses phase mask bit 4, which is true at eight evenly spaced phases per complete 256-pass cycle. Thus its nominal decrement opportunity occurs every 32 consecutive foreground passes, separately from the 240-admitted-call learning counter. The reload of 10 is a conditional qualification hold, not necessarily a one-time startup delay.

New tool-JavaScript checks: all 256 phase values agree with independent modulo-32 expression; all 256 starting phase values for a synthetic countdown of 10 agree with the closed-form next-opportunity calculation. Zero discrepancies; under continuous eligible invocation, monotonically advancing phase and no reload, expiry occurs after 289–320 subsequent foreground passes. This is a conditional mathematical range, not a bound for all running conditions. Missed opportunities, phase restart and repeated reload invalidate the uninterrupted-phase assumptions. The foreground wait also imposes a separate minimum event-count gate; no wall-clock period or physical timing inferred. No duplicate sweep of MAIN73 threshold pairs.

Status: ordinary foreground placement and nominal phase-divider relation STATIC + ABSTRACT MODEL PASS; actual wall-clock cadence, physical meaning of remaining admission conditions, reset/persistence and hardware remain OPEN. No new CPU16 execution, ASM, FLASH, calibration, XDF, CI configuration or hardware changes; B03/B04/S01 OPEN.

## Conditional nominal timebase — S02 reconciliation

2026-12-05. Reused Stock/ReCore architecture documentation and the current S02 A/B reconciliation in [sbec3-bench-validation.md](sbec3-bench-validation.md), blob a2dd313e94cefc53e7d2f3f5488d09deb792785f. The two architecture documents are related evidence, not independent physical measurement. Applying their nominal 32.768 kHz reference, PIT period 0.8544921875 ms and 14-tick foreground period gives 11.962890625 ms per nominal pass (83.5918367 Hz). Under uninterrupted nominal cadence and the eligibility assumptions already recorded, the 32-pass divider corresponds to 0.3828125 s, the ten-opportunity countdown to 3.457275390625–3.828125 s, and 240 admitted passes to 2.87109375 s. These are conditional time conversions only, not a new scheduler execution, guarantee of service latency, or physical measurement. Longer passes and interrupted eligibility invalidate a fixed elapsed-time claim. No new CPU16 count; no firmware, calibration or hardware changes. S02 physical clock remains independently owned. MAIN-73 PARTIAL; B03/B04/S01 OPEN.

## Nominal learning admission hysteresis — follow-up

2026-12-05. Re-read the ordinary learning admission block in the pinned 05269854 source; bank0 blob a29905d26d99f79d36cf41ae991b0f764dea5b11 unchanged. It uses a strict comparison and state-dependent hysteresis: the previous admitted state extends the threshold by three raw counts with unsigned saturation. This is separate from countdown qualification and the local update counter. Re-fetched the original ReCore ROM, blob e61e8c99813e95d2cfb4c8327c58bb2922fd01d0, decoded length 131072; stock threshold readback seven, retained-state threshold ten. No fresh independent image digest. Physical identity/scale of the compared quantity remains unresolved; keep raw units.

Independent tool JavaScript check of isolated ordinary comparison arithmetic: 256 thresholds x 256 input bytes x 2 prior admission states = 131072 abstract cases, zero discrepancies between saturating threshold comparison and independent inequality. This is not proof of actual stock admission reachability or a stock instruction execution. No duplication of earlier step or cadence matrices. Nominal hysteresis arithmetic STATIC + ABSTRACT PASS; complete admission predicate semantics and persistence remain OPEN. No new CPU16 calls, firmware, calibration, XDF, CI configuration or hardware changes. B03/B04/S01 OPEN.

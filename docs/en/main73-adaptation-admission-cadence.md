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

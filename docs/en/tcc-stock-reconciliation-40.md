# TCC-40 / MAIN-74 — integrated trace reuse and TPS learning observation gap (2026-12-13)

**Documentary trace reconciliation PASS; integrated modeled logical TCC sequence already covered; TPS baseline HOLD_ONLY.** Active baseline learning, retention and causal effect of a changed learned value on TCC remain OPEN.

Group 07 inspection HEAD 6138f9ac9ccfa99adaf17aba10b1491ce770fc7d. Reuse TCC-38/39 and the already qualified TCC-MAIN-COMPOSITION-01 trajectory. No new CPU execution. No other group writes.

## Primary evidence

Read exact published original ZIP from DDex89/ECU-Test-Bench at e124a7d7d9099e1eff51b5ac32e97916f863b372:
validation/coordination_2026-12-12/tcc_main_composition01/07_TCC_MAIN_COMPOSITION_01_20261212_062451_633077.zip
Git blob 5c591a41ce271a4b3fb7f9c759012061205fefdf, 68501 bytes, prior verified SHA-256 c9a8af79238b88d3a76e610a51a99fcc514ad33521603a28afc3e906e2229a4f (not independently recomputed in this review). Decoded original bytes and recomputed CRCs of all five members, 5/5 PASS; independently parsed the full trace.csv. The companion REVIEW.md blob 640dd5329d6e3da326b249bb43e82bf833d56451 and published group07 composition runner blob 28eb80d7b71f852d3c296a94da3d60040d764e38 were also re-read. Source fixture c1c27611af370f5a1e6a0342215c2caac6e066d6; ROM 05269854 owner-reported SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38. No independent raw ROM rehash.

Prior owner status NATIVE_TCC_MAIN_COMPOSITION_PASS. Prior coordinator review already establishes selected logical release/delay/apply/hold/release observations, 753 control pairs, 377 monitor pairs, and 753/753 comparisons with the published oracle. Reuse those findings, do not rerun or recount. This is not a physical transmission qualification or a learning-causality proof.

## New targeted documentary analysis

All 2625 CSV rows from BOOT to END, including 753 CONTROL_IN, 753 CONTROL_OUT, 377 MONITOR_IN, 377 MONITOR_OUT, 359 REPORT_IN, four INPUT_CHANGE and BOOT/END. All 2625 records have baseline 3; zero sampled postboot baseline changes.

| Stage | CONTROL_OUT | Working TPS | Baseline | Relative | Throttle flags | Switch-state byte | ECT |
|---|---:|---:|---:|---:|---:|---:|---:|
|0|126|40|3|37|144|0|219|
|1|318|40|3|37|144|0|219|
|2|150|85|3|82|144|0|219|
|3|75|85|3|82|144|0|219|
|4|84|40|3|37|144|0|219|

753/753 CONTROL_OUT samples agree with max(0,working TPS-baseline). Unlike TCC-38's stationary generic-temperature case, the existing integrated trajectory already includes the qualified hot ECT profile and logical P/N and VSS stimuli. The independently sampled switch-state byte stays zero in every CONTROL_OUT sample; it is not inferred from DriveFlags. Observations do not prove this value at the actual baseline update sites. The trace does not include the complete learning countdown/qualification inputs at routine entry or baseline writer provenance. No causal blocker identification at branch time is justified. No active learning was observed; the already established logical TCC changes occur with baseline fixed at 3.

## Disposition

Do not duplicate the existing hot combined input or TCC-38 trajectory. Remaining distinct task: passive observation of ordinary TPS update routine entry/exit and writer provenance in a new offline profile, retaining simultaneous qualification observations. Treat absence of an observed change as HOLD_ONLY, never as active learning PASS. No forcing flags, bypassing diagnostic or admission conditions, firmware edits or hardware outputs. Normal restart recovery remains a later dependency on group03's fixture, only after an ordinary learned value is demonstrated.

Zero new native trajectories, zero additive global independent coverage; 753 trace arithmetic comparisons are reused observations, not additional native cases. Group01 owns shared registry and main integration. No changes to stock code, emulator, calibration, other group files or common register.

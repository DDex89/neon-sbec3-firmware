# BATTERYTEMP13 — semantic response to Group03 natural ADC cadence handoff

2026-12-18. **NATIVE_BATTERYTEMP13_SCOPED_PASS; INDEPENDENT_BATTERYTEMP13_PASS.** Exact 05269854 only. Group03 ROM-PROFILE-10 at 4e08e732ffba2df8aac7c166a94ad2f4d698278d, report blob fbe1f81efd0e1173fb79fc2d68c5aa6026525244, identified raw candidate ADC ch1/selector4 -> RAM 0316, three cross-pass consumer roles. This experiment changes only the existing unresolved raw model input key "$0316", not the alias profile, ROM, calibration, counter or any RAM.

Original `07_BATTERYTEMP13_20261218_165202_105842.zip`, 15738 bytes, SHA-256 19c473d5ea95dac284735736d2b18a54eca55f3de7dc9b66d70b684fcb5b5a09, Git blob d683276a8b1cf73e3b9f32904f6584105979826c. Runner blob ba5a11937003b5b042e817e0097deda52cab9681 SHA-256 b9699148ac969b5fb40c37dfe869896bb0d31f1f9add9610b0a9ce049bd90ca7. CRC 4/4, SHA-256 3/3. Exact historical base c1c27611af370f5a1e6a0342215c2caac6e066d6, all nine file blobs and exact ROM SHA-256 rechecked. Linux actual CPU16 model execution, two fresh sessions, traced and untraced, each 40 completed MainLoop passes. Entire archived boundary state records equal 40/40 (memory SHA-256, registers, steps, clocks, observed faults). No crank/cam edges, no sensor physical mapping claim.

## Actual processing

Use five raw digital codes for 8 consecutive natural MainLoop passes each: 16,128,240,0,255. Selector 4 is reached naturally at zero-based passes 0,8,16,24,32. Actual read 10FD0 (channel1, selector4), actual dynamic STAB E,Z at 10FD4 -> 0316. All five byte values agree. Consumer 11FDE executes three passes later (3,11,19,27,35), exactly matching the latest raw producer; normal path re-reads 0316 at 1201C and uses Lookup2D at 12024. Actual table in these conditions is 403E (not alternate 4054). Independent integer interpolation and update checks; no time or temperature conversion inferred.

| Raw code | Table output | Processed byte 0315 | Derived 0415 output | Path |
|---:|---:|---:|---:|---|
|16|200|201|216|normal|
|128|139|138|231|normal|
|240|89|88|236|normal|
|0|not called|0|236|diagnostic calls|
|255|not called|255|216|diagnostic calls|

At the three normal observations, actual prior processed values 162,201,138; firmware applies lookup result minus 1 on a decrease and plus 1 for an increase of at least 3. No evidence of all other delta/saturation cases. All five 0415 values follow actual table 4064 and lower clamp 216, independently checked at 12174/12178/1217E, with end-of-stage values agreeing. No inference of physical units from these byte values; downstream use at other locations not exhaustively audited.

The original routine's lower and upper raw thresholds are 5 and 250. At codes 0 and 255 the actual two ReportFault call sites 1203A and 12044 execute, and 1204C publishes 0 or 255 in these observed model states. No visit to the explicit 190 default at 1204A. Do NOT claim confirmed latched DTC or fallback code qualification from model call observations. The historic source uses label BatteryTempInputs, uses two table candidates and a temperature-related correction path; the changed-code experiment strengthens **battery-temperature processing role candidate**. Physical sensor identity, electrical pin/curve, calibration, alternate 4054 selection, different EEPROM state, explicit 190 fallback, and sibling ROM runtime semantics remain open. Retain unresolved raw alias and notify group03/00 via this receipt.

## Accounting and reproducibility

96 selected records and 15 watched writes. Five raw stores, five processed stores, five correction stores. Three normal interpolation/update and five correction chain checks. Two accepted native executions of one changed-condition sequence (traced + untraced), no global coverage credit. An exploratory traced/untraced run also completed 40+40 loop passes but reviewer check incorrectly demanded 40 correction publications; failed host assertion preserved as a note, no archive was written by initial runner. Corrected check to match actual call/store publications (5), did not change fixture/inputs or force additional stores. Exploratory passes not added to accepted count. No firmware, profile or shared emulator edits.

Reproduce: `python run_07_batterytemp13.py --pinned-local <exact-nine-source-files-and-ROM-root> <output-dir>`. Read-only audit `python audit_batterytemp13.py originals/07_BATTERYTEMP13_20261218_165202_105842.zip`.

# MAIN-74 / SBEC3 TEMP-HISTORY-02 — dynamic thermal history (2026-12-13)

**NATIVE_TEMPERATURE_HISTORY_OBSERVATION_PASS in one exact-image offline trajectory. Both cold-to-hot range transitions and separate working-code updates observed. One postboot start ECT copy update identified; immutable-start-copy assumption not supported.** Group07 MAIN consumer handoff to the canonical ECU-Test-Bench temperature report; central registry unchanged.

Inspection HEAD/runner publication 4618acbe8792bb21651c8245eaf603cef1a1ba11. Owner archive 07_TEMP_HISTORY02_20261213_084044_643906.zip, 41882 bytes, independently calculated SHA-256 bfb6529230b643335e3d11cd2db77155c2871b2da9c4dab0a907e58d85746de0. Direct Python inert-data review: outer CRC 10/10, manifest SHA-256 9/9 with complete coverage, inner CRC 4/4 and byte identity 4/4, AST parse 2/2, native summary equals launcher copy. Runner independently calculated Git blob badd084132e4fb6ee5065fa5ae0ef3dde65958bd matches current repository; runner SHA-256 ece5dbd2c43933c1016fb008005f9aa79b35f654866ec5047f34fd247e948dec; inner ZIP e1fa570ca547b2ab7c41aa993304e293d4f234bfede5419385f46d97bfec6e85; trace.csv 089b3cdc166ab00c59602677d023b788e4b208d93ec49ecbb06d0d8f47739ec8; summary.json 7a576492dac1109bbf6bc89d90ba2519b457c007ada80c097dd5c52000a2b158; full.log 09b6e4445d7899bd3b9560622cc006b034b65a06296ee96d027c2e000337633b.

Owner WSL2 Python 3.14.4, exit 0, launcher elapsed 176 s; pinned base c1c27611af370f5a1e6a0342215c2caac6e066d6, fixture 095e72114092887429cb8c0abbbee068cd15514f, ROM 05269854 SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38 and nine dependency pins PASS per owner log; underlying dependency/ROM bytes absent from archive, not independently rehashed. No archived code executed by reviewer. Supplied 800 rpm, stationary, 3.6 modeled seconds after BOOT. ECT input 25 to 90 C at 0.6 s; IAT input 25 to 70 C at 1.8 s.

## Independent trace analysis

821 rows, 821 distinct clocks, contiguous sequence numbers, ordered clocks, event histogram exact match. 810 postboot rows including BOOT; 57 thermal-state changes (8 preboot, 49 postboot). Reconstructed all instruction-boundary field changes, zero continuity mismatches (ADC query snapshots excluded from boundary continuity as documented). 80 ADC result queries, 40 per channel including one preboot per channel; 38 complete temperature-process entry/return pairs, 302 IAC Manager and 301 TCC Control entries. No CAM errors or division overflows reported. All acquisition identifiers and acquisition clocks explicitly empty.

| Stage | Raw ECT / IAT at end | Working ECT / IAT at end | Cold-range bits ECT / IAT at end |
|---|---|---|---|
|0|130 / 130|153 / 153|1 / 1|
|1|129 / 130|161 / 153|0 / 1|
|2|129 / 166|180 / 168|0 / 0|

Nominal encoded temperature minus 128: initial working25/25 C, stage1 end33/25 C, stage2 end52/40 C. These are software representations, not measured temperatures. No steady-state convergence claim. Four postboot raw changes follow the most recent corresponding ADC result query by 10 modeled clocks and match its returned code, 4/4. This association is not conversion identity or exact physical latency. ECT raw sequence 130->0->129, IAT130->27->166. ECT cold raw0 under the requested 90 C input is a saturated model result in the cold curve; not a diagnosed physical short. Four temperature-process entries sample the new low raw code while still cold before each range switch, including the entry of the switching call.

| First observed event after respective actual input change (modeled ms) | ECT | IAT |
|---|---:|---:|
|New ADC result query|79.161644|15.661240|
|New raw publication|79.162240|15.661836|
|Cold-to-hot range change|393.258691|341.767550|
|Raw publication in new range|461.974978|398.452640|
|First working-code increment|488.807678|437.361717|

First following IAC Manager snapshot with new working code occurs 9.790301/9.625554 modeled ms after first ECT/IAT working publication respectively; first following TCC Control snapshot 12.057662/11.891484 ms. These show visibility, not proof of actual reads or earliest use.

27 ECT and 15 IAT increments, all exactly +1 code, all accounted for by 38 complete temperature-process pairs: 15 both increment, 12 ECT only, 11 neither. Median gap between successive working increments 95.741570/95.755219 modeled ms respectively. Median process-entry gap 95.734119 ms; not a universal exact scheduler period. No duplicate credit for prior nominal cadence or lookup results.

## Start copy exception

Boot start_ect/start_ect2/start_iat all153. At 3.062768459 modeled s after BOOT, one observed instruction-boundary change start_ect153->154 while working ECT174 and working IAT162; the two other sampled start copies remain153 throughout postboot. Final start values154/153/153. Owner summary correctly records start_copies_constant=false. Pinned bank0 blob a29905d26d99f79d36cf41ae991b0f764dea5b11 confirms ordinary initial ECT copies and the observed later instruction is a shared arithmetic-result store, not a uniquely named temperature producer. Caller provenance and complete state semantics remain OPEN. This one trajectory disproves blanket immutability of all three sampled start copies in this model; does not invalidate older A/B reports of stability at their sampled checkpoints or establish persistence/rekey behavior.

## Disposition

One new scoped owner observation trajectory, no reviewer CPU execution, zero additive global independent coverage. Dynamic range, raw and working-code histories and consumer-entry visibility established for the selected 05269854 profile. Full consumer read/first use, conversion identity/age, start-copy update provenance, reverse range transition, steady-state convergence, retention and physical qualification remain OPEN/DEFERRED. Next distinct task is attribution of the observed start-copy update using existing evidence, not a repeat of this profile. No firmware, calibration, emulator, CI, shared registry or other group edits. Original archive remains owner-held; documentary publication only.

# MAIN-74 / SBEC3 TEMP-HISTORY-04 — reverse range and convergence (2026-12-13)

**NATIVE_REVERSE_HISTORY_OBSERVATION_PASS. Both Hot-to-Cold transitions, decreasing working codes, settled cold reference, and two full-word slow ECT updates independently reconciled in one offline owner trajectory.** Group07 only. Inspection HEAD and runner publication b24e32eb506bf3245d962c5b59ce61fe8b8a8ef7.

Original owner archive 07_TEMP_HISTORY04_20261213_090349_946013.zip, 87707 bytes, independently calculated SHA-256 c250f8098add1f75ff1b85f31b47722a4b3e6c6749a9a379c49ceea67f748417. Direct inert ZIP/CSV review: outer CRC 10/10, SHA-256 manifest 9/9 complete, inner CRC 4/4, inner/outer byte identity 4/4, AST parse 2/2, native summary equal to launcher copy. Runner Git blob e5a6158a58bb2e46277e8e796538f6c223d4c427 independently recomputed and matches live published source. Runner SHA-256 bf1952ac8d4a41befba555c84c8f70bce49b69f847e9d4564a2bf105b5352b0b; original_native.zip f8bdc7ac137bec25a4d6fce6510fce362c9842411bd9f7be8a1aba1fdd9361b7; trace.csv af4a5196de0ecf26f49fec5ff70c5e72db6877cf8cd58400a4f0093d15b6cf8d; summary.json 08bd1870a0dd4391a254cfeb3118795f3ca83c5c2900deb8dbcb5e5dab84d646; full.log 6cdee7cd0ac0e42420fd0141c5bafd44ab3abbe2dcaedbed2c8f115d76120b0a.

Owner exit 0, 395 elapsed seconds, 8.6 modeled seconds at supplied 800 rpm, stationary, ROM 05269854 digest aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38 and nine source pins reported PASS. Base c1c27611af370f5a1e6a0342215c2caac6e066d6, fixture blob 095e72114092887429cb8c0abbbee068cd15514f. Underlying ROM/dependency bytes absent from ZIP; no independent rehash or execution here. No CAM errors or division overflows reported. No archived code executed.

## Independent trace reconciliation

3118 rows, 3118 distinct clocks, contiguous sequence and ordered clocks, event histogram matches summary; 3102 active rows. 130 boundary thermal changes (119 after BOOT), zero continuity mismatches excluding ADC query snapshots as specified by runner. 186 ADC result queries; 90 ordered temperature-process pairs, 589 ordered input-filter pairs, 720 IAC Manager and 719 TCC Control entries.

| Stage | Requested ECT/IAT C | Final raw ECT/IAT | Final working ECT/IAT | Cold range ECT/IAT |
|---|---|---|---|---|
|0|90/70|129/166|219/198|0/0|
|1|25/70|130/166|211/198|1/0|
|2|25/25|130/130|153/153|1/1|

All 66 ECT decrements and 45 IAT decrements are exactly -1 code. 90 process pairs: 45 decrement both, 21 ECT only, 24 neither. Median intervals between decrements 95.713735 and 95.713556 model ms. Last ten complete process outputs independently verified to hold both raw130, working153 and cold range. These samples span approximately 7.692–8.554 s after BOOT. Nominal working values at BOOT 91/70 C (encoded minus128), final 25/25 C. Requested ECT90 is not exactly equal to initial working91; no physical calibration accuracy claim.

| Event after actual input change (model ms) | ECT | IAT |
|---|---:|---:|
|First changed ADC query|79.000592|15.500069|
|Raw publication in hot range (238)|79.001188|15.500665|
|Hot-to-Cold transition|393.232703|341.718554|
|Raw130 in cold range|461.813807|398.288608|
|First working decrement|488.917828|437.344193|
|First working153|6709.563971|4648.097396|

Four successive process entries observe hot-range raw238 for each channel, with its observed range-counter component advancing 0,1,2,3 (ECT mask normalized from 0,16,32,48). Fourth call switches the range. This is scoped reverse-direction evidence, not an exhaustive threshold sweep or measured hysteresis width. Prior forward trajectory TEMP-HISTORY-02 reused without recount. Query times are not acquisition times; acquisition ID and clock empty throughout.

## Slow ECT reference: full-word confirmation of TEMP-HISTORY-03

589 input-filter pairs independently classified by local counter change: 358 increments, 229 unchanged, two 128-to-0 resets (pair ordinals 210 and421). All other sampled thermal values unchanged by these pairs except the two slow ECT reference updates. At both reset pairs, coefficient13 directly observed. Integer/fraction word arithmetic from TEMP-HISTORY-03 matches 2/2 observed updates:

| Time after BOOT (model ms) | Working ECT | Before integer:fraction | After integer:fraction | Word delta |
|---|---:|---|---|---:|
|3062.666416|198|219:0|217:239|-273|
|6149.099231|166|217:239|215:88|-663|

Observed spacing 3086.432815 model ms versus conditional nominal 3086.425781 ms; difference 0.007033 ms. Final slow reference 215+88/256 code, not settled to working153. Other sampled start copies remain219 and198. This confirms the observed two full-word recurrence updates, not a full-domain filter proof, upward fractional recurrence, or persistence after power loss.

## Disposition

One new scoped owner trajectory; no new reviewer execution, no additive global independent count. Close selected reverse range transition, decreasing temperature tracking, cold endpoint hold, and negative-direction fractional recurrence in this profile. Exact threshold/hysteresis width, broader calibration, actual ADC age, consumer first-read, slow reference full convergence, rekey/retention and physical qualification remain OPEN/DEFERRED. Do not repeat identical temperature trajectories. Handoff to canonical ECU-Test-Bench temperature crosswalk and group01 registry owner; next independent group07 priority FCC ADC V9/V10 evidence reconciliation. No shared registry, firmware, calibration, common emulator, CI, hardware or other group edits. Original archive owner-held; documentary publication only.

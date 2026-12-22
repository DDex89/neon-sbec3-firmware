# MAPTPS07 — native history-word and coefficient observation intake

2026-12-16. **NATIVE_MAPTPS_FILTER_OBSERVATION_PASS; independent 280/280 filter output and 340/340 coefficient-store comparisons.** Exact ROM 05269854, ordinary offline model only. Group07 Bench inspection c54ea775059b2f3fcf935834e4ca9ec017427e1e; Stock runner publication 477f005727fe1e291f6b9786e121f3be30b1316e.

## Original and provenance

07_MAPTPS07_20261216_091008_424835.zip, 48638 bytes, SHA-256 690225c702e546a43fba32b29f916cc4b0c532a41f29530da8099d78f50d5b7e, Git blob a1c1cb124864a349320a2c2f42ec29237bbe5c47. Actual mounted archive independently opened with Python zipfile/hashlib/json/csv/ast; six CRC members PASS, five declared SHA-256 member hashes PASS, complete member manifest. Runner AST parse PASS; runner SHA-256 cfdf1777200b997f2afc323180cc69177e077c4ace2788d6c9797582ac99c2d7, Git blob 38467fbd143e6325e7251f62faf632a93c12baeb matches exact published Stock runner. Observation JSON SHA-256 3d651338f31b5549f97ce9fd29515f59ed4e3787c4fa6608dbbeb9296804ca06; trace CSV SHA-256 91c52753ec6bb3d7aa84cff08c70cc61f2b47dec2e77a56195806d84a238f991. Owner Windows 10 Python 3.14.3; nine source pins and exact ROM digest aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38 reported PASS; historical source c1c27611af370f5a1e6a0342215c2caac6e066d6. Underlying ROM/dependency bytes not in archive, no fresh rehash. No archived executable run by reviewer. Original log contains a local temporary path retained in private primary archive, not reproduced here.

## Independent arithmetic and continuity

Recomputed expected word from each recorded operand tuple, using W+k*(targetHigh-floor(W/256)) for positive k (target copy if zero, not observed here). Checked actual old high byte against old word, old-at-store against old-at-add, and expected word against both pre-store E and stored word. All 280/280 match. All 280 entry words equal old-at-add. No incomplete filters/lookups or unattributed stores in export. All 279 successive capture windows ordered/nonoverlapping. Every recorded call-to-return span 112 model clocks; not a hardware timing qualification.

| History word | Captures | Up | Down | Hold | Distinct coefficients | Recorded temperature reference codes | Consecutive stored-to-old matches |
|---|---:|---:|---:|---:|---|---|---:|
| MAP |195|99|96|0|14,20,21|153,154,156|194/194|
| TPS |83|13|70|0|27,121,122|153,154,156|82/82|
| Slow ECT |2|2|0|0|13|153,154|1/1|
| Total |280|114|166|0| | |277/277|

All five selected static FilterWord call sites observed: 0x7E9E 96, 0x7F26 99, 0x7EDE 70, 0x7F3A 13, 0x7F0C 2. Continuity applies only to observed successive calls, not an exhaustive writer census. History words are distinct from live working sensor bytes. No zero-coefficient FilterWord execution observed.

## Actual coefficient selection

All 340/340 selected lookup rows have input A equal sampled slow temperature reference, returned A equal stored coefficient, and ordered lookup/store clocks. All four sites observed. The following are empirical mappings in the selected profile, not independent interpolation or table-domain qualification.

| Table | Call PC | Stores | Observed (reference -> coefficient : count) |
|---|---|---:|---|
|0ED6|7E7A|155|154 ->14 :68; 156 ->14 :87|
|0F73|7E8C|96|153 ->20 :44; 154 ->20 :48; 156 ->21 :4|
|0EB0|7EBA|19|153 ->121 :9; 154 ->122 :10|
|0F64|7ECC|70|154 ->27 :36; 156 ->27 :34|

For each of 278 MAP/TPS FilterWord captures, select the latest preceding observed coefficient store for that history word. All 278/278 coefficient and reference tuples agree (195 MAP and 83 TPS). Thus the selected runtime association between slow ECT reference, lookup result, coefficient store and later actual filter operand is demonstrated. At fixed table 0F73 observed coefficient20->21 and at fixed table 0EB0 observed121->122. This is sampled dependence, not full continuous transfer or physical thermistor calibration. No forcing or changing retained states.

## Trajectory and accounting
2624 CSV rows with ordered clocks, histogram exactly matches summary; BOOT, five input changes, END, 2028 BOUNDARY_IN, 589 FILTER_ROUTINE_OUT. Boot clock271032; final clock144555098. Slow ECT reference word39168->40117, working ECT153->217. End MAP target95, history word24211; TPS working40, history word10487. The final words are not exact copies of target bytes and no full settling result is asserted. Owner final summary run_ok true, zero CAM errors, zero division overflows, one new native execution. Earlier log PASS print precedes final SUMMARY and has newNativeExecutions=0; final count1 is authoritative for this archive, not a second run. This is one new combined input profile, no additive global coverage claimed; 620 output comparisons are within it. Reuse prior VBAT/TCC/temperature evidence without recount.

Close selected MAP/TPS history arithmetic and observed temperature-reference coefficient association. Independent lookup interpolation, full range/settling, true acquisition identity/time, actual consumer load beyond boundaries, learned TPS lifecycle, physical calibration and other ROMs remain OPEN/DEFERRED. No new reviewer native execution. No firmware, calibration, XDF, emulator, CI, hardware, shared registry or other-group branch edits. Original is an additional archive; fixed historical nine-archive audit not silently expanded.

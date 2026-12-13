# MAIN-74 / SBEC3 TEMP-HISTORY — consumer visibility crosswalk 01 (2026-12-13)

**DOCUMENTARY / EXISTING TRACE REANALYSIS PASS for ECT visibility at selected consumer entries, not a complete temperature lifecycle or first-use trace.** Inspection HEAD c19fd64c1367591ca47bc35840265c38064cce5b. Group07 MAIN/TCC report; sensor crosswalk handoff for the ECU-Test-Bench canonical temperature report and group01, not an edit to their shared register.

## Existing canonical evidence

Reopened ECU-Test-Bench main a4c99e614dd7d69fbaa5a2050acb9d56919884c7, profiles/FCC_SBEC3_TEMPERATURE_NOMINAL_CROSSWALK_2026-12-06.md blob a982f45293bea5f490699b712f818a9d80dc4de2. SBEC3-TEMP-HISTORY-OWNER-20261207 documents two continuous histories (04887050, 05293013AC), 22 checkpoints plus two fresh-instance snapshots, starting copies stable at sampled checkpoints; raw changes observed by 400 ms, working IAT by 500 ms, working ECT by 800 ms. The original TEMP_HISTORY_20261207_101302.zip, registered SHA-256 6c73b5d00138695fc61cc96f07a0f74701a53655c3a5ad6cb9cbd0bb1c86d29c, was not accessible in current mounted files or title search. Those results remain reused documentary evidence, not independently revalidated primary history. Neither first use nor retained power-loss history is established. The canonical nominal period of 95.703125 ms for representative families does not establish a complete 05269854 event-level contract.

Reopened stock docs/en/tcc-ect-01-review.md blob 50b4088dc19ac1e7378f6bded9d8088bca0732f8. Existing exact-image constant-temperature trajectories at 25 and 90 C establish cold/hot raw 130/129 and working ECT 153/219 respectively in 05269854, not a continuous range-transition trajectory. Reuse the 608 rows and 536 control entries in their original scope, without adding them to the present counts.

## New analysis of existing group07 traces

Four owner archives opened locally as inert ZIP/CSV data. All outer CRC and declared member SHA-256 checks passed (38/38 declared member digests, 42 total members). Clocks nondecreasing. No executable code run. All four use 05269854, owner-reported ROM SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38 and source c1c27611af370f5a1e6a0342215c2caac6e066d6, fixture blob 095e72114092887429cb8c0abbbee068cd15514f, WSL2 Python 3.14.4 (existing intake reports). ROM/dependency bytes not rehashed.

| Archive | Independently recalculated archive SHA-256 | From BOOT rows | ECT code at every such row |
|---|---|---:|---:|
|07_TCC38_20261213_031706_295192.zip|d419e1e8af996c68dcbc1f374b61cfb7ce583c887a1433f844137544ea223a36|1901|154|
|07_TCC41_20261213_035033_334092.zip|81f758b5e3991466a17913118be0dcff7a2b3c069027b8e61fa26d9ee6bd495c|4526|219|
|07_IAC_REGULATION02_20261213_081016_194025.zip|b3afc3799df24216f28d5a70437b2890ca358a6f59720b2e8e3aa06cdde94214|845|154|
|07_IAC_REGULATION04_20261213_082615_890746.zip|19381ae0dbaa7e7b0f806307b641cc34c4367c9cb1e96e1161900ba91c8dd9b2|3802|154|

Read archived runner text without execution. TCC41 explicitly applies exact-image thermistor profile and requests ECT90/IAT25 C. Other three have no explicit temperature request at Trace construction; distinguish default fixture ADC configuration from an exact-image physical temperature claim. Do not relabel code154 as a specified physical temperature. TCC41 working219 is consistent with TCC-ECT-01 exact-image hot profile; not evidence of a continuous rise from154 to219. Total 11074 sampled rows from BOOT, including four BOOT markers. No observed postboot ECT changes. All traces lack separate raw ECT, range, IAT and acquisition identity columns.

| Existing run | First sampled entry | ECT | Clocks from BOOT | Model ms from BOOT | Entries with same ECT |
|---|---|---:|---:|---:|---:|
|TCC38|CONTROL_IN|154|26668|1.589536667|627|
|TCC41|CONTROL_IN|219|25118|1.497149467|502|
|REGULATION02|MANAGER_IN|154|7638|0.455260277|101|
|REGULATION04|MANAGER_IN|154|7638|0.455260277|511|

In REGULATION02/04 respectively, 94/504 RPM and MAP entries each have ECT154; first sampled RPM and MAP entries occur 82.871675491 and 83.093523979 modeled ms after BOOT in both. This is a common-clock association of the already-published working value and routine entries, not proof of an actual read by an instruction at that entry, earliest consumption since Reset, acquisition age, or causal temperature response. Reuse 1129 TCC and 612 manager entry observations; no new native cases. Do not compare the first-entry differences as isolated temperature effects, since profiles and observed scopes differ.

## Handoff and next open gate

Close only the retrospective ECT-at-consumer-entry visibility inventory. The available history has dynamic raw/working snapshots for two other ROMs but lacks consumers; the 05269854 consumer traces lack dynamic thermal acquisition, IAT and start copies. They cannot be stitched into a single causal history or shared conversion identity. Required new evidence: one ordinary offline session with changing requested temperature, observed range/raw/working/start copies, consumer observations, aligned clock and explicit unknown acquisition identity when unavailable. Distinguish publication age from sampling age, fresh instance from rekey, and code units from measured temperature. No firmware/calibration/diagnostic/CI/hardware changes. No other groups or shared registry edits. Physical DEFERRED; active temperature lifecycle and first-use remain OPEN. Zero new native trajectories, zero additive global coverage.

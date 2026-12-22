# GROUP07-SENSOR-HANDOFF-01 — evidence and unit qualification
2026-12-14. **DOCUMENTARY HANDOFF PASS** for selected SBEC3 05269854 observation scopes; not a global sensor or physical calibration closure. For group01 integration and group11 unit/metadata review. No central registry or XDF edits.

Bench base 1e81d1ffde33e46b492eda6ea0bf1074b2a3c9a1; stock group07 HEAD 18b4090ce0f54fe8268aff08aa78a1a59d0bf8d8. Both refs read back on 2026-12-14. Stock source c1c27611af370f5a1e6a0342215c2caac6e066d6, owner-reported ROM 05269854 SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38, fixture Git blob 095e72114092887429cb8c0abbbee068cd15514f, WSL2 Python 3.14.4 per intake reports. ROM/dependency files are not supplied in the reviewed ZIPs, so their identities are not independently rehashed in this pass.

## Primary evidence recheck
Local Python read-only ZIP/CSV analysis, six owner archives, CRC PASS for every archive, 55/55 complete manifest SHA-256 comparisons, nondecreasing clocks in all six traces. No archived executable run. All data are reused; zero new native trajectories and zero additive global coverage.

| Owner archive (2026-12-13) | SHA-256 of archive | CSV rows |
|---|---|---:|
|07_IAC_REGULATION04_20261213_082615_890746.zip|19381ae0dbaa7e7b0f806307b641cc34c4367c9cb1e96e1161900ba91c8dd9b2|3803|
|07_TCC38_20261213_031706_295192.zip|d419e1e8af996c68dcbc1f374b61cfb7ce583c887a1433f844137544ea223a36|1909|
|07_TCC41_20261213_035033_334092.zip|81f758b5e3991466a17913118be0dcff7a2b3c069027b8e61fa26d9ee6bd495c|4528|
|07_TEMP_HISTORY02_20261213_084044_643906.zip|bfb6529230b643335e3d11cd2db77155c2871b2da9c4dab0a907e58d85746de0|821|
|07_TEMP_HISTORY04_20261213_090349_946013.zip|c250f8098add1f75ff1b85f31b47722a4b3e6c6749a9a379c49ceea67f748417|3118|
|07_VBAT02_20261213_235124_904013.zip|68edc0e45f8f017d7f3caa087a000da24414047e275a40916e0ce64d2ad85cc8|2427|

## Evidence-level partition, newly rechecked from CSV

MAP: REGULATION04, 511 manager entry snapshots. Four stage input/settled working pairs 77/95,55/74,95/112,77/95. Last 20 samples in each stage agree. Transient samples: one 95 at input55; three 93 at input95; two 112 at input77. Code93 is an intermediate observed value, not the preceding settled code74. No universal same-snapshot mapping, raw acquisition timestamp, or active IAC response proved. Requested MAP is not an independent raw acquisition field in this CSV.

TPS: TCC38+41, 2258 control entry/return snapshots; raw equals working in 2258/2258, relative equals max(0,working-baseline) in 2258/2258, raw/working equal request in 2256/2258. The two nonmatching snapshots are the entry and return of one TCC38 call. TCC41 also has 502 TPS returns matching all three relations. Baseline3 during these qualified observations. Counts describe observations, not distinct input test cases. Learning and retention OPEN; no percentage or angular calibration claim.

ECT/IAT: TEMP-HISTORY02/04, 1022 manager and 1020 TCC entry snapshots. Each entry type independently contains every integer code in the respective observed spans: rising ECT153..180 (28), IAT153..168 (16); falling ECT153..219 (67), IAT153..198 (46). Entry visibility is not actual load attribution or downstream causal response. Dynamic range and working-code history are supported by prior intake reports. Retain slow ECT reference distinction from ordinary working temperature and initial snapshots.

VBAT: VBAT02, 75/75 ordinary MAIN publications show coefficient8 and raw=corrected; 302/302 actual selected consumer load values equal corrected code. Stage load counts: 76 at224; 73 at200 plus2 previous224; 72 at232 plus3 previous200; 72 at224 plus4 previous232. Distinguish current corrected state from requested input. Nine older input-code loads are not correction failures. Downstream output correctness and non-neutral coefficient runtime cases remain open.

## Group11 unit and formula handoff

Reuse CAL-UNITS-15 (stock docs/en/05269854-calibration-units.md blob 856afeeef9680563e2d197b2449b15347fcc007e), and FCC_SBEC3_NOMINAL_SENSOR_UNIT_CROSSWALK_2026-12-06.md blob 56db6c48aa8d539cb6aef1282a559f33d9db1862. Distinguish demonstrated digital arithmetic, source-defined diagnostic representation, and nominal engineering-unit reference.

| Quantity | Qualified expression or representation | Status and limitation |
|---|---|---|
|TPS relative| max(0,working-baseline), codes | native observations in selected fixed-baseline profiles only; not mechanical angle or percentage|
|ECT/IAT| encoded temperature minus128 deg C | documented nominal encoding; dynamic working-code evidence above; no physical sensor calibration|
|VBAT neutral| corrected=raw for coefficient8 | 75 native publications; reference x/16.19 volts is nominal only, no physical divider qualification|
|MAP/BARO| 105/256 kPa/count and x/2.428 kPa are distinct documented nominal representations | neither universally assigns a physical pressure to a live byte; preserve source identity and rounding; no new diagnostic execution|

Do not use these as universal revision-independent units. FCC V9/V10 existing documentary results (5007033/5269718) are retained separately: 624 snapshots, 622 same-snapshot MAP references, two match previous reference. The original fcc_s01_native_v9_20261207_113215.zip (SHA-256 85bfa9672d7435d1be1307926cf2fbe201a043d3498f5fb39704f0af14b4cedd) is not among mounted group07 files. New primary FCC qualification remains blocked. No FCC scale changes implied.

## Report references for registry owner
- Stock 18b4090ce0f54fe8268aff08aa78a1a59d0bf8d8: docs/en/main74-iac-regulation-04.md, docs/en/tcc-stock-reconciliation-38.md, docs/en/tcc-stock-reconciliation-41.md, docs/en/main74-temp-history-02.md, docs/en/main74-temp-history-03.md, docs/en/main74-temp-history-04.md, docs/en/main74-iac-cadence-03.md.
- Bench 1e81d1ffde33e46b492eda6ea0bf1074b2a3c9a1: profiles/GROUP07_SBEC3_VBAT_02_2026-12-13.md, profiles/GROUP07_FCC_ADC_V9_V10_SENSOR_CROSSWALK_2026-12-13.md.
- Original ZIPs above contain their trace.csv and full.log; owner-held, not republished. Prior qualification counts retained without increment.

Open dependencies: group03 lifecycle fixture for ordinary TPS retention, group08 physical sensor and actuator qualification, group11 metadata acceptance, group01 registry integration. Active IAC regulation remains OPEN, not a successful observation of target holding. FCC V9 primary archive remains required. This is a published handoff proposal, not confirmation of receipt by another chat. No firmware, calibration, common emulator, hardware, CI, shared registry or other-group changes.

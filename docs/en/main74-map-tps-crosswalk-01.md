# MAIN-74 / MAP-TPS-CROSSWALK-01 — sampled boundary consistency
2026-12-15. **DOCUMENTARY TRACE PASS for selected MAP/TPS boundary observations; full acquisition-to-filter-to-consumer qualification OPEN.** Group07, exact ROM 05269854 only, per owner direction. Inspection HEAD 1617bf90d5af0e2fa71444f66d7af30942746aa9. Reuse SENSOR-HANDOFF-01, TCC42 and TEMP06 without recount. No ECU execution.

## Primary input
Actual mounted owner ZIPs independently read using Python zipfile, csv and hashlib. CRC PASS all three, 28/28 member SHA-256 checks with complete manifest membership. No archived code executed.
| Archive | Outer SHA-256 | trace.csv SHA-256 |
|---|---|---|
|07_TCC38_20261213_031706_295192.zip|d419e1e8af996c68dcbc1f374b61cfb7ce583c887a1433f844137544ea223a36|d617a7ceb997d805ae1a11fc8ec0d69e3fdc2d9893cc9d16cf6600099286e670|
|07_TCC41_20261213_035033_334092.zip|81f758b5e3991466a17913118be0dcff7a2b3c069027b8e61fa26d9ee6bd495c|fdb6432941d9694864d4735991c6b4e0052aed7d56e08b095eac84c916073c4a|
|07_IAC_REGULATION04_20261213_082615_890746.zip|19381ae0dbaa7e7b0f806307b641cc34c4367c9cb1e96e1161900ba91c8dd9b2|4f0ab889d0531a49ffbd96cb4095c24e4738220c8d6115eb5f9a65d49b2a1154|

Common historical source c1c27611af370f5a1e6a0342215c2caac6e066d6, fixture blob 095e72114092887429cb8c0abbbee068cd15514f, WSL2 Python3.14.4 and image digest aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38 per prior intake. TCC45 independently verified image identity; no fresh ROM/dependency rehash. All results below are retrospective observations.

## Joint boundary consistency
Pair corresponding CONTROL_IN/OUT (TCC38/41) and MANAGER_IN/OUT (REG04) by ordinal. Verify nonoverlapping pairs with strictly ordered boundary clocks. Compare five fields jointly: map, raw_tps, working_tps, baseline, relative_tps.
| Profile | Ordered pairs | Identical five-field tuples | MAP changes between successive pairs | Working TPS changes between successive pairs |
|---|---:|---:|---:|---:|
| TCC38 | 627 | 627 | 0 | 4 |
| TCC41 | 502 | 502 | 0 | 3 |
| REG04 | 511 | 511 | 4 | 0 |
| Total |1640|1640|4|7|

All entry snapshots agree with max(0,working TPS minus baseline). No observed within-pair difference of any selected field. This does not exclude intermediate writes, identify the first actual read, or prove these procedures never update the fields under other conditions. Reuse existing trajectories without treating pair counts as distinct native cases.

REG04 MAP input versus observed map at manager entries: initial77 ->95 (235/235); 55 ->74 (91/92), one95; 95 ->112 (89/92), three93; return77 ->95 (90/92), two112. Six transitional observations among511. These are sampled values in one trajectory, not a calibrated transfer curve. TCC38/41 all1129 control entries show requested77, observed95. TCC38 has one entry/return pair where requested TPS30 still shows raw/working55; no relative arithmetic mismatch. TCC41 all control entry/return samples match requested TPS.

## TPS boundary distinction
For TCC41 pair TPS_IN and TPS_OUT by call ID: 502/502 IDs match, all distinct. Raw and last_tps unchanged within all502 pairs, baseline and MAP likewise unchanged. Working and relative change in exactly three pairs. Raw=working at entry in499/502 and at return502/502. Last_tps equals raw in465/502 at each boundary; do not conflate last_tps with working or raw. Selected transition observations:
| Stage | Raw at both boundaries | Last TPS at both boundaries | Working IN -> OUT | Relative IN -> OUT | Model clocks between boundaries |
|---|---:|---:|---|---|---:|
|1|45|40|40 ->45|37 ->42|642|
|2|35|45|45 ->35|42 ->32|648|
|3|40|35|35 ->40|32 ->37|642|

These observations directly distinguish the sampled raw, last and working representations and their relative arithmetic. They do not establish acquisition timing, a full filter recurrence or learning. No extrapolation beyond the sampled values. Previously established TCC monitor filtering is a separate consumer-side representation, not the primary TPS filter. No conflation with diagnostic MAP scaling (CAL-UNITS-15 blob 856afeeef9680563e2d197b2449b15347fcc007e).

## Gap and handoff
Three reused owner trajectories, 1640 joint boundary comparisons and 502 paired TPS observations; previously covered arithmetic not credited again. Zero new native trajectories or additive global coverage. The mounted traces above do not record full primary MAP/TPS filter fractional states, temperature-dependent coefficient observations or independent conversion identifiers. TEMP05 supplies temperature reference history, but not simultaneous MAP/TPS filter states; do not stitch independent trajectories together to imply a causal temperature effect. Physical pressure, angle, acquisition age, actual consumer load and temperature-to-coefficient runtime relationship remain open. Next: audit existing primary sensor evidence and determine whether these missing fields are already recorded before requesting any additional ordinary passive observation. IAC REGULATION07 failure retained, TPS lifecycle remains a dependency, other ROMs deferred. No firmware, calibration, XDF, common emulator, CI, hardware, other group or central registry changes.
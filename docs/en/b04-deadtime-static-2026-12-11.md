# B04 CalcDeadTime static source and integer-domain qualification — 2026-12-11

Evidence ID B04-DEADTIME-STATIC-20261211. Group 04. Baseline main 9ac75c0a73be54be6eeb9e6e7c6be6b354506db3; working base 81cfc82507a2a3e9b24b020a15c7261ec7148445. Source inspection through GitHub and independent ECMAScript integer-domain enumeration; no original ROM execution, live I/O or hardware.

## Pinned sources

| Variant | bank0 Git blob | bank1 Git blob | Table | Reset / Main call lines in bank0 |
|---|---|---|---|---|
| AH 05269833AH | 25ed3adeccca9779e85bd9e87e071c8d08dcf107 | b61a4450f992ff164565ce20ec731d156f476075 | 0AEA | 16055 / 16191 |
| AI 05269833AI | 11ee87b1dd371da1cf9bb6922b3895cc985c04b7 | 06d72876c488f0d376cc1d8ad6eaeb06f13c86ab | 0AEA | 16242 / 16379 |
| F 05293190AC | 0e75dba4e18e598fde263433f114903218c996e6 | b003e072bf333feed1619c8fa11b446e1aab0979 | 0B76 | 17283 / 17435 |
| G 05032017AA | 09b7d689212daf6cd42c8d53485a6d8fe502b3c0 | 265b30db5755fc8c68ceeb4980597dae072f1896 | 0B74 | 16753 / 16891 |

All four bank1 routine texts agree (lines 13–22); input BatteryVolts2, unsigned lookup, three ASLD, output InjectorFuel80A. All four bank0 Lookup2D bodies agree after stripping comments and blank lines (153 nonblank lines including labels). Two direct JSR sites per inspected bank0; Reset site after ResetCoolantFuel publication and before CrankFuel; Main site between SpeedCtlSwitchRead and CalcEngineRpm. This is a lexical call inventory, not a dynamic trace.

Four catalogues confirm five points; bank0 table definitions confirm five points and flags 0x80. AH/AI/F share the same table data; G differs. All five annotations (including AJ) agree on volt16/pwus32, which are metadata, not independent physical-unit validation. F uses root annotations/tables.json (blob 767fa763e6c9960bfec0fed83e0e33b9338a55dc). AJ port annotation blob 976e1490690c4dfc9ce866e8d425feeb5a9bbc85 exists, but separate AJ bank1 and catalogue not found at expected paths. No AJ source or ROM equivalence inferred. Family C annotation-role discrepancy previously reviewed in docs/en/main45-family-c-annotation-crosswalk.md; reuse only, not extrapolated.

## Independent arithmetic check

Two distinct source tables, 256 unsigned byte inputs each, 512 distinct table/input vectors. Enumerate each table once, not three times for the shared AH/AI/F table. On descending segments the abstract integer oracle is y0 - floor((x-x0)*(y0-y1)/(x1-x0)); clamp endpoints, multiply by eight for the stored word. Source anchors: unsigned Lookup2D branch and CalcDeadTime shifts. No interpreter, timing, or peripheral model executed.

| Table group | Inputs | Integer range assertions | Scale assertions | Nonincreasing adjacent assertions | Exact knot assertions | Raw word min/max |
|---|---:|---:|---:|---:|---:|---|
| AH/AI/F | 256 | 256/256 | 256/256 | 255/255 | 5/5 | 144/752 |
| G | 256 | 256/256 | 256/256 | 255/255 | 5/5 | 120/800 |

1544/1544 assertions passed; range checked against unsigned-byte lookup multiplied by eight (0..2040); scale checked as divisible by eight. Across the two vectors 8/256 values equal, 248/256 differ. These are source-derived integer expectations, not observed CPU16 results. No physical injector timing inferred.

## Acceptance boundary

STATIC + MATH PASS for inspected sources and the two unique tables. Native CalcDeadTime qualification OPEN; original ROM SHA-256 not independently verified here, exact ROM inputs unavailable in the current execution environment. AJ exact ROM qualification OPEN. Prior B04-FOUR-EVENT-INIT-20261211 4096 scenarios and 217884 instructions reused without rerun or additive unique coverage. Existing runner/log published in 81cfc82507a2a3e9b24b020a15c7261ec7148445. Next: execute nominal CalcDeadTime on exact owner ROMs with pinned model, validate full RAM change domain and register/stack state, then continue startup composition. No complete Reset-to-First-Main, EEPROM, IRQ, peripheral timing or physical evidence. B03/B04/S01 OPEN. Physical DEFERRED. No firmware, calibration, core, CI, hardware or shared registry changes.

# MAIN-45 — measurement publication and evidence scope

2026-12-05. Read-only nominal measurement review. Source pin 677d33c86d48f3a773311c1df0c67abc17ff338d. Nine source variants; exact ReadMap entries extracted through the next named routine heading. Comments and standalone labels excluded. Direct store and named raw-scaling call counts are lexical, not execution frequencies.

| Source | Instruction lines | Store sites | Raw scaling calls |
|---|---:|---:|---:|
| 04887050 | 37 | 3 | 1 |
| 05293013AC | 38 | 4 | 1 |
| 05269854 | 37 | 3 | 1 |
| 05007038 | 35 | 4 | 1 |
| 05293148AA | 35 | 4 | 1 |
| 05269833AH | 37 | 5 | 2 |
| 05269833AI | 37 | 5 | 2 |
| 05293190AC | 37 | 5 | 2 |
| 05032017AA | 43 | 5 | 2 |
| Total | 336 | 38 | 13 |

All nine have one lexical return site. All publish a processed MAP and derived vacuum value in the reviewed nominal acquisition. Earlier established numeric equivalents are used for 05269854. Seven variants have a direct named raw-sample store within this routine; four have a separate alternate-scale store. This does not imply the other variants lack raw measurements elsewhere, nor that every store is visited on every invocation. Raw acquisition, processed measurement, optional smoothing history, derived vacuum and alternate scaling are distinct observation fields. This inventory corroborates MAIN-35/37, and is not a new independent execution count.

## Independent synthetic observation contract

A standalone JavaScript numerical check used eight representative unsigned-byte values (endpoints and interior points), enumerating all 512 triples of one MAP value and two reference-pressure observations. The clamped subtraction expression was checked against an independent conditional expression and the byte-range contract. Zero discrepancies. Of the 512 combinations, 64 had equal reference values, and 448 had different reference values; in 168 of those 448 the derived numerical value remained equal due to the clamped expression, while 280 produced distinct numerical values. These are abstract measurement examples, not firmware execution or actual sequence/reachability evidence. The result reinforces the observation contract: equality of derived values alone cannot establish that their input observations share the same generation. A test harness should preserve observation provenance separately from numeric equality.

## Coordination and qualification boundary

The concurrent CPU16 candidate synthetic suite (3bf4f073c0ca960398f7e6c168d7a9a2a2c1b0d1) reports 773,072 passing selected executions, not yet an original-ROM or physical validation. CAL51/52 document additional scoped adaptation and local-model checks (9e75f13bb0025133d074d5c13ec2657575050725, 56c11995f82264531d55720c1b9a1fd456f6f1bb); they are cross-references, not added to MAIN counts. The 420 computed sites in CAL52 have been grouped into 98 lexical sections, not fully resolved to runtime destinations. Maintain that distinction.

No autonomous scheduling, actual acquisition cadence, physical time bounds or EEPROM retention has been qualified. No new CPU16 executions. Historical MAIN count remains 200,576, subject to previous division dependency review. No ASM, FLASH, calibration, XDF, emulator, CI configuration or hardware changes. MAIN-45/B03/B04/S01 remain OPEN.

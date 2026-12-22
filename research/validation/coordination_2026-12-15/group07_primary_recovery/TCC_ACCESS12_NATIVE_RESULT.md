# TCC ACCESS12 — actual MAP/TPS read and branch observations

2026-12-18. **NATIVE_TCC_ACCESS12_SCOPED_PASS; INDEPENDENT_TCC_ACCESS12_PASS.** Original 05269854, exact historical CPU16 fixture. Replay the actual RATIO08 R2 model scenario (warm coolant, constant 800 RPM, P/N switch transitions and 130 Hz synthetic VSS input). No RAM forcing, no change to code/ROM or prior fixture adapter. All nine exact source blobs and 131072-byte ROM rehashed before execution.

Original: `07_TCC_ACCESS12_20261218_165159_530925.zip`, 415021 bytes, SHA-256 28edba19f81f6f236949bb4e34cf669a6b0aac23eaf28ef3e4387834a8d31d74, Git blob 39402a27c903c7cd1ebbd31eeeccbc45bd6360af. Runner SHA-256 5073c9e88d8d276f09fef20b65de5ab5724add4d8d43f0cc1a74cdc8f1c2548f, blob 3f6c227392431ddc2f801800d2ec846b82a01c47. CRC 7/7, member hashes 6/6. Prior original RATIO08 R2 archive re-read from GitHub, its SHA-256 matches historical receipt. CSV exactly byte-equal, inherited TCC JSON equal with CRLF/LF normalization only; same boot, event histogram, VSS 780/780 and prior blend counts, zero CAM errors or division overflows. Reused prior 754 blend records not recounted. One additional native execution, no new trajectory definition.

## Access and gates

| PC | Operand | Actual reads |
|---|---|---:|
| 16774 | working MAP 032B |93|
| 167AC | working MAP 032B |468|
| 167D0 | reverse subtraction of working MAP 032B |0|
| 167E2 | relative TPS 031B |0|
| 16830 | compare relative TPS 031B |414|
| 1684E | compare relative TPS 031B |315|
| 168AE | TccMonitor relative TPS 031B |377|

1667 actual selected reads, 10193 branch observations, 753 control calls. Addresses, data, A/B register results and C/Z for observed CMPA match; control calls pair with original trace and command bytes. New actual instruction evidence at 167AC, 16830, 1684E; still zero 167D0, 167E2. No new global coverage accounting.

Gate evidence: all 753 control calls pass warm coolant condition; 468 pass in-gear bit, 285 branch to 167BC. All 468 entering 167AA take low-speed path 167AC, all 468 at 167B4 do not borrow, all 468 at 167BA branch to 16804. Thus reverse path was not reached in this constant MAP trajectory. Upper table limit comparison 16834 takes rejecting branch 99 times, passes 315; all 315 lower comparison branches pass. Actual CPU branch destinations, not assumptions about real transmission lock-up, timing or pressure.

Independent auditor: `python audit_tcc_access12.py originals/07_TCC_ACCESS12_20261218_165159_530925.zip originals/07_TCC_RATIO08_R2_20261217_080859_305139.zip`. Inherited host observer checks 14/14 PASS (not new checks). Keep physical and acquisition qualification deferred. Next justified distinct scenario: lower host raw MAP during active gear-speed phase to induce a negative MAP difference without editing state.

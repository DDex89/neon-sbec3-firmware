# CONSUMER10 — native MAP/TPS selected access intake

2026-12-18. **NATIVE_CONSUMER10_SCOPED_PASS; INDEPENDENT_CONSUMER10_AUDIT_PASS.** Exact SBEC3 05269854 historical offline fixture only.

## Provenance

Original: 07_CONSUMER10_20261217_215413_897580.zip, 171671 bytes, SHA-256 `bfa7c5772ab2285fd8b60791b35dad395abceec5260d357c0ac9f10fdce8631c`, Git blob `e72d4ebc71c009d3b591ccbebbb50834dce93e70`. CRC 7/7, complete manifest 6/6, runner AST PASS. Runner SHA-256 `e99263a678ec92d7a9d15d2221a25f52e5df58e2b36059d05125ad6998f802b8` matches Stock published runner at 4415c69cdf4aa334d4d20a5066e9f5ce0644a06e (blob 14b8e4990b8c8ed3ddfc1ad5c6187b9bad4a4b52). Historical source c1c27611af370f5a1e6a0342215c2caac6e066d6 and ROM SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38, nine dependency pins as reported by owner; underlying ROM and dependencies not included in archive, not freshly rehashed in this intake.

Byte-for-byte comparison against the actual MAPTPS07 archive (SHA-256 690225c702e546a43fba32b29f916cc4b0c532a41f29530da8099d78f50d5b7e):
- trace.csv (2624 rows): identical.
- maptps07_observations.json: identical.
- Same source, ROM, nine pins, input schedule, boot clock, trace events, filter and coefficient counts.
- Windows owner run completed, zero CAM errors, zero division overflows. One new owner execution of the existing stationary scenario, no new unique scenario definition, no reviewer CPU execution, zero additive global coverage.

## Independently checked accesses

5489/5489 exact selected instruction records, 4769 reads + 720 stores, zero incomplete records. All 9/9 mandatory sites, 11/16 selected sites executed. Audit checks address, single access kind, direct-memory value, RAM snapshot, A/B register semantics, time ordering and per-site counts. CMPA flags are NOT captured; only operands and unchanged A/B are audited. SUBA result checked modulo 256, not flags. No full reader/writer census.

| PC | Operand / action | Count |
|---|---|---:|
|16774|LDAA 032B working MAP, TCC control|89|
|168AE|LDAA 031B relative TPS, TCC monitor|360|
|11C86|CMPA 032F working TPS|720|
|11C90|LDAA 032F working TPS|720|
|11C94|SUBA 0009 TPS baseline|720|
|11C9A|STAA 031B TPS relative publication|720|
|11C9E|LDAA 032F working TPS|720|
|7E66|LDAA 0329 MAP history high|360|
|7E6A|CMPA 032B working MAP|360|
|7EA6|LDAA 032D TPS history high|360|
|7EAA|CMPA 032F working TPS|360|

Zero visits at 167AC, 167D0, 167E2, 16830, 1684E. Do not equate stationary observation with gear-dependent TCC branch coverage. No state forcing.

## Findings

- The MAP/TPS filter comparisons consumed distinct history high bytes and working values. Unequal operands actually observed in 251/360 MAP comparisons and 89/360 TPS comparisons; no CMP condition flags inferred. The TCC control site at 16774 reads 032B, not the history high byte at 0329; observed working MAP codes 74,95,112.
- All 720 selected TPS publication sequences are ordered 11C86,11C90,11C94,11C9A,11C9E. Actual working TPS codes 35,40,65; baseline byte 3 in all 720 reads; relative publication codes 32,37,62. Loaded A -> subtracted A -> stored byte agrees in all 720 sequences. The monitor reads the relative byte at 031B, not working TPS 032F; observed codes 32,37,62. These are model RAM codes, not physical engineering units.
- Previous 280/280 FilterWord and 340/340 coefficient observations retained without recount. This closes selected same-scenario MAP/TPS filter + actual consumer evidence. It does not prove baseline learning/retention, full map/ADC acquisition provenance, physical calibration or branch completeness.
- Independent audit 10/10 synthetic negative row tests rejected (wrong address, memory value, load/CMP/SUB result, store kind/publication, missing/duplicated access, timestamp). These are host checks only.

Reproduce from this directory:

```sh
python audit_consumer10.py originals/07_CONSUMER10_20261217_215413_897580.zip originals/07_MAPTPS07_20261216_091008_424835.zip
```

Independent output: CONSUMER10_AUDIT_RESULT.json. Keep the fixed historical nine-archive publication manifest unchanged; CONSUMER10 is a subsequent admission.

## Remaining gates

- Issue #16: independent ADC conversion lifecycle and true acquisition identity still UNMODELED/UNKNOWN (ADC09 observations retained).
- TPS natural learning/retention: dependent on Group03 lifecycle evidence; constant 3 in this episode is not learning evidence.
- IAC active regulation and prior divide incident: dependent on Group05 qualified model provenance; no unchanged repeat.
- Five unvisited TCC selected sites: require an independently justified ordinary nonstationary/gear scenario, not internal state substitution.
- Physical sensor calibration and bench operation DEFERRED; no firmware, calibration, emulator, hardware, CI, registry or other-group changes in this admission.

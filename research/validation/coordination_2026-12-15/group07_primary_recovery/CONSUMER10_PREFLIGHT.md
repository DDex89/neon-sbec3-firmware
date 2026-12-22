# CONSUMER10 — actual MAP/TPS read-site observer preflight

2026-12-17. STATIC_DECODE_PASS 16/16; HOST_CONSUMER_SELF_TEST_PASS 23/23; native observation OPEN. Exact 05269854, historical offline model only. Bench base 17bba414aad749ec6117a4e693c70a858fba5093; Stock observer commit 4415c69cdf4aa334d4d20a5066e9f5ce0644a06e, tools/qualification/run_07_consumer10.py, blob 14b8e4990b8c8ed3ddfc1ad5c6187b9bad4a4b52, SHA-256 e99263a678ec92d7a9d15d2221a25f52e5df58e2b36059d05125ad6998f802b8.

## Primary evidence and reason for this gate

Reopened actual mounted MAPTPS07 archive: CRC PASS, archive SHA-256 690225c702e546a43fba32b29f916cc4b0c532a41f29530da8099d78f50d5b7e; archived runner SHA-256 cfdf1777200b997f2afc323180cc69177e077c4ace2788d6c9797582ac99c2d7 exactly matches local baseline. Independently parsed all 2624 historical CSV rows. MAP history high byte differs from working MAP on 1822 rows; TPS history high byte differs from working TPS on 644 rows. E.g. clock34355482 history word24320 (high95), working MAP74; clock33954652 history word10240 (high40), working TPS65. These are sampled boundary differences, not direct instruction read observations. Do not substitute either history high byte for the live working sensor byte. Counts overlap existing MAPTPS07 trajectory, not new native coverage.

## Source sites
Re-read bank1 TccLockupControl and TPS relative publication, bank0 MapTpsFilters and CPU memory access/step implementation at c1c27611af370f5a1e6a0342215c2caac6e066d6. Fetched exact 131072-byte ROM blob e61e8c99813e95d2cfb4c8327c58bb2922fd01d0 from recore-sbec3 revision 93e9658ba48077c5a859d703110e9eca15de09ad, and decoder table 7cc7427ae08bd042e4ec007aab8f3458257d5742; connector independently decoded all 16 selected instruction forms, Z-relative offsets and expected operations. No fresh full-image hash computed in connector; runner checks image digest and nine existing dependency pins.

| Selected PCs | Actual RAM byte offset | Interpretation |
|---|---|---|
|16774,167AC,167D0|032B|working MAP read in control|
|167E2,16830,1684E,168AE|031B|relative TPS read in control/monitor|
|11C86,11C90,11C9E|032F|working TPS read|
|11C94|0009|learned baseline byte read (not learning qualification)|
|11C9A|031B|relative TPS publication|
|7E66,7E6A|0329,032B|history high and working MAP compare|
|7EA6,7EAA|032D,032F|history high and working TPS compare|

## Test design and actual host validation
Derived standalone runner from byte-identical MAPTPS07 baseline. Preserve exact prior 8.6 model-second stationary 800 RPM scenario, historical inputs, strict halt and original filter observation. Extra passive rb/wb hooks delegate to the original once and record actual selected byte accesses, not additional bus reads. Snapshot RAM via existing direct inspection methods, capture selected instruction PC, expected address, returned read byte/actual written byte, direct memory value, registers before/after and separate history/working fields. Record unexpected extra accesses or missing access, incomplete selected instruction, and zero-count sites. For LDAA/LDAB verify actual register result, for STAA verify pre-store A and RAM. Compare/subtract sites verify actual byte address and value, not an exhaustive CPU flag/arithmetic test. Required sites include MAP control reference, monitor relative TPS, working TPS and baseline reads, relative TPS write and both history/working comparisons. Gear-dependent TCC paths may not execute in this stationary profile; zero counts retained, no inference of coverage. No direct calls, internal forcing or model changes.

Actual local syntax compile PASS, consumer --self-test 23/23 including all 16 selected access cases, incorrect history address, wrong load destination, missing/duplicate access, wrong access kind and incomplete observation. Existing filter --filter-self-test rerun 10/10 PASS, reused tests not new coverage. New test JSON blob fcda96e17fec71b686885dd9a631ccbef79329ef, SHA-256 aa87463a03cf44f0e34147f10f39a0399d02037cbd94e4b9b1b34e708e9975f0. Zero CPU steps. getent hosts github.com returned no address; no local full model run, no owner native attempt yet. Standalone owner launcher preserved. Output 07_CONSUMER10_*.zip on Desktop; compare original trace and original filter observations byte-for-byte with MAPTPS07 at intake. Actual CPU consumer hook compatibility and selected native accesses remain OPEN.

Group03 HEAD ef86e95b2f1aff1bd81dbb822ff59c546897d38d; delta sibling candidate/constructor symbol evidence paths inspected, no runtime TPS learning closure inferred. Group05 6d8f545bc07868597f5e3fc86b0b369295bfbcaa, group02 5808ac33173b59b1b262d6785c136237b9e8c4ed, HEADs checked. Issues #14 and #16 open, no comments at inspection. ADC09 and RATIO08 R2 PASS retained. No native coverage additions, no firmware, calibration, common model, CI, XDF, hardware, other-group or registry edits.

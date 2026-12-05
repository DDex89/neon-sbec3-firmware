# CAL-DISCOVERY-25 — direct-indexed data review and independent XDF coverage gate

2026-12-05. Source pin 6a128c3eb135f90bfbaf6e77cb61612e8c0db0f5. Six repository heads checked. Bank0 a29905d26d99f79d36cf41ae991b0f764dea5b11 and bank1 d52ae25c07425b84b3b70d4dba4e6aa60cfc4d26 unchanged. Exact 131072-byte stock ROM fetched again from prior verified private ReCore blob e61e8c99813e95d2cfb4c8327c58bb2922fd01d0; prior SHA-256 reused, not recomputed.

## Named lookup helper audit

All source banks scanned for symbolic JSR/BSR/LBSR to lookup/table/scale helpers. MtvRateLookup: eight calls, arithmetic rate calculation, no direct calibration table access in helper. AfterStartSparkLookup: three calls, composes previously known ordinary tables 04D7/1940/1A1F. Interpolate8: three calls internal to Lookup3DNorm. ScaleByFraction: 21 calls, arithmetic scaling and saturation, not an independent table. No new format from these four helpers. Scope is lexical call enumeration, not full indirect call graph.

## Direct-indexed structures

[Read-only manifest](05269854-calibration-discovery-25-direct-index.json), commit 414ee0aaad7eb5ad67a5583b90fa6c83d641782c. Bounded lexical scan of immediate numeric X/Y bases 0300..47FF, nine following lines for indexing arithmetic and indexed loads, yielded 18 candidate sites (3 bank0,15 bank1). Not exhaustive; only two benign calibration-related data candidates reviewed in detail. 12A0: 11 byte direct-indexed O2DownTrim gain vector, cell selector 0..8 via SelectCell3x3 or explicit 9/10 alternate cases. 1F06: 8-byte initialization seed vector, copy loop upper bound eight; complete downstream role still open. Exact bytes re-read; no overlap with 347 tables, 194 scalar addresses or 39 separate condition lists. Keep both as separate read-only candidates, 19 bytes, not automatically admitted to editable XDF. Do not infer physical gain/time units or modify controller settings. Known ordinary/special table union remains 347.

## Independent read-only geometry validator

[Checker](../../tools/research_xdf_geometry_05269854.py), commit ca4a4ab230d50ced0fa04a06b64c1dd467e790b7; Git blob 096f9e76026db4a57f832fd2ef5040971c2ced4d equals local tested module; local SHA-256 9c6806f591724649375f21d51cb8cb014edb78b7105929c092272f85395d623f. Uses standard Python XML parser, effective ordered byte addresses, exact element width, dimension, sign flags, axis identity and display index count, contiguous label indexes; normalizes implicit vs explicit equivalent stride. Full mode requires exact 347 manifest tables; curated mode requires exact 45. Extra tables reported separately but cause nonzero result until classified; not proof of exhaustive firmware coverage. This checker intentionally ignores scalar and flag definitions, physical units, equation and label values, ROM identity and actual generator behavior; use existing matching ROM gate and existing checker separately. No XDF write. Manifest verified to contain 347 distinct z addresses, 45 curated rows and maximum 289 cells per axis.

Local Python executed isolated synthetic fixtures against the exact checker module, 19/19 PASS. Three positive checks: synthetic 347, synthetic curated 45, equivalent explicit contiguous stride. Sixteen negative checks: missing/duplicate/unknown table, duplicate axis/embedded node, address/width/row/column/major stride/minor stride/type flag, index count, label index, unexpected embedded axis, partial-as-full. Reproducible equivalent test cases published in [test script](../../tools/test_research_xdf_geometry_05269854.py) commit 9088eb5a0563b421a765a1408255b4f6f227e2f3; local test driver differs only in organization, exact committed driver not separately executed. Python compilation and module identity checked. Full actual curated or generated XML not executed with this new native checker; CAL24 static baseline remains separate.

Example read-only usage from a checkout:
```sh
python tools/research_xdf_geometry_05269854.py docs/research/05269854-curated-candidate.xdf --curated
python tools/test_research_xdf_geometry_05269854.py
```

## Limitations and next

Local /mnt/data empty; getent ahosts github.com produced no address. Connector read/write works. Complete native repository and ROM generation/checker/TunerPro not available in this pass. No new native CPU16 or physical bench run. Review remaining direct-indexed data and benign consumer provenance, reconcile actual full generated XDF with manifest when checkout available, keep 139 additional scalar review definitions and physical 50 dispositions separate. No ASM, FLASH, stock values, XDF, canonical/research generator, CI or hardware changes. S01 OPEN.

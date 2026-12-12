# B04 CrankFuel remaining event bookkeeping — reference preparation

Group 04. Evidence ID B04-CRANKFUEL-EVENT-REFERENCE-20261212. Base 35837c85ba4ac53a92dad7a71772edfdd5b27ca6; group and main identical at inspection. Next unresolved scope selected: four byte offsets excluded from the previously accepted observer's semantic comparison. No firmware, calibration, CPU core, CI, main or registry changes.

Reopened actual owner upload B04_CRANKFUEL_JOIN_20261212_135507_413064.zip. SHA-256 9362a806c8cf6f1a9e47e3250bc4625d864dc11c3b9b1c0c57295a8126b4a4a0; 283665 bytes. Python independently checked 15 unique members, CRC 15/15, manifest 14/14, exact 1024-key prefix/join pairing, continuity, ROM totals and completion. Primary log Git blob ff8f3da6e58f81af8288e95e7ccb6b68bfbfa261. Incremental 475028 retired, 474408 historical prefix; 384 CALC / 128 EARLY_ZERO / 512 EARLY_RETAIN. No new CPU run. The original log has aggregate counts and full-RAM digests, not individual values or per-instruction metadata write observations. It cannot retrospectively close excluded byte semantics. Exact raw log and binary ZIP remain in conversation; no new raw archival transfer performed.

## Static attribution

Reviewed original AI/F/G bank1 sources pinned to blobs 06d72876c488f0d376cc1d8ad6eaeb06f13c86ab, b003e072bf333feed1619c8fa11b446e1aab0979, 265b30db5755fc8c68ceeb4980597dae072f1896. Relevant ranges 3192–3316 / 3478–3602 / 3270–3394 respectively. All three RAM equate files agree on the names, offsets and widths below. AJ has earlier admitted identical routine bytes to AI, but individual original-ROM data must still be admitted. Source review is not a dynamic qualification.

| Offset | Symbol | Explicit store | Remaining semantic requirement |
|---|---|---|---|
| 076E | Crank76E | STAB | Event bookkeeping value/retention at naturally observed store/return |
| 076F | FuelEvent76F | STAB | Event-number arithmetic/retention |
| 07CA–07CB | AccelTpsFuel | CLRW | Zero or unchanged, according to observed original store |

Three excluded fields / four bytes. The new pure reference addresses event-number arithmetic only. It does not choose a path or model authorization conditions, and is not a means of modifying controller behavior. Source-derived stock four-cylinder numerical transformation includes word subtraction with modular reduction, signed clamp, integer division, and final byte adjustment. Three source routines agree on the arithmetic structure. The six input words must be obtained and admitted from the original images; packed table contents not independently established here. AJ values remain unverified. Do not substitute synthetic words for ROM values in native evidence.

## Local reference-only test

tools/b04_crankfuel_event_reference.py: SHA-256 4129c13eeebcfd8033c172677e38bbbcf89e439ccb9b2d9413f3e27825f40115; Git blob 31af0146da29cd8300aa3dc6ba7718333b3d4f66. Executed exact file locally with Python: four synthetic six-word patterns x all 256 hold codes x all 256 offset codes = 262144 cases. Compared two arithmetic formulations, five output components per case, 1310720 component comparisons, zero discrepancies. This is mathematical cross-check only: no proof of original packed table contents, no original instruction retirement, no assertion of stock reachability. Output saved in REFERENCE_CHECK.log.

Next native step: admit original data words, collect passive metadata checkpoints on existing unmodified same-instance paths, compare event-number values with reference and independently verify retention and actual store footprint. Preserve prior complete path and RAM checks, do not force unobserved paths or change any authorization state. Native observer not yet prepared in this commit. Full event semantics OPEN, full CrankFuel semantic closure OPEN; B03/B04/S01 OPEN; physical DEFERRED. Existing native totals unchanged (45056 cases / 4312231 retired for CrankFuel section matrices). Group 01 owns integration.

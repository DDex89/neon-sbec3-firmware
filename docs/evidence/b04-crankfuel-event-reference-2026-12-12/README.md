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

## 2026-12-13 — paired cross-variant evidence and observability audit

Evidence ID B04-CRANKFUEL-JOIN-PAIRED-LOG-AUDIT-20261213. Baseline 4d58cb7c0f1e7a37e2b597aa86e5594e9d169490. Independent local Python parsing of the original owner ZIP, without executing any archived code. Archive SHA-256 9362a806c8cf6f1a9e47e3250bc4625d864dc11c3b9b1c0c57295a8126b4a4a0; CRC clean, manifest 14/14 matches; primary log SHA-256 611a0f634769b99c39fa2ac10b0a3963281e0eaff1c61d8aae50bc7c5e4fdd34. Primary archival CLOSED by publication 3c9a8dd79247bd1d423868538af70f9e74c3a4ff; see [updated acceptance](../b04-crankfuel-join-native-2026-12-12/README.md).

| Documentary comparison | Result |
|---|---:|
| Adjacent prefix/join pairs with matching ROM, fixture key and digest continuity | 1024/1024 |
| Distinct fixture keys with all four ROMs represented | 256/256 |
| Four-ROM agreement of recorded outcome category per paired key | 256/256 |
| AI/AJ/F agreement of recorded category, incremental retirement and both lookup counts per paired key | 256/256 |
| Agreement of all four ROMs on that complete recorded tuple | 0/256 |
| Join records with explicit named excluded-field observations | 0/1024 |
| Join records with distinct before/after whole-RAM digests | 1024/1024 |

All 1024 prefix records have 19 whitespace-separated fields; all 1024 join records have nine. There are 694 distinct before-digest strings and 694 distinct after-digest strings across the joined rows; these are not counts of unique physical states or unique instruction coverage. The observed category/tuple comparisons establish paired agreement only on recorded summaries; G's tuple differences do not by themselves establish a defect. No field-level value, retention or store trace is recoverable from a whole-RAM digest alone. The three excluded fields/four bytes therefore remain unqualified. Original ROM payloads are not included in the audited archive. The exact original images and appropriate explicit observations are still required for native semantic qualification; no substitute inputs accepted. Zero new CPU executions, zero new unique native cases. B03/B04/S01 remain OPEN, physical DEFERRED. Central registry and main unchanged; group 01 may register this documentary delta separately from the native matrix.

## 2026-12-13 — original FLASH input identity gate

Evidence ID B04-ORIGINAL-FLASH-INTAKE-20261213. Four owner-supplied binary files were read locally using Python pathlib and hashlib.sha256. All four lengths are exactly 262144 bytes and all four digests match the established original-image references in the [E2 prefix report](../b04-e2-continuous-prefix-2026-12-12/README_E2_CONTINUOUS_PREFIX.md).

| Variant | Part number | Bytes | Measured SHA-256 | Identity |
|---|---|---:|---|---|
| AI | 05269833AI | 262144 | 37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd | PASS |
| AJ | 05269834AJ | 262144 | 936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3 | PASS |
| F | 05293190AC | 262144 | f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea | PASS |
| G | 05032017AA | 262144 | 0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4 | PASS |

FLASH input availability and reference identity: PASS 4/4 for this intake. No EEPROM images supplied. Binary payloads not published. No new CPU execution, behavioral qualification, calibration or firmware changes. Prior runtime totals unchanged. Metadata semantics and full B03/B04 lifecycle remain OPEN. This intake resolves the prior missing FLASH input blocker only; no new coverage credit.

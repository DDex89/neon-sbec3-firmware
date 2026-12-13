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

## 2026-12-13 — native passive metadata observation

Evidence ID B04-CRANKFUEL-METADATA-OBSERVATION-20261213. Group 04 baseline 0e4e499b64d5b990ac02f9efef99888ce46cf960. Actual local Python 3.13.5 execution, exit 0, using the four owner-supplied original FLASH images (all four SHA-256 and lengths reverified) and exact historical ZIP (CRC 15/15, manifest SHA-256 14/14). The existing late join runner and original observer were preserved byte-for-byte; its normal pin checks passed. A separate passive wrapper recorded writes and entry/return values of the four previously excluded bytes. It forwarded original write calls unchanged and restored the instrumentation after each observation. No modifications to simulated control paths, fixture inputs, firmware, core or I/O model. This replay is justified by the new observations, not a new independent trajectory matrix.

| Observation | Result |
|---|---:|
| Existing trajectories replayed | 1024/1024 PASS |
| Historical PASS and CF_JOIN rows reproduced exactly | 2048/2048 |
| Newly recorded byte-level entry/return pairs | 4096 |
| Recorded byte write events | 2048 |
| Last-write/retention, paired-word footprint and zero-or-retain checks | 3072/3072 PASS |
| New unique trajectories | 0 |

Each AI/AJ/F/G image contributed 256 cases; for each of the four bytes there were 128 written and 128 untouched cases per image. A write of an unchanged value is distinguished from no write. Existing original matrix outcomes and counts unchanged: 384 CALC, 128 EARLY_ZERO, 512 EARLY_RETAIN; 474408 prefix plus 475028 CrankFuel-section retired instructions, counted as replay only. Observation establishes actual write accounting and selected word zero/retention behavior, not independent event arithmetic or natural path admission. Event semantic qualification, EEPROM composition, Reset to First Main, B03/B04/S01 remain OPEN; physical DEFERRED.

Generated local evidence package B04_METADATA_OBSERVATION_20261213.zip, 246894 bytes, SHA-256 1483ae9942b177678199971f68fcb5eaf15dae0eac1888f823d62074391ed472, CRC clean. Member SHA-256: audit.py 85f59d65fa7672c80837a66dbe632805ab689d87508f613aef26a1ce4fc4d2cc; audit.log 40dad28899317a0ea0c3f067b5904abe5cf59349889082e2c24d5787b5a70d87; metadata_rows.json 978e3927372de49f8c26f023b2f45fef6986690484fded50a8d3315f9a927573; summary.json b0a9c0ad40cab8ce76d7345d0ded1932ea9352c99c47037cca36c43064041c8d. Local package supplied to owner; raw package publication not claimed by this documentary commit. No ROM/EEPROM binaries published. Group 01 owns central registration; no other group files modified.

## 2026-12-13 — cross-variant metadata observation reconciliation

Evidence ID B04-METADATA-CROSS-VARIANT-20261213. Baseline e9854a10dcedf1bb50c70e8fd413b0a2c6425f8e. Independently executed a read-only Python 3.13.5 verifier on B04_METADATA_OBSERVATION_20261213.zip, SHA-256 1483ae9942b177678199971f68fcb5eaf15dae0eac1888f823d62074391ed472. ZIP CRC 5/5, SHA-256 manifest 4/4. All 1024 unique variant/key records grouped into 256 complete four-ROM fixture keys. No archived code or CPU execution.

| Paired comparison across AI/AJ/F/G | Matching fixture keys |
|---|---:|
| Outcome category | 256/256 |
| Four entry bytes | 256/256 |
| Four return bytes | 256/256 |
| Complete ordered recorded writes | 256/256 |

All four byte positions agree individually at both recorded stages for all 256 keys. Each variant retains 96 CALC / 32 EARLY_ZERO / 128 EARLY_RETAIN; 2048 recorded write events in total. These are comparisons of the previous observations, not new trajectories. G differences in earlier retired-instruction and lookup-count tuples are not contradictions of matching metadata observations. Independent arithmetic is not closed: the observation schema records variant, key, kind, before, after and writes, but does not explicitly retain the six original reference words and two per-event numeric reference inputs. Do not infer arithmetic correctness from cross-variant agreement. Status PASS_PAIRED_OBSERVATIONS_ONLY; event arithmetic OPEN. No new native runs or unique trajectory credit.

Local reproducibility package B04_METADATA_CROSS_VARIANT_20261213.zip, SHA-256 8ffa764f1e914552df4f5972324ea2c4c3e288762564c95b8355ac79fbd79359. Members verify.py (ce20eab1b73d58f9e2360a10d37117377b9ba3098d4ab779cdcda9fc230a4d18), result.json (2a6fc84042eb9f530a349cbba371fcb467223bda641c5e60c75fb65ec005f9d0), and SHA256SUMS.txt. The local ZIP is not claimed published here. No firmware, shared model, main, CI, or central register changes. B03/B04/S01 OPEN, physical DEFERRED.

## 2026-12-13 — independent metadata accounting and negative controls

Evidence ID B04-METADATA-ACCOUNTING-20261213; baseline 0600a8b34df84b84f5417c8bb35c03a0cbe9a367. Local Python 3.13.5 read-only verification of the pinned observation archive, CRC 5/5 and member SHA-256 4/4. No archived code executed. All 1024 rows passed byte-domain, key uniqueness and last-write reconstruction checks. Across 4096 byte observations: 1536 changed values, 512 writes of an unchanged value, 2048 untouched values. The five deliberately corrupted in-memory controls (missing row, duplicate key, invalid byte, out-of-scope write, inconsistent final value) were rejected 5/5. These controls are verifier tests, not stock ECU tests.

There are 512 recorded event-field writes requiring independent arithmetic comparison. Required explicit numeric reference inputs are absent from this archive; no prediction or arithmetic closure is claimed. Status: PASS_ACCOUNTING_ONLY; arithmetic OPEN. No additional CPU runs, unique trajectories, or physical evidence. Prior matrix counts unchanged.

Local reproducibility package B04_METADATA_ACCOUNTING_20261213.zip, 2562 bytes, SHA-256 402921593177592073010df4ee1c1f6bf9bf689089779f47cf2777707cac0fa3; member verify.py SHA-256 fa208a57d2ada9b6fd0d0b610a88c972e1e46715b81a3683aa831aa48f5fc40b; result.json SHA-256 b083a574b93ea65117419ef6ef9233491aff34a8ac9f07d13d63b7876c3b4a54. Raw ZIP publication not claimed. Group 04 documentation only; B03/B04/S01 OPEN; physical DEFERRED. No firmware, shared model, main, CI or central register changes.

## 2026-12-13 — machine-readable results publication

The three existing local archives were independently reopened and verified: 11/11 ZIP members CRC and 8/8 declared member SHA-256 digests. Exact original machine-readable result members are now published: [observation summary](metadata_observation_summary.json), [cross-variant result](metadata_cross_variant_result.json), [accounting result](metadata_accounting_result.json). Their Git blob identities match locally calculated originals (3/3), and connector readback matches. These are exact result members, not reconstructed test outcomes. The raw observation log, row-level JSON, verifier sources and original ZIP containers remain separately archived locally; full raw publication is OPEN. Zero new native executions and zero new unique trajectories. Event arithmetic remains OPEN; no new prediction or full lifecycle claim. Only group 04 evidence files updated.

## 2026-12-13 — original metadata archive publication closed

Evidence ID B04-METADATA-PUBLICATION-20261213. Owner WSL receipt B04_METADATA_PUBLICATION_20261213_035804_671446.zip (publication.json and publication.log, ZIP CRC clean) reports PUBLICATION_COMPLETE, exit 0, base 23a700005bf420fa7bb6e54a6ad1c6f03301f528, remote commit 0e268be945ddcfd666757ac5ffc0154ba57cd09a. All three exact original ZIPs were locally validated and remotely read back byte-for-byte by the publisher (3/3). All Git network operations succeeded on their first attempt. GitHub connector independently confirmed the publication commit and its three changed paths on the owner branch:

- [Observation ZIP](B04_METADATA_OBSERVATION_20261213.zip), 246894 bytes, SHA-256 1483ae9942b177678199971f68fcb5eaf15dae0eac1888f823d62074391ed472.
- [Cross-variant ZIP](B04_METADATA_CROSS_VARIANT_20261213.zip), 2535 bytes, SHA-256 8ffa764f1e914552df4f5972324ea2c4c3e288762564c95b8355ac79fbd79359.
- [Accounting ZIP](B04_METADATA_ACCOUNTING_20261213.zip), 2562 bytes, SHA-256 402921593177592073010df4ee1c1f6bf9bf689089779f47cf2777707cac0fa3.

Archive publication CLOSED; supersedes prior local-only publication status. Remote byte equality is attested by the WSL publisher receipt, not a second independent connector byte download. Zero new native executions, zero new unique trajectories. Independent event arithmetic and B03/B04 lifecycle qualification remain OPEN; physical DEFERRED. Only group 04 evidence documentation changed; central registry, firmware, common model and main untouched.

## 2026-12-13 — independent numerical comparison on observed trajectories

Evidence ID B04-EVENT-ARITHMETIC-20261213. Baseline 181b7aac9372a66c833531e4ef23e95c8e0aef61. Actual local Python 3.13.5 offline execution on the four admitted original ROMs and historical joined-runner archive (14/14 manifest hashes). Passive instruction-boundary observer captures the original six numerical input words and per-case inputs, intermediate values, and observed event store. An independent integer expression compares the intermediate numerical results and the final stored value where a store actually occurs. Original runner, ROM, fixtures and CPU core unchanged. Initial observer assertion incorrectly required a store on every arithmetic execution; corrected the observer to distinguish arithmetic execution from observed store. Completed two full replays, second exporting explicit inputs; reported counts refer to one matrix, not accumulated replays.

| Comparison | Result |
|---|---:|
| Original trajectory replay | 1024/1024 PASS |
| Historical PASS and CF_JOIN rows exactly reproduced | 2048/2048 |
| Intermediate numerical comparisons | 5120/5120 |
| Observed event-store comparisons | 512/512 |
| Total numerical comparisons | 5632/5632 |
| Observed event stores agreeing with prior passive metadata records | 512/512 |
| New unique trajectories | 0 |

Each AI/AJ/F/G has 256 arithmetic cases, 128 event stores, and four distinct numeric input tuples. Across all images there are only eight distinct tuples; all observed divisions use the four-cylinder numerical mode. Thus PASS_OBSERVED_FOUR_CYLINDER_ARITHMETIC closes comparison of the previously identified 512 recorded event stores, not general event semantics, unobserved numerical cases, stock reachability or full lifecycle. No extrapolation from repeated fixtures. Existing native coverage totals unchanged. No hardware or EEPROM run. B03/B04/S01 remain OPEN; physical DEFERRED.

[Machine-readable summary](event_arithmetic_summary.json). Local full archive B04_EVENT_ARITHMETIC_20261213.zip, 251458 bytes, SHA-256 9eb54303dc4d161b5a280956e29a525b4d6b9213329e5bc437452cd4d2ea6747, ZIP CRC clean. Member hashes: check_event.py ce543fa4d003793dbcc412432e7eba2521e26f19299d8a74c8f1f0357b273ede; event_check.log 1c2ebfde4ee9f1d096de06dab59d18552187c7ee3c88ecbd5a6a244407a264cf; event_rows.json 15c4f43318104dbda8c6cd2520ac976f1e5916b37cccc609bb165dc6eed5633b; summary.json 9de377773b5b0ea48fbf86739ea517cae29872dca620defccb00b4b712d42909. Full archive publication not claimed here. Only group 04 evidence files updated; no central registry, main, CI, shared model or firmware modifications.

## 2026-12-13 — arithmetic coverage denominator clarification

Evidence ID B04-EVENT-ARITHMETIC-COVERAGE-AUDIT-20261213. Read-only local Python audit of the existing exact archive (251458 bytes, SHA-256 9eb54303dc4d161b5a280956e29a525b4d6b9213329e5bc437452cd4d2ea6747; CRC 5/5, manifest 4/4). No archived code executed. The 1024 rows have 1024 distinct variant/fixture keys, but only eight distinct serialized input tuples and eight input-digest values. Of 512 rows with a recorded event store, only four distinct input digests occur (multiplicities 64, 64, 192, 192); each variant contributes 128 store observations on two distinct input digests. All 1024 recorded observed/predicted pairs agree. Recorded check counts are five for 512 rows and six for 512 rows, totaling 5632. These counts are repeated comparisons, not 5632 independent numeric inputs. The original PASS remains valid for the observed sample only. This audit does not independently recompute predictions, establish general numerical coverage, or add native trajectories. Full semantic and lifecycle qualification remains OPEN. No changes outside group 04 evidence documentation.

## 2026-12-13 — numerical reference domain and missing conditional dimension

Evidence ID B04-EVENT-NUMERIC-REFERENCE-AUDIT-20261213. Baseline 028c0bf95015435dfe10f8d3d95ad6c26599d885. Actual Python 3.13.5 read-only independent recomputation from serialized inputs of the pinned arithmetic archive (CRC 5/5, manifest 4/4, SHA-256 unchanged). All 1024 records, 5632 component comparisons, and 512 recorded store comparisons matched. Unlike the previous coverage-denominator audit, this verifier calculates the numerical result anew rather than only comparing existing prediction arrays.

New mathematical-domain checks: all 65536 signed-16-bit representations checked for signed conversion, clamping and quotient/remainder reconstruction; 93696 synthetic correction-term cases spanning both Boolean values, all byte values and the quotient range. All assertions pass. The older three-argument numerical reference omits a Boolean dimension present in the later observation verifier. Comparing the older expression with the conditional expression produces 549 synthetic disagreements but zero disagreements on the archived sample. The sample does not distinguish those expressions. This is a reference-model limitation, not evidence of a stock firmware defect. Historical reference preserved unchanged; do not treat it as a general reference outside its documented scope. Synthetic arithmetic checks are not native CPU coverage.

[Machine-readable result](event_numeric_reference_audit.json). Local reproducibility archive B04_EVENT_NUMERIC_REFERENCE_AUDIT_20261213.zip, 3176 bytes, SHA-256 a850d3d26bc67f6e6f16a708f762badfe15820331cc402a5313d455e9e554557; verify.py SHA-256 81a7308b7dd3c8de5ba9a7a33bba4ddb06743e2d1d26dc5d3df13479fcc6bf62; result.json SHA-256 1d1253a9e4859fff647971b69a50180e17fdc370eaca5a994dad54bb92e55959. Status PASS_NUMERIC_REFERENCE_DOMAIN_ONLY. New native executions 0; new unique trajectories 0. Observed-sample qualification retained; wider native semantics and B03/B04 lifecycle OPEN, physical DEFERRED. Raw ZIP not yet published. No firmware, common model, CI, main or other group changes.

## 2026-12-13 — numerical evidence archive publication closed

Evidence ID B04-EVENT-PUBLICATION-20261213. Owner WSL receipt B04_EVENT_PUBLICATION_V2_20261213_042236_021248.zip opened directly; both receipt members passed ZIP CRC. Receipt reports PUBLICATION_COMPLETE, exit 0, base 29537b52d59cc7b06bcc41255daa80cb3655bb7d, remote commit d4e57f6359a0154c2b07c3e89bb9456a28ef7343. Both original input archives found inside the downloaded bundle; local identity checks 2/2, CRC 8/8, member SHA-256 6/6, remote byte comparison 2/2. Clone, push and fetch succeeded on their first attempts. Connector independently confirmed the commit's two changed paths and retrieved both files with these Git blob identifiers:

- [Arithmetic ZIP](B04_EVENT_ARITHMETIC_20261213.zip), e8f959920a84fabb8e21887685fd3bef126a89f9.
- [Numerical reference audit ZIP](B04_EVENT_NUMERIC_REFERENCE_AUDIT_20261213.zip), 8ff3df67140873fa853f553e6e9c2450e13b7981.

Remote byte equality is attested by the WSL receipt. Archive publication CLOSED; this supersedes the earlier local-only status for these two archives and the group04 input-readiness publication note. No new native executions or trajectories; observed-sample arithmetic PASS, expanded native qualification and full lifecycle OPEN, physical DEFERRED. Only Group 04 documentation changed.

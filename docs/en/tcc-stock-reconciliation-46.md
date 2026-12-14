# TCC-46 / MAIN-74 — ratio observation coverage and settling boundary

2026-12-15. **ARCHIVE OBSERVABILITY REVIEW PASS; increasing ratio settling PASS; decreasing ratio remains OPEN.** Group07 only. Inspection base 2a6b4e702ae49a5294f8dbaa5f0e5429427a83db. TCC45 exact-image coefficient provenance retained; no ECU execution.

## Integrated composition archive
Direct connector read at DDex89/ECU-Test-Bench e124a7d7d9099e1eff51b5ac32e97916f863b372, validation/coordination_2026-12-12/tcc_main_composition01/07_TCC_MAIN_COMPOSITION_01_20261212_062451_633077.zip. Returned Git blob 5c591a41ce271a4b3fb7f9c759012061205fefdf, 68501 decoded bytes. All five members independently decompressed in the JavaScript tool runtime; independently calculated CRC32 matches ZIP metadata 5/5. No archived code executed. Prior REVIEW.md blob 640dd5329d6e3da326b249bb43e82bf833d56451 records archive SHA-256 c9a8af79238b88d3a76e610a51a99fcc514ad33521603a28afc3e906e2229a4f and trace SHA-256 3b3efbdca03ea07e7c1cbbe4905488d3caa3156f1192f9a2257973fc9c40cdb0; these two SHA-256 values were not independently recomputed in this cycle.

Direct inspection of the actual decompressed CSV header confirms ratio is present, but filtered_ratio, filtered_tps, ratio_peak and saved_tps are absent. Owner summary records 377 monitor entry/return pairs and 753 control pairs, consistent with the earlier review. The selected composition runner (blob 28eb80d7b71f852d3c296a94da3d60040d764e38) and ordinary observation support (de790eccdbe5f472991e1d3540c50c1940f8d662) distinguish the ratio byte from the separate filtered word. Thus the integrated archive cannot demonstrate the word-level downward filter recurrence even though it supports its original logical-composition scope. Do not substitute ratio for filtered_ratio, interpolate unrecorded values, or mark downward PASS.

The earlier TCC-MAIN-OBS-01 report (1398d4857c54ca582aa9a3cb4fa52201af9518a7) documents 243 monitor pairs and 486 historical arithmetic comparisons but does not establish direction coverage. Its original archive 07_TCC_MAIN_OBS_01_20261212_015202_357348.zip (reported SHA-256 9dfb509b18dd9157aa3231b9084166e9602318c21ddfc52afedec03867bb1954) is not among mounted group07 files or the inspected Bench main tree matching that archive name. Original strict phase-continuity assertion failed; that overall status is unchanged. No global absence claim. TCC-VSS-01 review describes capture/control entries, not paired monitor word observations.

## Independently derived ratio settling evidence
Read mounted TCC38 and TCC41 original ZIPs with Python zipfile/csv. CRC PASS both, manifest 18/18 SHA-256 verified; archive SHA-256 d419e1e8af996c68dcbc1f374b61cfb7ce583c887a1433f844137544ea223a36 and 81f758b5e3991466a17913118be0dcff7a2b3c069027b8e61fa26d9ee6bd495c respectively. Corresponding trace SHA-256 d617a7ceb997d805ae1a11fc8ec0d69e3fdc2d9893cc9d16cf6600099286e670 and fdb6432941d9694864d4735991c6b4e0052aed7d56e08b095eac84c916073c4a. Owner source c1c27611af370f5a1e6a0342215c2caac6e066d6, fixture blob 095e72114092887429cb8c0abbbee068cd15514f; WSL2 Python3.14.4, ROM 05269854 digest aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38 per owner evidence and independent TCC45 binary readback. No fresh ROM/dependency rehash in this cycle.

All 566 paired monitor inputs have ratio byte 255. Both traces begin with filtered ratio word zero and increase monotonically toward target word 65280. All 314/314 and 252/252 ratio recurrence comparisons and same counts of TPS comparisons reproduce TCC44; no new arithmetic credit for these. Newly calculated settling checkpoints use time from the first MONITOR_IN to the relevant MONITOR_OUT, at model frequency 16777216 Hz.

| Profile | First within 256 word units | Exact target first reached | Subsequent unchanged monitor returns |
|---|---|---|---:|
|TCC38|call54, word65031, 1266.656041 ms|call91, word65280, 2152.003765 ms|223|
|TCC41|call54, word65031, 1255.421281 ms|call91, word65280, 2140.653253 ms|161|

Identical sampled call counts; different model elapsed times. Exactly 182 increasing and 384 equal observations, zero decreasing. These are two repeated rising episodes at one input code, not evidence of changing physical ratio, full-domain settling or a universal time bound.

Clarification to TCC45 source attribution: the first source blend is the relative TPS word, the second the ratio word, as indicated by the support runner's distinct word labels and the pinned TccMonitor source. Both binary coefficients remain 25, so the ordering ambiguity in the prior report has no numerical effect.

## Disposition
No new native execution; two newly derived settling checkpoint pairs and hold counts, reused 1132 arithmetic comparisons. Zero additive global independent coverage. Downward ratio qualification requires a genuine paired observation of decreasing filter state in an ordinary model episode; no forced states or modified firmware. No justified repeat of the existing rising profiles. Continue independent evidence work while this remains open. TPS learning/retention and FCC V9 remain subject to prior dependencies. Physical DEFERRED. No edits to firmware, calibration, XDF, emulator, CI, hardware, group03 or central registry.

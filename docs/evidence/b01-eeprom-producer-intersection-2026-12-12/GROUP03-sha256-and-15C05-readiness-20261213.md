# Group 03 — remaining archive SHA-256 verification and 15C05 readiness

Date: 2026-12-13. Read pins: owner 7e5f69e596c41f86f7843d46b87c6e8b71d9c0fe, main a12746d82580438387eb2fbb419f24ff79db10bb (+19/-0 before this report), Bench main a4c99e614dd7d69fbaa5a2050acb9d56919884c7. Central ledger unchanged since prior reconciliation.

## Archive identity delta

Freshly retrieved the earlier fifteen cataloged container payloads from GitHub at the owner pin and recomputed SHA-256. The checker passed standard empty-string and abc test vectors before reviewing the archives. Each returned Git blob, decoded length and recomputed SHA-256 agrees with the catalog (GROUP03-originals-integration-20261213.json, blob 4a6a663d590f7e6c1916e516a5e91aa5a5fc7af1).

| ID | Bytes | Recomputed SHA-256 | Verdict |
|---|---:|---|---|
|15C03-original-blocked|6503|2ff9e83654a2cb88fda7c473ec9ea9b0926a12693fbbd06f475a5aed434d9a8e|PASS|
|15C03-recovery|41982|1b62f4862227afd819b28c406331da3008df01942be10b4627e50465b7a53932|PASS|
|15D01|23265|5010e69990efad92dcb4f0bab63a126c02fda4d56b1f7e5196333bf283160316|PASS|
|15D02A-original-failed|28790|6c2ea775efc05014f48b557dc8f7c7da1f6ab73351d3cb607474ec94cfc36c82|PASS|
|15D02A-R1|33455|86caa63dc0ef7c2c9125f612a1eb36face3ea87076d76a14d2e190a81a3aab53|PASS|
|15D02B-original-blocked|12768|72bcbcec60b2bf61549ca9c6019a033b22d056773d2d9ed7d316cf9df4a6c43a|PASS|
|15D02B-recovery|49574|ae2eacc1f66ef8659d3aa847dab2c94671dc31c192828fbee5eee8ab7c474cba|PASS|
|15D02C|47538|85020f0d411884d3e4d5ba7364947eead1c4766e415394f09788ee4de57bf269|PASS|
|B01-recovery-v2|275882|e5c32d8a0a2c9966e75a6976298a87a7b57bb9b54a167535e912162ae18be2c7|PASS|
|14C-14F-historical-partial|149320|1ddd7145fd1d73ba98043d767e8e902aa6270d7deea9bd973bc77e31b4b2157e|PASS|
|14C-14F-final|246633|435348443abdcef01564c98a354eb0fa9c3a3fa3273a2a4a200b4b7e251ef31f|PASS|
|B02-history|114197|a50aade13831972d371627ef8b5246f00c819a82055f2970612739ce82a8ab98|PASS|
|15C01|15953|f3c3fc8e35533bf91f0c824f7357aa9b70966251510a8f8cf01e57a753f02556|PASS|
|15C02|21595|9f18d7fb18036b5f207dfbcf43282bc17079fe04b29b438311f7d5318e2f2c62|PASS|
|15D02D|89833|e423c3addf1c3ca482d0a574efa0a68394542c79afa7224532febd153c696687|PASS|

Combined with previous independent SHA-256 readback of twelve new originals at 9bf4a3c9162c9ce41330c547785d32e79d8d4b3d and their unchanged blob/size at owner HEAD, all 27 cataloged outer containers are now covered by independent remote digest verification (across the two cycles). This is container identity, not a new review of every nested member or execution validity. No new test credit.

15D02C: exact outer wrapper verified. Separate native ZIP expected SHA-256 0341a9e355abdc7c0f090eca489c1d7a9471e2d1f792543c601227dd6ba43287 remains missing. Searched conversation/library by archive title and digest (no indexed result); inspected 22 unique locally mounted ZIP payloads, including nested archives up to depth 3, without executing anything. No digest match; one known damaged original COMBINED container could not be opened, its repaired counterpart was inspected. Search is limited to accessible attachments, not owner's whole filesystem. 15C01 historical runner identity remains unproven, not an archive hash defect.

## 15C05 readiness finding

Inspected the historical Stock input fixture tools/crank_cam_fixture.py at 804af3afbc053940aba680dd3c234df2c558ce55 (blob d7a0543a9dc427ccf768d5a93d2e177f3edce901). Its documented scope is crank/cam edge patterns, optional MainLoop, modeled GPT/ADC and always-complete QSPI. No VSS-specific documented input control found in this file. This does not establish absence of a separate suitable fixture in the repository. Re-read prior 15D02C intake and natural evidence inventory: directed persistence outcomes and historical warm controls are not evidence of naturally competing transactions. Repository search located a VSS-to-restart audit for the separate B02 05269854 image, not a qualifying four-ROM B01 natural completion history. No automatic transfer of B02 evidence to B01.

Readiness: existing selected B01 foreground controls are reusable as controls, but ordinary-input and competing-request observation capability for the exact B01 natural scenario remains unqualified. 15C05 NATURAL_OPEN / FIXTURE_QUALIFICATION_PENDING; no new native execution or runner. Do not equate missing event evidence with firmware failure. Existing owner-directed 15C04 remains narrowly closed.

Ledger remains 417 historical (148+269), registered directed B01 15238 and series 15 156; 8 consistency suffixes pending Group 01 acceptance. No new coverage, no main or shared registry edits, no firmware/core/calibration changes.
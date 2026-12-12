# B02 original archive intake — 2026-12-12

Group 03, CPU16 stock P05269854. Inspection base 35837c85ba4ac53a92dad7a71772edfdd5b27ca6 (main and group HEAD equal at preflight). Historical run pin 804af3afbc053940aba680dd3c234df2c558ce55; ROM SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38; 131072 bytes, WSL2 Python 3.14.4 as reported. Owner-supplied B02.rar, 114197 bytes, SHA-256 a50aade13831972d371627ef8b5246f00c819a82055f2970612739ce82a8ab98. Direct archive intake: 14/14 RAR member CRC, 14/14 nested ZIP CRC, 41 inner members read and hashed, 27 declared log/runner hashes match, 13 Python AST checks, 178 exact structured JSON/log matches, 75 case/status text comparisons (74 PASS + 1 FAIL), 18 additional textual PASS, 13 summaries match. No fresh ROM or full checkout rehash.

| Task | Original archive | SHA-256 | Historical status / series credit |
|---|---|---|---|
| TRIM-WARM preparation | B02_TRIM_WARM_RUN_PACKAGE.zip | c274ee9531720bc143a3b14c6fe72beb5ea1714fcbcfb1b5eb892e64fa9a9087 | preparation / 0 |
| B02-WRITER-COMPETE-BATCH-06 | B02_WRITER_COMPETE_NATIVE_20261209_214416_858481.zip | 75b84021f0d4dce5da2882b777091c761e3c540942853d37b55306cc3095dbb2 | 48/48 / 48 |
| B02-WRITER-KEYOFF-BATCH-07A | B02_WRITER_KEYOFF_07A_NATIVE_20261209_221423_120624.zip | 3e821d06698142a81e5bc2409cad013c3691fb8a15da87591c83edf388d20e0a | 48/48 / 48 |
| B02-ARBITRATION-BATCH-04 | B02_ARBITRATION_BATCH_NATIVE_20261209_211541_534494.zip | 52d125c0a50969ccc406888edfa44b0b3a0a711830cb8bb977f7dcf335c3a060 | RUN_FAILED 38/39 / 38 |
| B02-ARBITRATION-TRACE-04A | B02_ARBITRATION_TRACE_NATIVE_20261209_212135_826171.zip | 97f3ecf771383e521105abf4980510271eeebd12cc248f09b3c05c4bae10fbc5 | diagnostic repeat 1/1 / 0 |
| B02-ASD-LIFECYCLE-09 | B02_ASD_LIFECYCLE_NATIVE_20261210_063116_409939.zip | ccda423498bff653443af2da2a7e7bc6d072662af99e5bcbbff583a4ddb5dd64 | 15/15 / 15 |
| B02-CAM-CLEAR-WARM-08 | B02_CAM_CLEAR_WARM_NATIVE_20261209_223750_991620.zip | 2b311b2955ea2fda5881786e844c63f5a1c4472b6935b0f501a46757cfc50ae7 | 25/25 / 25 |
| B02-LIFECYCLE-BATCH-03 | B02_LIFECYCLE_BATCH_NATIVE_20261209_205811_241647.zip | 90b0164d5d59f7d06aba6babdaf9e1a130078d2452c5f931e545b53e46ffdbac | 35/35 / 35 |
| B02-OUTPUT-COUNTER-01 | B02_OUTPUT_COUNTER_NATIVE_20261209_194732_575200.zip | 1866dfa8ea069eea2a49f1e676f4de835aaf428b94e1df9882cf8bf9f31450ef | 7/7 / 7 |
| B02-OUTPUT-EEEE-01 | B02_OUTPUT_EEEE_NATIVE_20261209_201944_243521.zip | c4cbde5d087a59152a228916eec282384ea0af300d026569a64e77ee5545dae2 | 3/3 / 3 |
| B02-OUTPUT-EEEE-WARM-02 | B02_OUTPUT_EEEE_WARM_NATIVE_20261209_203926_297283.zip | fb530ea57dc52e51508e30ece3c839bb4f9a3c3d507a0e1223a5542a8055f8cc | 4/4 / 4 |
| B02-TRIM-PHASE-BATCH-05 | B02_TRIM_PHASE_NATIVE_20261209_212907_682375.zip | 0e1c6d201737e99fc1ae6e27933851276ce4e599e777c46e71e0f7fcf8e381e2 | 42/42 / 42 |
| B02-TRIM-WARM-02 initial | B02_TRIM_WARM_NATIVE_20261209_193523_950969.zip | 2533dae37bf403dd082c2a2d8a92ef7b781a0ff5c3af2eb9705c0479023e8395 | BLOCKED / 0 |
| B02-TRIM-WARM-02 final | B02_TRIM_WARM_NATIVE_20261209_193801_400101.zip | 3f9bce90a89baf0fdc60a22d437043d284f87f840561f96336d1e831a7367028 | 4/4 / 4 |

270 recorded PASS, 269 historical series credit; do not add to existing 269 or claim cross-series/global deduplication. B01 historical 148, total 417 unchanged. Original 04 failure is a targeted_repeat observer unpacking ValueError, not a qualified ROM failure; preserve original status. 04A excluded from additive counts.

## ASD-09 transaction attribution (new documentary audit)
Reopened the original ASD archive and parsed all 558 trace records and 15 result cases. For each case the verification counter increases one at a time, the corresponding program ordinal is unique, and the number of increases equals the recorded verification returns. All 51 program ordinals partition into 36 with a recorded return and 15 without. In all 15 cases the second program has no recorded return; 12 ordinary cases have the intermediate marker program, three discarded-write controls have the first retry of the ASD-associated stored byte. This identifies the missing ordinal from existing observations, not the full cause or physical persistence. No emulator rerun; no hardware/firmware changes. New execution credit 0.

## Handoff to group 01
Register original archive provenance and scoped historical results; exact B02 IDs absent in central JSON at earlier preflight, reconcile equivalent prior records before any global additive count. B01 freeze-frame final intake already published; owner archive checked directly in group 03, 14C reused, 8534 directed 14D-F PASS, additive independent credit zero. Retain B01/B02/S01 OPEN: natural admission coverage, independent model/peripheral integration, physical power interruption, remaining ROM profiles. Primary B01 historical archives 09B, 10A, 11B/C, 12A/B/C remain candidates for independent recovery; do not repeat successful model execution solely for registration. This report is documentation only; original archives remain with owner, per-member manifest delivered separately. Common registry/worklist owned by group 01.

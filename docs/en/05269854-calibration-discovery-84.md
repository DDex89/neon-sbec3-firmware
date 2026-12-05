# CAL-DISCOVERY-84 — published scalar identity crosswalk

2026-12-05. Before work, read current Stock CAL status/index and Bench register/worklist. MAIN73 ordinary learned-IAC consumer review, CPU16-Q03 and HC11 parallel scopes are separately owned. CAL82/83 geometry, snapshot and filesystem regressions not repeated.

Generated a machine-readable [scalar crosswalk](05269854-calibration-discovery-84-scalar-crosswalk.json) from four exact published input blobs: CAL23 scalar metadata, curated admission manifest, published research XDF and saved identity ledger. Actual JavaScript lexical extraction of the known pinned XML (not general XML parser or native TunerPro validation), JSON joins, 15/15 explicit consistency assertions PASS. Crosswalk published at a222ff81a1f08e7d530976cd1aebf598fa7227af, blob 4816be7c4517009efd168fa7f76e3448b2babf1c; readback JSON exactly equals generated data.

| Disposition | Metadata rows |
|---|---:|
| Represented numeric | 49 |
| Represented flag-storage | 6 |
| Source-qualified review-only | 89 |
| Physical-open | 50 |
| Total | 194 |

All 76 numeric/flag definitions (49+27) match active ledger keys and IDs, no additional active scalar ledger entries. All 49 constants match admitted address, width, nominal display unit/formula and unsigned type: 30 temperature, 18 rpm32, one rpmw. All 27 flags match existing admission address/mask and byte width. Six represented flag-storage rows refer to 18 definitions; nine additional already-existing flag definitions occupy five addresses outside CAL23, kept separately. No mixed numeric and flag storage. All 139 unrepresented rows have empty definition lists. Four preserved-existing numeric display titles differ from source names; retain both strings with deferred naming review, not a semantic equivalence or rename decision. No new editable admission.

The crosswalk is new per-row navigation evidence linking CAL23 to the published CAL81 stable IDs; earlier inventory counts and arithmetic are not new coverage. No new ROM read, native execution, physical measurements, XDF generation or TunerPro test. Physical-open 50, adaptation lifecycle OPEN, Lookup2D BLOCKED_PROVENANCE, Windows/TunerPro DEFERRED_POST_S01; B03/B04/S01 OPEN. No ASM, FLASH, core, calibration, published XDF/ledger, generator, CI or hardware changes.

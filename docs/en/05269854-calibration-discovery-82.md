# CAL-DISCOVERY-82 — actual artifact publication and explicit full geometry

2026-12-05. Owner requested publication of recovered files and resolution of the geometry discrepancy. Current Stock status/index and Bench register/worklist checked. CAL81 working outputs did not persist in the current local runtime; the owner archive and original image did. Recreated the current helper from the archived CAL72 helper plus published CAL79 change; Git blob 8e70a77277925d9dd11498965f14f19edfebd841 matches current source. Original image SHA-256 and curated seed SHA-256 match CAL81 pins. Local Python 3.13.5 regenerated the identity-managed and legacy XDF (both exit 0); all three SHA-256 values match CAL36/43 exactly. Existing Git blob objects were independently accessible through the connector. Published them at new research-only paths, not canonical XDF paths, and read back each exact blob:

| File under docs/research/cal81 | Commit | Blob |
|---|---|---|
| 05269854-research.xdf | 3c0477340a8bf931cb226b2c172df64bc25aa2f5 | 2383b08a2133b94d3ccbec5c07c771b1a85a80de |
| 05269854-identity-ledger.json | 81b2d270f8079fca24c7a7109ded51f336132003 | 344eda5437616f104f910b1aa04af969450ec015 |
| 05269854-legacy.xdf | cb0b8fcfe7b97f814ae0391defdf29243dd5c421 | 018d75fd1a891bd22151de9999c58668f1a2a02f |

[Artifact README and SHA-256 manifest](../research/cal81/README.md) published at 8464cf0461fc0c13e782191f8c82e15905a073a2.

## Strict geometry scope

Added a separate read-only full research geometry checker; original CAL24 ordinary-table checker is untouched. The new checker calls that existing comparison and requires 347/347 matches, no missing or geometry errors, and exactly the independently verified, separately inventoried condition-list class. It validates the class record, unique node, axes, count, contiguous storage geometry, raw equations and display label indexes. Unknown extras, missing or duplicated class and ordinary tables are not waived. Scope is geometry, not condition semantics or editable release approval.

Actual local full checker exit 0, 347/347 ordinary tables and 1/1 condition-list; original checker exit 1, one extra, zero ordinary errors. Envelope exit 0, 424 items, 90 categories, 656 references. Native regression 15/15 PASS (one positive, 14 in-memory negative controls; missing/duplicate class, unknown node, changed title, storage, display indexes, formula, missing ordinary table). Both scripts py_compile PASS. No ROM execution.

- New checker tools/research_xdf_full_geometry_05269854.py, commit a3a4e14f24aeecf30e466307e1a077239b2164e1, blob 7bfeefecf77dcc12dc2e3562ed134c5c4a6d9dd4.
- Test tools/test_research_xdf_full_geometry_05269854.py, commit 593092743711264f2ae5850f6609adf959c4d6d7, blob 8a4588a8162f287e04a6a7faa6c101432d82137a.
Both published blobs match local tested files. See README for read-only commands.

Disposition: recovered XDF artifact publication COMPLETE; full research table geometry PASS; historical ordinary-only gate FAIL by scope remains visible. No production firmware, ASM, FLASH, core, calibration values, canonical/curated XDF, original checker, generator, or CI configuration changed. Research artifacts are not approved for operational use. Windows/TunerPro DEFERRED_POST_S01. Physical units, adaptation lifecycle, Lookup2D historical provenance and S01 remain open.

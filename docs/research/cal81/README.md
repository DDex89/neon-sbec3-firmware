# 05269854 — recovered research XDF evidence

Research-only evidence snapshot, published 2026-12-05 in CAL82. No stock calibration or canonical XDF is replaced. Not a release or authorization to write vehicle firmware.

| File | SHA-256 | Git blob |
|---|---|---|
| [05269854-research.xdf](05269854-research.xdf) | `1c8460f6e8ddeb070abdf2224deb4060020660629925e4e948b9ceb3f38f97d8` | `2383b08a2133b94d3ccbec5c07c771b1a85a80de` |
| [05269854-identity-ledger.json](05269854-identity-ledger.json) | `9a51f299a283d871d46a6534e9324b2a2234ddd75794ef8c705fd55b739beb5e` | `344eda5437616f104f910b1aa04af969450ec015` |
| [05269854-legacy.xdf](05269854-legacy.xdf) | `ad4e29470fb3ea59821b4b8630d846c1405b97402608a9c1208caeaba6f6d645` | `018d75fd1a891bd22151de9999c58668f1a2a02f` |

All three hashes match historical CAL36/43. Regenerated locally on Linux and read back from GitHub in CAL82. 424 definitions (348 table nodes, 49 constants, 27 flags); preserve the saved ledger for future research regeneration.

## Read-only checks from repository root

```sh
python tools/research_xdf_envelope_05269854.py docs/research/cal81/05269854-research.xdf
python tools/research_xdf_full_geometry_05269854.py docs/research/cal81/05269854-research.xdf
python tools/test_research_xdf_full_geometry_05269854.py docs/research/cal81/05269854-research.xdf
```

Envelope PASS. Full research table geometry PASS: 347 ordinary tables and exactly one separately inventoried condition-list node. 15/15 regression checks PASS (one positive, 14 in-memory negative controls). Original ordinary-table-only geometry validator intentionally remains FAIL for this complete research XDF. It is unchanged. The full geometry gate validates the separately declared class explicitly and rejects unknown extras; it does not certify physical units, condition semantics, firmware behavior or TunerPro compatibility. Windows/TunerPro DEFERRED_POST_S01. S01 OPEN.

See [CAL81](../../en/05269854-calibration-discovery-81.md) and [CAL82](../../en/05269854-calibration-discovery-82.md).

## Combined pinned-snapshot check (CAL83)

```sh
python tools/verify_cal81_snapshot.py
python tools/test_verify_cal81_snapshot.py
```

Combined verifier PASS; 8/8 CLI regression scenarios PASS in two native Linux runs, including six changed/missing-file controls. Exact historical snapshot only; not a release qualification. See [CAL83](../../en/05269854-calibration-discovery-83.md).

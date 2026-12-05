# CAL-DISCOVERY-81 — actual-file integrated XDF regeneration on current helper

2026-12-05. Preflight Stock consolidated status/index and Bench register/worklist checked; MAIN70 and HC11-101 separately owned. Recovered exact curated and canonical XDF bytes from two newer owner-supplied archives: neon-sbec3-firmware-main(1).zip and neon-sbec3-firmware-aa1984f1721dd60c5e3ed302baf710b3c7124658.zip. Both curated files have 101315 bytes, Git blob 5dcd713b2381518a030f12671e5039688b766122, SHA256 335a0922a360dfa05a284bed586a1c500a794646eee898c90eb74ee515f6f0b8; canonical blob 0ef7d849e58220534e1a12b098b00951192a890a. Exact original local 05269854 ROM SHA256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38. Restored archive tools/annotations in isolated directory and used CAL79 helper blob 8e70a77277925d9dd11498965f14f19edfebd841. No digest substitution. Actual git hash-object comparisons of 18 selected local inputs (helper, wrapper, generator/checkers, analysis/decoder and support tools, integration test, three manifests, canonical and curated XDF) all match current GitHub blobs. CAL21 layout additionally matches da5ea92d533dfed58c02ee6e79b4d79b6bff6023. Not a complete checkout or all-file dependency audit.

## Actual native commands

Python 3.13.5 on Linux. In the isolated archive checkout, ran the previously documented three CAL45 init/reuse/check commands, plus no-ledger --xdf generation. All four exit 0. Both generated ledger-managed XDFs compare byte-identically. Generator intermediate message counts 351 tables, 60 constants, 27 flags; actual final XML inventory is 348 tables, 49 constants, 27 flags (424). Intermediate message is not final inventory.

| Artifact | SHA-256 |
|---|---|
| Legacy research XDF | ad4e29470fb3ea59821b4b8630d846c1405b97402608a9c1208caeaba6f6d645 |
| Both ledger-managed XDFs | 1c8460f6e8ddeb070abdf2224deb4060020660629925e4e948b9ceb3f38f97d8 |
| Allocation ledger | 9a51f299a283d871d46a6534e9324b2a2234ddd75794ef8c705fd55b739beb5e |

All three hashes match historical CAL36/43 pins. Current helper therefore reproduces historical output bytes on this Linux fixture. Actual integration test tools/test_research_xdf_identity_integration.py (cb7a82435e9262fcdf499d687d043faa6f243ff4) exits 0, 17/17 PASS; log SHA256 f508434914be46da5f3c68096b24334fed15b941453357d73e918a88c7560ba9. All non-ID XML unchanged; 37 canonical and 121 curated identities retained. Check exit 0, 424 items, zero errors/warnings.

## Geometry and envelope

Envelope exit 0, 424 items, 90 categories, 656 references, zero errors; log SHA256 5a251c1c4eba691ea802f869ff115fbd336673433b010a8021151e5486170f48. Strict geometry exit 1, 347 matched, none missing, zero errors, one extra CondList2FF1; log SHA256 7de0d5338ff0e19b742013f03b6c42ce9535a5331e67bc3d0d9096567ccca45a. Actual XML and exact CAL21 layout confirm the extra node belongs to the previously identified six-record, 25-byte condition-list class. Eleven local read-only shape assertions pass (unique candidate/node, storage start, width, rows/cols, size, raw equation, contiguous storage and label indices). This corroborates CAL45/75, not a waiver or a new class admission. No changes to validators or generator. Strict full geometry remains FAIL.

## Disposition

Actual-file Linux integration and historical output recovery COMPLETE on current helper and scoped verified inputs. Historical 17 integration checks and class-shape evidence reproduced, not new unique coverage. Recreated scratch files retained locally, not published as releases or editable admission. No physical observations or ECU execution. Native Windows/TunerPro DEFERRED_POST_S01. Lookup2D historical provenance BLOCKED_PROVENANCE, adaptation lifecycle OPEN, B03/B04/S01 OPEN. No production code, ASM, FLASH, calibration, published XDF, CI configuration or hardware changes.

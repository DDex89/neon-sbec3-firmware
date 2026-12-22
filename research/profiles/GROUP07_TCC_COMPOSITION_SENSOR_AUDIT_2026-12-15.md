# GROUP07 — TCC composition sensor boundary and ratio-input audit

2026-12-15. **ARCHIVE IDENTITY PASS; selected sampled boundary consistency PASS; decreasing ratio input observed; decreasing filtered-word recurrence OPEN.** Exact 05269854 only. Inspection Stock 4c69df90ea8633547ed569cc3fdbd00758d8c186; Bench 69578f3d36b4b08b9f47eaecd4dcce9c5fd3b541. Reuse TCC40 (a79e4ee687d7c7cf7886f6cd3c67176942ed6a64) and TCC46 (ec34f8a87d6cda78e2942ec70eb6a8d4c0104b5b); no new target execution.

## Direct primary evidence
Fetched exact original 07_TCC_MAIN_COMPOSITION_01_20261212_062451_633077.zip at Bench inspection pin, validation/coordination_2026-12-12/tcc_main_composition01/. Blob 5c591a41ce271a4b3fb7f9c759012061205fefdf. JS base64 decoding, DEFLATE decompression, CRC32 and independent SHA-256 calculation (standard abc vector passed). Archive 68501 bytes, SHA-256 c9a8af79238b88d3a76e610a51a99fcc514ad33521603a28afc3e906e2229a4f. All five CRCs and all five member SHA-256 values match the earlier coordinator review. No archived executable run.

| Member | SHA-256 |
|---|---|
|summary.json|0be7babf489a8d1a9ac3fbc9c27e32a7af8cd47c51a2041baf10145fc7f7ebb8|
|full.log|654f708b4c3ba74ed5d26a1463042bca4d958be7c0dc835f5688dd99e1ba5e09|
|trace.csv|3b3efbdca03ea07e7c1cbbe4905488d3caa3156f1192f9a2257973fc9c40cdb0|
|run.py|afbd046834d96f0ba12e89624b7a2378f5235aea2db256e98f41c1a43afab7a|
|run_07_tcc_main_observation_01.py|6714997a4edafd6586d2bd9e46989ab678a2ecfcbac060237f5d1c1a43afab7a|

Historical image SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38, source c1c27611af370f5a1e6a0342215c2caac6e066d6 per prior reports. No fresh ROM or dependency rehash. Analysis executes only on archived observations.

## Sampled boundary comparison

Parsed all 2625 records, 52 fields per row: 753 control entry/return pairs, 377 monitor entry/return pairs, 359 report entries, four input changes and BOOT/END. All pairs strictly ordered and nonoverlapping within each event type. Compare 11 recorded fields per pair: map_input, map, raw_tps, working_tps, baseline, relative, coolant, raw_ect, range, vbat, ratio. No within-pair mismatch among 1130 pairs (12430 scalar comparisons). Across all records raw TPS equals working TPS and relative equals max(0,working-baseline); no joint mismatch. These observations extend the selected boundary inventory to this already published integrated episode, not new independent trajectories. Constant MAP stimulus77/live95, ECT raw129/working219, range field16 and VBAT224. TPS raw/working observed at 40 and85, baseline3, relative37 and82. At the two requested TPS transitions, the input-change records still show the previous raw and working values; no assumption of instantaneous publication or exact acquisition age.

## Ratio-input observation

The recorded ratio byte at successive entry snapshots changes as follows (exclude initial BOOT). All recorded changes are downward, including a change from initial 255 to final 13 within this episode.

| Entry type | Samples | Decreasing transitions | Increasing | Unchanged |
|---|---:|---:|---:|---:|
|CONTROL_IN|753|20|0|732|
|MONITOR_IN|377|14|0|362|

Monitor entry ratio has 15 distinct values, control entry ratio has 21. Stage0 entry ratio constant255; stage1 spans13..255; stages2–4 constant13. All 377 monitor pairs preserve the recorded ratio byte within the sampled boundaries. The different transition counts are observations at different sampling boundaries, not independent physical events.

The integrated archive therefore contains actual decreasing ratio-input observations, unlike the constant255 profiles TCC38/41. This closes only the input-observability question for this archived episode. It does **not** contain filtered_ratio or filtered_tps word fields; no decreasing filtered-word recurrence, exact filter settling or coefficient runtime attribution can be inferred. Do not reconstruct missing word values from a reference formula and call them observations. Do not repeat an existing trajectory solely to inflate counts. Retain TCC46's filtered-word OPEN status.

## Disposition
Zero new native execution and zero additive global independent coverage. No actual acquisition identity, physical measurements or output qualification claimed. Group01/11 handoff ready; receipt not confirmed. No changes to firmware, calibration, XDF, emulator, hardware, CI, other groups or shared registry. Bench manual-only workflow retained; no dispatch. Existing TPS lifecycle, IAC fault and FCC V9 archive dependencies unchanged.

# GROUP07 — THERMAL-RANGE-QUERY-CONSISTENCY-06

2026-12-15. **Retrospective fixture query consistency PASS; physical transfer and acquisition identity OPEN.** Exact SBEC3 05269854 only. Bench inspection 2fe8245b92170abe99d2504eaa7d364ab8feda97; Stock historical reference 4c69df90ea8633547ed569cc3fdbd00758d8c186. This is a descriptive audit of existing recorded model data, distinct from the preceding query-to-process association and slow-reference counter checks. No new native execution.

## Primary evidence
Actual owner attachments reopened using Python zipfile/csv/hashlib; ZIP CRC PASS for all three. Archive and trace SHA-256 recalculated:
- TEMP02: bfb6529230b643335e3d11cd2db77155c2871b2da9c4dab0a907e58d85746de0; trace 089b3cdc166ab00c59602677d023b788e4b208d93ec49ecbb06d0d8f47739ec8.
- TEMP04: c250f8098add1f75ff1b85f31b47722a4b3e6c6749a9a379c49ceea67f748417; trace af4a5196de0ecf26f49fec5ff70c5e72db6877cf8cd58400a4f0093d15b6cf8d.
- TEMP05: b2444ce763d5dd7484d853c51c3e9c1c0bec9c0cddccd07c088eaad7a4bdedca; trace df3415234da4db3acb453582cc57815b032f27619e77d1c99c45cbf13a67b267.

No executable member run. Underlying ROM/dependency bytes not freshly rehashed. Historical identity retained from existing intake.

## New descriptive comparisons
For every ADC_RESULT_QUERY, independently group by the recorded channel name, requested temperature for that channel and corresponding cold-range flag. Count distinct returned codes and source profiles; retain preboot rows, marked separately in counts. No inference of physical temperature from the query code.

| Channel | Requested model C | Recorded cold flag | Observed returned code | TEMP02 count | TEMP04 count | TEMP05 count | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
|ECT|25|0|238|0|4|0|4|
|ECT|25|1|130|9|79|9|97|
|ECT|90|0|129|27|9|79|115|
|ECT|90|1|0|4|1|4|9|
|IAT|25|0|238|0|4|0|4|
|IAT|25|1|130|21|67|92|180|
|IAT|70|0|166|15|21|0|36|
|IAT|70|1|27|4|1|0|5|
|Total||||80|186|184|450|

All eight observed tuple groups are single-valued. Six groups occur in at least two independent archived profiles (442 query rows including preboot records); two groups occur only in TEMP04 (eight rows). Separately, 442 rows are active and eight preboot; the equality of these counts is incidental, not identity of the two sets. All 450 query records have internally consistent channel-name/channel/select tuples (two distinct tuples). All acquisition ID and clock fields are blank.

Across the full 7002 trace rows, compare recorded range_control with the arithmetic reconstruction of the two recorded cold flags. All 7002/7002 match. Observed range_control combinations 0, 8, 16, 24 only. This checks redundant field consistency within the trace, not independent validation of firmware bit extraction or all possible register states. No mismatches found in these selected comparisons.

## Interpretation and scope
Previously established cold/hot transition and query-to-process results are not new coverage here. New contribution: explicit cross-profile inventory of repeated fixture query conditions and their observed returned values, including the short opposite-range observations. Requested temperatures and returned bytes are model stimulus/observer quantities, not physical calibration points. No interpolation, unobserved range prediction, threshold derivation, independent sample identity or consumer causality claimed. Existing native verdicts unchanged. Zero new native cases and additive global independent coverage.

Remote tree recheck at inspection HEAD: 0/9 intended original paths verified; binary publication remains pending although attachments are available for local analysis. No remote binary transfer or CI dispatch. No firmware, calibration, XDF, emulator, hardware, registry or other-group changes.

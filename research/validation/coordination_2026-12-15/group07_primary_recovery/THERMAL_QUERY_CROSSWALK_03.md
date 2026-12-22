# GROUP07 — thermal ADC result-query to process snapshot crosswalk 03

2026-12-15. **SCOPED RETROSPECTIVE ASSOCIATION PASS; conversion identity and actual consumer instruction reads OPEN.** Exact 05269854, three existing offline owner trajectories. Bench inspection e896d43e329cdb146499c827219f134ee61d6d33, Stock 4c69df90ea8633547ed569cc3fdbd00758d8c186. No target execution. Reuse TEMP02/04/05 intake reports (a8f7c0efe4d7b579933111d3c9bfb267494d2987, 6bb20ba8d2c10cd576e3f754cc842b5b0cc96e51, a6e762c020d1807fec0a67dcd6caab6dfa9d85a6). Earlier publication-to-consumer-entry analysis is distinct and not credited again.

## Actual primary data
Reopened original attached ZIPs as inert data using Python zipfile/csv/hashlib. CRC pass 3/3; computed archive SHA-256 matches prior intake:
- TEMP02 bfb6529230b643335e3d11cd2db77155c2871b2da9c4dab0a907e58d85746de0, 821 rows.
- TEMP04 c250f8098add1f75ff1b85f31b47722a4b3e6c6749a9a379c49ceea67f748417, 3118 rows.
- TEMP05 b2444ce763d5dd7484d853c51c3e9c1c0bec9c0cddccd07c088eaad7a4bdedca, 3063 rows.
No archived executable run; underlying ROM/dependency bytes not freshly rehashed. Historical exact image SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38, source c1c27611af370f5a1e6a0342215c2caac6e066d6, fixture 095e72114092887429cb8c0abbbee068cd15514f per intake.

## New temporal association
For each TEMP_PROCESS_IN, use the latest earlier ADC_RESULT_QUERY row separately for the two recorded thermal channel names. Compare the returned code with the raw code at the process entry. Keep each trajectory independent. Track whether the query row has already been referenced by another entry. This is a recorded temporal association; neither equal codes nor ordered records prove producer identity or actual reads.

| Profile | All query rows | Active query rows | Process entries | Matching raw/query associations | Distinct active query rows referenced |
|---|---:|---:|---:|---:|---:|
| TEMP02 |80|78|38|76/76|76|
| TEMP04 |186|182|90|180/180|180|
| TEMP05 |184|182|90|180/180|180|
| Total |450|442|218|436/436|436|

All 218 entries have an earlier query for both recorded channels. No query row reused between successive process entries in this selection. Six active queries (initial pair in each profile) are not selected by the nearest-query association, not evidence of lost or discarded conversions. Eight preboot queries are outside the active association. Ten postboot raw-code changes agree with the latest same-channel returned code; these are previously observed changes, not new native credit. All 450 query rows have empty acquisition identity and acquisition clock fields.

For comparison only, rechecked TEMP05 publication-to-entry report timing and counts: 64 changed publications, 720/719 IAC/TCC entries, zero pair mismatches, seven BOOT-based entries per consumer. Prior REVIEW.md timing and counts reproduce exactly; no repeat coverage. Combined 3481/3481 entry associations and 314/314 changed-publication visibility checks remain historical retrospective results.

## Disposition
The selected raw-to-process snapshot correspondence is now independently checked across all three profiles. Do not equate query recency to physical sample age or infer exact sensor acquisition, first use, or causal response. No new successful native trajectories, additive global independent coverage, firmware, calibration, CI, hardware, emulator, XDF, shared registry or other-group changes.

Remote publication recheck: full untruncated tree at e896d43e329cdb146499c827219f134ee61d6d33 contains the publication manifest (1bc4f2c6eeec9aa64abe6c4dde0fcffbf759834b) but none of the nine intended original binary paths. Original attachments are available here; binary remote publication remains PENDING, not a data-availability blocker for local analysis. Prior self-contained publication package remains the owner-side option; no remote push or CI dispatch performed this cycle.

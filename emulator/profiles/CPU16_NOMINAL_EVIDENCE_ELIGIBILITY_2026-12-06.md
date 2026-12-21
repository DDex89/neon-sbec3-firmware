# CPU16 nominal evidence eligibility — documentary routing

2026-12-06. Continuation of the [existing consolidation](https://github.com/DDex89/ECU-Test-Bench/blob/781c4ba707b42f29d329d433885ddabb939993e7/profiles/CPU16_NOMINAL_EVIDENCE_CONSOLIDATION_2026-12-06.md). No new execution, simulator change, or timing observation.

Registry preflight: 387 researchDeltas. Targeted five-repository search did not return a directly matching eligibility report. The new FCC fixed-input convergence entry is a separate architecture and mathematical scope; no CPU16 coverage transferred.

Read pinned [joined matrix](https://github.com/DDex89/ECU-Test-Bench/blob/24919dd7eb45c3ed9340a94ee7d277d9dc1a050f/profiles/CPU16_SEMANTIC_TIMING_REFERENCE_MATRIX_2026-12-06.csv), blob 27309ffd8cdf965194bd5b1c0f3ac9f238263fa4. Connector CSV parsing verified 842 data rows, consistent column counts, 842 unique identities. Aggregated existing evidence labels for 793 fixed reference forms:

| Evidence label | Count |
|---|---:|
| prior Q03 | 761 |
| owner executed NOP | 1 |
| historical ordinary data | 8 |
| historical system | 4 |
| historical DSP state | 6 |
| historical DSP conversion | 2 |
| historical DSP arithmetic | 4 |
| historical DSP stack | 2 |
| owner executed ordinary call | 3 |
| historical defined CCR only | 1 |
| historical MAC/RMAC | 1 |

The labels identify 22 specialized-evidence forms, nine ordinary-tagged forms and one defined-field-only form outside Q03. These are evidence-provenance categories, not a complete ordinary/specialized instruction classification. Q03's 761 forms are not automatically eligible for ordinary replay; eligibility remains open. The ordinary-tagged nine are not asserted to be identical to the previously executed nine-form trace. All 793 fixed entries still have architecture qualification OPEN; all 842 rows have documentary-only timing evidence and dynamic timing OPEN.

| Mode group | Fixed | Q03 | Ordinary-tagged | Specialized-tagged | Defined-only |
|---|---:|---:|---:|---:|---:|
| IMM8/IMM16 | 59 | 58 | 0 | 1 | 0 |
| INH | 125 | 105 | 1 | 18 | 1 |
| IND8/IND16 | 411 | 411 | 0 | 0 | 0 |
| E-indexed | 96 | 96 | 0 | 0 | 0 |
| EXT | 82 | 80 | 2 | 0 | 0 |
| Other | 20 | 11 | 6 | 3 | 0 |
| Total | 793 | 761 | 9 | 22 | 1 |

Existing 41 nominally associated forms / 752 remaining retained from the reuse plan. No new individual-form nonoverlap or runtime eligibility asserted. The two grouping dimensions are distinct and must not be subtracted from one another without row-level evidence. Prior reference-accounting and validator parity results remain closed within their tested scope.

Disposition: documentary evidence-label inventory complete; ordinary eligibility and wider nominal integration remain PARTIAL/OPEN. Keep specialized evidence, independent timing and physical qualification separate. No new CPU coverage, changes to firmware, calibration, CI, hardware or emulator. S01/B03/B04 OPEN.

## Q03 documentary provenance verification

Original [Q03 matrix](https://github.com/DDex89/neon-sbec3-firmware/blob/136d0ecc936036a99c825054f12b746162805665/docs/en/cpu16-qualification-03-transfer-integer-ccr-opcodes.csv), blob 900e7c4a089c8a457adcec6c5d56ed2fd773d170, and joined matrix blob 27309ffd8cdf965194bd5b1c0f3ac9f238263fa4 were read directly. Connector JavaScript compared the original columns by unique row identity. All 842 original row prefixes and the header prefix match; all 805 Q03-tagged rows match. All 805 have a nonempty evidence URL, limit and suite-observation field. They link to the same original Q03 matrix and carry the same baseline-scope limit. Q03 source labels: 805 selected-input rows and 37 rows referring to suite assertions; joined Q03 partition: 761 fixed, 28 conditional, 2 parameterized, 14 restricted. The existing [CCR consolidation](https://github.com/DDex89/ECU-Test-Bench/blob/5f0b2e89723a7490e480c9adb0016a88fe5c87ff/profiles/CPU16_CCR_CONSOLIDATION_2026-12-06.md) independently documents these historical evidence classes, not new executions.

Documentary source identity and original-column preservation confirmed. This does not establish the eligibility of every operation for runtime reuse, independent timing observations, or architecture-wide conformance. No additional test execution or coverage. Retain historical counts unchanged. Further execution-level qualification remains open; no executable modifications.

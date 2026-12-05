# CAL-DISCOVERY-87 — display metadata provenance and decimal precision

2026-12-06. Current Stock status/index and Bench register/worklist checked. TCC-07–09, CPU16 timing and ADC lifecycle work remain separately owned. No repeat of prior geometry, identity, unrounded CAL86 arithmetic or CAL38 main-map label-vector tests.

Scoped JavaScript lexical extraction of three pinned published XDFs: canonical, curated, research. All 18 canonical and 135 curated ordinary-table axis identities retained. Compared unit text and embedded/display-only status: 14/18 canonical and 131/135 curated unchanged. The same four previously known display-only y-axis descriptions differ in both comparisons. No loss of embedded-axis unit labels in either baseline.

Full ordinary-table inventory: 1041 axes, 685 embedded and 356 display-only. Of these, 659 embedded and 306 display-only have blank unit text. Embedded blank-unit provenance: 3 canonical, 61 additional curated, 595 additional research-only. The display-only blank labels are not automatically physical-unit gaps. Explicit labels do not establish physical units. Do not infer units or modify the existing XDF.

Seven distinct formula/sign/decimal-place/output-type groups cover all 685 embedded axes. Executed 1792 group/code cases using integer-rational quantization to the configured decimal precision under two mathematical models: nearest ties-to-even and nearest ties-away-from-zero. Both models preserve 256 distinct displayed values and strict decoded-code ordering in every group. One group has eight exact half-step ties, four code cases differ between the two rounding policies. No collision or ordering failure in either model. This is a new rounded-arithmetic check, not a repeated CAL86 unrounded sweep, not a test of actual TunerPro formatting, and not an independent OEM or physical oracle. Group cases are not unique per-axis executions.

11/11 explicit consistency assertions PASS. Machine-readable results: [display metadata and rounding](05269854-calibration-discovery-87-display-metadata.json), commit 8a4b2d81c0d6c1e7a4d6e7615098b721cb119548, blob 4f7b656b2e0b6a1466c4e3e52805673972e3c3ef. JSON readback exactly equals generated result.

CAL87 CLOSED for metadata comparison and the stated rounding models. Actual application tie policy remains DEFERRED_POST_S01 with TunerPro qualification. Physical units and functional semantics OPEN. No new native ECU/ROM execution, firmware/calibration/XDF/generator changes or CI/hardware activity. S01 OPEN.

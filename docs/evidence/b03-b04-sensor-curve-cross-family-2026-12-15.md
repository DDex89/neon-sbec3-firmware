# B03/B04 — stock sensor curve cross-family data qualification

Evidence ID B03-B04-SENSOR-CURVE-CROSS-FAMILY-20261215. Group 04. Baseline ff0862bcc51fcccfd54c4f90cd728fca0afdc674. Independent data-only check of original FLASH recovered in the owner archive SBEC3-S01-RING-IRQ-evidence.zip, following the Bank0 comment-only reconciliation.

Read the two 128 KiB Family C originals and five 256 KiB D/E/F/G originals directly from the local archive. Family C ROM identities rechecked: 05007038 82581758ea9cfbe3f45e01e27b425a1569caa99b6170c1f88fd6cdab9694f651; 05293148AA 1c39aaef1f4702d2c4aeb1c35612083495a25a243705c62e99df11ba4ecb3951. AH also independently rehashed to its published identity. Prior archive manifest admission establishes the other four input identities. Sources for table layout: docs/catalogue/05007038.md blob d8244a80591ddf082fb44c6fe4a56f397521f5cf, previously qualified B04 curve data reports. A direct request for docs/catalogue/05293148AA.md returned 404; the same candidate Family C layout was tested against the original bytes, not an independently published AA catalogue. Identical complete table bytes observed.

| Curve | Nodes | Identical raw tables | Abstract output range | Distinct output codes |
|---|---:|---:|---|---:|
| ThermistorCold | 7 | 7/7 | 73..211 | 126 |
| ThermistorHot | 4 | 7/7 | 141..255 | 115 |
| Thermistor3Curve | 10 | 7/7 | 71..213 | 140 |
| Thermistor3CurveAlt | 7 | 7/7 | 88..228 | 130 |
| AcSensorCurve | 2 | 7/7 | 0..255 | 232 |

Python checked 35/35 table headers and lengths, five sets of seven equal raw byte strings (30 comparisons relative to AH, including ten new C-to-AH comparisons). All five unique input axes strictly increasing. Directional truncation plus endpoint clamping evaluated with Fraction arithmetic and an independent integer expression; 1280/1280 coordinates agree, 30/30 nodes and 1275/1275 adjacent monotonic comparisons pass. Mathematical output vectors for the five curves have SHA-256 respectively dfbdb91ddb30bb46bc2cd7146eb4577add057c02dc6003e125c0ed, d28f3d9509ebc7697724920915cb9e480561561e23d1da5a589535c353e4020e, 7f3fcc90e6a17b55e05ceff213e3b0d1644ef48db87a99745b64b3ad3d70dc9e, 302f716ac25ca1f3b7d2f0913ee4ef86a960216eddde028a158b1537c681c04f, 0d7f8029ba15f0478a7c0a6f4e743dc49b53e901109dc4fe70e399b5b64c5766. The mathematical domains repeat previous B04 checks; new result is the verified Family C table-byte correspondence, not additional mathematical coverage. No native lookup or physical sensor equivalence inferred.

Additional read-only comparison: two TPS scalar values in 05007038 and at the candidate same locations in 05293148AA agree (reset margin 3, closed default 61). Previous B04 closed-default value is 92, so a single universal TPS calibration is not justified. The AA parameter attribution remains candidate, not independently confirmed by an AA catalogue. No changes to any calibration.

The recovered original images allow this independent sensor data extension while producer/fault/ring composition and complete shutdown remain unqualified. Reviewed the pinned historical report docs/en/s01-family-c-reset-shutdown.md (5d88c5ecdef49ad4cac63e593ab3759a51c2fd7a): 4340 selected baseline executions are repeats; 84 valid sequential-ring inputs and 168 routine executions are separate historical observations; CPU frame mode comparisons share an interpreter. Do not add these to new unique coverage. No new CPU16 execution, peripheral acceptance, paired EEPROM or HIL evidence. B03/B04/S01 remain OPEN. No firmware, common model, CI, main, central register or other group modification. Private archive placement unchanged.

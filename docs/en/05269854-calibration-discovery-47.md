# CAL-DISCOVERY-47 — scalar metadata arithmetic and provenance

2026-12-05. Read-only independent JavaScript checks of published manifests; no native run or fresh ROM read this pass. CAL46 inventory summary blob 0acda08aaf4953cc8c754515bbbe1b08f7918fc5 retained.

## Source-qualified but unrepresented records

CAL23 metadata blob 363d54ed236c20c253d69147d2cfa6936b5ef393 minus represented address set from curated admission a2c997df0d7c581a51f00f43b0b4e082b4ed3d5a and 50 physical-pending rows gives 89 candidates. All 89 have valid byte values, matching declared size and expected unit width. Unit distribution: 22 rpm32, 28 tempc, 33 rpmw, one rpm8, two raw, three sparks. Independently recomputed big-endian raw and nominal arithmetic from byte metadata: 71/71 CAL20 raw values and 71/71 nominal values match manifest c7f0d1469d57a9b72a5f88e09e4698ccb5eb2fdb; 11/11 CAL22 nominal values match 3b3410535848281b3656bc8298f5b86d44cb81d7, including signed interpretation. Remaining seven match prior CAL21 records in address, width, unit and byte sequence (blob 7f940dca04432e1d23a6aa6e6cb733fef9a22ef2); not seven additional independently derived nominal-value checks. Two raw source-qualified coefficients remain raw. Existing unit definitions inspected in tools/xdf.py, no generator changes. Nominal signed correction metadata does not establish absolute angle semantics or physical measurement.

## Physical-pending metadata

All 50 entries retain raw unit, one-byte representation and digital-qualified-physical-open status. 40 diagnostic-domain nominal pressure references and eight unverified voltage-convention references independently reproduce all 48 stored numeric reference values exactly in JS. Two records intentionally have no nominal formula. These are arithmetic/metadata checks, not independent source-path, ADC, sensor, pressure or voltage calibration. No new editable admission, no change to parameters or diagnostic settings.

## Disposition

The scalar historical metadata consistency review is complete for this candidate list. Actual physical qualification, adaptation lifecycle, application validation and strict full XDF geometry remain open. No fresh native generation, CPU16 execution, physical tests, DNS check or ROM hash in this pass. No ASM, FLASH, XDF, generator, CI or hardware changes. S01 OPEN.

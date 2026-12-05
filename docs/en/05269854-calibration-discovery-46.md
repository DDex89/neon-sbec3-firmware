# CAL-DISCOVERY-46 — supplementary inventory reconciliation

2026-12-05. [Machine-readable summary](05269854-calibration-discovery-46-inventory.json), commit 8a838fcaac391a9357906259adbf800809cf5b7b. CAL45 prior results retained. Re-fetched five pinned manifests and pinned original 131072-byte ROM via connector, checked ROM blob and length. Independently rehashed retained local ROM, integrated XDF, and ledger with sha256sum; all match CAL43. Local geometry manifest and three integrated source blobs match published versions. Re-executed native strict geometry on retained CAL43 XDF: 347/347 match, zero missing or geometry errors, one extra, exit 1.

## Supplementary inventory

Computed full 588-span union in JS including five already-reviewed flag-storage bytes absent from CAL29; 8180 bytes, 172578 pair comparisons, zero overlaps and out-of-bounds/invalid spans. Original 583-span CAL29 inventory preserved, not retroactively redefined. All 194 scalar raw-byte records match ROM, all 49 curated numeric records match scalar address/width/unit and ROM bytes, 27 reviewed flags occupy 11 bytes with zero raw-byte mismatches and duplicate address/mask keys. Two CAL25 direct records match ROM; CAL28 supplement included in span accounting only. 39 condition headers and declared sizes match original ROM. These are storage and metadata checks, not proof of complete discovery or actual control behavior.

## Scalar qualification accounting

55 represented rows/56 bytes; 89 source-qualified but unrepresented rows/122 bytes; 50 physical-pending raw rows/50 bytes. Of the 89 rows, 87 have prior nominal numeric unit metadata and two are intentionally raw digital coefficients, not physical conversions. No promotion to editable definitions. Compared CAL22 prior 144 rows against CAL23: 144/144 preserve address/name/size/unit/source/raw bytes; all 50 pending records preserve address/name/raw bytes and remain raw in CAL23. All 71 earlier CAL20 qualifications retain reviewed unit, size and raw bytes. No lost candidate identities.

## Disposition

Supplementary machine-readable summary published. Full 588-span inventory consistency established within the exact checked manifests. Source-based nominal qualification is not hardware measurement. Physical pending entries, adaptation retention and TunerPro remain open. Strict full XDF gate unchanged and FAIL. No new generation, DNS probe, native CPU16 or physical tests; no ASM, FLASH, calibration values, XDF, generators, CI or hardware changes. S01 OPEN.

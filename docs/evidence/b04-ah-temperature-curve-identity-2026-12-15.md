# B04 AH — exact ROM admission and temperature-curve data qualification

Evidence ID B04-AH-TEMPERATURE-CURVE-IDENTITY-20261215. Group 04. Input revision f879b23cbdd2f0ee50066f4a851bcd88129dab25.

Owner supplied 05269833AH(1).bin. Raw bytes independently read in Python: 262144 bytes, SHA-256 91cb7e264c3cc657153ccab9c8137ef2ae12d96ce5dae670ed29a4a3ed6af9da. Exact match to historical AH evidence index and recovered NV report. AH original FLASH input availability blocker CLOSED. All five local original 256 KiB FLASH images independently rehashed and checked against historical pins; 5/5 PASS. No EEPROM supplied or inferred. No ROM uploaded to the repository.

## Temperature data comparison

Table locations, point counts and layout cross-checked against the existing catalogue for AH (blob 1e811fc52fe7a20ffefdaadd0aff949b5c6b61a1), AI (36ed4c9b8d48e6ed35ebe5925061856b94dc20ea), F (2fe789b594689b195294d2adb7e88cc700932bfc), G (2f98798e6384a784272f30ea187ab381b632b77e), and the historical four-ROM temperature test source (a5e2815979522de8f764cea11e269717be581757). AJ standalone catalogue lookup returned 404; used its explicit historical test-source table metadata instead. No instruction-model execution. Data-only inspection of two stock thermistor conversion curves, read from the five exact images.

| Curve | Points | Bytes | AH compared with AI/AJ/F/G |
|---|---:|---:|---:|
| ThermistorCold | 7 | 16 | 4/4 identical |
| ThermistorHot | 4 | 10 | 4/4 identical |

All ten table headers, lengths, strictly increasing input coordinates and nonincreasing output coordinates passed. Eight AH-to-peer byte comparisons passed. Cold table SHA-256 7b67a5891e39f165a2b5a9aba8d01a12619719c6d6850f61c9322c55d1a8f4eb; hot table SHA-256 fbc7802579a31db38a84ad867aa02a0d3a9ff9ed77965a233bef2993d72106f0.

Independent mathematical checks on the two unique curves: endpoint clamping and directional truncation of linear interpolation, exact rational arithmetic compared with independent integer arithmetic across all 256 input codes per curve. 512/512 agreement, 11/11 node checks, 510/510 adjacent monotonic comparisons. Cold abstract output range 73..211, 126 distinct values; hot 141..255, 115 distinct values. SHA-256 of abstract 256-byte cold output vector dfbdb91ddb30bb46bc2cd714a7d012d2146eb4577add057c02dc6003e125c0ed; hot d28f3d9509ebc7697724920915cb9e480561561e23d1da5a589535c353e4020e. This is table mathematics, not a new CPU16 Lookup2D qualification, range-selection behavior, physical temperature validation or complete startup trajectory. Same curve data do not establish identical callers.

## Remaining gates

Historical AH temperature report/log/runner not recovered in this pass; exact-title Library search did not return the requested temperature and auxiliary-temperature files. Their historical 1038 and 524 cases are not newly verified or credited. Auxiliary and TPS data not included in this check. Existing AH NV evidence recovery remains CLOSED; no reason to rerun successful historical cases solely because ROM is now supplied. No new CPU execution; no firmware, calibration, shared core, CI, main, shared registry or other group changes. Full AH Reset-to-First-Main and matched EEPROM composition OPEN; physical DEFERRED. Registration by group 01.

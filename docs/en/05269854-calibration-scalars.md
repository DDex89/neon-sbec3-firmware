# CAL-SCALARS-16 — scalar reader qualification and exact-ROM admission

Russian version: [../ru/05269854-calibration-scalars.md](../ru/05269854-calibration-scalars.md).

Source pin b12c2f011b1e59bdaaedb831ab3feca944de5eaa; initial register 143 entries. Six connected repositories checked, plus active ReCore dinofuel-128k at 93e9658ba48077c5a859d703110e9eca15de09ad. Reuse CAL-UNITS-15 and prior exact-ROM results rather than rerun them.

## Direct operands

[Reader inventory](05269854-calibration-scalars.json), eb90221f459bd7eefdbe899e4d991766a5552977. All 194 previous unit candidates resolved to direct reader sites, including four already-reviewed symbolic rev-limit bytes and the direct bit-test-only option sites. 89 same-offset indexed occurrences excluded (not direct FLASH reads; do not label all as SRAM without register-base proof). Of the 194, 10 already annotated, 45 new strict direct-producer qualifications, 139 remain unit/consumer review. New qualification requires every collected site to be a direct compare immediately preceded by same-width load of the diagnostic-qualified ECT/IAT or EngineRpm domain. 30 temperature, 14 rpm32, one rpmw. Lexical screen does not establish all indirect readers or runtime path feasibility. Reference role retained as context, not independent proof of option admission or vehicle behavior. No bulk import of pressure, voltage or derived-unit candidates.

## Original FLASH evidence

[Exact scalar-byte inventory](05269854-calibration-scalar-rom-check.json), 94335681b76a9ef4c92e5c5fcdf18c078ccefc2a. Original ReCore flash.bin fetched in base64 at pinned active revision, blob e61e8c99813e95d2cfb4c8327c58bb2922fd01d0. Independent JavaScript SHA-256 with abc known-answer self-test; 131072 bytes, digest aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38. Exact big-endian bytes extracted for all 194; no overlap with the 319 prior regular table spans. 45 new scalar entries added to port annotations (15->60 total dictionary entries), including $1195=FF (127 C), $19AD=D2 (82 C), $19AC=A0 (32 C), $1CAF=20 (1024 rpm), $2303=2600 (1216 rpm). Converted maximum values are numerical encodings, not assertions that stock runtime can reach them.

## Residual special table and diagnostic MAP producer

$403E..$4053 exactly 22 bytes, header 0A 80, ten ADC pairs (0,213),(47,173),(75,158),(100,148),(130,138),(160,128),(189,118),(222,103),(241,88),(255,71). Both reset and BatteryTempInputs initialize X=$403E, read EEPROM $0099; branch can replace pointer with $4054 (running path also tests $3DE1). Input $0316, result used for $0315. QspiWaitIdle leaves X unchanged and QspiCommandInit preserves X/K. Named BatteryTempDefaultCurve, raw axes; physical battery temperature scale remains unqualified. Port table dictionary 44->45.

$0269,Z diagnostic MAP ADC producer is ReadAnalogInputs, STAB after RJURR0_L read at bank1 source line 1348; existing RAM name AdcSequence0Raw retained. PID0B reads this raw byte, and freeze-frame path also applies RawScaleF4. Live MAP $032B instead produced in startup and IC1 ReadMap with its own sample/filter/limp logic; do not equate instantaneous values. Both use same digital scale. Pressure physical transfer and voltage scale remain bench gates.

## Curated XDF admission

[Metadata admission inventory](05269854-curated-xdf-admission.json), 2e89a05f18980c18dfa962a01ff5ee1a4f867472. Reuse the exact verified ROM blob; 45/45 explicit table headers and extents match, 49 non-bit scalars, 27 flags (18 set), no scalar overlap with explicitly annotated tables. Project 121 curated nodes (45 tables +49 constants +27 flags) versus 37 currently published. Not a generated scratch XML or a claim of full 351-node discovery coverage. No fresh native xdf.py/xdfcheck.py or TunerPro execution; no firmware, stock values, ASM, published XDF, CI or hardware changes. S01 remains OPEN. Next: use exact ROM to generate/check curated and broad scratch XDF, resolve remaining 139 scalar unit candidates by subsystem, and identify other nonregular table formats.

Annotations commits ef8a0f76fc8cbfe47fc778f195a26e08630d14c7 and d401a2ff5ff3acaef02ab69110cbb3d5f1b96c97.

# CAL-DISCOVERY-20 — scalar units, research checker and word-step format

2026-12-05. Source pin 4847adfd982a11294f7e75127f5313d67bcd9b98. Six repository heads reviewed; parallel EEPROM/S01 and FCC results not counted here. CAL-DISCOVERY-19 source and ROM manifest reused.

## Research generator/checker

[Isolated candidate](../../tools/research_caltables_05269854.py) updated at f3442600b477af8658ae2db2c081211a24a7af54. Stock xdfcheck imports gen_source.Calibration, which otherwise reconstructs the old caltables inventory and rejects recovered names. New --check route injects the same research discovery module before importing xdfcheck. Both generation/check require exact-ROM SHA gate, canonical filename and scratch out/research path; generation refuses overwrite, check requires existing file. Manifest address bounds and duplicate table check added. Inferred physical input units disabled in scratch generation; explicitly reviewed metadata retained.

The lexical source_of/resolve_rows combination does not establish complete register provenance, even when observed sources agree. Preserve lexical candidate diagnostics but only admit inverse-scale labels for four previously independently reviewed main maps (0715/1497 -> 0483; 07C2/1544 -> 048F); all other 3D row axes remain normalized positions. No physical pressure conversion promoted. Seven isolated native Python cases passed for the copied unchanged resolve_rows function (empty, singleton, repeated same, multiple pointers, missing source, different scales, empty set); not a native execution of the repository module or full generator.

Local git ls-remote failed DNS (github.com unresolved); no complete local checkout/ROM. No native xdf.py/xdfcheck.py/TunerPro/CPU16 execution. Use:
  python tools/research_caltables_05269854.py roms/05269854.bin --xdf out/research/05269854.xdf
  python tools/research_caltables_05269854.py roms/05269854.bin --check out/research/05269854.xdf
Then independently check exact embedded axis addresses/strides, compare generated spans against 342 regular 2D/3D inventory and 121 curated nodes. Five special word-step tables below not supported by candidate yet. Scratch output is not flash approval.

## Scalar qualification

[Machine-readable review](05269854-calibration-discovery-20-scalars.json), commit 07cfa7f132196c7b9ec1272b0bbe35a0c4f2f109. 71 additional source-qualified candidates: 20 ECT/IAT raw-128, 21 RPM byte *32, one RPM byte *8, 27 RPM word /8, two fuel K raw coefficients. Reuse CAL-SCALARS-16 exact bytes, PID0C/PID05/PID0F conversion and IDLE-RATE-RESET-03 segment RPM provenance. Segment RPM and filtered EngineRpm are distinct signals but comparator units compatible; no new dynamic evidence. Four 1196..1199 thresholds compare positive high-byte current-minus-target difference (not absolute engine RPM); 1DA7 zero is sentinel on one path. 2170 stock 105: MUL by 0x40 then 01FE -> 0652 word, /8 = 840 rpm, not reference rpm32 = 3360. Correct unit rpm8. 0356/0358 encoded 8160 rpm, 2301 encoded 8096 rpm; numeric encoding not proof of reachability. WotLeanMonitor E preserved by ReportFault normal stack. No production annotation changes; review data separate. 132/194 qualified including earlier work; 42 pressure domains awaiting final unit disposition, 20 other pending (8 battery temperature, 8 voltage, 3 spark, 216C mixed RPM error provenance). 62 final-unit pending. Battery temperature distinct from ECT/IAT, corrected voltage distinct from ADC acquisition; do not copy reference physical units automatically.

## Special word-step tables

[Exact-ROM rows and model](05269854-calibration-word-step.json), commit bbf2a046c578be7215b8a507eb0c6dfcbd710adb. LookupWordStep at 07D4C (source label, bank0 line 9092); three direct calls bank0 lines 9006,9019,9023. X points to byte N followed by N triples (unsigned descending threshold, two output bytes). CMPA/BCC selects first threshold <= input; otherwise final row. No interpolation. Five previously unlisted pointers 1148,1166,1176,119A,266D, 18 rows, 59 bytes, no overlap with prior ordinary/curated/manifest or 696 scalar spans in static screen. ROM re-fetched same previously hash-verified blob e61e8c99813e95d2cfb4c8327c58bb2922fd01d0, 131072 bytes. Source loop modeled vs independent threshold rule for 1280 input/table combinations, zero mismatches, no native CPU16. Two output bytes are also published separately to 05CF/05D0 and used in event path; do not present packed D as a physical 16-bit calibration quantity. Proposed XDF separate high/low byte lanes, stride 24 bits; descending threshold axis, check shared-axis overlap policy and actual consumers first.

Known union now 347 addresses = 342 prior regular + five special. Not proof of exhaustive inventory or generated output. No ASM, FLASH, stock values, canonical generator, published/research XDF or CI changes. S01 OPEN.

Next: native scratch generation/check with exact ROM, verify address/axis coverage and negative controls, add word-step representation with separate outputs, resolve remaining physical domains and 216C/spark, inspect ConditionTable and other direct-indexed formats without double-counting previously catalogued items.

# MAIN-65 — diagnostic display information-loss bounds

2026-12-05. Reuse gate MAIN-62 applied. Recent Stock, Bench, FCC, ReCore and DinoFuel commit summaries and central register checked. CAL73 defers native Windows and TunerPro until after S01; physical metadata remains open. Existing CAL-UNITS-15 source-derived temperature, RPM and spark conversion formulas reused; no repeat of pressure conversion or prior stock execution matrices. New scope is inverse multiplicity and display quantization of the documented arithmetic contracts.

Executed standalone JavaScript mathematical enumeration (not ECU or physical measurement): 256 temperature inputs, 65536 RPM inputs, 256 signed-angle inputs, total 66048. Grouped each input by encoded output and checked inverse multiplicities and reconstruction.

| Model | Inputs | Output codes | Inverse property |
|---|---:|---:|---|
| Temperature | 256 | 168 | Code zero corresponds to 89 input codes, remaining codes unique |
| RPM word | 65536 | 32768 | Exactly two adjacent words per output |
| Signed angle byte | 256 | 256 | Bijection |

Temperature model max(0,x-88), then output minus 40 degrees Celsius; internal nominal range -128..127 C, displayed range -40..127 C. Low-end ambiguity is a property of the entire mathematical domain, not proof of physical temperatures being reachable. RPM model floor(word/2), decoded by dividing by 4; relative to word/8 the loss is 0 or 0.125 rpm; maximum displayed value 8191.75 rpm in this mathematical domain, not engine speed capability. Signed angle model bias by 128 modulo 256 then decode response/2-64; exact round trip, range -64..63.5 degrees. No physical accuracy or production reachability claim. All inverse checks passed.

Published exact mathematical function tools/diagnostic_display_inverse_reference.mjs at 672b652b9c437b8c11e9d2c66eb4fcdc08b9b6df and fetched after publication. Executed in tool JavaScript runtime, not separate Node CLI. This is not new stock instruction-level qualification. Existing scope and provenance limitations remain. Lookup2D deferred; actual measurement provenance, adaptation lifecycle and B03/B04/S01 open. No changes to ASM, FLASH, firmware, calibration, XDF, emulator, CI or hardware. No new CPU16 execution.

# CAL-DISCOVERY-66 — independent arithmetic-width and fixed-point review

2026-12-05. Arithmetic-only continuation of CAL65, same canonical signed endpoint and difference/span/progress domain. Executed JavaScript Number integer arithmetic over all 16,809,345 tuples. No interpreter, firmware, production calibration or hardware execution.

For signed int8 endpoints and an unsigned axis span 1..255, endpoint delta is -255..255, progress 0..span. Exact delta*progress range is -65025..65025; signed 17 bits or unsigned 16-bit magnitude is sufficient, signed 16-bit is not. 944292 tuples have a product outside signed int16; zero exceed unsigned 16-bit magnitude or signed 17-bit. Sign/magnitude reference and +128 integer translation comparison each had zero discrepancies. Weighted numerator a*(s-p)+b*p range -32640..32385 fits signed 16 bits (convex weighted average times span).

Independent fixed-point countermodel: coefficient floor(p*2^k/s), then directional truncation of d*coefficient/2^k. Compared with CAL65 direct directional reference, not historical per-case ECU observations.

| Fractional bits | Mismatch | Integral reference mismatch | Max absolute error | Endpoint mismatch |
|---|---:|---:|---:|---:|
| 8 | 4088992 | 281152 | 1 | 0 |
| 12 | 446400 | 281152 | 1 | 0 |
| 16 | 281152 | 281152 | 1 | 0 |

635841 exact-integral reference tuples overall. Higher fractional precision reduces discrepancies but a downward quantized fraction can still cause one-unit errors at exact integral results. For these tested mathematical models, quantization alone cannot explain CAL59's reported error magnitude up to 255 or failing exact knots. Width analysis is a mathematical requirement, not a diagnosis of the original routine or evidence of an overflow in actual execution.

No new unique ECU inputs or emulator executions. Historical excerpt provenance remains BLOCKED_PROVENANCE. Lookup2D unsigned stock correspondence requires revalidation; signed contract/root cause/S01 OPEN. No changes to ASM, FLASH, core, calibrations, XDF, generators, runners, CI, hardware or Master Handoff. CAL66 independent arithmetic review complete. Next meaningful numerical qualification requires independent provenance-validated observed outputs; do not count further arithmetic variants as stock qualification.

# MAIN-71 — remaining ordinary long delay arguments and Family G reuse screen

2026-12-05. Missing-only gate MAIN-62 applied. Reviewed fresh Stock, Bench, ReCore, FCC and DinoFuel commit summaries and central register. CAL80 publication lifecycle, HC11-101 and S02 clock-source work remain independently owned; not repeated.

## Family G evidence

Read the original 05032017AA and 05269833AH from the owner-supplied FLASH archive, and the original 05269854 from its retained file. Full ROM digests match the manifest: G 0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4; AH 91cb7e264c3cc657153ccab9c8137ef2ae12d96ce5dae670ed29a4a3ed6af9da; 854 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38. Whole-image exact comparison in G found zero occurrences of the previously qualified 42-byte and 68-byte routines (fragment SHA-256 3dcd89bfb924ff088bb3bb433f44a3c4c14720bc6fde1f4fa5529297d434ad1a and 24e5af32f7455792eb759803306454620fb7ddfa2591f099867475ffffca43c5). No DelayLoop label or reference in the five G ASM files in the supplied aa1984f archive. This does not prove the absence of an alternative or inlined delay. No G execution; reuse not established.

## New nominal domain

Reviewed source-listed immediate delay arguments for AH, AI and F (05293190AC). Each has the same set of eight distinct arguments, with three values above the MAIN67 range 0..512: 3000, 10000, 15000. Only those three new representative arguments selected. The existing CAL55 tests on a different 128-KB implementation are not equivalent to the 256-KB routine. Prior MAIN67 and MAIN70 matrices not repeated.

Actual local Python CLI test on original AH, using all four exact component blob pins from candidate aa1984f1721dd60c5e3ed302baf710b3c7124658. Five ordinary initial D patterns, two shared-interpreter frame modes, three new E values. Checked selected register preservation, terminal E=0, normal return, and previously established independent instruction count expression. Python compilation and execution succeeded, all assertions PASS.

| E | Instructions/call | Calls (both modes) | Modeled instructions |
|---:|---:|---:|---:|
| 3000 | 13495 | 10 | 134950 |
| 10000 | 44995 | 10 | 449950 |
| 15000 | 67495 | 10 | 674950 |
| Total | | 30 | 1259850 |

The counts are instructions, not physical cycles or elapsed time. These fixtures are newly selected relative to MAIN67, not a claim of global uniqueness or full caller execution. Source-listed immediate values for the three checked variants now fall inside the combined MAIN67 and MAIN71 representative domains; caller and hardware behavior remain separate.

Exact executed portable script tools/stock_main71_delay_nominal.py published at 87700b351bbda6c44e5ebe264d746fbc2d6f8687. Local and fetched Git blob 559b9e3a1cd74b959c58b25a811b49fccd3826d9, SHA-256 f24f3d7fcc18de80a403a3c41d2fd7bd372417c0d6fb1851ede1680a02a3af10; local stdout SHA-256 bc8ddae5cd1452e263582f1d0198be4360c1630035b4fa24472c82ed7a6212ec. Reported MAIN successful calls aggregate 1149920 + 30 = 1149950, not unique scenarios.

No firmware, ASM, FLASH, calibration, XDF, emulator, CI or hardware changes. G remains OPEN; physical time TODO; Lookup2D deferred; B03/B04/S01 OPEN. Do not repeat the same exact-body absence screen or completed nominal delay tests without new evidence.

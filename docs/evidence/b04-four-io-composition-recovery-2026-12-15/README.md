# B04 four-ROM post-QSPI I/O composition — exact historical log recovery

Evidence ID B04-FOUR-IO-LOG-RECOVERY-20261215. Group 04. Recovered the original 138-line log from the owner Library as UTF-8 LF text with one final newline, 21011 bytes, matching Library size. Git blob 31f54058ee389993242c1a92829a05b3c1304fc6 exactly matches the independently recorded blob in [historical report](../../en/b04-four-io-composition-2026-12-10.md), blob 2d19da339510767ececc7b3a90524e47c1d7b9be. Historical report gives log SHA-256 a157215a2e4cd978257cd834a209299e66c244a086f85d7f95e067ba9a762b79; SHA-256 not independently recomputed in this pass. The original [log](B04_FOUR_IO_COMPOSITION_2026-12-10.log) published at 429e46877ad2cc05065fbd60ea9ecd6632d3b707; expected blob and exact text verified after fetch, one added path, non-forced branch update confirmed.

Independent JavaScript parser counted 128 PASS records with 128 distinct printed keys, validated each row's case and warm/cold accounting and independently summed eight numeric fields. All four ROM subtotals and overall TOTAL match; explicit EXIT=0 in historical log.

| ROM | Cases | Warm | Cold prefix | Reported steps |
|---|---:|---:|---:|---:|
| 05269833AI | 32 | 8 | 24 | 56160 |
| 05269834AJ | 32 | 8 | 24 | 56160 |
| 05293190AC | 32 | 8 | 24 | 56160 |
| 05032017AA | 32 | 8 | 24 | 56064 |
| Total | 128 | 32 | 96 | 224544 |

Additional reported counts: I/O segment steps 7456; I/O writes 6144; total ordered writes 115072; bus reads 512. Every count recomputed from rows. These are original selected post-QSPI fixture histories, not a new run, not complete Reset-to-First-Main, not physical bus or EEPROM qualification. No additive coverage credit. Primary log recovery CLOSED by exact recorded Git identity; runner and complete initial-composition archive still OPEN. Search for initial composition log/ZIP and AH temperature/TPS logs did not return exact matches; no proof of global absence. Group 01 registration candidate only. No firmware, calibration, common model, CI, main, or other group changes.

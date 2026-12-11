# B04 four-ROM post-QSPI I/O and marker composition — 2026-12-10

Evidence ID B04-FOUR-IO-COMPOSITION-20261210. Group 04. Stock main baseline 443f7d9afa8c28fd87615e26b569e6d2b9f24ce8; group baseline 7478b0e0c3848df0710e0087f388dd1d82eced8d. Actual local Python 3.13.5 execution, original 262144-byte ROMs checked against pinned SHA-256 values. CPU16 model 6d3b53e241085d4f686af59a06cb5a3c05315d37, decoder 9da4a5068bda97cd35f7b0f7556c166edeee2085, ISA 7cc7427ae08bd042e4ec007aab8f3458257d5742 verified from actual local bytes.

| ROM | SHA-256 | Warm | Cold prefix | Instructions |
|---|---|---:|---:|---:|
| 05269833AI | 37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd | 8 | 24 | 56160 |
| 05269834AJ | 936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3 | 8 | 24 | 56160 |
| 05293190AC | f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea | 8 | 24 | 56160 |
| 05032017AA | 0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4 | 8 | 24 | 56064 |
| Total | | 32 | 96 | 224544 |

128/128 PASS; one actual local process, EXIT=0. Four supplied marker values x four RAM/register seeds x two supplied bus patterns x four ROMs. One CPU and one RAM state per scenario throughout the post-QSPI SCI/ADC, previously unexecuted I/O gap, and marker consumer. No forced intermediate PC changes, no calls skipped. I/O gap: 7456 instructions, 6144 ordered byte writes (48 per case), 512 bus-register reads (four per case), 115072 total ordered byte writes. I/O gap 59 instructions per AI/AJ/F case, 56 per G case. Independent source-derived expected sequence selected by exact stock calibration bytes; no ROM option overrides. At both intermediate checkpoints verify expected write sequence and full RAM equality with initial fixture; at final boundary verify expected full RAM, complete ordered writes, unchanged bus-register contents, unchanged FLASH, stack and IPL7.

| Boundary | AI/AJ/F | G |
|---|---|---|
| Post-QSPI start | D2FA | D304 |
| I/O entry | D318 | D322 |
| Marker entry | D432 | D43C |
| Warm stop | D538 | D54C |
| Cold stop before EepromReadStartup | D458 | D462 |

Warm branch retains first 750 RAM bytes apart from ordinary flag update, clears remaining 3346 bytes; cold prefix publishes supplied scratch values and clears reset counters before EEPROM call. No EEPROM read/write or physical interaction. Model uses flat synthetic peripheral registers; actual bus read side effects, IRQ, ADC conversion timing and hardware behavior remain unqualified. No full initial Reset composition, no First Main. The earlier 320 post-QSPI disjoint slices, 176 QSPI cases, 512 setup cases, 96 retention cases and 276 historical rekey cases reused without separate reruns; overlapping SCI/ADC and marker instructions are necessary parts of new compositions, not new independent slice coverage.

Local primary artifacts, not uploaded:
- b04_four_io_composition/b04_four_io_composition.py — SHA-256 bab3cae036e8256d3781d71c53b3d81a987df8fd139e5793df76188d658b246b, Git blob ebc08501b102e9f88a9605b3cbaf12233da52a62.
- B04_FOUR_IO_COMPOSITION_2026-12-10.log — SHA-256 a157215a2e4cd978257cd834a209299e66c244a086f85d7f95e067ba9a762b79, Git blob 31f54058ee389993242c1a92829a05b3c1304fc6, 138 lines, EXIT=0.

Replay requires three pinned CPU16 files next to runner, Python 3.13.5, four exact private ROM paths AI AJ F G. No ROM, calibration, core, CI, hardware or common registry changes. Group 01 owns shared registration; group 05 owns shared peripheral semantics. Next: compose the complete initial Reset D08C to warm continuation/cold EEPROM boundary without resetting state. B03/B04/S01 OPEN; physical DEFERRED.

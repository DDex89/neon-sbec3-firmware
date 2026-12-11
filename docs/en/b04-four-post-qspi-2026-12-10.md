# B04 four-ROM SCI/ADC and Reset marker slices — 2026-12-10

Evidence ID B04-FOUR-POSTQSPI-20261210. Group 04. Stock main baseline 443f7d9afa8c28fd87615e26b569e6d2b9f24ce8, group starting commit fa41d98fad8660167d661dd6878151dcec9d5fd1. Actual local Python 3.13.5 CPU16 instruction-model execution, exact 262144-byte ROMs. CPU16 model Git blob 6d3b53e241085d4f686af59a06cb5a3c05315d37, decoder 9da4a5068bda97cd35f7b0f7556c166edeee2085, ISA 7cc7427ae08bd042e4ec007aab8f3458257d5742 verified at execution.

| ROM | SHA-256 | SCI/ADC | Warm | Cold prefix | Instructions |
|---|---|---:|---:|---:|---:|
| 05269833AI | 37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd | 16 | 16 | 48 | 108160 |
| 05269834AJ | 936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3 | 16 | 16 | 48 | 108160 |
| 05293190AC | f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea | 16 | 16 | 48 | 108160 |
| 05032017AA | 0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4 | 16 | 16 | 48 | 108160 |
| Total | | 64 | 64 | 192 | 432640 |

Actual execution EXIT=0. SCI/ADC 64 cases, 512 instructions, 448 writes. Marker warm 64 cases, 429248 instructions, 214336 writes; cold prefix 192 cases, 2880 instructions, 1728 writes. 320 passing cases, 216512 byte writes. SCI starts with 16 distinct synthetic register and RAM patterns; marker fixture uses four marker values, four RAM patterns and four port values. Independent byte-level expected write sequence and full modeled RAM comparison, unchanged FLASH, stack balance and IPL7 checked.

| Slice | AI/AJ/F | G |
|---|---|---|
| SCI/ADC only | D2FA–D318 | D304–D322 |
| Marker to warm continuation | D432–D538 | D43C–D54C |
| Marker to cold EEPROM call (not executed) | D432–D458 | D43C–D462 |

Warm retains first 750 RAM bytes except the ordinary flag update and clears all 3346 remaining bytes. Cold prefix publishes supplied diagnostic scratch state and clears reset counters, then stops before EepromReadStartup. All register values synthetic, no live ADC conversion, bus, device, IRQ or physical timing qualification. No EEPROM data substituted. These are disjoint slices: intervening I/O setup between the SCI and marker boundaries is not executed or qualified. No full Reset or First Main trajectory. Exact AJ binary executed despite no separate ASM at expected path. Source review pinned AI bank0 11ee87b1dd371da1cf9bb6922b3895cc985c04b7, F 0e75dba4e18e598fde263433f114903218c996e6, G 09b7d689212daf6cd42c8d53485a6d8fe502b3c0.

Prior four-ROM QSPI 176 cases, setup 512 cases, retained RAM 96 cases and historical rekey 276 cases reused; no standalone reruns or additive unique coverage claim. No ROM/core/calibration/CI/hardware/common-registry changes. Group 01 owns central registration, group 05 shared peripheral behavior.

## Local primary artifacts (not uploaded here)

- b04_four_postqspi/b04_four_postqspi.py — SHA-256 0fc9bfb32c5e9d1792b748c2dc295bc55b611cde9685d62053e444f89434fb93, Git blob 87e06d52ff210e7b7cb7eae6666cdcbca18e7c28.
- B04_FOUR_POSTQSPI_2026-12-10.log — SHA-256 e200a0ad6de2b81c32c0a2299b039a58fa6d79ed44a1f4c29233ccfe3c9991d5, Git blob ec74de79ef26ce4beeffb159ab4efcf3092069ea, 330 lines, EXIT=0.

Replay requires exact private ROM paths AI AJ F G and three pinned core files alongside the runner. Next: remaining ordinary I/O setup and initial warm Reset composition, preserve G-specific boundaries. B03/B04/S01 OPEN; physical DEFERRED.

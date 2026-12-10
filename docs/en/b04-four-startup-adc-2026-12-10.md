# B04 four-ROM initial raw ADC acquisition — 2026-12-10

Evidence ID B04-FOUR-STARTUP-ADC-20261210. Group 04. Stock main 443f7d9afa8c28fd87615e26b569e6d2b9f24ce8; group base 79a52d62a5c006c94b7b5ddd7a2e32afe7589e96. Actual local Python 3.13.5 instruction-model execution. All four original 262144-byte ROMs rehashed, exact CPU16 model/decoder/ISA blobs verified at execution (6d3b53e241085d4f686af59a06cb5a3c05315d37, 9da4a5068bda97cd35f7b0f7556c166edeee2085, 7cc7427ae08bd042e4ec007aab8f3458257d5742).

| ROM | SHA-256 | Completed | Bounded wait | Instructions |
|---|---|---:|---:|---:|
| 05269833AI | 37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd | 4 | 1 | 338546 |
| 05269834AJ | 936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3 | 4 | 1 | 338546 |
| 05293190AC | f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea | 4 | 1 | 338546 |
| 05032017AA | 0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4 | 4 | 1 | 376035 |
| Total | | 16 | 4 | 1391673 |

20/20 expected outcomes across two processes: initial 18 successful outcomes then step-budget assertion at G double-reacquisition; initial exit 1. Increased only instruction limit from 160000 to 220000 and added selective G tail replay. Remaining two outcomes passed, exit 0. Previously successful cases not rerun. Final combined counts exclude interrupted run: 52 ADC requests, 48 modeled completions, 624 status polls, four bounded waits of 128 polls. No actual timer duration inferred.

Selected continuous slices D542–D67C (AI/AJ/F) and D556–D6B6 (G), start after the conditional PCI initialization and stop before next optional/further routine. Waiting boundaries D5A8/D5CE. Supplied initial ADC results, four ECT/IAT boundary combinations 3F/40, conditional BARO retain/update, supplied MAP raw codes 00/7F/FF/C8, completion-before-read and exact read order, range-selection word, delay arguments, watchdog byte writes, selected RAM publications, FLASH, stack and IPL checked. No full-RAM write oracle; only selected output fields plus address guard. No physical sampling, temperature engineering units, output driving, interrupts, EEPROM or full Reset/First Main claim. The slice starts from a supplied fixture, not a snapshot from the previous composition. G extra call at D6B6 and final analog acquisition are not executed. PCI initialization gap remains separate.

| MAP raw (hex) | AI/AJ/F primary/secondary | G primary/secondary |
|---|---|---|
| 00 | 15/09 | 03/01 |
| 7F | 8E/3A | 80/35 |
| FF | FF/69 | FE/68 |
| C8 | D4/57 | C8/52 |

AI/AJ/F raw scaling uses constant multiplier F4 and offset 15DC. G exact ROM bytes at 7000–7002 are FC034A (multiplier FC, offset 034A). Both selected secondary scales use 69 with rounding. These are digital codes, not calibrated pressure. Both families have the same selected ECT/IAT threshold behavior. G additionally publishes initial TPS copy and selected auxiliary RAM word; assertions use exact G offsets. Delay arguments remain 3000/15000, while completed double-reacquisition uses 165278 G instructions versus 148785 AI/AJ/F, not a measured timing ratio.

Reused prior AH startup ADC 5 expected outcomes and four-ROM initial Reset 64 outcomes without rerun. Source bank0 reviewed at pinned AI 11ee87b1dd371da1cf9bb6922b3895cc985c04b7, F 0e75dba4e18e598fde263433f114903218c996e6, G 09b7d689212daf6cd42c8d53485a6d8fe502b3c0; AJ exact binary decoded and executed. No firmware/core/calibration/CI/hardware/common registry changes.

Local evidence, not uploaded here:
- b04_four_startup_adc/b04_four_startup_adc_initial.py SHA-256 1d74093884da014be326093f01845c4fe663ae04a8b9d2f0cc92bcd551bd96c4.
- b04_four_startup_adc/b04_four_startup_adc.py SHA-256 587e6c567d0c7715faf42e9253e99b4dcec85e427fc51476898b866a02b658a5.
- B04_FOUR_STARTUP_ADC_INITIAL_2026-12-10.log SHA-256 ecef2cbbd215bd51e9350bd936929e9bf4ce54fa9e90e186e4286d83e53855b3 (exit 1 after 18 successful outcomes).
- B04_FOUR_STARTUP_ADC_G_TAIL_2026-12-10.log SHA-256 6830b6f17989f8e6e0594075616537749df0ec8363267ee36c628d322438e6be (exit 0, two remaining outcomes).
Final full runner not rerun. Next ordinary temperature conversion and remaining startup acquisition/PCI boundaries; group 05 owns peripheral semantics, group 01 central registry. B03/B04/S01 OPEN.

# B04 four-ROM event initialization — 2026-12-11

Evidence ID B04-FOUR-EVENT-INIT-20261211. Group 04. Main ff8f9b5327ed5ec8ecf6418742921032935b0592; group base 0a0626280116a3ed92458d89226e7dc8e122a48e. Python 3.13.5, isolated local execution of original ROM bytes, no live I/O. Exact model Git blobs verified: cpu16sim.py 6d3b53e241085d4f686af59a06cb5a3c05315d37, cpu16.py 9da4a5068bda97cd35f7b0f7556c166edeee2085, cpu16_isa.json 7cc7427ae08bd042e4ec007aab8f3458257d5742.

| ROM | SHA-256 | Cases | Instructions | Start to exclusive stop |
|---|---|---:|---:|---|
| 05269833AI | 37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd | 1024 | 57908 | D9F6–DA8C |
| 05269834AJ | 936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3 | 1024 | 55316 | D9F6–DA8C |
| 05293190AC | f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea | 1024 | 60980 | D9F6–DA92 |
| 05032017AA | 0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4 | 1024 | 43680 | DA2A–DAC0 |
| Total | | 4096 | 217884 | |

Actual local process EXIT=0; 4096/4096 expected outcomes. Per ROM 256 ECT codes x four RAM seeds (00/55/AA/FF), paired CrankIsrFlags byte via four bijections. Not full Cartesian matrix. Verified original stock event-layout and flex gates, actual EmptyHook and Lookup2D calls, independent descending integer lookup arithmetic, all RAM outside upper 32 stack bytes, original FLASH equality, stack balance and IPL7. Address guard admits ROM/RAM reads and RAM writes only. All four RpmEventFilter 26, resulting weight 0D00 and complement 7300. G event state RAM offsets shifted. 4096 calls each of EmptyHook and Lookup2D; 2688 temperature comparisons admitted HotRestart gate, not a count of actual engine starts. F only has extra CrankIsrFlags mask; 1008 changed values. ResetCoolantFuelInit point counts AI/F 3, AJ 2, G 1; G constant zero in selected stock lookup. No physical fuel delivery, timing, actuation or calibration recommendation.

Source review at main: AI bank0 11ee87b1dd371da1cf9bb6922b3895cc985c04b7; F 0e75dba4e18e598fde263433f114903218c996e6; G 09b7d689212daf6cd42c8d53485a6d8fe502b3c0. AJ separate source absent at expected path; exact ROM decode and execution used. An exploratory decoder display initially used nonexistent Insn.length attribute; corrected to Insn.size before qualification, no scenario executed by failed inspection. No failed qualification or repeated successful cases.

Prior AH startup TPS 256 full slices and 65536 TPS matrix cases, AH pre-main 1024 table cases, AI/AJ/F/G 1280 TPS/BARO cases reused as prior evidence, not rerun. New slices begin with supplied RAM, stop before CalcDeadTime; do not establish continuity from previous TPS/BARO or complete Reset-to-Main. Group 05 owns shared model; group 01 common registry. No firmware, calibration, core, CI, hardware or common registry changes.

## Local primary evidence (not uploaded in this commit)

- b04_four_event/b04_four_event.py SHA-256 c81d605ea53339d5e5aa9079a5302562ca8bf9ff70da1694899decafe0d73974; Git blob e69e4bfa6193423b2e24ef7307352d94e17aa33b.
- B04_FOUR_EVENT_2026-12-11.log SHA-256 2baef8c343a60c894c7da7b5bfd0ed6a3b409ff0b60ed22cdf6c493c3b25182d; Git blob 02a5cea38d598a01cada68b12484ce8ce782e076; 4110 lines; EXIT=0.

Replay with exact three core files beside runner and owner-supplied private ROM paths in AI AJ F G order. No ROM publication. Next: independently qualify remaining ordinary startup calculations and later initialization boundaries; no matched EEPROM, peripheral timing, First Main or full lifecycle claim. B03/B04/S01 OPEN; physical DEFERRED.

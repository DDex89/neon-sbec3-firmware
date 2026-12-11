# B04 four-ROM auxiliary temperature startup — 2026-12-11

Evidence ID B04-FOUR-AUX-TEMP-20261211. Group 04. Branch starting commit 918cd03adc2725548587be5aff7732697092bc04. Current main ff8f9b5327ed5ec8ecf6418742921032935b0592; three CPU16 component blobs and AI/F/G bank0 blobs checked unchanged against previous main 443f7d9afa8c28fd87615e26b569e6d2b9f24ce8. Exact original 262144-byte ROMs, Python 3.13.5 local instruction-model execution. Core pins cpu16sim.py 6d3b53e241085d4f686af59a06cb5a3c05315d37, cpu16.py 9da4a5068bda97cd35f7b0f7556c166edeee2085, cpu16_isa.json 7cc7427ae08bd042e4ec007aab8f3458257d5742.

| ROM | SHA-256 | Cases | Instructions | Lookup calls |
|---|---|---:|---:|---:|
| 05269833AI | 37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd | 524 | 84415 | 1000 |
| 05269834AJ | 936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3 | 524 | 84415 | 1000 |
| 05293190AC | f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea | 524 | 84415 | 1000 |
| 05032017AA | 0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4 | 524 | 84415 | 1000 |
| Total | | 2096 | 337660 | 4000 |

One actual local process EXIT=0. Per ROM 512 paired raw combinations (AC raw, 255-raw battery, for each of two supplied markers 4AB5/4AB6) and 12 boundary controls for three other markers. Not a full Cartesian input matrix. Exact Lookup2D call addresses, table and input, independent ascending/descending interpolation, expected RAM outside top 32 stack bytes, unchanged FLASH, stack pointer and IPL7 checked. Address guard admits ROM/RAM reads and RAM writes only. 88 AC default and 104 battery default outcomes; 1024 stops before IacResetBaro call, 1072 skip it. AI/AJ/F D8D6 to D96E (call boundary) or D972 (skip); G D914 to D9AC or D9B0. IacResetBaro not executed. Supplied initial fixture, not continuation from prior temperature slice.

All four images contain same selected table data: AC [(9,0),(240,255)], battery [(0,213),(47,173),(75,158),(100,148),(130,138),(160,128),(189,118),(222,103),(241,88),(255,71)]. AI/AJ/F table addresses 7095/7061; G 70BF/708B. AC valid inclusive 3..250, default E0. Battery valid inclusive 5..250, default BE. Digital codes only. Stock options exclude alternative battery curve, battery thermal model and C18 PWM initialization in all four images. G distinct RAM offsets verified. No ROM modification or alternate calibration test. Cold marker updates battery model value; other supplied markers retain it. No EEPROM or physical device I/O. No actual timing, full Reset, First Main or hardware qualification.

Prior AH 524 auxiliary temperature cases and four-ROM 4152 ECT/IAT cases reused without rerun; no aggregate unique-coverage claim. Group 01 owns registry, group 05 owns peripheral model. No core, firmware, calibration, CI, hardware or common registry changes.

## Primary artifacts (local, not uploaded in this commit)

- b04_four_aux_temp/b04_four_aux_temp.py SHA-256 a1bd388068a5233b553b46a58c3c8f90958a22e31601bc53719d3cb8a772dfb4, Git blob 12f1efbb6798d8701e24cfcb974b6bf02d4dd935.
- B04_FOUR_AUX_TEMP_2026-12-11.log SHA-256 581089207d7c7c847eb11cbc64de6398def015c210d956d2aaea6fd5afce6115, Git blob e18dc60f952fb53190a71b57b146eae26b8e8b0e, 2114 lines, EXIT=0.

Replay: python b04_four_aux_temp.py PATH_AI PATH_AJ PATH_F PATH_G, with the three pinned model components next to runner. No ROM publication. Next: selected ordinary post-temperature startup parameters and TPS/BARO, retaining separate pending acquisition/EEPROM and IacResetBaro boundaries. B03/B04/S01 OPEN; physical DEFERRED.

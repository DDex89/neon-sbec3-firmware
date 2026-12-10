# B04 four-ROM startup ECT/IAT conversion — 2026-12-11

Evidence ID B04-FOUR-STARTUP-TEMPERATURE-20261211. Group 04. Stock main pin 443f7d9afa8c28fd87615e26b569e6d2b9f24ce8; group base d0f044d3d003663861d1382a37d003cb76754334. Actual isolated local Python 3.13.5 execution. Original ROMs 262144 bytes each verified by SHA-256. CPU16 model 6d3b53e241085d4f686af59a06cb5a3c05315d37, decoder 9da4a5068bda97cd35f7b0f7556c166edeee2085 and ISA 7cc7427ae08bd042e4ec007aab8f3458257d5742 verified at execution.

| ROM | SHA-256 | Cases | Steps | Lookup2D calls |
|---|---|---:|---:|---:|
| 05269833AI | 37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd | 1038 | 201302 | 3912 |
| 05269834AJ | 936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3 | 1038 | 201302 | 3912 |
| 05293190AC | f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea | 1038 | 201302 | 3912 |
| 05032017AA | 0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4 | 1038 | 228242 | 3912 |
| Total | | 4152 | 832148 | 15648 |

Final actual process EXIT=0. 1024 complementary ECT/IAT pairs per ROM (raw,255-raw, all four range-bit combinations) and 14 paired controls, not full Cartesian ECT/IAT matrix. Actual original Lookup2D executed at each call; expected table addresses and inputs, independent integer interpolation, full RAM outside top 32 stack bytes, stack pointer, IPL7, read-only supplied IoCtl12 byte and unchanged FLASH checked. Guard admits ROM and RAM reads plus the one supplied I/O byte, RAM writes only. Starts D83C stops D8D6 AI/AJ/F; G D87A–D914. Not continuous from earlier ADC slice; no hardware or EEPROM interaction. 480 ECT default outcomes, 480 IAT default outcomes, 32 cases meeting both HotStart comparisons, 44 with final bit set including retained preexisting state.

All four original hot/cold records contain identical points. Hot: (66,255),(87,241),(197,181),(255,141). Cold: (0,211),(83,171),(215,120),(230,110),(241,100),(246,94),(255,73). Valid raw 26..252 inclusive, default 174. HotStart thresholds both 255. Output codes not physical temperature or RPM. ResetCoolant2 / IdleRpmRefStart: AI/AJ/F 13/255 (constant); G 255/10..19, with IdleRpmRefStart record (99,19),(210,10) and descending integer interpolation. G shifted RAM offsets accounted for independently. Actual source and original binary include TBA before ResetCoolantInit2 lookup, unlike previously observed AH input dataflow. Initial oracle incorrectly reused AH raw fault input; first case failed before any PASS. Corrected only oracle to use published ECT for both startup lookups. Initial failure retained separately. No successful cases rerun.

Bank0 sources AI 11ee87b1dd371da1cf9bb6922b3895cc985c04b7, F 0e75dba4e18e598fde263433f114903218c996e6, G 09b7d689212daf6cd42c8d53485a6d8fe502b3c0 reviewed at Stock pin. AJ exact binary independently decoded and executed. Prior AH 1038 temperature cases, four-ROM initial ADC 20 outcomes and initial Reset 64 cases reused as separate evidence, not rerun. No combined unique-coverage claim. Intermediate startup acquisition, output/EEPROM setup and other procedures remain open; no complete Reset-to-First-Main. Group 07 owns general sensor semantics, group 05 timing/peripheral model, group 01 shared registry.

## Local artifacts (not uploaded here)

- b04_four_temperature/b04_four_temperature.py — SHA-256 54caddb5ac095908e3d83bea0e8fb1fe70c2a7beb5604be2d9d5031780dadaa1; Git blob a5e2815979522de8f764cea11e269717be581757.
- B04_FOUR_TEMPERATURE_2026-12-11.log — SHA-256 01244c70d09d5e580e348df07d5acace0ffe6624f49c8efad042f0640c199a4d; Git blob 0b8a0678752ac0bbe9418797438db4370dd3d303.
- b04_four_temperature/b04_four_temperature_initial.py — SHA-256 4b07a78d482fbe5e73e098e213b63df3c732ec406275fc965f0e3c6fb9a0d0f9.
- B04_FOUR_TEMPERATURE_INITIAL_2026-12-11.log — SHA-256 ac8ffaeaddb5e3388e155634bf3b01feaae556f1ceeec4bde1d01806b3a0f508; EXIT=1 before successful cases.

Replay with the three pinned core components alongside runner: python b04_four_temperature.py PATH_AI PATH_AJ PATH_F PATH_G. No ROM, firmware, calibration, core, CI, hardware or common registry edits. Next: AC sensor and battery-temperature initialization, and ordinary remaining acquisition; keep G-specific dataflow distinct. B03/B04/S01 OPEN; physical DEFERRED.

# B01 EEPROM 15C02 — verification/readback recovery intake (2026-12-12)

Owner-run 12/12 directed PASS, zero fail/blocked, scoped to directed offline recovery with a fresh synthetic request. Intake base 2f0578146d6f91f075963cb9b270cc9abdadba2a, main 35837c85ba4ac53a92dad7a71772edfdd5b27ca6 (ahead 7, behind 0). ReCore runtime pin 4a426d6b0c7ed3193f4f6c0f95e2f3a85dce7e2b, WSL2 Linux 6.18.58.1, Python 3.14.4.

Archive B01_EEPROM_15C02_VERIFICATION_RECOVERY_20261212_165924_903878.zip, 21595 bytes, SHA-256 9f18d7fb18036b5f207dfbcf43282bc17079fe04b29b438311f7d5318e2f2c62. Direct local CRC 6/6, member SHA-256 5/5:
- runner.py 5412bc6c65f0bddd65e562791003446902e8cad7b75af0e96311caea8dc074d0
- summary.json 0c964af53c8269b3b0afb1c23802e985235fb2e6b168822fa49310e34339a4af
- cases.json 019b8c6f9e588238dea1ade0957a8050d64c470b0eda714506b96d2b55159b9c
- full.log 7a331f90b49d81a36bd0bf14f173f11670cea1259bc53432f934fc11fb1b00c0
- source_manifest.txt 0d5b36cf56f4cf45572d1ef0c15e9882686d081972136ca6e19783f3b756b863

Runner compile-only PASS. Manifest 399 entries, remote pinned tree 399 non-tree entries, four matching blob identities independently checked: fixture ae373c92f19b8847088bc536e84304818f7b747c, CPU 9da4a5068bda97cd35f7b0f7556c166edeee2085, frames 2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7, simulator 6d3b53e241085d4f686af59a06cb5a3c05315d37. Full per-path comparison not done.

|ROM|Owner-reported SHA-256|Mismatch / Busy / Timeout|
|---|---|---|
|04887050|4d564f3b3a49b4e3eba838562c7001fe5fa10b82756cf4e57aae0019ed3138ef|1/1 / 1/1 / 1/1|
|04887051|5bcb410b08030ba24973e72e352bfb7e1b456b28546cecba8d1de40c32aba8ec|1/1 / 1/1 / 1/1|
|05293013AC|e2cd98527a32d0618d0c3f0bc0b637440d3a10e3447f93a51ae2fff49e539f23|1/1 / 1/1 / 1/1|
|05293014AC|504d2b0cd16be82dc8590188b55885e74e5107e45736d8d2d40fead4c373b487|1/1 / 1/1 / 1/1|

12 distinct ROM/scenario keys within package. All 12 JSON case records exactly equal structured log rows. Independent host audit of all 108 recorded stage rows / 864 field comparisons: PASS. Device digests independently reconstructed from documented synthetic initial fixture, first and second word changes, matching all 108 stage digests. 24 observed modeled programs, four report calls (one per mismatch case), no additional report in recovery. Busy and timeout preserve initial mirror at first readback. Mismatch preserves mirror at verification; subsequent available readback publishes first byte only. All 12 fresh directed recovery requests complete with final mirror and modeled device word equal. Not an automatic retry, natural producer or full restart qualification. Report entry does not prove stored DTC. Raw ROM absent, no fresh independent ROM rehash. No independent CPU re-execution, no physical device or persistence test.

Local 15C02 scoped CLOSED. Directed task executions 15098 + 12 = 15110 reported, not globally deduplicated states; independent histories unchanged 417 (148 B01 +269 B02). Group 01 owns common registry. Recovered B01/B02 evidence appeared in current branch since earlier intake; reconcile that before choosing new scenarios. No firmware, calibration, emulator or shared registry changes.

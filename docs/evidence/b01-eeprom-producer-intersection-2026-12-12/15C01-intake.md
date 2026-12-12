# B01-EEPROM-15C01 — owner-run intake (2026-12-12)

**16/16 directed native PASS, 32 modeled transactions. CLOSED only for the selected nominal serialization fixture.** Natural producer admission, competition, interruption and warm restart remain OPEN. No independent full-history increment.

Stock intake base a4d800110bf82cc72a7745416810c3684a0f8cda; main at inspection 35837c85ba4ac53a92dad7a71772edfdd5b27ca6. Runtime uses ReCore pin 4a426d6b0c7ed3193f4f6c0f95e2f3a85dce7e2b, not current Stock. Owner Python 3.14.4, Linux 6.18.58.1 WSL2 x86_64 glibc2.43.

Archive B01_EEPROM_15C01_DIRECTED_SERIALIZATION_20261212_164616_911210.zip SHA-256 f3c3fc8e35533bf91f0c824f7357aa9b70966251510a8f8cf01e57a753f02556. Direct local inspection CRC 5/5, declared SHA-256 4/4 match:
- summary.json 97f0b950cfb4f37e8c26e960758cbe358da3799c2df5595165b4b309608592a0
- cases.json 0de496b345fdb372fc6e3c5c0d2c977292e3f2e179a8955dd8e38af0ea0edfbb
- full.log b1c6e0ab585b28b1b965912381156a3fdacee9be6f15a33e6d11ca33de41ca50
- source_manifest.txt 0d5b36cf56f4cf45572d1ef0c15e9882686d081972136ca6e19783f3b756b863

Manifest 399 entries, remote pinned tree 399 non-tree entries, matching count; independently compared four Git blob identities: fixture ae373c92f19b8847088bc536e84304818f7b747c, tools/cpu16.py 9da4a5068bda97cd35f7b0f7556c166edeee2085, tools/cpu16frames.py 2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7, tools/cpu16sim.py 6d3b53e241085d4f686af59a06cb5a3c05315d37. Full per-path remote comparison not performed.

|ROM|Reported SHA-256 (owner rehashed)|Cases|Transactions|
|---|---|---:|---:|
|04887050|4d564f3b3a49b4e3eba838562c7001fe5fa10b82756cf4e57aae0019ed3138ef|4|8|
|04887051|5bcb410b08030ba24973e72e352bfb7e1b456b28546cecba8d1de40c32aba8ec|4|8|
|05293013AC|e2cd98527a32d0618d0c3f0bc0b637440d3a10e3447f93a51ae2fff49e539f23|4|8|
|05293014AC|504d2b0cd16be82dc8590188b55885e74e5107e45736d8d2d40fead4c373b487|4|8|

All 16 ROM/value-pair keys distinct within this package; four patterns per ROM: 7BD4/26E1, 26E1/7BD4, 1234/5678, 5678/1234. Independently checked all 160 recorded state rows against nominal five-stage expectations: request, program, verification, first byte mirror, second byte mirror. Program count increments once per transaction; zero observed fault reports; old mirror preserved until readback; both final mirror and modeled device equal requested word. A cursor sequence 94/96/98 decimal, B 90/92/94 decimal; no extra program during mirror publication. Neighboring state and complete device write-scope assertions reported PASS by original runner, but archive does not contain full byte snapshots for independent recheck.

Synthetic initial RAM/device and directly seeded request, nominal device replies. No natural producer admission claim. Original runner supplied in chat, not included in result ZIP; exact runner hash therefore unavailable in this intake. Raw ROMs absent from archive, no independent rehash of ROM bytes here. No repeat native execution or physical test. Prior 15082 directed task executions plus 16 = 15098 reported directed executions (not a globally deduplicated state count); independent total unchanged 417 (B01 148 + B02 269). Group 01 to reconcile shared register; no shared register, firmware, calibration or emulator edits. 15B producer inventory and remaining 15C/15D lifecycle qualification stay open.

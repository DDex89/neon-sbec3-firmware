# B01-EEPROM-15C03 — recovered producer deferral, 2026-12-12

**8/8 directed native PASS; original source-acquisition blocker resolved. CLOSED only for selected producer deferral and later admission.** Group inspection HEAD 0b7a6d063734cc6b2a6581f0665cffb523443e55; main 6dfd9ce6ea91d93c33cb6b7814874c309f59d57a. Original blocked intake preserved.

Archive B01_EEPROM_15C03_PRODUCER_DEFERRAL_20261212_231826_747443.zip, 41982 bytes, SHA-256 1b62f4862227afd819b28c406331da3008df01942be10b4627e50465b7a53932. Directly reopened; CRC 9/9, declared SHA-256 8/8, AST parse 3/3. Eight distinct ROM/scenario keys and exact JSON/log equality 8/8. Member SHA-256:
- runner.py c94bf2932915906978d130236cf32fedf768da6ee30815c8d3f7c48fafcaf3ea
- runner_original.py 6a802fec2fe6d8b474bf139fa8af7127e4b2a48aeb94812bcfb817bf135bbcd5 (matches original blocked intake)
- recovery.py c523a72927a15c3a118766c33fbf0d31898fe0d768e82a10ab29b64eedbcb79d
- expected_manifest.txt and source_manifest.txt both 0d5b36cf56f4cf45572d1ef0c15e9882686d081972136ca6e19783f3b756b863
- summary.json 3e30cd0ca4151c9183088c02a5f9c888ef3e0b2ed9eaa7c57facf1d80f75879c
- cases.json afd6a50d7ee2d76f31bbb21144b751678a6fa9ed65029c35a59605ef2bd7a671
- full.log 1ecd1187d29fab76df59272726582bb23afe24c5d800dea714c5aaf81fae4783

ReCore runtime pin 4a426d6b0c7ed3193f4f6c0f95e2f3a85dce7e2b; owner Python 3.14.4 WSL2 Linux 6.18.58.1. Recovered source by remote Git fetch after rejecting a nonidentical local source directory. The two 399-path manifests are byte-identical to each other, and their SHA-256 matches prior 15C01/02. Four selected manifest blobs independently confirmed against pinned GitHub paths: stock_vss_eeprom_audit.py ae373c92f19b8847088bc536e84304818f7b747c; cpu16.py 9da4a5068bda97cd35f7b0f7556c166edeee2085; cpu16frames.py 2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7; cpu16sim.py 6d3b53e241085d4f686af59a06cb5a3c05315d37. Full independent remote verification of 399 paths not performed. Original and recovered runner capture/run_case function ASTs identical; text diff limited to acquisition/search/output packaging. No archived code executed by reviewer.

| ROM | Owner-rehashed exact SHA-256 | Before program | Before verify |
|---|---|---|---|
|04887050|4d564f3b3a49b4e3eba838562c7001fe5fa10b82756cf4e57aae0019ed3138ef|PASS|PASS|
|04887051|5bcb410b08030ba24973e72e352bfb7e1b456b28546cecba8d1de40c32aba8ec|PASS|PASS|
|05293013AC|e2cd98527a32d0618d0c3f0bc0b637440d3a10e3447f93a51ae2fff49e539f23|PASS|PASS|
|05293014AC|504d2b0cd16be82dc8590188b55885e74e5107e45736d8d2d40fead4c373b487|PASS|PASS|

Independent host oracle: 56 stage rows, 9 field comparisons per row = 504/504 PASS. Reconstructed full synthetic 512-byte device hashes before/after original program match every row. Eight modeled original programs and zero report calls. Occupied entry and deferred snapshots identical in all eight cases; original request is not replaced. Mirror sequence 3A6C -> 7B6C -> 7BD4. Deferred SRI producer admitted when revisited; its own programming is not executed in this matrix. Latch retention, transfer equality and full byte write scope are runner assertions (not all raw states/transfers serialized). Raw ROM bytes absent; no fresh independent ROM rehash.

15C03 source acquisition BLOCKED resolved; do not repeat the eight cases. 15C01+02+03: 36 directed cases. Directed execution ledger 15194+8=15202; independent historical 417 unchanged; no globally deduplicated coverage increment. Next distinct gap 15D02B held key-off with nominal device first, then modeled unsuccessful/partial persistence separately, without repeating early nominal 15D02A or 15D01 selected slices. Natural full producer scheduling, deferred request completion across key cycle, other producer classes and physical EEPROM remain OPEN. No firmware, calibration, emulator, CI or common register edits. Group 01 owns central registry.

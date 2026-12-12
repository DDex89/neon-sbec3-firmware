# B01-EEPROM-15D01 — directed interruption and reset-slice readback intake (2026-12-12)

**72/72 directed native PASS, 36/36 prefix trajectories. Scoped CLOSED; full continuous shutdown/reset/rekey OPEN.** Inspection group HEAD 8340bf1265f631340e64a765932b34aed6fdc915, main 6dfd9ce6ea91d93c33cb6b7814874c309f59d57a. Runtime ReCore 4a426d6b0c7ed3193f4f6c0f95e2f3a85dce7e2b, Stock 804af3afbc053940aba680dd3c234df2c558ce55; owner Python 3.14.4.

Original B01_EEPROM_15D01_20261212_205246_856490.zip (23265 bytes), SHA-256 5010e69990efad92dcb4f0bab63a126c02fda4d56b1f7e5196333bf283160316. Reopened directly; CRC 5/5, declared SHA-256 4/4, Python AST parse PASS. Member SHA-256:
- result.json 54d2668d7ae94d2aecf6ab49423efb36aeb558fd33cf3507ca8e3dc7f982e071
- source_manifest.json 62f4ba0ce7193854665ba3f2ef5a0451160d899914aad0f1c5c1ebdff52eefc1
- full.log bd454a758afd99e082ece5a82d5a04ef75aabc6980c3efe40c9e822eec46bd26
- runner.py 0a2c9e386bc3667c038ef97fba7d80be4c74a64aeda861ca9770647ac0902cbb

Runner Git blob 0399924636788fdbb84354defa0fe71b5317e1c9 exactly matches publication 0cca4dbbcd38ad7ec7ea8c98a554576eaf166069. Manifest has 266 ReCore + 291 Stock source records; five ReCore pins and four overlapping Stock CPU/ISA pins match prior individually fetched identities. Full independent remote comparison of all 557 source paths not performed. ROM identities below reported rehashed by owner; raw ROMs absent. 05293013AC reconstructed from pinned Stock with reported exact digest; three others supplied locally.

| ROM | Reported SHA-256 | Prefixes | Recovery cases |
|---|---|---:|---:|
|04887050|4d564f3b3a49b4e3eba838562c7001fe5fa10b82756cf4e57aae0019ed3138ef|9|18/18|
|04887051|5bcb410b08030ba24973e72e352bfb7e1b456b28546cecba8d1de40c32aba8ec|9|18/18|
|05293013AC|e2cd98527a32d0618d0c3f0bc0b637440d3a10e3447f93a51ae2fff49e539f23|9|18/18|
|05293014AC|504d2b0cd16be82dc8590188b55885e74e5107e45736d8d2d40fead4c373b487|9|18/18|

72 distinct ROM/cut/mode keys, all structured log rows exactly equal JSON cases. Independent documentary oracle reconstructed full 512-byte synthetic device content for each cut from ring seed and fill, checked all 36 prefix digests and all 72 suffix digests. 360 prefix field comparisons (10 each), 648 suffix field comparisons (9 each), total 1008/1008 PASS. Counts: 16 modeled programs in distinct prefixes; 108 prefix transfers and 324 suffix transfers. No recovery programs or report calls. Cleared/retained mirror modes 36/36 each. No fresh model execution by reviewer.

| Cut | Modeled stored word | Mirror before recovery | Both suffixes final mirror |
|---|---|---|---|
| requested / enable pending / program pending | 3A6C | 3A6C | 3A6C |
| supplied high-byte only | 7B6C | 3A6C | 7B6C |
| supplied low-byte only | 3AD4 | 3A6C | 3AD4 |
| program complete / verified | 7BD4 | 3A6C | 7BD4 |
| first mirror | 7BD4 | 7B6C | 7BD4 |
| fully mirrored | 7BD4 | 7BD4 | 7BD4 |

The mixed persistent words are supplied model outcomes, not physical programming evidence. Recovery starts a new CPU fixture, executes selected reset branch and two queue readback calls with supplied cursor admission. It is not an automatic retry, full continuous warm rekey, or natural producer reachability proof. No firmware/calibration/emulator/CI changes. Separate parallel 15C03 intake reports 8 BLOCKED before CPU execution due to fetch exit 128; not closed by 15D01. Reuse 15C01/02 and 15D01 without replay. Next: resolve blocked 15C03 source acquisition independently; 15D02 continuous lifecycle acceptance remains OPEN, with actual admission and model compatibility gates. Historical independent credit 417 unchanged; reported directed suffix pass ledger 15110 + 72 = 15182, not globally deduplicated states. Prefix count separate; additive independent credit zero. Group 01 owns shared register.

# Group 04 — AH Crank/Purge evidence recovery and original input receipt

Evidence ID B04-AH-CRANK-PURGE-RECOVERY-20261215. Publication f14dadae3d3a73d8d71a1bef56d83e4aef391487. Owner supplied two identical copies of the report and one primary log. Independently computed SHA-256 from mounted original bytes, checked against historical index and report respectively. Both original files archived without edits; remote Git blob identities independently confirmed. Only the two evidence files were added in the publication commit.

| Original | Bytes | SHA-256 | Git blob |
|---|---:|---|---|
| [Report](B04_AH_CRANK_PURGE_2026-12-10.md) | 4688 | 6045f3f5c830f1c677c53fffe0aa69997c09c7d97984341a9dfa2af7a9a27768 | 997f5857720d46760ac56cfe3493865bf9067cf9 |
| [Log](B04_AH_CRANK_PURGE_2026-12-10.log) | 37147 | b5583a777b357abb5e8105fb374662af1652bb72adb4fff788f57aec02c31596 | 6a1941e1eaf166c9089b4f57fd4339256400399e |

Local independent parser: 528 PASS rows, 528 distinct printed scenario keys, 744870 reported steps, 80512 modeled polls, all per-row segment sums match. All four segment totals match the historical report. Report/log recovery CLOSED; original runner identity not verified. Historical result only, no new execution or coverage credit, no new physical or full lifecycle qualification.

Original input receipt: SBEC3-S01-RING-IRQ-evidence.zip, 3188299 bytes, SHA-256 3377e7a52cd9e51bcbefa98cac34df98d3c1317bccebc0cd1574cef6ce2b4f54, all 64 member CRC checks passed. All seven original FLASH images in the archive match the published ROM inventory by size and SHA-256, including both B03 images 05007038 and 05293148AA. Separately supplied 05007038_98A(1).bin also matches 05007038 inventory. This supersedes missing-original-input statements in earlier group 04 documents. No claim of verified paired EEPROM or of execution of archive contents.

The binary archive includes original Chrysler FLASH images; the public repository NOTICE and roms/README.md exclude distributing them. Original binary archive and standalone FLASH remain local; private archive publication pending placement authorization/access. No firmware, shared model, CI, main or central register modifications. B03/B04 lifecycle OPEN, physical DEFERRED.

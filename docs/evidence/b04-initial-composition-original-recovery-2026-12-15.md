# B04 — exact initial composition package recovered

Evidence ID B04-INITIAL-COMPOSITION-ORIGINAL-RECOVERY-20261215. Group 04. Input 61da9085df5fe71067b4ef6e8c2711cc7d56561d. Supersedes the missing-package status in [recovery audit](b04-initial-composition-recovery-audit-2026-12-15.md).

Owner provided B04_FOUR_INITIAL_COMPOSITION_REPLAY_2026-12-10(2).zip. Local Python opened the mounted original directly. Size 25063 bytes, SHA-256 6d101f400229f193e71c505f9fba641df7c635844d4063d673f5230878cbc3d7, exact match to [historical report](../en/b04-four-initial-composition-2026-12-10.md) blob 40430f3d2b12bfff6d460ee834c5767fca0ee2a4. CRC 9/9 PASS. No original ROMs in package. No archived code executed.

| Member | Bytes | SHA-256 |
|---|---:|---|
| b04_four_initial_composition.py | 5981 | ae31fc0dbdfd392e9d103e33a0676e2e42eae3b8fc1702ea42ab77a179da606a |
| b04_four_setup.py | 5063 | d51ec4a2634694a96c89e2f0e7cd98ec5c198c04e4fdc4a37d3bf4ae7ffb0571 |
| b04_four_io_composition.py | 4989 | bab3cae036e8256d3781d71c53b3d81a987df8fd139e5793df76188d658b246b |
| b04_four_qspi.py | 4075 | b9f3f54d66d2752355ace223742cbfab4f8ce5912a2b2681c736b9a91b88edd5 |
| cpu16.py | 3471 | b4f2055a5c6beb8e3e8428bfd698806967778ee0251c32931803bf4dd173554b |
| cpu16sim.py | 24704 | 4b9a98a78d52b0a02cd6a5a7200fe2e5973cbe0cc2c93040f11a635a97d76639 |
| cpu16_isa.json | 61946 | 5bf6ed07b3119568add9095577be23844a4555117dd4c9e6c635612e68f6b6b3 |
| execution.log | 22207 | 85c17c6c587aa5491973949b1b6dcba1c084c14c69511ddf35f33842faf2bf57 |
| README.txt | 263 | 4795197ea0307568b99c1c02532a7bcb8f3b6cdda4a3de7e1c7731217fc53f00 |

Original runner and log Git blob identities 5c1edc817b25f0fbe8460e01adccc35b2bc7fa57 and 199c186ca740541f1e3dd8d4f0808291f20824dc match historical report. All six supporting source/model blobs calculated locally from the actual archive bytes match the current branch's corresponding GitHub file metadata. Thus no model drift in the reviewed package dependencies.

Independent local Python parser read all 77 log lines, validated 64 distinct PASS keys, 320 recorded strictly ordered checkpoints with final checkpoint before reported endpoint, and recomputed every per-ROM subtotal and grand total. Explicit historical EXIT=0.

| ROM | Warm | Cold prefix | Reported steps |
|---|---:|---:|---:|
| 05269833AI | 8 | 8 | 126928 |
| 05269834AJ | 8 | 8 | 126960 |
| 05293190AC | 8 | 8 | 126928 |
| 05032017AA | 8 | 8 | 126912 |
| Total | 32 | 32 | 507728 |

Also independently summed: 47360 checksum reads, 256 RSR reads, 256 bus reads, 96 modeled transfers, 8288 polls, 32 expected timeout observations, 124896 writes. All match historical report. Historical selected initial Reset composition primary evidence now verified; local original package recovery CLOSED. This is not a new CPU run or new unique coverage; no paired EEPROM, actual peripheral timing, full startup or HIL qualification.

Publication: this manifest and recount only. Direct git ls-remote failed DNS resolution for github.com in this environment; binary ZIP and exact runner/log payloads have not been transferred to GitHub in this pass. Preserve original ZIP without repacking. Remote primary package publication remains OPEN. No firmware, calibration, shared model, CI, main, other group or central registry modifications.


## 2026-12-16 — original primary publication CLOSED

Evidence ID B04-INITIAL-COMPOSITION-PRIMARY-PUBLICATION-20261216. Owner PowerShell receipt B04_INITIAL_COMPOSITION_PUBLICATION.json (1385 bytes, SHA-256 ee92eda2a109a185b181d951bdf08a91edfc170fd5080fecf33ee4bf2fa01cb4) parsed locally. Receipt reports PUBLICATION_COMPLETE, native_runs=0, three verified files, commit c168c9af4e7663313d3c449915dc054f2fff3fff. Independent connector comparison against parent be33edbd7ac30d2b65d609516d7ff9688f7ae816 confirms exactly three added paths and no other changes. Current branch HEAD matched the receipt before this update.

Retrieved all three remote files using base64 encoding, decoded the actual bytes and independently computed SHA-256 (implementation self-test on abc passed). All three original recorded digests and Git blob identities match:

| Original payload | Bytes | SHA-256 | Git blob |
|---|---:|---|---|
| [Original ZIP](b04-initial-composition-original-recovery-2026-12-15/B04_FOUR_INITIAL_COMPOSITION_REPLAY_2026-12-10.zip) | 25063 | 6d101f400229f193e71c505f9fba641df7c635844d4063d673f5230878cbc3d7 | 5fceb4e1e025a36bba6cca798716aaba6ef11193 |
| [Original runner](b04-initial-composition-original-recovery-2026-12-15/b04_four_initial_composition.py) | 5981 | ae31fc0dbdfd392e9d103e33a0676e2e42eae3b8fc1702ea42ab77a179da606a | 5c1edc817b25f0fbe8460e01adccc35b2bc7fa57 |
| [Original log](b04-initial-composition-original-recovery-2026-12-15/B04_FOUR_INITIAL_COMPOSITION_2026-12-10.log) | 22207 | 85c17c6c587aa5491973949b1b6dcba1c084c14c69511ddf35f33842faf2bf57 | 199c186ca740541f1e3dd8d4f0808291f20824dc |

This supersedes the earlier pending publication status. Original archive recovered and published; remote SHA-256 3/3 and blob identity 3/3 independently verified. Historical 64 selected initial compositions retain their existing scope; no rerun and no additional native coverage. Full Reset-to-First-Main, E2.4–6, matched EEPROM and complete lifecycle remain OPEN. No firmware, model, calibration, CI, main, registry or other-group changes.

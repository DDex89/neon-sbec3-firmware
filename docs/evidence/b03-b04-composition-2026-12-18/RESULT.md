# Group 04 B03/B04 — post-boot EEPROM composition and sibling admission/restore comparison

Date 2026-12-18. Parent group HEAD ce56ad581ae24a95459152b7b60ccb598233b68c, DDex89/neon-sbec3-firmware branch ecu/04-sbec3-stock-b03-b04. Source input 5727a09a52372e7e90ea4d02606fefc776e0c22f. Six independently reconstructed ROMs passed exact SHA-256 and size gates; source and tool Git blob identities recorded in GIT_BLOBS.txt. No ROM or calibration edits.

## 1. Family C B03 candidate: restore -> actual first Main -> producer -> write/verify -> queue -> next producer

Same isolated G05 AUTO_IACK01 core candidate as prior stage, from ECU-Test-Bench branch ecu/05-cpu16-emulator at bf6a804c0e9af3b5ea749ce8025ea31cb3d4ba02. Archive SHA-256 ae7c02999ccef7b735241aca2ebfb582e92fed769d60215e6c6c1f55c4bcc1d3; four core file hash checks and module-origin gate inherited from stock_family_c_g05_restore_candidate.py. Legacy CPU remains unmodified and its cold blocker remains open.

Native Linux Python execution. For each C ROM 05007038 and 05293148AA, warm/selected cold checksum fault, restore success and selected timeout indices 0,2,44,87: reach first Main natively via the rekey/Reset sequence, verify the actual restore request and write prefix, copy checkpoint at first Main. This yields 20 actual preconditions. For each precondition: 4 native NvWriteRequest slots, four data words 0x1234/0x9C3F/0x9C40/0xFFFF (threshold boundary included), 7 first-transfer outcomes:
- normal success, write-enable timeout, program timeout, initially busy then ready, persistently busy, corrupt readback, readback timeout.
- Seed request data/flag only after first Main; invoke actual producer 0x7DF8 with synthetic subroutine call boundary. A competing second producer while pending must leave in-flight address, data and flags intact and retain the second pending request.
- Execute native service 0x1ED14 and queue 0x1EBE0; verify first failure/acceptance, 0x31 pending fault and count where appropriate, actual program payloads, two mapped readback writes and cursor. A failure after synthetic program does not roll back programmed bytes. Fault-free second request then programs the next slot and is read back. Entire model EEPROM compared to expected bytes and full ROM unchanged.

20 x 4 x 4 x 7 = 2240 completed cases; 1600 intended first failures were handled, 640 first successes; 2240/2240 second requests completed. All domains, expected final EEPROM hashes, ordered program payloads, fault and producer guard checks independently verified. No natural Main-loop scheduling claimed: native subroutine entry is deliberate after actual first Main. QSPI ready/status/data and failure injection are fixture policy, not electrical EEPROM timing, atomicity or durability.

Supplement: 20 preconditions x 4 pending-slot modes plus 2 split-state controls = 120 cases. Each of 80 pending cases issues 12 failed native producer/service transactions and a subsequent successful recovery, with free/second/full/age controls. P1696 bit matures on ninth consecutive failure in available pending-slot cases, not in selected full/aged cases; subsequent success does not clear matured fault. 40 split controls reproduce a known sticky split flag at the real OutputTestEeprom and subsequent NvWriteRequest: without native read-helper clear, writes 34 34 at 0xC5; when helper clears flags, writes 12 34 at 0xC4. Observed in the selected restored state on both ROMs; do not infer a physical corruption rate or alter firmware. These are composed fixture results, not new direct-routine domain credit.

## 2. B04 D/E/F/G comparison on unchanged legacy stock interpreter

| Family / ROM | Reset marker commit | Admission / gate entry | Restore rows | Marker tests | Admission tests | Gate tests | Restore tests |
|---|---|---|---:|---:|---:|---:|---:|
| D 05269833AH | 0x0D192 | 0x0DF6E | 101 | 238 | 2048 | 0 | 104 |
| E 05269833AI | 0x0D0EC | 0x0DED0 | 102 | 238 | 2048 | 8 | 105 |
| F 05293190AC | 0x0D0EC | 0x0DEF2 | 105 | 238 | 2048 | 8 | 108 |
| G 05032017AA | 0x0D0EC | 0x0DF18 | 103 | 238 | 2048 | 8 | 106 |

All six ROM builds byte-identical, all four siblings 262144 bytes. Sibling checksum covers RAM offsets 0x000A through 0x02ED, with 0x00F0..0x00FF explicitly zeroed before summation (Family C has smaller and different range). Marker: 14 backgrounds x valid plus all 16 one-bit stored-checksum corruptions; zero, FF, exact 65536 wrap, boundary positions. Admission: 256 delay seeds x reference high-byte values 0,3,4,255 x two key states. Exactly four admissions per ROM. Every row digest independently recomputed from expected endpoint, delay and step count. D selected comparator replay is not credited as novel relative to earlier AH results; report counts are actual executions, not cumulative unique project coverage.

Difference: Family E/F/G include an additional pre-shutdown QSPI gate with a signed SPCR2 check and busy flag. All 8 cases per ROM passed: immediately proceed when sign clear or busy flag clear; hold for 32 iterations when both set (bounded stop before iteration 33); explicit host clearing of busy after 1,2,8,32 polls releases to the post-gate admission PC. D does not have that same gate at admission. G uses RAM offsets 0x0AC1 (reference high byte), 0x0947 (busy), versus 0x0ABD/0x0945 for D/E/F. No real QSPI clock, autonomous progress or interrupt timing proven.

### Restore behavior differs from Family C

Native EepromReadInit direct call on each sibling; map extracted from exact ROM, all table addresses unique. 1 success + timeout at every individual row + all timeouts + preseeded QSPI busy = row count + 3 per ROM. Patterned read data and readiness supplied by synthetic fixture at the native register accesses. All mapped writes and ordered read attempts checked; independent expected value digests verified.

Unlike C, D/E/F/G EepromReadInit does not branch on failure return before storing A. With this exact fixture:
- one timeout: all table entries are visited and written; failed entry gets zero; hardware error flag 0x06B6 bit 1 set; following successful read clears selected transfer flag bit 5.
- all timeouts: all entries written zero, error and transfer flag set.
- preseeded QSPI busy: no read transfer started, but loop writes each EEPROM address high byte into its mapped RAM cell; no simulated timeout error. This is native behavior under explicit seeded state, not a claim that normal Reset can naturally enter this state.
- Family C prior evidence: restore stops at first failure, preserving all remaining mapped cells.

No complete sibling cold/warm Reset-to-Main claim; these are bounded marker/admission/direct restore slices. Additional 9168 marker/admission/gate cases and 423 direct restore cases = 9591 actual B04 executions; comparator D and any historical overlap are not credited as necessarily new. Total this stage 11951 completed case branches across six images, no count inflation from shared prefixes or previous replays.

## 3. Reproduction and handoff

From stock repo root, with pinned inputs and all six images built by tools/build.py:
- python3 -E tools/stock_family_c_restore_write_composition.py <verified G05 AUTO_IACK01 extract>
- python3 -E tools/stock_family_c_restore_pending_matrix.py <verified G05 AUTO_IACK01 extract>
- python3 -E tools/stock_b04_sibling_admission.py
- python3 -E tools/stock_b04_sibling_restore.py
- save their outputs respectively as composition.jsonl, pending.jsonl, sibling.jsonl, sibling_restore.jsonl beside verify_composition.py; execute that verifier to generate summary.json. Raw proof bundle includes all four logs and SHA256SUMS.txt. Scripts import previously published group04 helper modules adjacent in tools/.

Group00/01: candidate and stock results are separate. Group05 candidate integration approval and derivative-specific shared peripheral model remain open; S01/E2.4 complete lifecycle and physical ECU tests not closed. Next: derive native full Reset-to-first-Main fixture per sibling family, then compare EEPROM mapping/producer/write and shutdown/rekey composition. No other branch, common core, firmware, calibration, CI, or main changes.

## Published exact archive

[Base64 archive](04_FAMILY_C_COMPOSITION_B04_SIBLING_20261218.zip.b64) (text transport of exact 160752-byte ZIP, not a modified archive). Decode: `base64 -d 04_FAMILY_C_COMPOSITION_B04_SIBLING_20261218.zip.b64 > 04_FAMILY_C_COMPOSITION_B04_SIBLING_20261218.zip`; expected SHA-256 `075423b75f1fead20158514aa5707efaf617e5df6e8e0c20c505155285a4a6d6`. Full uncompressed logs and manifest are inside. [Summary](summary.json), [source blob list](GIT_BLOBS.txt).

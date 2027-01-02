# Group 04 B03 — Family C rekey window and reset/EEPROM restore composition

Date: 2026-12-18. Group 04 branch ecu/04-sbec3-stock-b03-b04 in DDex89/neon-sbec3-firmware. Parent HEAD 35a6b163d46f69c44a1cf1f1f4110933a0a3b00b. Stock core/ROM inputs pinned at 5727a09a52372e7e90ea4d02606fefc776e0c22f (ten tool and six assembly blob identities from 2026-12-17). Both reconstructed ROMs verified at 131072 bytes:
- 05007038 SHA-256 82581758ea9cfbe3f45e01e27b425a1569caa99b6170c1f88fd6cdab9694f651
- 05293148AA SHA-256 1c39aaef1f4702d2c4aeb1c35612083495a25a243705c62e99df11ba4ecb3951.

Actual local Linux Python execution; not real ECU hardware. All test cases are bounded native instruction-level emulation with the existing synthetic immediate-ready ADC/QSPI Boot fixture and explicit key-bit changes at actual executed instruction boundaries. Shared prefixes were run from admission 0x75FC; native checkpoint states deep-copied per independent branch, not fabricated PC or register state. Physical ignition timing, clock, interrupts, actual EEPROM electrical behavior and natural Main scheduling remain unqualified.

## 1. Stock rekey windows — scoped PASS

| Scope | Per ROM | Both ROMs |
|---|---:|---:|
| Every cancellation poll (32) before first output shutdown | 32 | 64 |
| Selected hold polls (1,2,3,8,16,32,64,128,256) | 9 | 18 |
| Selected key-off rebound watchdog-wait polls (same values) | 9 | 18 |
| Every final debounce poll (64), rebound and restart after three wait polls | 64 | 128 |
| Reassert off just after final successful poll | 1 | 2 |
| Bounded persistent-off control, 256 wait polls | 1 | 2 |
| Total | 116 | 232 |

Early cancellation reached 0x7762 without reset, clearing admission delay. On 83 suffixes/ROM first Main 0x739A reached, valid marker 0x4AB5 and stack F:87FE. At each bounce the original native 64-sample debounce restarted in full, exactly one reset and marker; after last poll, reasserting key-off does not cancel this selected reset slice. Persistent-off stayed in the watchdog-wait loop (256 polls, 1536 instructions) with intact saved checksum, not evidence of infinite behavior or elapsed physical time. No flash or EEPROM mutation in any window fixture. 1 hold case/ROM repeats historical first-hold rekey scenario; credit 230 new scoped window cases only. Prefix counts 298774 and 298721; 2907391 and 2902992 actual suffix steps, separately recorded. Historical rekey audit reran with identical data.

## 2. Stock warm rekey -> Reset -> EEPROM -> first Main — scoped PASS

The actual rekey-to-Reset path reached EepromReadInit 0x1EC78 with valid 0x4AB5. Existing boot fixture subclass records actual synthetic QSPI read command addresses and RAM writes; seeded EEPROM pattern f(a)=(37*a+0x29) mod 256. Each 88-entry ordered ROM mapping traversed once with no fault and each of the 88 individual transfer timeouts. For selected failure at index n, exactly n mapped writes occurred, the failed read was attempted, remaining mapped bytes stayed at snapshot values. All warm scenarios reached first Main with marker 0x4AB5, normal stack and unchanged EEPROM/ROM. This is a composition of prior direct routine tests with actual native rekey/reset arrival and post-restore continuation, not 89 new direct-routine domain cases. 89/89 per ROM (178 total), 178 first Main. Shared prefix steps 294762/294761; suffix 295380/290752.

## 3. Stock cold reset blocker — preserved, not silently waived

Flip one bit of saved checksum after the native second checksum commit at 0x775E. Both ROMs select invalid/cold marker 0x4AB6 and then stop at 0x06DF2 with NotImplementedError LDED (EXT), opcode 27 71 28 E9 (four bytes; next two bytes 37 6A are logged as context). Operand 0x28E9. This is an unimplemented instruction in the pinned legacy stock interpreter, not a demonstrated stock ROM defect. Two blocked observations; no complete cold-start PASS on this core. Step accounting includes attempted unsupported instruction. Original interpreter was not changed.

## 4. Separate G05 core candidate — scoped candidate PASS

Group 05 ECU-Test-Bench branch ecu/05-cpu16-emulator checked HEAD bf6a804c0e9af3b5ea749ce8025ea31cb3d4ba02 (AUTO_IACK01). Retrieved original archive validation/nominal_2026-12-18/cpu16_coordinator_auto_iack01/original_archive/05_CPU16_COORDINATOR_AUTO_IACK01_NATIVE_20261218.zip. Git blob 060141849eca2383247771cbb2935a2f1ae80876 matched decoded archive; SHA-256 ae7c02999ccef7b735241aca2ebfb582e92fed769d60215e6c6c1f55c4bcc1d3; CRC PASS, 64/64 payload manifest entries verified. Candidate core has LDED implementation; exact core file SHA-256 gates in standalone runner. Import the core from extracted G05 archive before loading stock fixtures, assert module origin, and use existing Family C images/fixtures unchanged. No replacement, merge or update to either group's core.

| Mode | 05007038 | 05293148AA | Total |
|---|---:|---:|---:|
| Warm: 1 success + 88 transfer timeouts | 89 | 89 | 178 |
| Cold: checksum-bit fault, 1 success + 88 transfer timeouts | 89 | 89 | 178 |
| Total candidate | 178 | 178 | 356 |

Warm rows exactly match stock warm rows including step counts. Cold prefix executed LDED at the formerly blocked PC: effective address 0x28E9, ROM E:D bytes and CCR/PC behavior asserted. Cold marker remains 0x4AB6 through all 178 cases to first Main. Restore transfer request, exact write prefix, timeout endpoint, and restore step count match warm cases for each ROM, independently cross-checked; suffix differences after restore are retained. Candidate prefix steps warm/cold: 294762/295824 and 294761/295821; corresponding suffix steps 295380/298851 and 290752/294223. No EEPROM program or ROM change. The cold fault injection is the one selected checksum-bit flip, not every possible cold hardware state.

Accounting: 232 window + 178 warm composition stock + 356 G05 candidate = 766 completed case branches, plus 2 blocked legacy cold observations. Prior baseline repetitions (2 window) and identical candidate warm replay (178) are not additive unique credit. 586 distinct new composed/selected cases (230 window, 178 warm composition, 178 candidate cold), distinct from earlier direct routine domains; do not aggregate them into a claim of firmware-complete coverage. Separate prefix and suffix counts, not summed as if every branch independently ran the shared prefix.

## Reproduction and handoff

Build both pinned ROMs with tools/build.py. From repository root:
- python3 -E tools/stock_family_c_rekey_windows.py
- python3 -E tools/stock_family_c_rekey_restore.py
- python3 -E tools/stock_family_c_g05_restore_candidate.py <verified G05 AUTO_IACK01 extract directory>
- run verify_rekey_evidence.py beside saved three JSONL outputs.

Results: rekey_windows.jsonl 236 rows; rekey_restore.jsonl 184 rows; g05_restore_candidate.jsonl 364 rows. Independent verification PASS for row domains, exact request/write prefix, marker outcomes, cross-ROM results and exact warm reproduction.

Group 00/01 may ingest scoped PASS and candidate evidence; Group 05 should record the existing LDED implementation passes this firmware-specific trace, without granting physical peripheral or timing credit. Legacy stock cold blocker remains until an approved integration of the newer model. No ADC/QSPI electrical or shared model closure, complete lifecycle, E2.4 or S01 overall closure. No other branch, firmware, calibration or CI changes. Next: evaluate selected restore-to-producer/write service composition with explicit pending/timeout state and sibling Family D/E/F/G startup slices, separate hash gates.

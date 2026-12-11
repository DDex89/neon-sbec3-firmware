# B04 E2 intermediate QSPI sequence — offline shadow-register qualification

Evidence ID `B04-E2-QSPI-SHADOW-20261211`. Group 04. Group baseline `6b4769f01a7365b36b860f2edc1897fa9d4e12b2`, observed main `fd181a0842dd73cf791cd8741fdccadbab2093a8`. Original private input archive: 5/5 manifest hashes verified. Prior switch-state archive: 6/6 manifest hashes verified. Runtime Python 3.13.5; exact core Git blobs checked before execution. No hardware connection, no ROM modifications.

| Original ROM | SHA-256 | Start–exclusive stop | Cases | Retired instructions |
|---|---|---|---:|---:|
| 05269833AI | 37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd | D70C–D758 | 128 | 77440 |
| 05269834AJ | 936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3 | D70C–D758 | 128 | 77440 |
| 05293190AC | f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea | D70C–D758 | 128 | 77440 |
| 05032017AA | 0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4 | D74A–D796 | 128 | 83456 |
| Total | | | 512/512 | 315776 |

Each variant uses four RAM fill patterns, four selected index values, four paired synthetic completion schedules and two clock flag states. No full Cartesian product of all possible independent inputs. All selected stock table bytes and call anchors checked against the original ROM. Within each case original code runs continuously from the previous slice's exclusive stop to the following RAM slice's start. Independently seeded RAM, entry register D and synthetic reply word; no same-instance continuity to previous or following slices claimed. Exactly 1024 calls to the polling routine, 1024 delay calls and 5376 synthetic polls. Original instructions executed, with shadow memory restricted to explicitly enumerated registers; ordered access and write values, received-word publication, full non-stack RAM, unchanged FLASH, stack balance and IPL7 checked. Upper 32 stack bytes excluded. No physical bus, actuator, watchdog, peripheral timing or actual ECU test; shadow model does not validate electrical behavior, timer duration or actual QSPI receive generation.

Initial process exited 1 before the first PASS: expected read-list omitted read-before-write behavior of two CLRW instructions in the pinned CPU16 model. Both prior and corrected runner/log retained; only read-list oracle corrected, core and fixtures unchanged. Final process EXIT=0, 512 unique case keys and independently reconciled instruction/poll sums. No previously successful cases repeated. All cases use successful synthetic completion; timeout/fault behavior not qualified by this test.

Core Git blobs: cpu16sim.py `6d3b53e241085d4f686af59a06cb5a3c05315d37`, cpu16.py `9da4a5068bda97cd35f7b0f7556c166edeee2085`, cpu16_isa.json `7cc7427ae08bd042e4ec007aab8f3458257d5742`. AI/F/G bank0 source blobs reviewed `11ee87b1dd371da1cf9bb6922b3895cc985c04b7` / `0e75dba4e18e598fde263433f114903218c996e6` / `09b7d689212daf6cd42c8d53485a6d8fe502b3c0`; AJ exact binary executed.

## Replay and boundary

`sha256sum -c SHA256SUMS_QSPI.txt`; `python3 b04_e2_qspi_shadow.py PATH_TO_PRIVATE_ROM_DIRECTORY`. No ROM or EEPROM distributed. Repeat only for justified regression. E2.2 nominal shadow-register slice PASS; E2 overall remains OPEN (earlier optional acquisition gate, G-specific preceding call, EEPROM-dependent state, same-instance joins, timeout/fault behavior not established). AH not tested. Prior 16400 E2 outcomes and 9296 CalcDeadTime/E1/E3 outcomes reused without replay. B03/B04/S01 OPEN; physical DEFERRED. No firmware/calibration/core/CI/common registry/main changes. Group 01 owns integration and registration.

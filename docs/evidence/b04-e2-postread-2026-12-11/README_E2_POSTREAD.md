# B04 E2 post-read consumer — isolated native qualification

Evidence ID `B04-E2-POSTREAD-20261211`. Group 04. Group baseline `5cd7a6e73a212b12083c9964d0bb8e2e87a72433`; main observed `4db6bce28202f9c8c60df24aca984a6da569646c`. Python 3.13.5. Actual offline execution of four original owner-supplied FLASH images. SHA-256 verified at entry. No EEPROM contents supplied or inferred; no physical I/O.

| ROM | SHA-256 | Start–exclusive stop | Cases | Retired instructions |
|---|---|---|---:|---:|
| 05269833AI | 37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd | D81C–D83C | 4096 | 33280 |
| 05269834AJ | 936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3 | D81C–D83C | 4096 | 33280 |
| 05293190AC | f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea | D81C–D83C | 4096 | 33280 |
| 05032017AA | 0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4 | D85A–D87A | 4096 | 33280 |
| Total | | | 16384/16384 | 133120 |

Four RAM fill patterns, all 256 byte values of the input state flag, four selected synthetic return classes (ordinary nonmatch, match, one-byte mismatches). Not the full 16-bit return domain. Original code is executed from immediately after the EEPROM call through the monitor-flag publication, ending at the prior temperature slice's entry. All 16,384 keys unique; 4,096 comparator matches, 6,144 increments and 64 byte wraps. Independently reconciled log totals and row keys. First and only execution exited 0; no successful scenario repeated. Whole 4096-byte RAM checked against independent expected changes, exact write set, FLASH unchanged, stack and Z state and IPL7 checked. Reads limited to ROM/RAM; writes limited to RAM. No external EEPROM read, no peripheral transaction, no real output or actuator behavior. The match cases are synthetic controls in a host-only model and do not assert an actual ECU's EEPROM state. Do not use as hardware procedure.

AI/F/G bank0 source blobs inspected: `11ee87b1dd371da1cf9bb6922b3895cc985c04b7`, `0e75dba4e18e598fde263433f114903218c996e6`, `09b7d689212daf6cd42c8d53485a6d8fe502b3c0`. AJ exact original bytes decoded and executed. Exact core blobs verified before execution: `cpu16sim.py` 6d3b53e241085d4f686af59a06cb5a3c05315d37, `cpu16.py` 9da4a5068bda97cd35f7b0f7556c166edeee2085, `cpu16_isa.json` 7cc7427ae08bd042e4ec007aab8f3458257d5742.

## Replay and limits

`sha256sum -c SHA256SUMS_POSTREAD.txt`; `python3 b04_e2_postread.py PATH_TO_PRIVATE_ROM_DIRECTORY`. Exact owner ROMs required separately. No ROM or EEPROM published. Reuse existing successful evidence rather than replay without cause. Prior 17,948 E2 outcomes and 1,424,080 retired instructions reused, not rerun. Cumulative E2: 34,332 expected outcomes, 1,557,200 retired instructions, separate slice cases rather than full trajectories. E2.5 post-read consumer NATIVE PASS (synthetic inputs); EEPROM call/paired EEPROM state OPEN. Next independent task: bounded QSPI hold/error coverage and continuous E2 joins, with exact matched EEPROM still required for full state provenance. AH not included. B03/B04/S01 OPEN; physical DEFERRED. No core/firmware/calibration/CI/common registry/main changes. Group 01 owns registration and integration.

# B04 E2 state publication and SwitchBitsCollect composition

Evidence ID B04-E2-SWITCH-STATE-20261211. Group 04, main/group baseline `fd181a0842dd73cf791cd8741fdccadbab2093a8`. Python 3.13.5, offline CPU16 instruction execution; all five private ROM archive hashes and nine prior E2 manifest members checked before work. Four original ROMs admitted for this slice (AH excluded, not extrapolated).

| Original ROM | SHA-256 | Start–exclusive stop | Cases | Retired instructions |
|---|---|---|---:|---:|
| 05269833AI | 37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd | D6D2–D70C | 1024 | 168704 |
| 05269834AJ | 936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3 | D6D2–D70C | 1024 | 168704 |
| 05293190AC | f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea | D6D2–D70C | 1024 | 168704 |
| 05032017AA | 0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4 | D710–D74A | 1024 | 170752 |
| Total | | | 4096/4096 | 676864 |

One actual process EXIT=0, 4096 unique ROM/retained-word/flag case keys, no unsuccessful cases or repeats. Each ROM covers all 256 input flag bytes for four selected retained-word states, paired bijective initial status bytes and four alternating RAM fill patterns (not the full Cartesian product of independent RAM inputs). Stock selected table rows independently checked against the source-derived mask oracle: 16 records per ROM. Each case executes state publication, original SwitchBitsCollect, its two inner lookups and copy to the previous-state field in one CPU/RAM state. 4096 outer and 8192 inner calls, 512 conditional flag-set paths (not necessarily changed bytes); 1536 FF and 2560 E7 results. Full non-stack RAM and unchanged FLASH, stack balance and IPL7 checked; top 32 stack bytes excluded. Reads restricted to FLASH/RAM and writes to RAM; no shadow peripherals or hardware. Complete log independently reconciled by unique case keys and retired instruction sums. AI/F/G bank0 source blobs verified 11ee87b1dd371da1cf9bb6922b3895cc985c04b7 / 0e75dba4e18e598fde263433f114903218c996e6 / 09b7d689212daf6cd42c8d53485a6d8fe502b3c0; AJ executed from original binary. Exact core Git blob pins checked at runtime: cpu16sim.py 6d3b53e241085d4f686af59a06cb5a3c05315d37, cpu16.py 9da4a5068bda97cd35f7b0f7556c166edeee2085, cpu16_isa.json 7cc7427ae08bd042e4ec007aab8f3458257d5742.

## Replay and limits

`sha256sum -c SHA256SUMS_SWITCH_STATE.txt` then `python3 b04_e2_switch_state.py PATH_TO_PRIVATE_ROM_DIRECTORY` (exact canonical filenames; only four ROMs used). Replay only for a justified regression. No ROM or EEPROM included. The earlier E2 final ADC reaches the new entry PC but the new test supplies its own initial RAM; no continuous ADC-to-switch-state claim. The new slice ends before the first QSPI operation; later QSPI exchange, G-specific preceding call, optional acquisition gate and EEPROM-dependent slice remain OPEN. Previous 12304 E2 ADC/RAM/equipment outcomes and 9296 CalcDeadTime/E1/E3 outcomes reused without rerun or duplicate unique-trajectory credit. No full Reset, timing, First Main or physical qualification. B03/B04/S01 OPEN; physical DEFERRED. No firmware/calibration/core/CI/common registry/main modifications. Group 01 owns registration/integration.

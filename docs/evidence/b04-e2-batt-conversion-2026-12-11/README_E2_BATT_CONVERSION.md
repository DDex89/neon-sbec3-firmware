# B04 E2 battery-temperature conversion and nominal optional acquisition gate

Evidence ID `B04-E2-BATT-CONVERSION-20261211`. Group 04. Group base `4db6bce28202f9c8c60df24aca984a6da569646c`; main observed `fd181a0842dd73cf791cd8741fdccadbab2093a8`. Original private input archive SHA-256 `d11b3e492b9fd1b14264fd7a751359fbfa035768c7d83a3480cc5b91650af4fc`, CRC PASS, all five manifest members verified. No distribution of ROM/EEPROM bytes. Python 3.13.5, local offline execution of exact stock images.

| ROM | SHA-256 | Start–exclusive stop | Outcomes | Retired instructions |
|---|---|---|---:|---:|
| 05269833AI | 37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd | D67C–D6A6 | 4 | 4 |
| 05269834AJ | 936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3 | D67C–D6A6 | 4 | 4 |
| 05293190AC | f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea | D67C–D6A6 | 4 | 4 |
| 05032017AA | 0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4 | D6B6–D6E4 | 1024 | 113412 |
| Total | | | 1036/1036 | 113424 |

G executes the original additional battery-temperature conversion (one call to Sub_2C67A and one call to Lookup2D per case). Four RAM fill patterns, full byte domain 0..255, paired initial register D values. The original ROM-selected ten-point table, unsigned descending interpolation and integer conversion compared with independent mathematical oracle. Exact raw word range 3413..39663; all 256 vector entries agree across four RAM patterns, 255 adjacent monotonic comparisons pass. These are digital values, not physical temperature units. All four stock option bytes select skip of optional additional acquisition; 1036/1036 gate skips. AI/AJ/F use four initial RAM patterns each and execute one branch instruction only. No option mutation and no qualification of the optional call body or alternative temperature curve. G's conversion and gate execute in a single CPU instance; initial input is supplied RAM, not a producer snapshot from earlier ADC tests. The whole non-stack RAM is checked, including two expected G destinations; original D, stack balance, Z bank and IPL7 checked, upper 32 stack bytes excluded. Reads limited to ROM/RAM, writes to RAM only. No physical I/O or timing. No failed attempts or repeated successful executions; process exit 0, 1036 unique row keys and instruction sum independently verified from log.

Sources reviewed: AI/F/G bank0 blobs `11ee87b1dd371da1cf9bb6922b3895cc985c04b7`, `0e75dba4e18e598fde263433f114903218c996e6`, `09b7d689212daf6cd42c8d53485a6d8fe502b3c0`; G bank2 `214d9156b12e4bf49ecfe1a6cd75982e1622c85a`. AJ exact binary executed. Exact core blobs verified at runtime: cpu16sim.py `6d3b53e241085d4f686af59a06cb5a3c05315d37`, cpu16.py `9da4a5068bda97cd35f7b0f7556c166edeee2085`, cpu16_isa.json `7cc7427ae08bd042e4ec007aab8f3458257d5742`.

## Replay and limits

`sha256sum -c SHA256SUMS_BATT_CONVERSION.txt`; `python3 b04_e2_batt_conversion.py PATH_TO_PRIVATE_ROM_DIRECTORY` (one matching file per variant, exact SHA-256). No hardware connection. Previous 16912 E2 outcomes and 9296 CalcDeadTime/E1/E3 outcomes reused without replay. Updated E2 cumulative 17948 expected outcomes and 1424080 retired instructions (separate slices, not unique lifecycle trajectories). Nominal gap from earlier ADC slice to final ADC entry is now locally qualified for all four stock ROMs. Remaining E2: EEPROM-dependent state, QSPI error/held behavior, same-instance joins. Alternative option paths and AH not tested here. No matched EEPROM. B03/B04/S01 OPEN; physical DEFERRED. No firmware, calibration, core, CI, common registry or main changes. Group 01 owns registration and integration.

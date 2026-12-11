# B04 four-ROM Reset retained RAM admission — 2026-12-10

Evidence ID B04-FOUR-RESET-RETENTION-20261210. Group 04. Stock main base 443f7d9afa8c28fd87615e26b569e6d2b9f24ce8; group base a8b7c7e9922921c53adbe38619f5bcf3039e6c9d. Python 3.13.5, original 256 KiB ROMs verified against manifest; CPU16 model pinned to 6d3b53e241085d4f686af59a06cb5a3c05315d37, decoder 9da4a5068bda97cd35f7b0f7556c166edeee2085, ISA 7cc7427ae08bd042e4ec007aab8f3458257d5742.

| ROM | SHA-256 | Passing cases | Instructions |
|---|---|---:|---:|
| 05269833AI | 37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd | 24 | 92064 |
| 05269834AJ | 936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3 | 24 | 92064 |
| 05293190AC | f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea | 24 | 92064 |
| 05032017AA | 0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4 | 24 | 92064 |
| Total | | 96 | 368256 |

AJ local filename 05269834AI.bin is misleading; canonical identity determined by digest. AI and G recovered from owner Library; F and AJ from existing local inputs. Separate AJ bank0 source not found at expected GitHub path; actual ROM decoded independently. Bank0 source blobs AI 11ee87b1dd371da1cf9bb6922b3895cc985c04b7, F 0e75dba4e18e598fde263433f114903218c996e6, G 09b7d689212daf6cd42c8d53485a6d8fe502b3c0. All four binary Reset spans [D08C,D0EE) match, SHA-256 8c4293d7b5ab1744ac90bb9e36c2937b2eb341d2fb9c83a2c9266def48c2662a; NvChecksum spans [C3F0,C420) match, SHA-256 30fa4ea15112eab75b750b806a575fab795ee20ff40faeddf2610669680984af.

Actual local execution exit 0. Six scenarios times four RAM patterns per ROM: matching checksum, single byte change, incorrect stored sum, Scratch change, outside-range change, compensating two-byte change. Each run executes Reset D08C through marker publication, stops at D0EE. All 740 checksum byte reads per case compared with expected address list; total 71040. Independent sum, expected marker, flags, stack, IPL7, unchanged ROM and selected RAM range checked; flat register writes recorded and compared. 64 matching-sum, 32 mismatch cases. Synthetic initial RAM, not snapshots from earlier shutdown. No EEPROM or live peripheral model, interrupts, physical timing, or Main execution. The 276 prior rekey histories and eight guarded entry smoke runs reused as prior evidence, not rerun as standalone tests; overlapping first nine instructions are necessary prefix of new continuous slice, not new independent entry cases. No cumulative unique-coverage claim.

## Evidence

- [Executed runner](https://github.com/DDex89/neon-sbec3-firmware/blob/06c8c5a604057942ae5d9855bda75b21235be91b/tools/b04_reset_four.py), Git blob 258b6fbe420c539e725f68e22e8e06d38690b3f6; SHA-256 87f1097253657c9c8a4e1fc7d71f12e6c10f134b470ef4ab9a9574a088731677.
- [Execution log](https://github.com/DDex89/neon-sbec3-firmware/blob/b97cda9a7a9f6dcfc24df8ed53b8dc7229049474/docs/evidence/b04-four-reset-retention-2026-12-10.log), Git blob 6df8f1cf256a28e1c0a0c014940ca9d7485056b0; SHA-256 3f4c77ae77539e1de1ccbb56b87f79183e6a39c9c28cd7f434933112714c6e16.

Both remote blobs verified against local artifacts. Replay: python tools/b04_reset_four.py PATH_AI PATH_AJ PATH_F PATH_G (private exact ROMs supplied locally).

Next: compare four-ROM reset setup and QSPI boundaries, then warm/cold marker consumption. Group 05 owns shared peripheral model, Group 01 owns common registry. No ROM published, no core/firmware/calibration/CI/hardware changes, no main merge. B03/B04/S01 OPEN; physical DEFERRED.

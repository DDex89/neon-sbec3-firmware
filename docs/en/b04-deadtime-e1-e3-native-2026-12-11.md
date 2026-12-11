# B04 nominal CalcDeadTime / E1 / E3 native qualification — 2026-12-11

Evidence ID B04-DEADTIME-E1-E3-NATIVE-20261211. Group 04 baseline e9705408969c320a042f38a1b8f06b4020538cd4. Original five 262144-byte owner images admitted by pinned SHA-256 (B04-DEADTIME-ROM-PREFLIGHT-20261211). Core Git blobs verified from returned owner archive and extracted local copies: cpu16sim.py 6d3b53e241085d4f686af59a06cb5a3c05315d37, cpu16.py 9da4a5068bda97cd35f7b0f7556c166edeee2085, cpu16_isa.json 7cc7427ae08bd042e4ec007aab8f3458257d5742.

## Actual executed cases
| Slice | Cases | Retired instructions | Environment |
|---|---:|---:|---|
| CalcDeadTime | 5120/5120 | 330516 | Owner WSL Python 3.14.4 |
| E1 | 80/80 | 768 | Local Python 3.13.5 |
| E3 | 4096/4096 | 370484 | Local Python 3.13.5 |

All three process exits 0. Owner archive B04_NATIVE_20261211_131118.zip CRC and 6/6 manifest members verified; 5120 unique ROM/seed/input rows, exact mathematical output and per-ROM digest recomputed independently, 1024 each. No re-execution of successful CalcDeadTime cases. Local E1 and E3 unique row keys and retired sums independently verified.

E1: five variants x four RAM seeds x four shadow word patterns, 64 nominal skip and 16 G call-and-return. G uses only one explicitly admitted synthetic I/O word, ordered writes and retained bits checked, loop instruction count verified, no physical device or timing. All non-stack RAM and unchanged FLASH verified; end at actual caller continuation. E3: AI/AJ/F/G x four RAM seeds x 256 input bytes. Actual call and return, 5120 Lookup2D calls, full non-stack RAM compared against independent ascending/descending integer interpolation and selected stock table-copy behavior. AH E3 not part of this matrix. Guard permits only ROM/RAM reads and RAM writes. Both tests verify stack balance and IPL7, exclude top 32 stack bytes from RAM oracle, start from independent supplied state. E3 not continuous with the prior auxiliary-temperature producer fixture.

## Primary artifacts available in local replay ZIP (not uploaded in this commit)
- b04_e1_e3_native.py SHA-256 f0dda6ea186a0dcc3ef9c53bdf48f6ba7c845e0c7e41663f6f1859a9dba90c9f, Git blob 8c368adc13b8a79fe24b9bff12c632faa0fa5047.
- E1.log SHA-256 a175caba610f9c84307126c3e2c0d57930c54c23dd45851a32011e171452e2b2, Git blob 9b68bff5f0d928ad2a386c08e2ce431cd1f63338.
- E3.log SHA-256 916f8b5c2b6635537ddc561f9e98acdb547f4544721103650a563f26ae2ab1f5, Git blob 249009f4f64cb9eb424c4f252fe59149202d374d.
- B04_DEADTIME_NATIVE.log SHA-256 f66f5e2d19018cef18898c4d3f48d386bb32d14b1a13ced970b6bb08b978d42b, Git blob c45c2f137fdaa8d13f056226b2aaf9b5acdfd524.
- b04_deadtime_native.py existing blob 117a0682991064b82b0329b729281d58d79eabf6.

CalcDeadTime native isolated scope PASS, E1 nominal slice PASS, E3 isolated call-and-return PASS. No full Reset composition, E2 intermediate acquisition, exact matched EEPROM, First Main or physical qualification. Counts are separate slice executions, not unique full trajectories. B03/B04/S01 OPEN. Physical DEFERRED. No firmware/calibration/core/CI/common registry changes. Group 01 registration candidate; primary ZIP local, not a remote replay claim.

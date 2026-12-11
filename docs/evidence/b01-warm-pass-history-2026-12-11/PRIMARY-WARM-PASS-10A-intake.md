# B01-AB-PRIMARY-WARM-PASS-10A — owner-run intake, 2026-12-11

**4/4 NATIVE PASS**, offline model; checkpoint 11 selected histories for primary 05293013AC complete. Parent PRIMARY-WARM-PASS-10 was 4 PASS (04887050), 4 BLOCKED before execution (05293013AC). Count only the four newly executed histories; local group 03 cumulative 417 (B01 148, B02 269), subject to group 01 registry deduplication. Parent B01/B02 remain OPEN.

## Input and integrity
- Owner WSL2 Linux 6.18.58.1, Python 3.14.4.
- Stock pin 804af3afbc053940aba680dd3c234df2c558ce55; read-only Git blob snapshot.
- Exact ROM SHA-256 reported by runner: e2cd98527a32d0618d0c3f0bc0b637440d3a10e3447f93a51ae2fff49e539f23. Raw ROM not part of result archive; no independent byte rehash of ROM during this intake.
- Archive B01_PRIMARY_WARM_PASS_10A_NATIVE_20261211_144556_953357.zip: d11d92b660082d0b44f2db83a2d6517822fa2c9142762e6dad2c5aa1931d214d (SHA-256).
- full.log SHA-256 874ac4b984892e91649ab6f0d157b93bde9618bd7432e1081ed2b72283ee0683
- result.json SHA-256 b59ad44f4a31b9c39de754cd7fdc7c1c73ba3c8f5795d38b20e6d3db4922333f
- runner.py SHA-256 cfe2eb88eae9bbd5efdefcf6504c74ea8b115e0c734077338c514daa8a56d743; Git blob d6bffd9430d3c6cbb4c5c68e8383b094477ec845 matches published runner at commit 5763a74df5c99d66795e9d1709adf6f0c25fac6a.
- CRC 3/3; declared runner and log SHA-256 match; all four structured log rows exactly match JSON cases. All 122 reported path/blob pairs match the pinned Git tree by canonical manifest SHA-256 b5efc25ecb7a5edd4ddcbc695c43578df5c1e3095236e20bf371476d33d40975 (sorted path + space + blob SHA, LF between rows, no trailing LF).
- Original ZIP remains in owner intake; not uploaded by this documentation-only commit.

## Results
| Scenario | SRI seed | Checksum observations | Foreground model clocks | Result |
|---|---|---|---:|---|
| early | 032F | 0EDB/0ED7 | 152696 | PASS |
| early | 0390 | 0F3C/0F38 | 152696 | PASS |
| held | 032F | 0EBB/0EB7 | 152718 | PASS |
| held | 0390 | 0F1C/0F18 | 152718 | PASS |

All four: cold marker 4AB6, warm 4AB5; Options0324=32, bit0 clear; warm branch 0D088 -> 0D0BC; ResetF09=0000; SRI retained at reset, main, tail and second MainLoop; main 0D1EE, tail 0D456; counter 0->1; queue flags 00->00; VSS word 00FF. Early/held histories have distinct hold and ADC-poll counts (3/0 and 342529/1). P1495 and P0412 are ReportFault entry observations, not stored DTC; interval 22380 model clocks for both seeds and histories. Diagnostic provenance native qualification remains OPEN. Synthetic RAM seed, ideal QSPI, no physical EEPROM persistence, real timing, or hardware claim.

No re-execution during intake. No firmware, calibration, or emulator changes. Next: native diagnostic observation provenance under the existing B01-WARM-DTC-PROVENANCE-11 acceptance gate. Group 01 to register primary evidence and reconcile branch history.

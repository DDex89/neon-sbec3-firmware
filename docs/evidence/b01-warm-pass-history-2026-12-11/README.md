# B01 warm-pass history — evidence recovery 2026-12-11

Original runner sequence: [08A](../../../tools/run_b01_warm_main_08a.py), [09](../../../tools/run_b01_warm_pass_09.py), [09A](../../../tools/run_b01_warm_pass_09a.py), [09B](../../../tools/run_b01_warm_pass_09b.py), [10](../../../tools/run_b01_primary_warm_pass_10.py). Preserve historical assertions in 09/09A; do not substitute them for 09B. The original runners are unmodified and require the pinned Stock Git objects and exact original ROMs; see each runner's --stock, --rom-dir and --output options. Do not use Python -O. Original runner may create a disposable snapshot and a ZIP of its results. No firmware writes or live ECU operations.

Primary 10 original ZIP: SHA-256 b009b0029b8c0da97a3b820ea5411cc088b546d8475e15b11b4dc92d348a6472, CRC 3/3, log and runner declared SHA-256 verified. Four 04887050 histories PASS; four 05293013AC histories BLOCKED before execution (exact ROM missing). Source pin 804af3afbc053940aba680dd3c234df2c558ce55. See primary-10/result.json, full.log, runner.py and original.zip. Preserve report-call observations as such, not stored DTC or physical persistence. Scope synthetic SRI RAM seeds, ideal QSPI, selected quiet-key-off histories; no hardware qualification. No new execution or additive coverage in this recovery.

09B native archive and earlier 08A/09/09A result archives are not present in this intake; the 09B 8/8 result is documented in the owner report, not a new independent coordinator admission. The owner published the 10A recovery runner separately at tools/qualification/run_b01_primary_warm_pass_10a.py; its result package remains pending. B01/B02 OPEN.

## SHA-256 of supplied exact artifacts

- `d31a346796e6cadf522d0817aa3dbbf1692cc50bf43d780118b25de31935851f`  `docs/evidence/b01-warm-pass-history-2026-12-11/primary-10/full.log`
- `7d8095eed630eaed30545c15c621eb1657b25ff91e56b425476b2c3f26c9f68b`  `docs/evidence/b01-warm-pass-history-2026-12-11/primary-10/result.json`
- `107be0f02c4918fa6df1698bbee83540fd2241b60ffb2e47d4c57e6217fd7bd2`  `docs/evidence/b01-warm-pass-history-2026-12-11/primary-10/runner.py`
- `b009b0029b8c0da97a3b820ea5411cc088b546d8475e15b11b4dc92d348a6472`  `docs/evidence/b01-warm-pass-history-2026-12-11/primary-10/original.zip`
- `9d03c84f7721d01fe0185f0ed58cf60b2352eaca2b2cd041fe6ebc0e70571d7b`  `tools/run_b01_warm_main_08a.py`
- `107be0f02c4918fa6df1698bbee83540fd2241b60ffb2e47d4c57e6217fd7bd2`  `tools/run_b01_primary_warm_pass_10.py`
- `8c1c844d91050b9c6e54ccb018d6336ca3402a89f5c7d8309a6ff3a397b0953a`  `tools/run_b01_warm_pass_09b.py`
- `40f0d75fe600aef8d29cfc54ecc098c2cbe251fed99828fc6e532898a44327ea`  `tools/run_b01_warm_pass_09.py`
- `1b4e01b0e47b697d3cc218eb2fa8f26be5ae947f4752333d57eb2c84268e562c`  `tools/run_b01_warm_pass_09a.py`

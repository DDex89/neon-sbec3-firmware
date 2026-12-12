# Freeze Frame 14C–14F package intake (2026-12-12)

Owner archive B01_FREEZE_FRAME_14C_14F_PACKAGE_20261212_133242_458513(1).zip, 149320 bytes, SHA-256 1ddd7145fd1d73ba98043d767e8e902aa6270d7deea9bd973bc77e31b4b2157e. Actual local inspection: outer and four nested ZIP CRC checks PASS; four child ZIP SHA-256 values match package.json; 13 declared member hashes verified, 10 Python source compilation checks including launcher. Original launcher Git blob 8ba4a7f89c53e509b111b5963885e75ce1fdaae4. Four runner blobs and base blob match branch 376a445b58615bfabb1535b3b217fa7978a497e0. Two available 122-path manifests independently recomputed, match pinned stock 804af3afbc053940aba680dd3c234df2c558ce55. No independent rerun. Owner preflight: 5299 files, 350 archive headers, 41659 members, 8 seconds; all four ROMs located and six runners compiled; no preflight errors.

| Task | Child ZIP SHA-256 | Original result |
|---|---|---|
|14C|03efa06432658d9c345ab943818f1c737dd4fb575818d86433d0d496955cb3a9|4/4 PASS|
|14D|a2546f8278db0d875e16cad96a4baa8b4b3e66b91d42ed8f6425d33f97a9cd9f|536/992 PARTIAL|
|14E|eaf133cbeea5bcbcca130d113c1459af230710d9e26601259ad83eb07b9f2f3d|BLOCKED before execution|
|14F|a2f849c786239d824d7795d585ab7ed34c27cf24bdd1f1e29b1f11c15cb87d3a|BLOCKED before execution|

## 14C CLOSED, scoped natural retention
All four independently recomputed baseline, sample, capture-history and historical-rekey digests/checksum pairs match pinned runner constants. All 20 frame and 20 historical boundary records match full.log. 280 boundary bytes identical to corresponding pre-keyoff frame, zero payload stores (including same-value stores), zero observed capture/clear/select/OBD process entries in the rekey window. A: both zero controls stable. B: both nonzero frames 03 B7 01 00 00 DB 00 00 00 00 5F 00 00 00 retained. This is model RAM retention, not physical EEPROM persistence. Increment to independent histories zero.

## 14D PARTIAL; checker omission
All 992 test records compared with full.log, all distinct per ROM excluding case label, all payload values and frame write-offset sets match. 536 actual PASS: 468 rejected, 60 priority-only, 8 clear. 456 full captures failed solely write_scope; all other reported checks true. Every full capture had exactly one additional distinct write address: A F83B0, B F82FE. Verified pinned source Lookup2D epilogues L0E50C/L0E60C explicitly STAA >LookupResult,Z; exact family equates 03B0/02FE. This is a legitimate stock side effect, not an emulator or firmware failure. Prior records lack scratch value trace; do not promote 456 by inference. Revised runner explicitly seeds and checks LookupResult value and expected write presence for full vs nonfull, allows only that additional exact address. New runner commit b693ca6290caddd0b0393e00e6952b63ac95e8ef blob 072f1dc1accae593961c55ab4930b7831e336b0a. Re-run changed contract matrix; previously passing tuples are not additional coverage.

## 14E/F BLOCKED; checker hash typos
Both stopped at load_base before CPU execution. Actual base SHA-256 cfe2eb88eae9bbd5efdefcf6504c74ea8b115e0c734077338c514daa8a56d743, blob d6bffd9430d3c6cbb4c5c68e8383b094477ec845. Old E constant ended c514eaa8a56d743; old F c514faa8a56d743. Corrected only dependency SHA constants. E commit eef32f0f931dd88a834f6c0c1c334a53945ff59c blob 666816e32080df352787f18a763d7f1fc72e49bf; F commit a4de8da62cd355837643747eb568d1173a9bbfcc blob cbe7e8e7d4593978fe6e6c6ff54f38c15c6f4698.

Correction launcher f0cd70f418552b797d4a0632c44c683513663359 blob 47eb39e2f039257807a2852b78206927cc93a1f0 pins updated runners. Prioritizes package archive recovery; 14C is reused or marked registered previous evidence if original archive absent, no rerun. Revised runners and launcher published, not compiled/executed here. No stock firmware, calibration or emulator changes. Independent history count remains 417 (148 B01 +269 B02). Prior directed baseline 6548 executions /6468 distinct states; 536 partial matrix successes reported separately until corrected 14D intake to avoid double counting. 

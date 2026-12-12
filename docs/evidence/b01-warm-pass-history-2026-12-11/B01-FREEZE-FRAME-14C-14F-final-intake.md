# B01 Freeze Frame 14C–14F final intake — 2026-12-12

Inspection base: 4c38b03e08741a45b62a8f26dec997346af3288e. Stock pin 804af3afbc053940aba680dd3c234df2c558ce55. Reported runner revision a4de8da62cd355837643747eb568d1173a9bbfcc. Owner environment Python 3.14.4; directed tasks Linux-6.18.58.1-microsoft-standard-WSL2-x86_64-with-glibc2.43.

Both owner archives inspected directly. Old 133242 package (149320 bytes) SHA-256 1ddd7145fd1d73ba98043d767e8e902aa6270d7deea9bd973bc77e31b4b2157e, historical PARTIAL_OR_BLOCKED, retained. Final 134120 package (246633 bytes) SHA-256 435348443abdcef01564c98a354eb0fa9c3a3fa3273a2a4a200b4b7e251ef31f, PASS. Outer and all eight nested ZIP CRC checks passed; child archive hashes and declared log/runner/base/aging member hashes matched. Final 122-path source manifest equals earlier inspected 14D manifest; no fresh independent source-tree or ROM-byte verification here.

| Task | Final result | Child ZIP SHA-256 | Runner Git blob |
|---|---|---|---|
|14C|4/4 observational PASS, reused byte-identically|03efa06432658d9c345ab943818f1c737dd4fb575818d86433d0d496955cb3a9|45dc53b5f76dd990ec316b98c6c871858971a280|
|14D|992/992 directed PASS|1495f0601b52b6b04495466278f6b3fa7dde20d7f225d58cc0cdaca7daf40e7d|072f1dc1accae593961c55ab4930b7831e336b0a|
|14E|130/130 directed PASS|6853d6dcbd1e6187c170155a0ac9bc0603469962c82b6a6410b4e0892b44cca2|666816e32080df352787f18a763d7f1fc72e49bf|
|14F|7412/7412 directed PASS|eff3587a4d2edba44c332895c9fd789cdaf430a57645451fd57e8c2ffbc53a1c|cbe7e8e7d4593978fe6e6c6ff54f38c15c6f4698|

Corrected D/E/F runner blobs, base d6bffd9430d3c6cbb4c5c68e8383b094477ec845 and launcher 47eb39e2f039257807a2852b78206927cc93a1f0 match previously published correction intake. All 8534 final directed test records have PASS and all reported checks true; per-ROM counts reconcile. Inputs are distinct within each ROM/task after excluding case label. 14C archive identical across both packages. Prior 536 partial 14D passes must not be added again.

| ROM | Recorded ROM SHA-256 | 14C | 14D | 14E | 14F |
|---|---|---:|---:|---:|---:|
|04887050|4d564f3b3a49b4e3eba838562c7001fe5fa10b82756cf4e57aae0019ed3138ef|1|166|26|1853|
|04887051|5bcb410b08030ba24973e72e352bfb7e1b456b28546cecba8d1de40c32aba8ec|1|166|26|1853|
|05293013AC|e2cd98527a32d0618d0c3f0bc0b637440d3a10e3447f93a51ae2fff49e539f23|1|330|39|1853|
|05293014AC|504d2b0cd16be82dc8590188b55885e74e5107e45736d8d2d40fead4c373b487|1|330|39|1853|

Disposition: 14C–14F CLOSED within defined model scope. 14C is natural-history RAM retention; D/E/F directed CPU-routine synthetic RAM, no peripherals. Internal OBD presentation is not physical transport validation. No fresh execution, no physical ECU test, no changes to firmware or emulator. Individual ROM profiles, EEPROM lifecycle and FaultPendingWork not closed by this package. Independent history increment zero; 148 B01 +269 B02 =417 previously registered. Directed baseline 13A 6548 executions plus final 8534 =15082 directed task executions, not globally deduplicated states. Group 01 to reconcile central register; no central register changes by group 03.

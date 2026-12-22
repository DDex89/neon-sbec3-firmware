# TCC HIGHSPEED17 — durable replay result, 2026-12-21 UTC

Status: NATIVE_TCC_HIGHSPEED17_SCOPED_PASS; INDEPENDENT_TCC_HIGHSPEED17_PASS.

Reproduced the previously observed result with the exact unchanged runner (SHA-256 8d5357c08c0bc2e11efda8ca11904fdf46deb6ed34416d87709218e240cfffce), all nine pinned source blobs (base c1c27611af370f5a1e6a0342215c2caac6e066d6), and stock 05269854 ROM SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38. Native run used synthetic VSS 260 Hz, 800 RPM, scheduled raw MAP/TPS and P/N inputs for 5.5 model seconds; no forced RAM or firmware edits. Host observer self-test 14/14 PASS.

| Observation | Result |
|---|---:|
| High-speed gate 0x167AA -> 0x167CC | 221 |
| Reverse borrow 0x167D4 -> 0x16804 | 8 |
| Max speed code (threshold 200) | 223 |
| Selected actual reads | 1022 |
| Branch records | 6674 |
| Completed control calls | 460 |
| Paired blends (TPS + ratio) | 462/462 |
| Downward ratio stores | 93 |
| VSS captures / IC3 entries / IRQ returns | 780/780/780 |
| CAM errors / division overflows | 0/0 |

All seven monitored read sites reached; newly observed versus preceding MAPDROP scope 0x167D0 and 0x167E2. Independent archive-only auditor verified CRC, member hashes, raw read/register/flag semantics, branch targets, input schedule, control-call crosswalk, speed and borrow gates. 

Durable new archive: 07_TCC_HIGHSPEED17_20261221_005317_712784.zip, 277978 bytes; SHA-256 041446cb950a7fe228c3794198c3c8a5cefb318fea655d97cda88dabfd73218b; Git blob e99fb984054178c95eb09b7e9ecb4942afc480b3. The original December 19 archive remains unavailable, and the interrupted second run has no verified result. This new archive replaces the missing evidence for the same scenario; no duplicate or additive global coverage credit. Model only; physical qualification DEFERRED. No main merge.

Independent audit: HIGHSPEED17_AUDIT.json. Native log: HIGHSPEED17_NATIVE.log. Prior checkpoints retained as history.

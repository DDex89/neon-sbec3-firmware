# B01-DTC-PENDING-AGING-13C — owner-run intake

**4/4 observational NATIVE PASS**. Natural expiry of pending slot 2 ID 2C proven on all four selected A/B ROM histories. 13C CLOSED for this target. Additive independent full-history count zero: local B01 148, B02 269, total 417. Directed 13A remains separately counted (6548 executions, 6468 distinct ROM/input pairs).

## Archive identity and duplicate handling

Canonical intake: B01_DTC_PENDING_AGING_13C_NATIVE_20261212_015428_675360.zip, 943929 bytes, SHA-256 409d82ecd061d6b61d96c1ceae14a939a7e7bf48096c2b1cd6eac6b9f6449b15.
Second archive B01_DTC_PENDING_AGING_13C_NATIVE_20261212_020310_422474.zip, 943929 bytes, SHA-256 4b8f8c0b99e463d908a502438068d088a2692dc3173349cb19cd98b291d6e01c. All five decompressed members byte-identical to canonical intake; no additional coverage credit.
Additional uploaded 13B archive B01_DTC_PENDING_AGING_13B_NATIVE_20261212_002924_251075(1).zip SHA-256 d55cd04cec0e48db4ddf2ead7ad66211b35ce43aada37d40b254bfccd1947709 has all five decompressed members byte-identical to previously registered 13B archive SHA-256 66b79695a70d051106713e86554d580fbc8a673b2c2bd1a0ef5666f5901acd91. No additional credit. Different container hashes do not establish distinct execution histories.

13C member SHA-256:
- result.json: f53bc6ddcea7376a7d1102fa8ec0068c927b9da9e378ec93b2f6d3cb23965823
- full.log: 43877a111b09e675ee144d335b6c3ffdfdf45675a1e8327823ea4bafcd9a57b1
- runner.py: fbadb1b8c4e1b55f773aed10a5a24f590a4fc7bd3b6cf0b7efcd4dfa65fadbb5; Git blob 24b4ee64b656d4fcc6652b6c4cdd8cf4818cb813
- aging_runner.py: 76044103451a06a51c62de102f3b6a0decebfea071c94b66cb478e673e174cf7; Git blob d67670bf9a56ad9783936b55d35883cf40460d6b
- base_runner.py: cfe2eb88eae9bbd5efdefcf6504c74ea8b115e0c734077338c514daa8a56d743; Git blob d6bffd9430d3c6cbb4c5c68e8383b094477ec845

All four archive files directly opened in container, CRC 20/20, declared SHA-256 16/16, Python compilation 12/12 (includes repeats). Git blob identities match group HEAD 922acf79d8e64b3f0b44e453906f3938a85e3fc7. Recomputed 122-entry canonical manifest b5efc25ecb7a5edd4ddcbc695c43578df5c1e3095236e20bf371476d33d40975 for each archive, Stock pin 804af3afbc053940aba680dd3c234df2c558ce55. Exact JSON/log equality for canonical 13C: 13820 samples, 56 age records, 12622 ReportFault records. Independently reopened 13B; all four baseline objects and complete 255-loop prefixes (1020 samples, 4 age records, 1360 ReportFault records) equal original evidence, and prefix digests match. Checked each recorded MainLoopCounter, all 56 age state transitions and changed-byte write replays, including 4 expiries. Raw ROM images not included in evidence ZIP; owner runner reports exact identity. No independent execution of ROMs in this intake.

## Non-overlapping extension beyond 13B

| ROM | New passes | New age calls | New decrements | New expiries | New changed-byte writes | New ReportFault records | Expiry clock |
|---|---:|---:|---:|---:|---:|---:|---:|
| 04887050 | 3200 | 13 | 17 | 1 | 18 | 2817 | 697135074 |
| 04887051 | 3200 | 13 | 16 | 1 | 17 | 2814 | 697136328 |
| 05293013AC | 3200 | 13 | 16 | 1 | 17 | 2814 | 697141912 |
| 05293014AC | 3200 | 13 | 17 | 1 | 18 | 2817 | 697141180 |
| Total | 12800 | 52 | 66 | 4 | 70 | 11262 | |

All stop at additional foreground pass 3455 from initial baseline (3200 beyond 13B). Target count decreases 13 -> 0 at 13 successive natural age invocations, with no recorded target ReportFault state changes. Every expiry begins with [0,44,0,1,0,0] and ends [0,0,0,0,0,0], same at final MainLoop boundary. At expiry MainLoopCounter 80 hex, depth zero. Actual writes clear count 1->0 and ID 2C->00. A write PCs 1BA30/1BA36, B 1E34C/1E352; 76 model clocks entry to RTS boundary (not physical time). Total including 13B prefix: 74 decrements, 78 changed-byte writes, 56 natural age calls. Work pair inactive at all observed age calls.

## Remaining scope

13C CLOSED for observed target slot expiry; not proof of every naturally reachable aging or work-pair state. Raw ReportFault counts are not stored DTC counts. Next independent item: FreezeFrameCapture payload provenance, distinguish natural family-B confirmation call from later ObdFaultProcess and persistence; reuse 12A/12B/12C evidence. Natural active work-pair lifecycle remains OPEN; physical EEPROM persistence and individual profiles remain OPEN. No stock firmware, calibration or emulator changes. Only evidence report registered; original ZIPs retained externally.

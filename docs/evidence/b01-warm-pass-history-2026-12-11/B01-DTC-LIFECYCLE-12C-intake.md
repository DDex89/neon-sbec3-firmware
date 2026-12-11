# B01-DTC-LIFECYCLE-12C — owner-run intake

**2/2 observational NATIVE PASS** on exact sibling ROMs 04887051 and 05293014AC. Together with 12A/12B, P1495 confirmation and subsequent warm rekey are qualified on all four selected A/B images in the specified histories. Additive history count 0: B01 148, B02 269, local cumulative 417. B01/B02 overall OPEN.

## Artifact verification

Archive B01_DTC_LIFECYCLE_12C_NATIVE_20261211_235522_518950.zip, 85100 bytes, SHA-256 1827f0d719b50e2457816d58d6c0dac0008ce34e08c56b733bf9607d38265952.
- result.json: a2e5d475813ada52c7e4d51211e99b05f816259333972d4c77446d4def2c8df8
- full.log: 089f51ae47b0dd0416c8b1d6b6fbdcd5f77d616ddccc870f05c4fa59f2438035
- runner.py: 3057e2f366addaaa0fc338d93fb652f99aab9d1738edd9ab2f1e4940d5ee7dfe; Git blob 4c234e6afa5bb9419a6b6a01da532e9b2fdbbd7c
- observer.py: 28380582ab3317f02dd24088db97ac6d7a3276b520c866793344432d69b841ca; Git blob b9468cd224ad92c099202a5ef34b634c87e57266
- base_runner.py: cfe2eb88eae9bbd5efdefcf6504c74ea8b115e0c734077338c514daa8a56d743; Git blob d6bffd9430d3c6cbb4c5c68e8383b094477ec845

Actual uploaded archive read directly. CRC 5/5; declared member SHA-256 4/4; Python compilation 3/3; computed Git blobs match published tree 7822a971b757b03edb553cc93eb68c1aad04bfa7. Exact JSON/log list equality: 4 initial reports, 64 extended reports and decisions, 104 samples, 96 changed-byte writes, 10 rekey boundaries, 1847 rekey events, 4 rekey reports. 122 path/blob pairs reproduce previously independently verified pinned manifest SHA-256 b5efc25ecb7a5edd4ddcbc695c43578df5c1e3095236e20bf371476d33d40975. Stock pin 804af3afbc053940aba680dd3c234df2c558ce55. No raw ROMs supplied in result ZIP. Both canonical baseline JSON digests independently recomputed and match declared 11C pins in published runner; original 11C archive not independently reopened in this intake.

## Confirmation

| ROM | Initial P1495/P0412 clocks | Foreground clocks | Additional passes | Confirmation clock | Handler clocks |
|---|---|---:|---:|---:|---:|
| 04887051 | 3740324 / 3763588 | 160642 | 52 | 14137682 | 438 |
| 05293014AC | 3754350 / 3777046 | 152720 | 52 | 14142928 | 1364 |

Each case: 25 additional increments, one actual confirmation (count 26->27->0), six rejected P0412 calls, zero observed aging decrements within confirmation window. Both target memory and set bits asserted. No forced diagnostic state changes.

## Warm rekey

Both images: FaultMem target bit retained at all five sampled boundaries; FaultSet pattern set/set/clear/clear/clear. Clear at reset PC 0CB0A / 0CC40 respectively. No target FaultMem changed-byte write recorded. Pending slots cleared at warm main entry, then P1495 naturally readmitted to slot 1 ID B7 count 1; P0412 rejected. A final MIL count/FF ID/flags 0/00/00; B 1/B7/80, flags changed 84->80 at 1FCF2. FreezeFrameCount remains 0; full payload not qualified. SRI 032F retained. Shutdown checksums A 0EF0/0EEC, B 1264/1260. 64 rekey polls each.

| ROM | QSPI reads | QSPI writes | Selected routine entries | Diagnostic RAM changes |
|---|---:|---:|---:|---:|
| 04887051 | 384 | 312 | 73 | 9 |
| 05293014AC | 529 | 428 | 102 | 10 |

Same observed event counts as primary 12B, not identical absolute clocks. No trace overflow; SPSR reads 80, RR9 bytes 00. No external EEPROM storage model or cold-power-cycle persistence proof. No physical MIL or output feedback claim.

12C CLOSED for these two histories. Four-image selected confirmation and warm rekey qualification CLOSED. Next independent item: qualify FaultPendingAge decrement/expiry path, including slot isolation and boundary values, separately identifying directed routine tests versus naturally reached foreground evidence. Full freeze-frame payload, EEPROM persistence, remaining individual profiles remain OPEN. Original archive retained outside Git; this commit registers evidence hashes and observations. No firmware/calibration/emulator changes or new execution in intake.

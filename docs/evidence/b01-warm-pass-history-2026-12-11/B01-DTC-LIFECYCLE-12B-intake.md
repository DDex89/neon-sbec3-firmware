# B01-DTC-LIFECYCLE-12B — owner-run intake

**2/2 observational NATIVE PASS** for the second ordinary early key-off/rekey after naturally confirmed P1495 on both primary ROMs. Scope: retained RAM in the existing offline model, not physical EEPROM persistence. B01 148, B02 269, local total 417; additive independent history count 0 (continuation of the existing qualification histories). B01/B02 overall remain OPEN.

## Primary artifact verification
- Archive B01_DTC_LIFECYCLE_12B_NATIVE_20261211_234348_198291.zip, 83063 bytes, SHA-256 17ebd010349b1b08ba4168e50bed3a7c02861f2d1328dd9b1434bbf1aac868c1
- result.json SHA-256 e9e5dbad024068dafdf6241ed71cdcb51ca8ecdf769fc5aaf4efc8eab17930c3
- full.log SHA-256 365b9cfdea95ef2012090942c9bdd3fc2ab6d585546d7cec4757c052a61ebb0d
- runner.py SHA-256 6a8f0b31e631f6f20c43adab2f34570cff84d0c5364ea1826d1fc00a11724754, Git blob 481e8e7dfe79b827278387a07e6b4ecbbcd9a236
- observer.py SHA-256 2b2da07edc9fce57b981b3c4627558a028f6a0f71e80c3ef04759c9840a3ac14, Git blob 2ba9981fc3240d10af3e99200c979bbada668186
- base_runner.py SHA-256 cfe2eb88eae9bbd5efdefcf6504c74ea8b115e0c734077338c514daa8a56d743, Git blob d6bffd9430d3c6cbb4c5c68e8383b094477ec845

Read actual uploaded ZIP: CRC 5/5, declared SHA-256 4/4, Python compilation 3/3. All three runner blob identities match group HEAD 75680f3c7e43d8d38c8945f05d1e8675fd024cd4. JSON/log exact list equality: 4 initial reports, 64 lifecycle reports, 104 samples, 96 lifecycle writes, 10 rekey boundaries, 1847 rekey events, 4 rekey reports. 122 reported Git path/blob pairs match previously independently verified pinned tree manifest SHA-256 b5efc25ecb7a5edd4ddcbc695c43578df5c1e3095236e20bf371476d33d40975 (sorted path + space + blob SHA, LF between rows, no trailing LF). Stock pin 804af3afbc053940aba680dd3c234df2c558ce55. Raw ROMs not included; runner reports exact SHA-256 identity. No rerun during intake.

## Diagnostic state

| Boundary | FaultMem P1495 (both) | FaultSet P1495 (both) | A MIL count / FF ID / flags | B MIL count / FF ID / flags |
|---|---|---|---|---|
| confirmed_pre_keyoff | 80 | 80 | 0/00/00 | 1/B7/84 |
| reset_entry | 80 | 80 | 0/00/00 | 1/B7/84 |
| warm_main_entry | 80 | 00 | 0/00/00 | 1/B7/80 |
| warm_tail | 80 | 00 | 0/00/00 | 1/B7/80 |
| warm_second_main | 80 | 00 | 0/00/00 | 1/B7/80 |

Target mask 80, row offset 17 hex. No changed-byte write to target FaultMem recorded during rekey. FaultSet clear observed at PC 0CB0A (04887050) and 0CC40 (05293013AC), during Reset-to-warm-main. Existing pending slots cleared by warm entry; natural P1495 re-admission in first foreground pass allocates slot 1 B7, count 1, despite retained history bit. P0412 rejected. B DiagStatusFlags 84->80 at PC 1FCF2; retained FreezeFrameFault ID B7 and MIL count 1; FreezeFrameCount remains 0. This does not establish complete freeze-frame payload retention or physical MIL output.

Checksums A 0F05/0F01, B 122D/1229, both passed runner checks; warm marker 4AB5 and final VSS word 00FF. SRI 032F retained. Both shutdown counts entry=8, qualified=1, hold=3, adc=0, keywait=1, rekey=64. Both reproduce the 52-pass confirmation precondition. Baseline faults dictionary is now frozen at initial boundary.

## QSPI observation limits

| ROM | Read accesses | Write accesses | Selected routine entries | Changed diagnostic RAM bytes |
|---|---:|---:|---:|---:|
| 04887050 | 384 | 312 | 73 | 9 |
| 05293013AC | 529 | 428 | 102 | 10 |

Trace not truncated. Read-byte routine entries A 54, B 83 (including one each during shutdown); write-queue and write-service entries 9 each per ROM. No observed EepromPowerDownWrite, ObdFaultProcess or FreezeFrameCapture routine entry within second rekey observation window. Selected reads SPSR=80 throughout (258/345 reads); RR9 high and low bytes always 00 (63/92 reads of each byte respectively). These are modeled register accesses, not verified external EEPROM transactions or data persistence. No physical storage model; no cold-power-cycle persistence claim.

12B CLOSED for selected primary warm-rekey RAM observations. Next: qualify sibling-ROM confirmation/retention if exact inputs available; separately investigate EEPROM storage model/producer mapping before claiming cold restoration. FaultPendingAge decrement and complete freeze-frame payload remain OPEN. Original ZIP retained outside Git; this documentation commit records checksums and findings only. Firmware/calibration/emulator unchanged.

# B01-DTC-LIFECYCLE-12A — owner-run intake

**2/2 observational NATIVE PASS**, both primary exact ROMs, bounded passive continuation of the previously qualified early history (synthetic SRI seed 032F). Confirmation observed in RAM on both images. Additive independent history count 0: local group 03 B01 148, B02 269, total 417. Physical persistence and B01/B02 overall remain OPEN.

## Artifact identity and verification

Archive B01_DTC_LIFECYCLE_12A_NATIVE_20261211_230608_532892.zip, 50035 bytes, SHA-256 ddc174c5906868543875e5a839741883e25661290c1a6543737f684c03031163.
- result.json: 3dce7eda5920c2c1c017ddee8bc016b71c6609b69f804debea842de7d8ee571d
- full.log: cfda4e670b487d50d39307b0613772eec82865131002f4b593788b145d576118
- runner.py: b053910244e87b1d7fde54232bcc4f963a01bfb19da4f936a28413fe7f6ac921, Git blob eaa6ab113f6d5f884aa497e6c92a6ee139118872
- observer.py: 2b2da07edc9fce57b981b3c4627558a028f6a0f71e80c3ef04759c9840a3ac14, Git blob 2ba9981fc3240d10af3e99200c979bbada668186
- base_runner.py: cfe2eb88eae9bbd5efdefcf6504c74ea8b115e0c734077338c514daa8a56d743, Git blob d6bffd9430d3c6cbb4c5c68e8383b094477ec845

Independently inspected actual supplied ZIP: CRC 5/5; four declared SHA-256 digests match; three Python sources compile and their blob hashes match group HEAD c1c27611af370f5a1e6a0342215c2caac6e066d6. Exact JSON/log equivalence for 4 initial reports, 64 extended reports, 104 samples, 96 changed-byte writes, 64 classifications. Pinned Stock 804af3afbc053940aba680dd3c234df2c558ce55; 122 path/blob pairs reproduce independently verified canonical manifest b5efc25ecb7a5edd4ddcbc695c43578df5c1e3095236e20bf371476d33d40975 (sorted path + space + blob SHA, LF between rows, no trailing LF). ROM identity verified by owner runner; raw images are not in the result ZIP. No new independent execution in intake.

## Observed lifecycle

| ROM | Additional complete foreground passes | Additional P1495 calls | Additional P0412 calls | P1495 confirmation clock | FaultMem/FaultSet mask 80 |
|---|---:|---:|---:|---:|---|
| 04887050 | 52 | 26 | 6 | 14136870 | both set |
| 05293013AC | 52 | 26 | 6 | 14143796 | both set |

Both cases begin with P1495 ID B7 pending in slot 1, count 1. Independently reconciled all 26 further P1495 events per ROM: 25 increments (1 to 26), then actual count write 26 to 27, clear pending ID B7 to 0 and count 27 to 0, set target FaultMem and FaultSet. Six additional P0412 requests per ROM rejected. No observed aging decrement during these selected 52 passes; this is not proof that FaultPendingAge is disabled or absent in general. Pending slot 1 was subsequently reused for ID 12, count 1; slot 2 contains ID 2C, count 13 at final boundary. Do not mistake reuse for continued P1495 pending state.

A (descriptor 83): MilFaultCount=0, FreezeFrameFault=0, DiagStatusFlags=00. B (descriptor C3): MilFaultCount 0->1, FreezeFrameFault 00->B7, DiagStatusFlags 00->04->84. Confirmation handler entry-to-exit branch 438 and 1364 model clocks respectively. This establishes RAM state and freeze-frame request/identifier in model, not a verified complete freeze-frame record, physical MIL lamp output or EEPROM readback. No hardware timing claim.

## Scope and caveats

Initial observer checks against 11B passed; baseline foreground clocks 160634/152696 and initial target report clocks match. The returned baseline.faults dictionary is a live reference that accumulates other fault first-report entries during extension; its final serialized value is not a frozen snapshot of the initial boundary. Use initial_reports and initial_state for that boundary; retain original artifact unchanged. No classification of the other fault IDs is implied. The 128-pass limit was a test budget; both cases stopped after 52. No forced P1495 calls, counter writes or diagnostic gate changes. No evidence of physical output feedback fidelity.

12A CLOSED for confirmation in RAM on two primary images. Next bounded objective: verify actual post-confirmation lifecycle at ordinary key-off/rekey, distinguish RAM checksum retention from EEPROM write/read evidence; establish what diagnostic state survives and whether the B freeze-frame request is processed. Sibling confirmation and aging branch qualification remain OPEN. Preserve original ZIP externally; only intake report published by this commit. Firmware/calibration/emulator unchanged.

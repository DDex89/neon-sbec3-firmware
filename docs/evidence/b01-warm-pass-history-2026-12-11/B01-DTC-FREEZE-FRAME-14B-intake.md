# B01-DTC-FREEZE-FRAME-14B — owner-run intake, 2026-12-12

**4/4 observational NATIVE PASS** for the selected P1495 confirmation histories: two full B-family captures, two A-family no-capture controls. **14B CLOSED within this scope**. Independent full-history increment zero; B01 148 + B02 269 = 417 previously qualified independent histories. Directed 13A coverage remains separately counted.

## Evidence integrity
Canonical B01_DTC_FREEZE_FRAME_14B_NATIVE_20261212_052605_316592.zip, 46487 bytes, SHA-256 6a32df6dc6a15d4af905347b8d1e36cc4f99ee3456a3cfa5fd95f283dc6c9fa5.
Duplicate B01_DTC_FREEZE_FRAME_14B_NATIVE_20261212_054330_385244.zip, 46487 bytes, SHA-256 7521971e240d4e4f19c830695d01e86cf0c424937ba359450582377656a2e618. Both actual files inspected; all five decompressed members byte-identical. No additional execution credit.
- result.json SHA-256 8828f2c654d601793c02fda15f4c5876f56f0a36b7ffa75beeddc19880a15271
- full.log SHA-256 db8593617f81169872f510fcb485da0fd1852d0afdd8860efd91b9e4073d4b17
- runner.py SHA-256 31fe55834f34c5745515a9c6783676504f2ebb6d3e54fd0ae41d7eeafe15dd05, Git blob d7de9e316f79f10228a574e169ab11079221e200
- aging_runner.py SHA-256 76044103451a06a51c62de102f3b6a0decebfea071c94b66cb478e673e174cf7, Git blob d67670bf9a56ad9783936b55d35883cf40460d6b
- base_runner.py SHA-256 cfe2eb88eae9bbd5efdefcf6504c74ea8b115e0c734077338c514daa8a56d743, Git blob d6bffd9430d3c6cbb4c5c68e8383b094477ec845

CRC 10/10, declared hashes 8/8, Python compilation 6/6 including duplicate. All three runner blob identities match published group tree 7e029a92ef405256e80ffa353fd3f55630c5753d. Recomputed archive manifest 122 paths SHA-256 b5efc25ecb7a5edd4ddcbc695c43578df5c1e3095236e20bf371476d33d40975, matching previously qualified Stock pin 804af3afbc053940aba680dd3c234df2c558ce55; pinned tree rechecked for count and core/frames/fixture blobs. Exact JSON/log equivalence: 208 samples, 108 target ReportFault records, 2 captures and 2 provenance records. Recomputed baseline and sample hashes for each ROM; directly compared all four baseline objects and 208 samples with actual 13B archive (remove 13B-only work field). All match. Owner-run Python 3.14.4. Raw ROMs not present in new result archives; ROM identity reported by runner. No independent native rerun.

## Natural capture evidence
| ROM | Mode | Capture entry clock | Epilogue clock | Instructions before epilogue | Payload stores |
|---|---|---:|---:|---:|---:|
| 04887050 | target_capture_not_called | — | — | — | 0 |
| 04887051 | target_capture_not_called | — | — | — | 0 |
| 05293013AC | full | 14144310 | 14145106 | 114 | 14 |
| 05293014AC | full | 14143442 | 14144238 | 114 | 14 |

Both A final frames all zero, no capture recorded. Both B caller JSR 1E748 -> 1F904, epilogue 1F99A, input A=03 B=B7 X=F006, depth zero, pass 52, no external writes recorded. All 14 physical offsets written once per full capture, independently replayed 28 stores from initial zero frame; matched post-capture and recorded final frame. 28 provenance values match corresponding payload bytes; all 20 direct-source records checked against actual load instruction read trace. Descriptor pointer F132 and special-path selection recorded; runner qualifies pointer reads. MAP raw 77 decimal -> 95 independently computed by RawScaleF4. Coolant raw 129, table 4034 hex (hot), lookup result 219; provenance only, not independent interpolation qualification. Identical B frame (physical byte order, hexadecimal): 03 B7 01 00 00 DB 00 00 00 00 5F 00 00 00. Capture interval 796 model clocks to epilogue, not complete call latency or measured hardware timing. Full frame capture does not establish OBD conversion or physical persistence.

## Next
14C: observe full 14-byte frame at the five already qualified 12B/12C second-rekey boundaries, distinguish retention, clearing and replacement; replay actual stores. Compare 14B capture and 12B/12C rekey provenance before adding coverage. Directed priority-only and rejected branches, A-family full capture, B general descriptor path, OBD presentation, natural active FaultPendingWork, and EEPROM physical persistence remain open. No stock firmware, calibration or emulator changes. Original ZIPs retained outside Git.

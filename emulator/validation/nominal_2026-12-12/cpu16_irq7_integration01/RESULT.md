# CPU16-G05-IRQ7-INTEGRATION-01-20261212 — NATIVE PASS / REVIEWED

Owner ZIP: 05_CPU16_IRQ7_INTEGRATION_20261212_063442_891319391.zip (9274 bytes), SHA-256 bbfa39dbb9cce1182ef7747e478861fdacb4b81ef42d9773b86422d3e60abf94. ZIP CRC PASS, 3/3 listed hashes PASS, exit code 0, 24 PASS scenario lines. Python 3.14.4.

Primary evidence: [native.json](owner_native/native.json), [launcher.log](owner_native/launcher.log), [exitcode.txt](owner_native/exitcode.txt), [SHA256SUMS.txt](owner_native/SHA256SUMS.txt). All four text members byte-matched to the owner archive by SHA-256 before publication and again after retrieval from Git. Native JSON SHA-256 212318697241ec8eea0ab92a221c1757971e8a9eeaa03fdb581d2d9fc11fe238 (225030 bytes). Complete primary evidence commit f213d1926d410eab768ecd944e13827083df2d11; original ZIP container remains in attachment. Text transfer reconstructed from extracted event data and verified against original bytes by SHA-256; no replacement execution.

Runner 2aa2c45e8acff31c7a67bc461d663980c9ad1b98; SHA256 07a276db2ec0976d9ab5e29e3d24f28fe35b0698faaef665eaadf3a0570c65aa. Three runner hashes, eight embedded dependency hashes and all four pinned firmware Git blobs and SHA256 independently checked against fetched sources: PASS. Firmware revision afa7bdb4043e2b3341a329a5c1bcca48dba3304e.

| Metric | Observed |
|---|---:|
| Cases | 24 |
| Completed retirements | 38 |
| Admission denials | 4 |
| Access faults | 2 |
| Latched denials | 2 |
| Step receipts | 46 |
| Normalized samples | 90 |
| Recognition decisions | 118 |
| Mock acceptance success | 34 |
| Mock acceptance rejected | 10 |
| Warm resets | 2 |
| IRQ entry / hardware wake | 0 / 0 |

Independent Python offline replay of all 300 events PASS, including 90 samples, 118 decisions, 46 step receipts, 44 mock acceptance outcomes and two resets. All 24 final states matched; 12/12 CPU vs RawFrameCPU scenario history pairs identical. Aggregate totals independently recomputed. Four RTI scenarios use supplied synthetic frame; each RTI reports two data reads and return PC 0x180. RTI drop 7->0 requalifies held IRQ7; 7->7 does not. Post-mask delay survives denied/faulting dispatch; completed retirement alone releases it. Warm reset starts new epoch and requires new inactive baseline for edge detection. WAI mock acceptance does not wake CPU; BGND and LPSTOP guard retained. No rerun of owner CPU execution.

PASS only within reviewed synthetic host contract. No actual IRQ7 entry, IACK, arbitration, physical wake, LPSTOP qualification, physical/observed/nominal CLT, or stock ROM. New ISA forms zero; no aggregate increment (prior coordinator 582/793). Group 05 branch publication only, main not modified; central reconciliation remains separate. Next: IRQ arbitration contract combining eligible levels with IRQ7, distinct from entry and timing.

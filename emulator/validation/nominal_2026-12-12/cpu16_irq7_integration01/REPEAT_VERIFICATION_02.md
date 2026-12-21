# IRQ7 integration — repeat archive verification

Owner attachment `05_CPU16_IRQ7_INTEGRATION01_20261212_065220_420988845.zip`, 9131 bytes, SHA-256 `934c4d8fc4ecd4525b6c37cfb71d67ca678250f2da4bd77ad1233e6d81669149`. ZIP CRC PASS, all 3 listed SHA-256 entries PASS, exit code 0, 24 PASS scenario lines and independent reconciliation PASS.

`native.json` (225030 bytes) SHA-256 `212318697241ec8eea0ab92a221c1757971e8a9eeaa03fdb581d2d9fc11fe238`, Git blob `4f1e46020e55e6d20418960d41adbe3998323724`, exactly matches already published primary evidence and RESULT.md. Launcher SHA-256 `e8bc5a8d5ef17bae15c9cfd444c27b00781ba13d7605369917f1b5998864205b`. Launcher records successful pinned Git fetches and local execution. Offline recount: 300 events; 90 samples, 118 decisions, 46 step receipts (38 completed, 4 denied, 2 access_fault, 2 latched_denial), 34 accepted and 10 rejected mock tokens, 2 warm resets. All 12 CPU/RawFrameCPU scenario pairs have identical events, fixture digests and final states.

Repeat evidence only, not additional ISA or native qualification credit; previous primary evidence remains canonical. No reviewer rerun, no main change. No IRQ entry, physical wake, arbitration or CLT qualification. Next open item: IRQ arbitration contract unit execution.

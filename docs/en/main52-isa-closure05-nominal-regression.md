# MAIN-52 — ISA-CLOSURE-05 nominal regression

2026-12-05. Actual offline Python 3.13.5 execution of five retained nominal regression runners in the MAIN-46 workspace. Reconstructed the published candidate d1cfc81fa772ac7c6248b5e203149f6039c14617 in a separate local copy using the published comparison to ISA-CLOSURE-04. Verified exact local simulator Git blob 977d31657202d6f74bb3558934840b47d6336d89 and SHA-256 04587d75f650320b75b3b909ba335d4bd766c6cd61a9d1f8f6c11a83d2b9659c; common decoder 9da4a5068bda97cd35f7b0f7556c166edeee2085, frame model 2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7, ISA 7cc7427ae08bd042e4ec007aab8f3458257d5742. All five runner SHA-256 values match MAIN-51. Retained 12 ROM copies reused; no fresh independent ROM digests in this pass.

| Matrix | Calls | Stdout SHA-256 |
|---|---:|---|
| MAIN-39 | 84800 | 1336337919dea67bc4e82510ece89c9f33696230061de3121c00b1348df066ee |
| MAIN-40 | 54720 | dece230e89bc5569726e4a8f912cbdb8785200501139169b51dd1581d3b337c7 |
| MAIN-41 replacement | 5184 | 69d495d180086e43b440cc520d4872a84170aa5e3f5a7c125f3f3a984e3ec9f5 |
| MAIN-42 | 12672 | c2c5286205f43a70efec16aef1a9326db36b9fa7d9a5542c71111f4aea9621a9 |
| MAIN-43 replacement | 43200 | ec6b107b47c9e40057e9d0883265a4414f56a5ddab1c418a3e470c7842539031 |
| Total | 200576 | |

All five serial processes returned exit 0, zero stderr bytes. Actual programmatic comparison against retained ISA-CLOSURE-04 logs: MAIN-39/40 identical bytes; MAIN-41/42/43 identical lines after four identity headers. Separate 96 wrong-oracle checks and 48 host guard stops passed. No additional unique cases. Aggregate reported MAIN replay/replacement executions 1057600 = previous 857024 + new 200576. MAIN-41/43 remain replacement matrices, not historical identity. The CLOSURE-05 report records 838/842 bundled handler paths, including raw-only RTI; nominal regression does not qualify complete DSP/ISA semantics or timing. DNS check `getent hosts github.com` returned no address, exit 2; connector available. No full Git network test this pass. Actual scheduling, measurement age, RAM ownership, persistence and physical validation remain open. No repository emulator merge, stock firmware, ASM, FLASH, XDF, calibration, CI or hardware changes. B03/B04/S01 OPEN.

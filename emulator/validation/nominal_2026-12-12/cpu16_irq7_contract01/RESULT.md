# CPU16-G05-IRQ7-RECOGNITION-CONTRACT-01-20261212 — CONTRACT UNIT PASS / REVIEWED

Owner archive: 05_CPU16_IRQ7_CONTRACT_20261212_061443_623309912.zip (1835 bytes), SHA-256 fc2ddb5788cd256ddfdd0a03341bbd27f84caef61eb06472c4e8cb474ac0b035.
ZIP CRC PASS, 3/3 listed member hashes PASS, exit code 0, launcher counts identical to unit.json. Independent count sum: 4900 across 19 categories. Python 3.14.4.

Primary files: [unit.json](owner_native/unit.json), [launcher.log](owner_native/launcher.log), [exitcode.txt](owner_native/exitcode.txt), [SHA256SUMS.txt](owner_native/SHA256SUMS.txt). All four published files independently fetched and SHA-256 verified, including the checksum manifest. Primary evidence commit 65aa8130e71c15870d981d5049a90c07ebbbc00a. Original ZIP container remains owner attachment.

Runner a2caa3027da0b68acee1b8b044aaf02769820870, blob 01e100a8aac5a1abc84a008a98bd7455ebcce70d, SHA-256 26fc6eb770aa1ff30b317b43706c5cbb4e3f9b799155d39ee55d2a18e6721f11 independently fetched and verified.

| Category | Expected | Reported |
|---|---:|---:|
| Sample sequences | 4599 | 4599 |
| Known/unknown IP transition and released-line checks | 162 | 162 |
| Hold, reassertion, withdrawal, reset baseline and double acceptance | 45 | 45 |
| Delay and fault retirement | 20 | 20 |
| Context matrix and blocked acceptance | 62 | 62 |
| Epoch, input and null timing | 12 | 12 |
| Total | 4900 | 4900 |

PASS is restricted to the prepared synthetic host contract, not hardware validation. Known inactive baseline for edge detection; one host token, mock acceptance only; LPSTOP excluded; IP change during debounce excluded; no arbitration, entry or hardware timing. No new CPU execution, no new ISA forms, nominal/observed/physical CLT null. No rerun performed in review. Existing maskable integration remains distinct. No aggregate increment. Group branch fast-forwarded to main 5be2f99870986b0947bf1dcda1791224dab36ef3 before publication; main not modified. Coordinator admission pending. Next: IRQ7 integration with actual completed CPU retirement/IP transitions; LPSTOP remains open pending reference qualification.

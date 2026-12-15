# B04 four-ROM Reset — primary archive reconciliation

Evidence ID B04-FOUR-RESET-PRIMARY-ARCHIVE-RECONCILIATION-20261215. Group 04. Input 2c18b44374e4d54a0f5cfeecd46049f7d7f7f955. Historical evidence verification only; no CPU runs.

GitHub filename search located the original QSPI and post-QSPI reports under docs/en/b04-four-qspi-init-2026-12-10.md (blob 38f32d7aa7dd3fa31935ef76ab49748f7b6dbcf7) and docs/en/b04-four-post-qspi-2026-12-10.md (32831a4c8a7652a2e067abb258ae5b05b493808c). The previous guessed paths were incorrect. Both original logs already exist under docs/evidence at this input, and their complete text equals the corresponding owner Library text plus its final LF. No additional copy needed.

Reopened seven canonical log files and independently computed SHA-256 of the retrieved UTF-8 contents in JavaScript (SHA-256 self-test on abc passed). All seven exactly match the respective historical report digests:

| Canonical log under docs/evidence | Git blob | SHA-256 |
|---|---|---|
| B04_FOUR_RESET_SETUP_INITIAL_2026-12-10.log | 2fee735e921e4b5c0871448499984de11b3f9621 | 9a5551e7ad6943b68e1a5f89dccb54476316d8932899450cdfb6a6f1f12b324c |
| B04_FOUR_RESET_SETUP_FG_2026-12-10.log | 7eb39cf28088fbe630d893a00b972475f1be1316 | 10d7c1f2f0453b42a477d317d4181e85b4731a6ee91657e3e4f045b1610ad881 |
| B04_FOUR_RESET_SETUP_G_2026-12-10.log | 8c07ea85bf8f5fd93fe24320738b556bd552969d | c98a5ab4ef96cb1a21d033b3effbd6664c21953e58d83f15402b7ea75ae8c366 |
| B04_FOUR_QSPI_2026-12-10.log | 03ba575d1c53a2f758d00f07b05c8c1db8f9393b | d6667ac99388653929092b3a9203e950473bd3a17560bf5c3d30d809054c9925 |
| B04_FOUR_POSTQSPI_2026-12-10.log | ec74de79ef26ce4beeffb159ab4efcf3092069ea | e200a0ad6de2b81c32c0a2299b039a58fa6d79ed44a1f4c29233ccfe3c9991d5 |
| B04_FOUR_IO_COMPOSITION_2026-12-10.log | 31f54058ee389993242c1a92829a05b3c1304fc6 | a157215a2e4cd978257cd834a209299e66c244a086f85d7f95e067ba9a762b79 |
| b04-four-reset-retention-2026-12-10.log | 6df8f1cf256a28e1c0a0c014940ca9d7485056b0 | 3f4c77ae77539e1de1ccbb56b87f79183e6a39c9c28cd7f434933112714c6e16 |

All five final/historical runner Git identities also checked against recorded reports using GitHub metadata: tools/b04_reset_four.py 258b6fbe420c539e725f68e22e8e06d38690b3f6; tools/b04_four_setup.py 51e6013ab1e2a159957e22cbcb5e025d8c65fd91; tools/b04_four_qspi.py c86bbccd616c6a16514fe3908b51d61b192545f7; tools/b04_four_postqspi.py 87e06d52ff210e7b7cb7eae6666cdcbca18e7c28; tools/b04_four_io_composition.py ebc08501b102e9f88a9605b3cbaf12233da52a62. No new runner execution or independent runner SHA-256 claim.

## Reset setup provenance

Historical [setup report](../en/b04-four-reset-setup-2026-12-10.md), blob c5fc1c3cc585984fa1821fa545763407a8e7557c. Independent parser summed the four successful per-ROM records across the three original logs: 512/512 reported cases, 122112 steps, 56832 writes, 2048 RSR reads. Original processes exited 1, 1, 0 respectively; first two stopped with fixture assertions after previously completed ROMs. Report attributes these to an incorrectly entered digest and a variant-specific fixture mismatch. Do not label the aggregate as one successful process or a replay of the final runner on all four ROMs. Original initial and intermediate runner versions not verified here. No new cases.

## Archive correction and remaining scope

The I/O log recovered in 429e46877ad2cc05065fbd60ea9ecd6632d3b707 duplicates the existing canonical docs/evidence/B04_FOUR_IO_COMPOSITION_2026-12-10.log (identical Git blob). Earlier claims of absent canonical log and pending I/O runner were incorrect; superseded by this report. Preserve both paths for now, count one artifact and one historical result only. This also supersedes the previous QSPI/post-QSPI raw identity pending status. Seven canonical log checks PASS; five runner blob checks PASS.

Complete initial-composition runner, log and ZIP not found at the three expected canonical paths (404). Do not infer global absence. Historical 64-case initial composition report remains valid only within original scope; exact package recovery OPEN. Full Reset-to-First-Main, matched EEPROM and E2.4–6 remain OPEN. No native execution, no new coverage credit, no firmware, calibration, shared model, CI, main, registry or other-group changes. Group 01 documentary intake candidate.

# CPU16-G05-RESET-BDM-TERMINAL-01-20261212 — SYNTHETIC NATIVE PASS

## Reference boundary

Motorola CPU16 Reference Manual (1997), figure 9-2 sheets 1–2, printed pp. 9-4–9-5 (PDF zero-based pages 385–386), and §9.7.1.2 p. 9-11 (PDF page 392), original page images independently reviewed in this cycle: https://www.nxp.com/docs/en/reference-manual/CPU16RM.pdf. The reset-vector bus-error path has a distinct terminal outcome from ordinary instruction bus-error handling. The test only checks the existing serialized software fixture and terminal dispatch inhibition, not physical bus signals, debug communications or debugger behavior. Host validation failures remain separate from modeled vector faults.

## Execution and evidence

Existing runner, no source changes: Bench commit 243f919a11cf4e287629c6a0a6b795e1c8957550, blob a621f98979362e52ca98b606758245ebdde91073, SHA-256 3b48b6d8158160cea4428c8786aac462cf3dc63deb259e29e29fde5d2546d4e3. Exact bytes recovered and hash matched before execution. Six dependencies recovered from the previously verified RESET EPOCHS owner archive (SHA-256 4d07a450f6b28fb8311190246dbcba77257adc72407da27e58575dde9274b72a); CRC and 12/12 manifest hashes PASS. Runner enforces exact source and core pins. Firmware revision afa7bdb4043e2b3341a329a5c1bcca48dba3304e. Executed locally in isolated synthetic memory with Python 3.13.5; exit 0.

128 unique cases, 64 matching CPU/RawFrameCPU pairs. 1584 events: 128 assertions, 128 releases, 416 vector attempts, 16 commits, 8 NOP steps, 888 rejected operations. Outcomes: 48 BDM-labelled terminal states, 16 HALT-labelled terminal states, 48 host validation blocks, 16 committed projections. All counts refer only to the software fixture.

Independent structural recount without importing the runner: complete Cartesian matrix, all 64 paired records equal, 888 rejected-state snapshots unchanged, 1584 event snapshots checked for preserved memory and empty write footprint, and all final snapshots matched. This is not a second CPU execution and does not independently qualify the physical configuration or timing.

## Publication

[Original local evidence ZIP](05_CPU16_RESET_BDM_TERMINAL01_LOCAL_20261212.zip), 62045 bytes, SHA-256 2d2a94d788114f81d679f2ee5bc8eacc0c000f550f7fede9204ef5f3967c359e, Git blob faf63f2b8966bf6d33919a6609614375d83ae464. ZIP CRC PASS. Contains all 12 manifest entries plus the manifest itself, including original native.json (2066197 bytes, SHA-256 da048c59c5482963477d30ff06036dc9e8880b1090561060f3f871829a282b1d, blob da3d704e40c0ded4b0d88dff18520bfd50b2f66d), review.json, log, exit code, revisions and all seven exact source files. Full native JSON is preserved within the ZIP; not duplicated as a standalone Git file.

No new ISA forms, no ROM execution, no physical bus cycles or CLT, no hardware reset/debug qualification, no production scheduler or general recovery qualification. No previous matrix rerun, no changes to firmware/core/main, no aggregate unique ISA coverage credit. Coordinator admission separate.

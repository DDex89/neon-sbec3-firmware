# CAL-DISCOVERY-26 — adaptation provenance and published XDF readback

2026-12-05. Source pin 6a128c3eb135f90bfbaf6e77cb61612e8c0db0f5; both source bank blobs re-read and match CAL25 (bank0 a29905d26d99f79d36cf41ae991b0f764dea5b11; bank1 d52ae25c07425b84b3b70d4dba4e6aa60cfc4d26). CAL25 registry and document commits checked. ROM not re-fetched or rehashed in this pass.

## Read-only structure qualification

- 12A0: prior 11-byte geometry and bounded selector retained. Source bank0 lines 10250–10290 independently re-read; consumer performs signed accumulation with saturation, supporting a digital integration-coefficient classification rather than a conventional interpolated map. Physical scaling and dynamic behavior not newly qualified. No admission to editable XDF.
- 1F06: eight-byte initialization seed vector. Source bank0 lines 14245–14355 and 12920–13110 re-read. Both destination arrays are subsequently read and updated by the same adaptive routine; selection is drive-state dependent. The stock zeros recorded in CAL25 are initialization values, not a claim that subsequent learned values remain zero. Signedness, physical units, persistence and full indirect consumer closure remain open.
- New adjacent selector candidate 1F0E: seven threshold bytes for eight adaptation cells, followed by a separately referenced hysteresis byte. Evidence: bank0 lines 12920–13020. Not a normal Lookup2D/3D header. Neither the seven-byte range nor adjacent hysteresis overlaps the 347 table spans or 194 scalar starts; condition-list and exact ROM byte checks remain pending. Keep as read-only candidate pending full bound/consumer and overlap review. Do not add to confirmed counts.

Both full source banks searched for literal bases of the two original candidates and their destination arrays. No corresponding literal hits in bank1; this is not proof of absence of aliases or computed accesses. No new complete indirect graph or physical bench execution.

## Published curated XDF readback

GitHub retrieved geometry manifest blob a168bbb0b6328da56cfb37b2b141df8383c2dfa5 and existing curated XDF blob 5dcd713b2381518a030f12671e5039688b766122. Independent JavaScript lexical comparison executed over the actual retrieved XML: 45 expected tables, 45 observed, 45 matched; zero missing, extra or geometry errors. Checked embedded axis identities, widths, effective ordered byte addresses, dimensions, flags, index counts and contiguous label indexes; explicit/implicit equivalent strides normalized. Counted 49 constant and 27 flag nodes, without independently requalifying their formulas. Not an XML parser run, not native Python validator, not newly generated full XDF or TunerPro validation.

Research generator blob 1e2e825afbb32eefef0d5b2c765ca1e5efd62ead reviewed statically. Explicit pointer manifest and special word-step support remain separate from direct-index structures. No direct-index admission; retain 347 ordinary/special tables, 194 scalar addresses, 39 condition lists and the two prior 19-byte candidates as separate classes. Adjacent selector candidate pending, not counted. The 139 additional scalar definitions remain review-only.

## Blockers and next

Local /mnt/data has no checkout; getent ahosts github.com returned no address in this pass. Connector works. Native committed regression, actual full generated XDF, native xdfcheck and TunerPro remain unexecuted. Next: qualify 1F0E adjacency and selector bounds against exact ROM and condition lists; extend bounded direct/indirect inventory; verify remaining adaptation provenance; run full native generator and standalone geometry checker when accessible. No ASM, FLASH, stock calibration, XDF, either generator, CI or hardware changes. S01 OPEN.

# B01 EEPROM 15D02A-R1 — continuous early key-cycle intake, 2026-12-12

**12/12 native directed PASS. CLOSED for selected nominal early rekey with initial directed non-ring request; not physical retention or natural producer admission.** Inspection HEAD 24317b90925c74fd5685d08bd0838af9babf49e2; main 6dfd9ce6ea91d93c33cb6b7814874c309f59d57a. Original B01_EEPROM_15D02A_R1_20261212_211109_844609.zip, 33455 bytes, SHA-256 86caa63dc0ef7c2c9125f612a1eb36face3ea87076d76a14d2e190a81a3aab53. Direct archive review CRC 6/6, declared SHA-256 5/5, AST 2/2, structured JSON/log equality 12/12. Member SHA-256:
- result.json e35c8dacc7b43dc7ef00c6035f307db9d184c53e3250bb057f9ae71202e8e848
- source_manifest.json 62f4ba0ce7193854665ba3f2ef5a0451160d899914aad0f1c5c1ebdff52eefc1
- full.log 2c5a2b93b5263770895fb5f3f53b4409e2328218bea6ea508c7a722213d0924d
- runner.py 13d14e30db1549640c7e79d1e278b2bff6b98322adf443cad66f845fecd5cbe3
- base_runner.py 0a2c9e386bc3667c038ef97fba7d80be4c74a64aeda861ca9770647ac0902cbb

Runner Git blob 0315f4454dc06ad6800b7419d8d69e484c614a17 matches publication abef75bf1aec8df910c1882994d174c0722bc780; base blob 0399924636788fdbb84354defa0fe71b5317e1c9. Stock pin 804af3afbc053940aba680dd3c234df2c558ce55; ReCore pin 4a426d6b0c7ed3193f4f6c0f95e2f3a85dce7e2b; owner Python 3.14.4. Same 266+291 source-map records and exact manifest digest as 15D01. No new full remote comparison or fresh raw ROM rehash by reviewer. All four reported ROM hashes match historical manifest, including 05293013AC supplied from Desktop/repo.

| ROM | SHA-256 reported | Requested / programmed / verified |
|---|---|---|
|04887050|4d564f3b3a49b4e3eba838562c7001fe5fa10b82756cf4e57aae0019ed3138ef|1/1 each|
|04887051|5bcb410b08030ba24973e72e352bfb7e1b456b28546cecba8d1de40c32aba8ec|1/1 each|
|05293013AC|e2cd98527a32d0618d0c3f0bc0b637440d3a10e3447f93a51ae2fff49e539f23|1/1 each|
|05293014AC|504d2b0cd16be82dc8590188b55885e74e5107e45736d8d2d40fead4c373b487|1/1 each|

Independent host audit: 648/648 selected lifecycle consistency predicates PASS, including 96 snapshots with independently reconstructed 512-byte device hashes, word values, mirror values, queue flags and program counts; 24 read-init snapshot predicates; remaining per-case status/order/clocks, program ledger, shutdown counts, checksum relation, markers, final snapshot, read-init count, program event chronology and transfer ledger. 12 distinct case keys; 12 programs total, 1922 recognized QSPI transfers, 196 separate neutral completions. All cases 8 shutdown entry calls, 1 qualification, 3 hold observations, 1 key wait, 64 rekey polls, 24 recorded checksum values across cases; checksum pair difference 4, second matches reset-entry record. Full RAM snapshot absent, so actual checksum arithmetic is runner-asserted, not independently recomputed. First warm foreground pass 152698–160644 model clocks.

At key-off request: requested 3A6C/3A6C device/mirror and zero programs; program_complete 7BD4/3A6C with one program; verified 7BD4/3A6C and verification-stage queue state. In all cases the single target program completes and both device/mirror reach 7BD4 before qualified shutdown. All 12 reset entries, warm Main, warm tail and second Main snapshots retain 7BD4; no additional modeled programs after Reset. Warm read-init entry observes mirror zero with persistent word 7BD4, then warm Main publishes 7BD4 via stock initialization without a supplied cursor. Thus this is nominal key-off completion, not interruption of physical programming.

Diagnostic observation (exploratory, not acceptance predicate): all 12 report P1495/P0412 calls; all four verified-stage cases additionally report P0443/P0743/P1487. The eight earlier-stage cases contain only the first two recorded distinct report names. Do not infer stored DTC, actual electrical failure or new firmware defect; ideal QSPI/neutral outputs and elapsed model interval differ. Additional report provenance remains open. Prior original 15D02A 0/12 runner-interface failure preserved. No native repeat by reviewer. 15C03 remains 8 BLOCKED independent of this result. Next selected delta: held key-off and distinct failure/interruption outcomes with appropriate device model, reuse 15D01 and 15D02A without replay. Directed ledger 15182+12=15194; independent historical 148+269=417 unchanged, zero additive independent credit, no global deduplication claim. Group 01 owns central register. No firmware/calibration/core/CI changes.

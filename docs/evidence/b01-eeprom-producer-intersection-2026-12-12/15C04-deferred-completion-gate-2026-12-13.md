# B01-EEPROM-15C04 — deferred transaction completion qualification gate

Date: 2026-12-13. Group 03 only. Proposed task identifier 15C04. Status: PLAN_READY / NATIVE_OPEN / NATURAL_OPEN / HIL_OPEN. This is a documentary qualification plan, not an executed test or a claim of new coverage.

## Pinned evidence

Stock group HEAD at inspection: 31034280b6a03caad3aa422abf4b8067a5534461; stock main a12746d82580438387eb2fbb419f24ff79db10bb. Group branch is six commits ahead and zero behind at inspection.
- 15C03-recovery-intake.md blob d67657d6952d35dd35741b86568a8c9039bce664; 15C03-recovery-audit.json; original ZIP SHA-256 1b62f4862227afd819b28c406331da3008df01942be10b4627e50465b7a53932. Eight directed cases, 504 documentary predicates already reported. Deferral and later admission closed in that scope; admitted transaction completion not established.
- 15C01/02 intake: directed nominal serialization and directed verification recovery only. Reuse, not replay.
- 15D02A-R1/B/C/D: 48 owner-reported modeled continuous lifecycle cases already accepted in selected scope. 15D02D original SHA-256 e423c3addf1c3ca482d0a574efa0a68394542c79afa7224532febd153c696687; see 15C01-runner-recovery-and-15D02D-intake-2026-12-13.md. These cases do not establish natural completion of the deferred producer.
- 15C03 source baseline ReCore 4a426d6b0c7ed3193f4f6c0f95e2f3a85dce7e2b; prior fixture blob ae373c92f19b8847088bc536e84304818f7b747c. New runner and environment must be pinned separately.

## Exact-ROM matrix

The following identities are from the prior owner-rehashed archive, not new reviewer rehashes.

| ROM | SHA-256 | Before program / before verify (15C03) | Completion delta |
|---|---|---|---|
|04887050|4d564f3b3a49b4e3eba838562c7001fe5fa10b82756cf4e57aae0019ed3138ef|PASS / PASS|OPEN / OPEN|
|04887051|5bcb410b08030ba24973e72e352bfb7e1b456b28546cecba8d1de40c32aba8ec|PASS / PASS|OPEN / OPEN|
|05293013AC|e2cd98527a32d0618d0c3f0bc0b637440d3a10e3447f93a51ae2fff49e539f23|PASS / PASS|OPEN / OPEN|
|05293014AC|504d2b0cd16be82dc8590188b55885e74e5107e45736d8d2d40fead4c373b487|PASS / PASS|OPEN / OPEN|

## Acceptance and counting

First qualify the narrow completion delta for the eight selected existing fixture keys. Keep original historical records intact. A fresh prefix may be necessary to recreate the model state unless a validated restorable checkpoint exists; count it separately and do not award duplicate coverage. Observe admission, modeled persistence, verification, RAM mirror update and end-of-transaction state as separate outcomes; record chronological observations and unrelated-state changes. A missing trace, mismatched pin, or unqualified fixture is BLOCKED rather than PASS. Actual assertions and expected results must be derived from the exact qualified fixture and independently reviewed before execution. Do not report natural scheduling from a directed fixture: a separate normal-input continuous execution with demonstrated producer reachability, no injected transaction state, and a complete trace is needed. If reachability is not established, preserve NATURAL_OPEN regardless of directed outcome. Hardware programming and power-loss behavior require separate HIL evidence.

Archive required: exact ROM identities and hashes, runner hash, source pin and manifest, fixture description and seed provenance (synthetic if applicable), environment version, per-case trace and verdict, full log, checksums, and distinction between reused coverage and new execution. Do not include private ROM bytes in the public evidence package. No real vehicle, calibration, firmware, emulator core, CI, central register or other group changes authorized by this plan.

## Handoff to group 01

Proposed result ID B01-EEPROM-15C04-PLAN; state PLAN_READY / NOT_EXECUTED. Existing ledger remains 417 independent historical (148 B01 + 269 B02), 15238 reported directed B01, 156 reported series 15; zero new native runs and zero new unique coverage. Exact previously executed 15C01 runner provenance, individual ROM profiles, natural scheduling and HIL remain open. Required next input: owner-side exact ROMs and pinned executable offline model with a reviewed completion runner or a validated resumable fixture. This plan contains no runner and does not establish any native PASS. Group 01 owns common registry.

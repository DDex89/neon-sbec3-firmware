# B01-EEPROM-PRODUCER-INTERSECTION-15A — evidence preflight and acceptance contract

2026-12-12. DOCUMENTARY PREFLIGHT COMPLETE; NATIVE OPEN. Parent B01/B02 OPEN. Scope: offline model, ordinary EEPROM lifecycle and RAM mirror consistency, no physical ECU, no changes to ROM or peripheral model. B02 is a separate follow-up, not a fifth B01 variant.

## Baseline and inputs

Stock group branch inspection base 95fc4b084403a145f24119b9fcf3c5df45bdb788; main 071497d0216460d0986438f9d3259c752af576c6, ahead 8 / behind 0. Historical native source pin 804af3afbc053940aba680dd3c234df2c558ce55 is not automatically interchangeable with current HEAD. Resolve fixture dependency manifest before native execution. Preserve original result and source pins. All five identities below are manifest declarations, not fresh ROM byte measurements.

| Image | Scope | SHA-256 expected, 131072 bytes |
|---|---|---|
|04887050|B01 A|4d564f3b3a49b4e3eba838562c7001fe5fa10b82756cf4e57aae0019ed3138ef|
|04887051|B01 A sibling|5bcb410b08030ba24973e72e352bfb7e1b456b28546cecba8d1de40c32aba8ec|
|05293013AC|B01 B|e2cd98527a32d0618d0c3f0bc0b637440d3a10e3447f93a51ae2fff49e539f23|
|05293014AC|B01 B sibling|504d2b0cd16be82dc8590188b55885e74e5107e45736d8d2d40fead4c373b487|
|05269854|B02 separate|aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38|

Retrieved at inspection base:
- roms/README.md blob 15e1b33b1b4506e1db919eae96b637aac0ca9807
- docs/en/eeprom-128k-audit.md blob a43154673fcdb2d7c50c693a565c1e91ee88d182, especially address/state contracts, follow-up gates and checkpoint 12.
- docs/catalogue/05269854.md blob 3655d783935e10d9db6cd1ac656324ac8e7f5cc0
- tools/stock_05269854_eeprom_boundary_audit.py blob eae6bd6a9ec94e74c279b3c664772478a99ad7a7
- tools/stock_05269854_eeprom_producer_audit.py blob 611f7c031db7596654c21b8d24326e59281175c2
- tools/stock_05269854_eeprom_fault_audit.py blob 0b77bbf8880e78e8bdadb3408edae72268119a2c
- tools/stock_05269854_cam_full_cycle.py blob 9bb7bb842ea6274ec0e69d978600aaa44dd7f843
- docs/evidence/b01-warm-pass-history-2026-12-11/PRIMARY-WARM-PASS-10A-intake.md blob d29f428ce09032b130e3a5cd9773823dfe6c92f9: missing four primary warm histories registered; do not treat old checkpoint 11 OPEN entry as current.
- B01-FREEZE-FRAME-14C-14F-final-intake.md, commit 95fc4b084403a145f24119b9fcf3c5df45bdb788: closed scoped diagnostic qualification, not EEPROM durability.

## Deduplication and scope

Reuse historical 256 cold/warm paired controls, 768 PIT controls, 44 ring controls, 786 table readback outcomes; these have different units and must not be added to independent history count. Reuse SRI-07, COMBINED-06, WARM-MAIN-08A, WARM-PASS-09B and PRIMARY-WARM-PASS-10/10A subject to original individual evidence boundaries. Do not repeat historical nominal or single-request failure cases merely to populate a new matrix. Do not assume sibling equivalence.

B02: EEPROM-FAULT-07 already covers selected competing SRI/output predicates and pending-slot aging; EEPROM-BOUNDARY-09 covers selected split, verification and restart controls; EEPROM-PRODUCERS-10 covers selected foreground ownership and cam-clear tally; CAM-BOUNDARY-17 and CAM-WARM-18 separate device outcomes, verification and mirror publication; CAM-CLEAR-19 covers tally lifetime. Local B02 series also reports 269 histories, including producer/keyoff batches: obtain exact original case lists before selecting further B02 cases. Do not transfer B02 results to B01.

## New acceptance matrix (planning rows, not execution counts)

| Gate | B01 four independent ROM records | Required observation |
|---|---|---|
|15A historical evidence and identity reconciliation|Documentary preflight complete|Pinned source and existing results distinguished from new work|
|15B ordinary producer coverage inventory|OPEN|Per-image applicable producer, normal admission predicate, available fixture and prior matching case ID; distinguish natural and directed inputs|
|15C selected nonduplicated lifecycle composition|OPEN|Observe request ownership, deferral, completion and next admitted request in bounded offline model; evaluate per ROM against reviewed stock behavior, not family inference|
|15D selected lifecycle restart reconciliation|OPEN|Record three separate facts: modeled device content, verification result and RAM mirror; use already qualified warm/reset controls as reference, not new executions|
|15E intake and registration|OPEN|Raw logs, exact source and ROM identities, unique case keys, explicit model assumptions, failed and blocked cases retained|

Do not construct a full Cartesian product or prescribe a case count before admission and prior evidence are reconciled. Start with the ordinary non-ring producer coverage gap from checkpoint 12; keep any security/diagnostic-interface operation outside this contract. Treat supplied internal predicates as directed fixtures rather than natural admissions. No hardware communication or firmware change.

## Native acceptance / stopping rules

For each eligible new case: exact ROM size and SHA-256, source and model revision, fixture hash, seed provenance, actual execution environment, bounded run, initial and final device and RAM values (separate), observed verification and completion state, and reason for each assertion. Include a bounded allowed-write check and a neighboring-state control. Keep expected observations independent from actual results; mark missing oracle or unreachable state BLOCKED, not PASS. Distinguish firmware observations from model assumptions. No unsupported claims about silicon timing, interruption durability, physical device behavior or fault-free operation.

Capture full logs and machine-readable per-case results. Compare case identity against prior results before increasing counts; directed execution totals and complete independent histories stay separate. No repeat of 14C–14F, no new CI run. Group 01 owns global registry and S01 worklist.

## Disposition

Selected checkpoint 12 is still OPEN. 15A documentary preflight complete at above pin; 15B is the next open work item. No native runner written or executed here; no local ROM bytes or fresh primary B02 archives available for verification in this turn. No count increment: local accepted independent 417 (148+269); directed 15082 prior reported task executions. No firmware, calibration, shared registry or emulator edits.

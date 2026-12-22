# Group 05 — STOCK_PROFILE_ADMISSION01 (2026-12-19)
**SCOPED_PASS: real ROM replay on unchanged candidate core; synthetic coordinator NOT_ADMITTED to stock ROMs.**
G05 prior head `02458402a57cf058c4e6c24fa4f1c527ec218b37`, branch `ecu/05-cpu16-emulator`. G04 stock reconstruction pin `DDex89/neon-sbec3-firmware@5727a09a52372e7e90ea4d02606fefc776e0c22f`. All 36 source Git blobs verified (GIT_BLOBS.txt), all six assembled ROM hashes and lengths match. Direct Git HTTPS unavailable (TLS validation failed); retrieved exact pinned blobs via authenticated GitHub connector, without bypassing TLS. No ROM bytes republished, no source/core changes. G05 AUTO_IACK and DELAYED_IACK archives have identical four core SHA-256 pins. All six Group03/04 input archive hashes and internal payload manifests checked. Source evidence immutable.

## Independent reexecution, not new unique stock scenarios
| Family | ROM | Restore cases (warm+cold) | Early QSPI + first Main | First Main PC |
|---|---|---:|---:|---|
| C | 05007038 | 178 | — | 0x0739A |
| C | 05293148AA | 178 | — | 0x0739A |
| D | 05269833AH | 206 | 53 | 0x0DCA6 |
| E | 05269833AI | 208 | 53 | 0x0DC18 |
| F | 05293190AC | 214 | 53 | 0x0DC36 |
| G | 05032017AA | 210 | 53 | 0x0DC50 |
| Total | 6 ROMs | **1194** | **212** | |

All 17 replay JSONL streams exactly match Group04 references: 5 restore streams and 12 early/Main streams. Empty stderr, independent source verifiers pass. 8,643,284 actual CPU steps for restore; 15,141,487 for early/Main; **23,784,771** total, shared prefixes counted once. 10 observed cold LDED EXT events independently checked against opcode and data bytes of unchanged ROM. No new ISA coverage claimed. Family C first Main entry only; D/E/F/G first Main entry in restore or early QSPI tests, first full iteration only in 24 selected Main tests.

* C: nominal + each of 88 restore row timeout positions per ROM/mode. Stop at first timeout; only preceding destinations updated, remainder untouched (G04 runner oracle). Rekey starts with explicit synthetic RAM/key initial conditions; warm/cold conditional marker, not arbitrary hardware power-up.
* D/E/F/G: each restore row, all rows timeout and nominal. 838 cases, 86,122 observed destination writes; failed row zero, later rows still processed. Do not reuse C policy.
* Early QSPI: 148 full resets, 860 observed early transfers; 88 delayed-ready cases, 44 individual early timeout cases and 8 all-timeout. 254 withheld polls still succeed, 255 time out under fixture rules. 20/44 single-timeout flags cleared by later initialization, 24 retained. This is firmware behavior under declared initial conditions, not device timing or hardware diagnosis.
* Main: 32 expected bounded ADC polls without CCF0; 8 expected bounded loop pacing waits with CCF0 but no PIT; 24 full first Main iterations with immediate synthetic CCF0 and already accepted PIT IRQs. 1,163 completed RTIs (668 successful-path and 495 negative-control); register/context and counter deltas checked. Logical instruction periods, no physical clock. No IRQ scheduler or IACK model in stock replay. Early fixture uses pinned RawFrameCPU only for Main runs; restore scripts use core CPU, not coordinator.

## New routing admission probes
Using actual stock images and G05 RoutedDataMixin (no execution, no ROM mutation, no access dispatch), each fixture region and full previous synthetic map gated independently. The rule rejects non-ROM region starting below contiguous protected ROM size.
| Map candidate | 128 KiB C (2) | 256 KiB D/E/F/G (4) |
|---|---|---|
| Full synthetic map | reject | reject |
| Synthetic MMIO vector region 0x00000..001FF | reject | reject |
| Synthetic RAM stack 0x08F00..090FF | reject | reject |
| Synthetic timer 0x34000..34002 | binds only; not admitted | reject |
**24 new bind probes: 22 expected denials, 2 bind-only controls**, no CPU execution. Neither C timer binding constitutes real address evidence. Do not bypass ROM protection or reuse these fixtures as a stock map. Existing contiguous ROM and annotated RAM base 0xF8000 retained. Real vector contents must remain in ROM; real PIT is not the synthetic TimerBank.

## Profile boundary
Pinned assembly equates (annotations, not a hardware map certification): SYNCR_L FFA05, TCNT_L FF90B, ADCMCR FF700, ADCSTAT FF70E, RJURR0..7_L FF711..FF71F, SPCR1 FFC1A, SPCR2 FFC1C, SPSR FFC1F, TR1 FFD22. D/E/F/G RR2 FFD04/RR3 FFD06, QSPI selector 0201 and TR1 on restore SPE. C restore responds to selector 0908 with TR bytes FFD30/FFD31 on FFC1D access. Do not unify QSPI transaction layout. ADC ready/CCF0 and timer status in these runs are behavioral fixture responses.
G03 siblings 04887051/05293014AC: reviewed prior host-only 9 constructor + 19 isolation checks each, zero CPU steps, 208-row FaultTable with 5 changed attributes each; no production loader/native runtime admission. No rerun of those G03 host tests. Distinct profile metadata remains mandatory.

## Reproduction
Run the components separately as in source archives or use `replay.sh STOCK G05_EXTRACTED AUTO_ZIP DELAYED_ZIP G03_G04_ZIP_DIR EARLY_ZIP OUTPUT_DIR` (Bash/Python 3, assertions enabled). This wrapper orchestrates commands executed for this result; wrapper syntax checked, underlying commands and independent verifier executed, not a second complete end-to-end wrapper run. Only disposable copy of stock sources used by wrapper. Required input hashes in admission.json, provenance.json and wrapper. `run_profile_admission01.py` independently verifies manifests, exact byte matches, source blob IDs, ROM/table/marker/timeouts/LDED, annotated equate addresses, admission gate, and G03 scope. Source archives remain original prior publications; no modified G04 source shipped. No current physical ECU or actuator tests.
## Next
Build opt-in stock map from actual ROM/RAM and per-family register evidence; replace overridden boot fixture transactions with routed adapters while preserving trace. Use native PICR/PITR/vector-derived IRQ sources, explicit ADC CCF0 and QSPI status/timeout state; only then connect current G05 coordinator to a stock boot and first Main oracle. Verify every RTI and delayed ACK boundary, negative ADC/PIT cases and retained-versus-cleared error flags; expand iterations only after trace parity. Coordinate with G04. No promotion of production loader, G03 runtime or hardware qualification.

# Group 04 — AH local evidence reconciliation (2026-12-10)

ID: B04-AH-EVIDENCE-RECONCILIATION-20261210. Documentary registration candidate only; no new ROM execution or unique coverage. Owner group 04, CPU16 Family D, original 05269833AH, 262144 bytes, SHA-256 `91cb7e264c3cc657153ccab9c8137ef2ae12d96ce5dae670ed29a4a3ed6af9da`.

Stock base `443f7d9afa8c28fd87615e26b569e6d2b9f24ce8`; Bench base `70de4b8a5bf38e01b2037ea9ae40ce31217b8410`. Compared Stock docs/en/shutdown-256k-audit.md (blob b4889900d77fc2ec2b7b0f810b25ed791bff7003), Bench RESEARCH_REGISTER.md (3629b77778b2524358dd087ac9f50ca3d2f08f6d) and STOCK_S01_WORKLIST.md (231c8062f6344faab9a6bf89c5486f900a2e640c). All 24 exact local IDs absent from these three checked documents. This is a registration gap, not proof no equivalent technical coverage exists elsewhere.

Local inventory independently hashed 24 reports, 33 logs, and 26 runner versions (83 artifacts); each report contained at least one digest matching a local evidence artifact. Full inventory filename B04_AH_EVIDENCE_INVENTORY_2026-12-10.json, SHA-256 a0329182abf7e90370fee35b5fdd7f5be9b58bfdaadc36dc19c2e0fe65a0ba57. Raw artifacts remain in owner session, not published here. The following counts are historical report claims, not independently replayed in this reconciliation; different units, overlapping slices and held-gate controls must not be summed as unique trajectories.

| Evidence ID | Reported passing cases | Local report SHA-256 | Scope |
|---|---:|---|---|
| B04-AH-ADMISSION-20261209 | 7 | `10dd3d93fb6e535369b7ee7e037d3d24ca276426b132568eeea67ce023458a7a` | Archived-model admission |
| B04-AH-CHECKSUM-CONFIRMATION-20261209 | 4 | `2f38bdb5e56a4fa248290feb5c90ef4fb7c13606ed98c64ee098f863bc084bae` | Selected shutdown checksum |
| B04-AH-OUTPUT-QSPI-20261209 | 2 | `cf330c86bdfbc2f188e5d9aa59c23319496f43dd3efacb51db07514ecdee2f0d` | Selected shutdown outputs |
| B04-AH-HOLD-20261209 | 7 | `cc97adfd59361d1c19da48be46697daefdd6e0cd29d8cc7afd591a72b04fbb7e` | Selected hold histories |
| B04-AH-REKEY-20261209 | 69 | `5fe9eff6fc633b7cd17a940fd1ef42ed134ce379c17b8f9d7893559a3b59fd1a` | Selected rekey histories |
| B04-AH-COMPOSITION-20261209 | 3 | `d0ab585da0f0fa760403a06043ea4c6147b1fe9e39bc834efc0b6d3c679ba486` | Continuous selected shutdown to guarded Reset; initial tool timeout, third case separately completed |
| B04-AH-RESET-RETENTION-20261209 | 8 | `62405f27e1a1af875da2b88af8cbcf498dbe21e00981e9f8c2ed72be8e53e199` | Isolated retention fixtures |
| B04-AH-RESET-SETUP-20261209 | 4176 | `41bfbbbac1bea6be7a1172ec56d6b60f969586911e5a84ffa1d2fb8e2ff6b8aa` | Selected setup and marker consumer; initial guard correction |
| B04-AH-QSPI-INIT-20261209 | 268 | `322643608142e178d2bce64797ec199573844f3dc925bf9ad29df259999de19b` | Synthetic peripheral responses |
| B04-AH-RESET-COMPOSITION-20261209 | 12 | `64edb9159ace713eaa23cc6c8c9276eabfb4839ee52d799403afc837c8328800` | 8 warm and 4 cold-prefix compositions |
| B04-AH-STARTUP-ADC-20261209 | 5 | `8dfbc1a23cbb8bc78ddd14f02592fdabbb1b7c3289277565cfdb67cf5802727e` | 4 completed slices and 1 held-gate control |
| B04-AH-STARTUP-OUTPUT-20261209 | 41 | `1c217834c9a4e337b17397040e86126538392f3f720c9a7884ec7f5a48609b73` | Selected output-init slice |
| B04-AH-EQUIPMENT-20261209 | 256 | `2b6054f2f0fec79677d42e80fc0a8474b52b422b4eb8f02f41f530be43835fe0` | Selected equipment-init slice |
| B04-AH-STARTUP-EEPROM-20261209 | 1030 | `0f37e3806626d3ad7066b1c77d91e7d6fe6212e7e40f4cc89c9e26cf2537008b` | Read-only synthetic responses, corrected endpoint |
| B04-AH-STARTUP-TEMPERATURE-20261209 | 1038 | `03a8ad91a6639815428c0d93fde6eecba3aab2cd0b2bad8f4e0be0328ddd5a31` | ECT/IAT selected matrix, corrected oracle |
| B04-AH-STARTUP-AUX-TEMP-20261209 | 524 | `7f60d0a2eb42335c055a03e8b20c85f0d81193dd82baccb2f74e09281b5d2ae0` | Auxiliary sensor initialization |
| B04-AH-STARTUP-TPS-20261210 | 65792 | `7b591a8f0a9141ae5c6d68067f2913f123e55844f289a61d6a7fc2d4733ae16f` | Full TPS pair matrix plus selected caller; full-slice exit not independently captured |
| B04-AH-STARTUP-PRE-MAIN-20261210 | 1048 | `f8625ed62a63d7775d1ade6f97753659dfe54e35159f6c57b773bef83d487c39` | Two independent slices |
| B04-AH-STARTUP-TIMER-GATES-20261210 | 1136 | `838c71ed3752fdbca224de2ed80b9f70159fdd9c9426cd0aceccddbb03d98914` | Three independent timer and gate slices |
| B04-AH-STARTUP-DIAG-20261210 | 67840 | `03a698d6240b85f6f510dcbfdb685c1533e9889b28578da6fb2da9ed242bbf6b` | Four independently executed routines |
| B04-AH-STARTUP-O2-OBD-20261210 | 1584 | `fdab38af538acbf21f2639dc1b98b3ffcc0bd8d86cacda6a6c014e5d1b0fb0c7` | Partial OBD coverage; initial OBD oracle corrected |
| B04-AH-STARTUP-NV-20261210 | 14848 | `2380b65eb80426892c6128da526c02e28fe21ad12a821f3078259af72a60e4e1` | Selected RAM-ring read-only fixtures |
| B04-AH-FINAL-COMPOSITION-20261210 | 56 | `a7aa32d06581da9abe0120e6c8de421c2b188d3616052dd0ad1b0727d9f8b601` | 48 MainLoop-entry and 8 held-gate controls |
| B04-AH-CRANK-PURGE-20261210 | 528 | `6045f3f5c830f1c677c53fffe0aa69997c09c7d97984341a9dfa2af7a9a27768` | Nominal continuous DB02–DB82; limited arithmetic assertions |

## Remaining coverage

AH selected continuous shutdown to guarded Reset: 3 histories; selected early Reset: 8 warm and 4 cold-prefix histories; selected final tail: 48 MainLoop-entry and 8 waiting controls; selected DB02–DB82 composition: 528 histories. The remaining DBAE–DC0E startup dependency and integration across the separately qualified middle slices remain open. No complete same-instance shutdown through First Main; no execution of First Main asserted. No matched AH EEPROM supplied. Other AI/AJ/F/G 276 rekey histories and guarded Reset entry smoke reused without new count; their post-reset full trajectories remain open. Family C residual producer/fault/RING/main/IRQ and full shutdown remain a separate Group 04 scope. Group 05 owns shared peripheral/IRQ behavior; Bench offline ADC replay is not equivalent to exact-ROM startup. No firmware, calibration, common core, CI, hardware, or common MD/JSON registry changes. Group 01 owns final registration and deduplication. B03/B04/S01 OPEN; physical DEFERRED.

Next: reconcile independent normal startup procedures and required peripheral inputs, then integrate longer nominal trajectories without skipping unqualified procedures or substituting an unrelated EEPROM. Publish individually reviewed group evidence separately before claiming remote replayability.

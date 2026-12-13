# B04 E2.4 admission — independent archive reconciliation and handoff

Evidence ID: B04-E2-CHAIN-AUDIT-20261213. Audit input revision b92f6b41e6aba46a48763cdd8dbd8d0af8b706b1. Exact admission summary published at a981dee6f4bdc920f8f9fddc21b50b92a165bd59, Git blob 525683f4529fd832bc6fa518b3dfb8c31a46fe6a.

## Local evidence checks

Read the four existing ZIPs without executing any included code. Checked ZIP CRCs, unique member names, exact manifest membership and member SHA-256. Independently indexed JSON rows by ROM SHA-256 and case, compared repeated row sets and matched the adjacent RAM digests.

| Artifact | Bytes | SHA-256 | Git blob | CRC | Manifest |
|---|---:|---|---|---:|---:|
| B04_ADC_E2_CONVERSION_JOIN_20261213.zip | 4720 | 647902facf771b2f67972843ccb0139928644d721feedada3a0ed1986a9cc25a | ea51657fa3f4dca4e8cce90caac6a42fbef6efc4 | 5/5 | 4/4 |
| B04_ADC_E2_ACQUISITION_JOIN_20261213.zip | 6659 | be14ef97f5d8e37fb52870400f27c712960045fe7051e1b8836d1e720f9cf5f9 | 9ca01f20188e70fafd36674002502797bab0751d | 6/6 | 5/5 |
| B04_ADC_E2_STATE_JOIN_20261213.zip | 8718 | 0c6a1ea5d92b09684afd469521b83bf290b92270850b4314d9fe6f6c92489546 | 4634407990941e5eec84f6665d8445d68243cbed | 7/7 | 6/6 |
| B04_E2_STAGE4_ADMISSION_20261213.zip | 7055 | c411efacb301f4f2f8267cc67769f8d34312e19dfa1042be271ee46dfc149507 | da471b8c139c0ed6651fa2cad4b6379a39c8ba7d | 5/5 | 4/4 |

Totals: CRC 23/23, manifest hashes 19/19. Conversion rows 20/20 exactly equal across applicable archives; acquisition rows 16/16 exactly equal. All 16 completed producer keys match across all four stages; acquisition-to-state and state-to-admission RAM digest links 32/32. Four bounded waits excluded. E2.1–3 additional retired instructions 464 + 252 + 2728 = 3444 across the same 16 trajectories. All 16 E2.4 stops are peripheral admission stops with unchanged FLASH; the 16 interrupted counter increments are excluded from retired totals. New CPU executions 0; newly qualified trajectories 0. A first audit-parser attempt assumed an incremental counter on bounded-wait rows and raised KeyError; the corrected parser sums only completed conversion rows. This is an audit-script issue, not an ECU issue.

## Model ownership and scope

Observed main a12746d82580438387eb2fbb419f24ff79db10bb and group-04 audit input revision. Both retain the historical model identities:
- tools/cpu16sim.py: 6d3b53e241085d4f686af59a06cb5a3c05315d37
- tools/cpu16.py: 9da4a5068bda97cd35f7b0f7556c166edeee2085
- tools/cpu16_isa.json: 7cc7427ae08bd042e4ec007aab8f3458257d5742

Historical [shadow report](../b04-e2-qspi-shadow-2026-12-11/README_E2_QSPI.md), [timeout report](../b04-e2-qspi-timeout-2026-12-12/README_E2_QSPI_TIMEOUT.md) and [continuous-prefix report](../b04-e2-continuous-prefix-2026-12-12/README_E2_CONTINUOUS_PREFIX.md) remain separate evidence: respectively 512 isolated selected scenarios, 224 isolated selected scenarios and 256 synthetic-start six-stage trajectories. None supplies qualification of E2.4 on these actual ADC producer states. Do not add historical counts to the current 16.

Group 05 dependency: request a documented decision on the offline peripheral-model qualification/admission boundary, with applicable model identity, supported scope and evidence. No change to the model or admission guard in group 04. This document is the handoff record; it does not assert that another group received or accepted the request.

Current status: E2.1–3 PASS on selected continuous sample; E2.4 diagnostic boundary confirmed, completion OPEN (0/16); E2.5–6 and full ADC-to-E2 remain OPEN. No EEPROM, First Main or hardware qualification.

## Publication

The conversion archive is already present in the repository. Acquisition, state and admission original ZIPs are still pending remote publication; their local checks passed. The exact admission summary is available [here](summary.json). Direct Git access in the local environment failed DNS resolution; connector text publication works. An exact-copy bundle of the three pending ZIPs was prepared locally: B04_E2_PENDING_ARCHIVES_20261213.zip, 22902 bytes, SHA-256 f236700189d4ba5abe62980ef7b5bcd6e4ea23203b49764238cbf57554f100dd. It is not claimed to have been published.

Group 04 evidence only. No firmware, canonical CPU model, CI, main, shared registry or other group changes.

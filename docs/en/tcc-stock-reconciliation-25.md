# TCC-25 — nominal closed-throttle baseline lifecycle
2026-12-06. Owner: Stock SBEC3/main. Scope: ordinary sensor representation, initialization and learned baseline; documentary source observations only. Preflight central JSON profiles/ECU_RESEARCH_REGISTER.json blob 3ff5f1e609b267a8b5c03cafe78db013a8ad000f (450 researchDeltas); central MD ed5ac19227bc189d7f1bbb58566ee0328cd0a143, worklist 56705002ecc4eb8fd020bf1e75bc38178f25c1b8, stock references a3e7364beac6bfde9279a8aef8d38416fb8982ee. TCC-24 report blob 60472a46cb9f2a4f2842479e13b434ddc5a23dd9 retained. Reuse TCC-19/20/23/24 and HC11-138–144 (including retention ownership), MAIN-43 historical 43200 calls; no duplicate runtime counts.

## Selected nominal source observations
Previous chat inspected one representative per A–G family: selected learning sequences use ThrottleClosedDefault as a calibrated bound, and update ThrottleFilterState separately (7/7 each). This is not merely an initial value; complete learning semantics remain partial. Current pass checked bank0 in the same seven representatives. All seven contain a selected direct default-to-closed-baseline initialization, and a subsequent selected ordinary initialization sequence publishes measured throttle, updates the closed baseline using its existing value and publishes relative throttle after the baseline update. This establishes local order and distinct roles, not a proof of prior-state validity, persistent recovery or first valid acquisition. Raw-to-Throttle assignment and relative arithmetic already counted in TCC-23/24; only the initialization and ordering observations are new.

| ROM | bank0 blob | selected default initialization line | selected ordinary baseline comparison line |
|---|---|---:|---:|
| 04887050 | 601d59d4e39ce5623a2b7960d8de913c3d9b0c11 | 18258 | 18637 |
| 05293013AC | 81aa8e6db5ed95e74c9b8a05034ba09bb72c181d | 18449 | 18849 |
| 05007038 | d169b26557a54632d84a84f7689c40bef04fb5d3 | 11152 | 11509 |
| 05269833AH | 4031921cdcec924f60e045067461212e9f9df655 | 15557 | 15988 |
| 05269833AI | 85bb3a253216885ffd155f27aa9e3fe2019848bc | 15741 | 16175 |
| 05293190AC | 2941e3ebd1d6932193a3fd69939a849823594850 | 16779 | 17213 |
| 05032017AA | 9004837bfeb924ea18b3042e4f505138477bd6ff | 16245 | 16692 |

## Evidence boundary
Default assignment STATIC PASS 7/7; local order of baseline update before relative publication STATIC PASS 7/7. Do not equate default, learned minimum, filter state, relative value and retained state. Existing reset and EEPROM reports do not establish dedicated TPS persistence. Exact applicability to 05269854, sibling variants, first valid acquisition, actual warm/cold recovery, full learning lifecycle and TPS/TCC integration remain OPEN. Physical deferred. No native/model executions, new ROM reads, firmware, calibration, XDF, emulator, CI configuration or hardware changes. Registration separate from technical closure.

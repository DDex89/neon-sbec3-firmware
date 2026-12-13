# MAIN-74 / IAC-REGULATION-01 — target producer observation gap (2026-12-13)

**Selected source producer census STATIC PASS; existing trace reconciliation PASS. Active regulation and writer attribution remain OPEN.** Inspection HEAD d62ecffadd6eec764329d6889a478f0075a7b512. Group07 only.

Target 05269854; source bank0 a29905d26d99f79d36cf41ae991b0f764dea5b11, bank1 d52ae25c07425b84b3b70d4dba4e6aa60cfc4d26. Re-read exact manager, ordinary error/adjustment and driver source. Manager has several distinct target producers, including the conditional startup-related target calculation, selected ordinary corrections and paths publishing target and software position together. A lexical scan finds ten direct byte-store sites in bank0 for the target field, and three direct target modification sites in bank1 in the output-test area. This is a selected lexical census, not an exhaustive alias/word-store census or proof of reachability. The ordinary driver consumes target and updates digital position separately. The signed adjustment path is not the only target producer; absence of its entry does not imply target cannot change. No modification of firmware or diagnostic logic.

## New read-only analysis of existing owner trace

Reopened /mnt/data/07_IAC_CADENCE03_20261213_041742_518055.zip as inert data using Python zipfile/csv. Archive SHA-256 independently recalculated: 06b42c34a2dd29a71c8e515878af556a35b2403bfa51752d4c6bb7d0f69b26a0; CRC PASS. Reuse fixture c1c27611af370f5a1e6a0342215c2caac6e066d6 and owner-reported ROM SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38. No fresh ROM or dependency bytes.

6031 existing rows, observed target histogram: 0 (3), 82 (47), 106 (369), 131 (55), 143 (5541), 118 (16). Twelve changes between adjacent sampled rows, including four initial upward changes (0->82->106->131->143) and four paired temporary excursions 143->118->143. Each excursion includes PIT_DUE, PIT_ACCEPT, PIT_IN and ELIGIBLE observations; none includes a DRIVER_IN, DRIVER_OUT or MANAGER_IN sample. The 156 existing driver entries/returns sample only 82,106,131,143. The 101 manager entries sample 0,82,106,131,143. Thus the sampled temporary target excursions are not captured at the downstream consumer entries and must not be inferred from final target alone.

| Excursion | First sampled 118 clock | Last sampled 118 clock | Next sampled 143 clock |
|---|---:|---:|---:|
|1|6474968|6475110|6489306|
|2|6675674|6683186|6690010|
|3|7879896|7880038|7894234|
|4|12897504|12897646|12911834|

These are sample brackets, not actual writer timestamps or exact pulse duration. No attribution of the excursions to a particular source routine, sensor, control error or defect. The existing timing trace lacks the necessary simultaneous sensor/error values and instruction-boundary target changes. Prior long IAC traces also do not establish the actual producer. Reuse their evidence without recount; no new CPU execution.

Next distinct gate: passive instruction-boundary target-change attribution, simultaneous processed MAP/TPS/RPM/temperature, selected error operands, manager and driver entry/return. A change not consumed by the driver remains a transient publication, not physical motion. Ordinary model observation only; do not force RAM, bypass qualification, change firmware or connect real actuator. Active closed-loop behavior and physical qualification remain separate. Zero new native cases; zero additive global coverage. No other group, shared registry, emulator, CI or calibration changes.

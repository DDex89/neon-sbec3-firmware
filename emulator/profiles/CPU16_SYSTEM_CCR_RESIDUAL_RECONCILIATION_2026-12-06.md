# CPU16 system-form CCR residual reconciliation — 2026-12-06

Documentary audit only; no new execution. Read the canonical register and pinned [Q01 manifest](https://github.com/DDex89/neon-sbec3-firmware/blob/aa1984f1721dd60c5e3ed302baf710b3c7124658/docs/en/cpu16-qualification-01-manifest.json), [Q03 matrix](https://github.com/DDex89/neon-sbec3-firmware/blob/136d0ecc936036a99c825054f12b746162805665/docs/en/cpu16-qualification-03-transfer-integer-ccr-opcodes.csv), and the two historical fixtures. Both fixture blobs match the Q01 manifest and both suite exit codes are zero.

## Selected modeled CCR assertion evidence

| Form | Historical source | Assertion classification |
|---|---|---|
| RTS | cpu16frames.py | Direct whole modeled CCR comparison on completed ordinary return |
| RTI | cpu16frames.py / cpu16_system_regression.py | Direct whole modeled CCR comparison for selected historical model states |
| LPSTOP | cpu16_system_regression.py | Direct CCR comparison in selected model entry cases |
| WAI | cpu16_system_regression.py | Direct CCR comparison in selected model entry cases |
| SWI | cpu16_system_regression.py | Direct CCR comparison in selected historical model states |
| BGND | cpu16_system_regression.py | Direct CCR comparison in selected model states |

Pins: cpu16frames.py eb61ab99665496de6c06d94efd42b32c1cb49e58; cpu16_system_regression.py 232f74c4f0a81d7f45f243d73d089ebac66259fe. Credit only presence of selected whole modeled CCR assertions, not complete architecture, lifecycle, interrupt or physical device qualification. System state model limitations remain open. Do not credit all suite observations as full-CCR cases merely from aggregate counters.

## Remaining ordinary forms

BSR, LBSR and the residual JSR form have prior targeted observations, but the reviewed historical ordinary call fixture does not explicitly compare live CCR immediately after each call. Existing observations are not new executions. Keep these three forms open for selected full modeled CCR evidence. No new runner or runtime result claimed here.

## Consolidation

Canonical Q03 matrix: 805/842 selected whole modeled CCR. Owner NOP: +1 documented separately. Proposed historical reconciliations: 24 data/DSP + 2 MAC/RMAC + 6 system forms = 32. Potential selected whole modeled CCR 838/842. DAA separately has selected defined-field coverage (V undefined), bringing the combined scoped candidate to 839/842. Three ordinary forms remain outside that proposed scope. This is not an authoritative matrix update or a claim of architecture-wide conformance. No additional unique target forms, new executions, or firmware cases. No core, firmware, calibration, CI or hardware changes.

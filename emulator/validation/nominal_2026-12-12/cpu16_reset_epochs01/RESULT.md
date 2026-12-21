# CPU16-G05-RESET-EPOCHS-01-20261212 — NATIVE PASS (synthetic fixture)

Owner WSL execution, 2026-12-12. Independent archive readback performed; no new execution or rerun by reviewer.

- Archive: `05_CPU16_RESET_EPOCHS_20261212_225957_352194987.zip`, 86943 bytes, SHA-256 `4d07a450f6b28fb8311190246dbcba77257adc72407da27e58575dde9274b72a`.
- ZIP CRC PASS; 13 regular members, including manifest. All 12 manifest entries verified, four core Git blob IDs and SHA-256 pins match, three test source SHA-256 pins match. Exit code 0.
- Firmware revision `afa7bdb4043e2b3341a329a5c1bcca48dba3304e`. Runner SHA-256 `225ae07894bd4f722eb208a03c6ba1c32110d19c6f1a908c6fad805b16cb1bce`. Python 3.14.4.
- Preflight: 12 scenarios, 204 checks, PREFLIGHT_PASS. Exact preflight.json SHA-256 matches the earlier preflight report; original separate preflight ZIP not recovered here.
- Native: PASS, 48 unique cases, complete Cartesian matrix (CPU/RawFrameCPU × WAI/LPSTOP × first warm/POR × second warm/POR × partial/blocked/ready). All 24 corresponding cross-core pairs match in archived state and events. Recounted 1056 events from primary JSON.

| Event | Count |
| --- | ---: |
| Suspend | 48 |
| Explicit reset assertions | 96 |
| Releases | 96 |
| Rejections | 396 |
| Vector attempts | 336 |
| Committed projections | 64 |
| NOP steps | 20 |

Scope: two explicit host reset episodes after simulated WAI/LPSTOP, serialized synthetic reset lifecycle as defined in PREFLIGHT.md. No claim of automatic silicon recovery, physical wake, hardware reset clocks, BDM/HALT, production ROM mapping, timing or additional ISA coverage. Native report records newISAForms=0, physicalWakeCount=0, ROM and all CLT fields null. No aggregate unique coverage increment. Do not repeat this matrix absent a revision change or concrete discrepancy.

## Publication and admission

Owner synthetic native matrix complete. The report and exact archive member hash manifest [SHA256SUMS.txt](SHA256SUMS.txt) register the result. The exact primary [preflight.json](preflight.json), [launcher.log](launcher.log), [exitcode.txt](exitcode.txt) and [revisions.txt](revisions.txt) have now been published and their Git blob identities verified against the original owner archive. The exact full [native.json](native.json) is now published as a single file (1895354 bytes, SHA-256 `8f3300974eec738e2f0838334e9ee67ecd967d329e9611b37d7b43db36ba2565`, Git blob `4d5f8c16e6d39a65d675b82a3074c6a9f25b2537`). Its Git blob matches the independently read original owner ZIP. All primary reports are published. The exact [original owner ZIP](05_CPU16_RESET_EPOCHS_20261212_225957_352194987.zip) is now published (86943 bytes, SHA-256 `4d07a450f6b28fb8311190246dbcba77257adc72407da27e58575dde9274b72a`, Git blob `0b5ef71175af3afe5343bd9d551ed351c993bc91`), matching the original attachment byte identity; repository directory readback verifies its size and blob. Publication of this native evidence package is COMPLETE. The distinct historical standalone preflight ZIP remains unrecovered. No additional execution or coverage. Coordinator admission remains separate. No changes to main or CPU core.

## Historical preflight recovery package — 2026-12-12

The exact reconstructed attachment [05_CPU16_RESET_EPOCHS_PREFLIGHT_RECONSTRUCTED.zip](05_CPU16_RESET_EPOCHS_PREFLIGHT_RECONSTRUCTED.zip) is preserved (11965 bytes; SHA-256 `b4321ac224b5bfaaef142711236aed6f0ad95dbebe7f7c2bde50e42f1396c4cb`; Git blob `9d286fd8354dd521da616ed73ddca04b6a1a5c90`). Local ZIP CRC PASS, 5/5 reconstruction manifest entries verified; the source native archive CRC and 12/12 manifest entries also verified. The four historical payloads (preflight.json and three runner sources) match the recorded historical SHA-256 pins. RECOVERY.md and SHA256SUMS.txt are newly generated. Status: RECONSTRUCTED / VERIFIED PAYLOAD. The original standalone preflight ZIP (SHA-256 `2ae7d8353491503492752a14217a4790302d08b919f53009395f3be83c54a5e6`) remains unrecovered; no claim of original container identity, complete historical membership or new execution/coverage.

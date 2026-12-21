# CPU16 timing implementation readiness — 2026-12-06

Static readiness audit; no new CPU execution. Existing [semantic and timing reference matrix](https://github.com/DDex89/ECU-Test-Bench/blob/24919dd7eb45c3ed9340a94ee7d277d9dc1a050f/profiles/CPU16_SEMANTIC_TIMING_REFERENCE_MATRIX_2026-12-06.csv) and [owner exact-catalogue replay](https://github.com/DDex89/neon-sbec3-firmware/blob/5f017ccc28730a70d89e31bf0910dbad458a12e3/docs/en/cpu16-nominal-reference-accounting-02.md) remain valid in their scopes.

## Baseline and missing capability

| Inspected source | Git blob | Finding |
|---|---|---|
| Stock main tools/cpu16sim.py, at inspection | 6d3b53e241085d4f686af59a06cb5a3c05315d37 | Source header explicitly excludes timing; steps is an instruction counter |
| [Q01 pinned candidate tools/cpu16sim.py](https://github.com/DDex89/neon-sbec3-firmware/blob/aa1984f1721dd60c5e3ed302baf710b3c7124658/tools/cpu16sim.py) | f5c4cfb51094d65720a95ce361888025dac3b65c | Header excludes timing; steps increments once per decoded instruction |
| [Reference accounting helper](https://github.com/DDex89/neon-sbec3-firmware/blob/9d3604b2a6f1887fe267807079c61eeaa62aef6a/tools/cpu16_nominal_reference_accounting.mjs) | e1141e9f83339dac424dedb2f4255760d0f088e2 | Pure documentary aggregation, not an execution clock |

The stock main and qualified candidate are different source identities. Do not silently treat a main-branch change as covered by the pinned candidate tests. No CPU16 dynamic timing implementation was established by inspected files. Targeted commit searches for CPU16 timing/cycle-model work in ReCore and ECU-Test-Bench did not identify a separately qualified CPU16 execution clock; negative search is not proof of absence across all branches. A result for FCC timer modeling is architecture-specific and not transferable as CPU16 timing evidence.

## Evidence gate

Keep instruction count, nominal CLT, independently observed simulated clocks, physical clocks, and host elapsed time distinct. Reference inventory: 793 fixed, 33 nonfixed nominal, 16 restricted/N/A. Reference accounting replay is CLOSED; repeating it cannot qualify execution clocks. Runtime timing: no independently validated observations established here. For the next ordinary fixed-duration qualification use a version-pinned isolated model and an independent measurement source; retain clock domain, reference identity, measured value, measurement uncertainty and conditions. Unknown or restricted timing stays unqualified; do not substitute nominal values for observations. Start with ordinary data/arithmetic semantics. Conditional, device-dependent and other specialized timing remains separate.

No new dynamic steps or firmware counts; no firmware, simulator source, CI, calibration or hardware changes. Existing semantic qualification unchanged. Runtime timing integration and physical measurement OPEN; S01/B03/B04 unchanged.

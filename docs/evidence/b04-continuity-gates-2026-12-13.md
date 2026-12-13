# B04 — remaining same-instance composition gates, 2026-12-13

Evidence ID B04-CONTINUITY-GATES-20261213. Baseline 0117974e10f149004b47a5a0584d4456d00854d2. Group 04. Read-only reconciliation of published reports at this exact revision; no CPU execution, hardware testing, or new trajectory credit.

## Updated composition boundary

The 2026-12-11 [boundary matrix](../en/b04-four-composition-boundaries-2026-12-11.md) predates the E1/E3, E2 and late-join evidence. Its original gap classifications must not be treated as the latest status. The following table distinguishes executed slices from state continuity.

| Boundary | Current evidence | Remaining gate |
|---|---|---|
| Initial Reset to initial warm checkpoint | 32 warm and 32 cold-prefix histories, single-instance within each history | Actual shutdown-produced state not carried into this matrix; cold EEPROM transaction absent |
| E1 | 80 isolated expected outcomes | Same-instance transition from initial Reset into ADC |
| Initial ADC | 16 completions, four bounded waits | Producer provenance into E2; do not count waits as completion |
| E2 nominal prefix | 256 selected continuous trajectories | Actual upstream ADC state and post-prefix EEPROM-dependent connection |
| E3 | 4096 isolated outcomes; subsequently 512 original call/return and 512 skip cases inside the late join | No separate E3 repetition required merely for composition within the already accepted late slice |
| Temperature through CalcDeadTime and CrankFuel | 1024 continuous selected trajectories, subsequent metadata observations and arithmetic sample PASS | Upstream EEPROM-dependent state and continuation toward First Main remain unqualified |

## Specific remaining middle connection

Parsed the per-ROM tables of the published E2 prefix and late join reports independently; all four have different end/start anchors with an identical arithmetic address separation of 40 bytes. This separation is not a count of instructions, paths or executed bytes. More importantly, the late-join report explicitly states that its initial state is an independently seeded post-EEPROM-dependent state, not a snapshot from E2.

| ROM | E2 prefix cases | Late-join cases | Same-instance E2-to-late provenance established by these reports |
|---|---:|---:|---|
| AI 05269833AI | 64 | 256 | No |
| AJ 05269834AJ | 64 | 256 | No |
| F 05293190AC | 64 | 256 | No |
| G 05032017AA | 64 | 256 | No |

Acceptance requires the exact original paired EEPROM input, documented provenance of the initial RAM state, and observed uninterrupted state continuity across the intervening original operations. An unrelated EEPROM, a synthetic downstream snapshot, or summing the two case counts cannot establish this result. No claim that the 40-byte anchor interval is the only missing behavior. The present branch has no newly qualified complete Reset-to-First-Main trajectory in this review.

## Sources pinned at baseline

- [Initial composition](../en/b04-four-initial-composition-2026-12-10.md): blob 40430f3d2b12bfff6d460ee834c5767fca0ee2a4.
- [Initial ADC](../en/b04-four-startup-adc-2026-12-10.md): blob c4dd1b00600576aed7160cbf10fa7acc4058d92d.
- [E1/E3](b04-deadtime-e1-e3-native-2026-12-11/README.md): blob b45dfa3608b98d7219feba4bac5ec679e3a71c52.
- [E2 prefix](b04-e2-continuous-prefix-2026-12-12/README_E2_CONTINUOUS_PREFIX.md): blob c71097ae7ac05a07f0ce77ceb2061871c771c4f2.
- [Late join](b04-late-join-2026-12-12/README_LATE_JOIN.md): blob 4caab244d4f493e5239cc22e64cfac72706c26a6.
- [CrankFuel join](b04-crankfuel-join-native-2026-12-12/README.md): blob 6bd26152818db3d635600ceb5867264ea00f2343.

Numerical evidence archive publication CLOSED per 0117974e10f149004b47a5a0584d4456d00854d2; previous local-only status superseded. Wider native numerical qualification remains OPEN. B03/B04/S01 OPEN; physical DEFERRED. Next independent nominal continuity gate: initial Reset through the previously qualified ADC prefix with original unmodified offline execution; matched EEPROM-dependent composition remains separately blocked until input provenance is established. No firmware, core, CI, main, other group or shared registry changes.

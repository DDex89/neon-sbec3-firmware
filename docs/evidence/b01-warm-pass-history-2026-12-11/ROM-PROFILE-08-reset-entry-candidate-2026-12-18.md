# Group 03 — ROM-PROFILE-08 bounded reset-entry candidate

2026-12-18; group head before this evidence: `36e27fa8f279018b1c6c63abd8202d86c805c669`.
Prerequisite: [ROM-PROFILE-07-explicit-loader-full-qualification-2026-12-18.json](ROM-PROFILE-07-explicit-loader-full-qualification-2026-12-18.json) (5/5 constructor gate PASS).

All five actual saved owner ROMs were independently identified by whole-image SHA-256. New sessions use the exact-ROM loader. Conditions: no crank/cam edges, unchanged fixture default sensor inputs, constant timeline 800 rpm for host time conversion only (no engine motion), 16.777216 MHz nominal clock, existing fixture's bounded Reset boot with 0.5 s maximum model time. Stop **before executing the first MainLoop instruction** at the SLOCK branch's target. No main-loop, relay, ignition, injector, IRQ scenario, physical or timing qualification.

| ROM | Reset vector | Exact MainLoop entry | Executed CPU instructions | Model clocks | Checks |
|---|---:|---:|---:|---:|---:|
| 04887050 | $0C760 | $0D0AE | 40,521 | 350,254 | 12/12 |
| 04887051 | $0C760 | $0D0AE | 40,524 | 350,264 | 10/10 |
| 05293013AC | $0C860 | $0D1EE | 41,763 | 359,802 | 12/12 |
| 05293014AC | $0C860 | $0D1EE | 41,760 | 359,792 | 10/10 |
| 05269854 | $0C760 | $0D0AE | 40,603 | 350,838 | 12/12 |

Formal result **56/56**, five distinct candidate cases, 13 execution instances (2 independent fresh sessions per ROM, plus legacy-default constructor comparison for three source-backed base ROMs). The two candidate runs for each ROM produced identical complete model-memory SHA-256, RAM SHA-256, register state, clock/step counts, and host-observed fault records. The three base ROM legacy comparisons also match these states; both siblings instead have repeat-state evidence only (no legacy source path). No active IRQ frame or crank/cam edges at the stop. No fault calls observed in this prefix. A separate exploratory smoke ran once per ROM (5 instances, not counted as formal cases).

All clocks are model clocks, not measured ECU timing. Do not count executions as new historical native coverage (417 remains the reconciled historical count); keep candidate prefix evidence separate pending coordination. No full runtime profile promotion.

- [GROUP03_PROFILE_RESET_ENTRY_20261218_065257_943828Z.zip](originals/GROUP03_PROFILE_RESET_ENTRY_20261218_065257_943828Z.zip)
- [ROM-PROFILE-08-reset-entry-candidate-2026-12-18.json](ROM-PROFILE-08-reset-entry-candidate-2026-12-18.json)
- Reproduce: `python tools/qualification/run_group03_profile_reset_entry.py --rom-dir PATH --out PATH` (or `--owner-search`).

**Next:** exact entry -> bounded first MainLoop iteration/ADC consumer trace; compare three legacy-supported baselines and isolate differences of the sibling profiles. Preserve ambiguity of raw mux consumers; no semantic or physical inference from reset entry.

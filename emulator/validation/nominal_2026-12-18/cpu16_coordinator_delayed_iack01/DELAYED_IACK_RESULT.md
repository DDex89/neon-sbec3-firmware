# COORDINATOR_DELAYED_IACK01 — scoped native PASS (2026-12-18)

Parent: ECU-Test-Bench ecu/05-cpu16-emulator at dcf0e3cfda8fab4b477ad8bd660fa8641943e278.
Original PENDING_CLOCK01 archive SHA-256 e08c8795d19428360faa8b6bb9ef7feeb901447ebf9e3322266c5c35a8a2624f; all 75 parent payloads verified unchanged. New opt-in DelayedIACK subclass; prior core, adapters and evidence unchanged.

## Contract and decisions
- Exact immutable per-module delay configuration and nonnegative integer transaction timeout, measured exclusively in explicit synthetic ticks. Boolean/noninteger/negative values and missing or unknown modules reject.
- Start creates a per-ticket window: entry tick, inclusive deadline = entry + timeout, and selected ownership revision/selection tick. All owner-revision changes conservatively restart local response delay (including revisions where the same owner remains selected), but never extend the global deadline. A new transaction starts a fresh window.
- Before configured delay expires, an explicit checked or unchecked automatic poll returns logical pending with no IACK completion, vector, retirement, bus transfer, or tick. The checked entry point must traverse the same delay gate, not bypass it. Permanent configured pending remains pending until change/timeout.
- ACK exactly on the inclusive deadline is admitted if ready; first tick after deadline seals unresolved transaction. Timer effects and normalized samples from that tick persist; refresh is logged before timeout if both happen on one tick. Timeout emits no BERR, no logical IACK, no vector/fetch and no inferred silicon fault. The host state is sealed fault, with the unacknowledged transaction retained for evidence.
- Existing zero-contention spurious BERR is a separate admitted policy, not timeout; ambiguous arbitration never guesses a response. Configured BERR remains an explicit response. Once ACK completes, the deadline no longer applies to fetch; the prior owner/vector stays frozen.
- RESET explicitly ordered before/at/after deadline or after ACK clears timing window and recognition histories, records cancellation/reset history, and preserves prior flag/enable policy. Tick history and attempt log remain monotonic. Faulted/stale tickets cannot be reused.
- Immutable timing events (entry, refresh, ack, timeout, reset) and timing-window fields are fingerprinted and included in audit summaries. All operations remain serialized; no real-time scheduler, asynchronous host clock, physical CLT or automatic fetch.

## Native results
- 233 fixtures, 18,357 assertions, including separate 8 invalid-configuration controls and 3 tamper fixtures.
- 236 IRQ entries, 597 checked ACK calls (433 pending polls and 164 completed ACKs), plus 3 directly checked out-of-scope device-vector ACKs; 156 vector fetch attempts.
- 636 explicit pending ticks, 699 initial running ticks, 951 checked CPU cycles, 1,007 denial controls, 50 timeout cases.
- 126 exact-deadline successes, 9 owner handovers, 4 same-winner lease refreshes, 6 exact/expired arrival cases, 32 reset fixtures, 3 fresh transaction windows, 2 LPSTOP wake/returns, 9 terminal faults, 9 ambiguous contention cases, 3 zero-contention spurious cases.
- Prior reruns: PENDING_CLOCK01 127 / 8,305; AUTO_IACK01 191 / 10,270; TIMER_MMIO01 78 / 4,865; PERIPHERAL_CLOCK01 50 / 3,520; LOWPOWER01 211 / 2,758; WAI01 168 / 4,116 = 825 / 33,834. Aggregate current distinct fixtures = 1,058 / 52,191. All PASS on Linux/Python actual emulator execution. No physical ECU or Windows run.

No new ISA forms, semantic or nominal admission credit. Existing 793/793 semantic and 826/842 nominal forms unchanged. Observed and physical CLT null. This is a synthetic, explicit host model; actual silicon sampling, arbitration latch, bus timeout/electrical BERR and real device clock timing remain unverified. In particular the inclusive cutoff and revision-reset rule are deliberately chosen fixture policy rather than CPU16 fact.

## Reproduction

Unzip exact package, verify SHA256SUMS.txt, run python run_delayed_iack01.py and compare report/delayed_iack.json. Parent manifest preserved as PENDING_CLOCK01_SHA256SUMS.txt. Prior rerun outputs/environment in delay_rerun/. G05_COORDINATOR_HANDOFF.md records the consumer/profile admission checklist for G00/G01.

Next: consumer/profile admission and documentary/ROM evidence against pinned identities; no automatic promotion to real-world ECU behavior.

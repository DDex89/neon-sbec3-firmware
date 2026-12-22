# COORDINATOR_PENDING_CLOCK01 — scoped native PASS (2026-12-18)

Parent: ECU-Test-Bench ecu/05-cpu16-emulator at bf6a804c0e9af3b5ea749ce8025ea31cb3d4ba02.
Original AUTO_IACK01 archive SHA-256 ae7c02999ccef7b735241aca2ebfb582e92fed769d60215e6c6c1f55c4bcc1d3; all 64 parent payloads verified, unchanged. The extension is opt-in; prior adapters and CPU core are unchanged.

## Explicit phase policy

PendingClock subclasses AutoIACK. One explicit tick is admitted in running (inherited), await_iack or await_fetch. It advances exactly one synthetic timer count, sets sticky expiry flags, increments expiry counters and makes exactly one normalized maskable/IRQ7 recognition sample. No CPU instruction retirement, reference ledger increment, CPU PC/SP/CCR change, bus access, automatic IACK, automatic fetch or physical time inferred.

- Await IACK: accepted CPU IRQ level and ticket identity are fixed. The canonical IARB snapshot is refreshed only when the complete asserted-module tuple changes. A higher IARB contender at the accepted level can replace the selected module; another level cannot retarget the accepted ticket. A repeated expiry with no projection change does not invalidate ownership lease. Disabled timers set STATUS but do not participate. Ambiguity remains pending without guessing a response.
- Await FETCH: transaction, owner snapshot, vector number and address are frozen; live timer projection and recognition samples continue independently. Late same-level/higher-level requests remain live; a completed ACK is never re-arbitrated. Fetch uses the originally acknowledged address.
- Explicit normalized samples while waiting may qualify a late request, but no CPU acceptance occurs in either pending phase. After fetch, the prior first-handler-instruction window still blocks acceptance. Tests include late maskable IRQ and IRQ7, then a subsequent nested entry after that protected instruction.
- In addition to automatic ACK using the latest owner, checked_auto_acknowledge(ticket, observed_offer) admits only a current ownership lease (including session/revision). No caller chooses the actual vector or response. Old and foreign leases reject without mutation. Previous timer-owned external sample/configure and manual acknowledgment remain denied.
- RESET invalidates the ticket/owner, resets recognition histories, and preserves the existing clear/retain policy for STATUS/ENABLE. Tick/expiry history and audit records remain monotonic. Invalid or failed fetch seals the CPU boundary; prior clock effects are not rolled back. Tampering at pending boundary is detected; no clock advances on denied operation.
- Immutable PendingTick records track phase, ticket/epoch, clock, flags, IRQ projection, before/after owner revision and winner plus frozen vector. Fingerprint includes full pending history; audit receipts include sample counts/qualification and pending tick ordinal. This is a serialized, explicit synthetic scheduling choice; no threading or asynchronous real-hardware model.

## Native results

Linux/Python actual emulator execution (not Windows/physical ECU):
- 127 fixtures, 8,305 assertions, 219 explicit pending ticks and 381 initial running ticks (16 further first-after-reset running ticks checked in RESET fixtures).
- 177 IRQ entries, 215 checked ACK operations (plus 2 out-of-scope-vector ACKs directly checked), 134 fetch attempts, 600 checked CPU cycles, 530 denied controls.
- 14 handovers, 14 unchanged winners, 42 frozen ACK cases, 8 late higher-level cases, 9 ambiguity denials, 3 zero-contention fixtures, 6 disabled timer fixtures, one 8-timer bank fixture, 2 foreign-lease fixtures, 2 LPSTOP wakes, 16 pending RESET cases, 6 failed vector fetches, 2 invalid late vectors, 2 tamper controls.
- Prior reruns: AUTO_IACK01 191 / 10,270; TIMER_MMIO01 78 / 4,865; PERIPHERAL_CLOCK01 50 / 3,520; LOWPOWER01 211 / 2,758; WAI01 168 / 4,116 = 698 / 25,529. New plus distinct prior executions = 825 / 33,834. All PASS. No new ISA or nominal/semantic coverage credit; prior 793/793 semantic and 826/842 nominal forms unchanged. Observed/physical CLT remain null.

No claim about actual CPU16 electrical sampling while in exception, IACK timing, arbitration latch point, ECU timer registers/clock or real bus cycles. Fixed configured PENDING response still does not spontaneously complete without a changed owner; delayed response/timeout would require a separate explicitly opted-in policy. Actual hardware testing remains open.

## Reproduction
Unzip exact package, verify SHA256SUMS.txt, run python run_pending_clock01.py and compare report/pending_clock.json. The prior manifest is preserved at AUTO_IACK01_SHA256SUMS.txt. Prior rerun outputs and environment recorded in pending_rerun/.

Next: qualify a separate programmable delayed-response / timeout model with explicit pending tick deadlines (not silicon timing); preserve selection leases, avoid inferred BERR on contention, and test reset/fetch at the deadline. Then hand off the whole synthetic coordinator contract for profile admission; do not promote real-device semantics without evidence.

# COORDINATOR_TIMER_MMIO01 — scoped native PASS (2026-12-17)

Base: ECU-Test-Bench ecu/05-cpu16-emulator at 138cdbeab1c208a80865f308c75f0b65e9f061ab.
Original PERIPHERAL_CLOCK01 archive SHA-256 b725735b6177586aed2e051860408f334fa5d7e488c759ea1d67e436c5fca16d; all 44 original manifest payloads verified before extension. Core and previous stage files unchanged.

New opt-in TimerMMIO/TimerBank subclass atop LowPower/IARB/UnifiedAudit; real emulator instructions perform routed byte accesses at synthetic base 0x34000. STATUS (+0) read-only sticky expiry bitmap, ENABLE (+1) read/write mask, CLEAR (+2) write-only W1C. Up to 8 configured timers; fixed period, IRQ level and IARB. Reserved-bit writes, invalid direction and unsupported word accesses fault without changing the bank. Reset policy is explicit clear (STATUS+ENABLE zero) or retain; epoch histories reset either way; global tick and expiry count remain monotonic. No autonomous IACK.

Ordering policy (fixture only):
- Explicit tick increments independent synthetic clock; expiry sets flags regardless of enable, then IARB projection and one normalized pin sample. CPU retirement/reference-ledger counter, bus trace and PC do not advance.
- MMIO writes take effect in the CPU dispatch; after successful retirement, publish module projection. Only a change in the aggregate IRQ line vector adds one logical pin sample, counted separately from tick; unchanged lines (including same-level owner changes) do not add a sample. Thus a transition on another line may count as a sample of an already-asserted line; no timing equivalence asserted.
- A clear preceding a tick may be followed by expiry at that tick. CPU reads do not by themselves sample. Pending IACK/fetch rejects ticks and external sample/configure; no inferred peripheral ticks from dispatch, waits, reset, entry, ACK, fetch or RTI.
- Faults seal the CPU boundary; no rollback claim. Invalid register accesses are validated before mutation; successful partial effects, if any, are retained without a new pin sample. This suite does not inject a post-write failure in the dispatcher.
- Fingerprint covers bank state and binding; detached hash-chain receipts show ordered access, retirement, projected state and samples. Serialized fixture, not a thread-safe scheduler or actual CPU16 peripheral design.

Native Python cloud execution on pinned emulator: 78 fixtures / 4,865 assertions / 358 explicit ticks / 354 checked cycles / 40 acknowledged and vector-fetched IRQ entries / 16 pending RESET fixtures / 6 invalid-access faults / 261 denials / 4 blocked wakes. Additional IRQ entries exercised within pending RESET fixtures counted separately. Tests cover IRQ1..7, mixed levels, same-level IARB, masked status, WAI/LPSTOP/BGND, stale offers and tickets, W1C, invalid register access, tamper detection, trace/retirement/audit conservation. Prior distinct regressions: PERIPHERAL_CLOCK01 50 / 3,520; LOWPOWER01 211 / 2,758; WAI01 168 / 4,116; combined 429 / 10,394. Additional LOWPOWER_WAI rerun reproduced WAI counts (not added to distinct total).

Native here means actual Python emulator execution in Linux, not Windows/ECU hardware execution. Synthetic address map, register policy, gate, sample sequence and local ledger durations are fixture choices. No observed/physical CLT, no added ISA forms, no new nominal or semantic credit. Carry forward existing 793/793 semantic forms, 826/842 nominal forms (unchanged). No firmware-specific claims.

Reproduction: unzip exact archive, verify SHA256SUMS.txt, run python run_timer_mmio01.py; compare report/timer_mmio.json; prior reruns in rerun/. Parent manifest retained as BASE_SHA256SUMS.txt.

Next: automatic IACK response based on explicit per-module configuration (autovector / vector / denial), preserve owner snapshot and ticket phase; then evaluate a separate pending-phase timer progression policy. Real peripheral register definitions remain gated by documentary/ROM/hardware evidence.

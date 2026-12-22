# G05 — coordinator synthetic profile handoff (2026-12-18)

Consumer: Group 00 (coordination), Group 01 (registry), Group 04 (SBEC Stock) as appropriate. Source: DDex89/ECU-Test-Bench, branch ecu/05-cpu16-emulator. Predecessor verified HEAD dcf0e3cfda8fab4b477ad8bd660fa8641943e278; successor evidence is this suite, cpu16_coordinator_delayed_iack01 under validation/nominal_2026-12-18. All integration is opt-in; no change to main or production core.

## Admissible host contract
- Serialized instruction dispatch/retirement, routed MMIO access, maskable and IRQ7 recognition, WAI/LPSTOP/BGND policy, reset epochs, exact ticket/owner leases, routed vector fetch, immutable audit receipts.
- Independent explicit synthetic clock and STATUS/ENABLE/W1C register bank; optional per-module configured response, pending-phase timer progression, and separate bounded delayed response/timeout policy.
- Choose adapter according to profile: TimerMMIO (manual acknowledge/ticks only running), AutoIACK (automatic configured response), PendingClock (explicit ticks while awaiting response/fetch), DelayedIACK (explicit per-module delay and inclusive transaction deadline). Do not conflate these policies.
- Integration candidate only. Existing evidence archives and all core hashes preserved; no new ISA coverage, no physical/observed CLT, no real-device register map or bus timings asserted. Physical ECU and production profile admission remain OPEN.

## Consumer admission checklist
1. Verify exact ZIP SHA-256 and every SHA256SUMS.txt member; compare pinned core against the consumer's exact branch/HEAD.
2. Select a synthetic profile explicitly; never automatically apply synthetic addresses to a stock ROM or infer a real interrupt vector/period. Require actual ROM/device documentation for mapping.
3. Reject conflicting source/profile identities; preserve separate repository ownership. Test constructor, MMIO routing, session and reset boundaries, and consumer-specific register/interrupt traces; record exact input hashes.
4. Run this suite and the earlier runners in the archive. Compare report JSON; record the environment and provenance. Keep semantic/nominal ISA ledger unchanged unless independent new evidence exists.
5. Report unresolved production dependencies to G00/G01, not a blanket status promotion. Existing synthetic tests do not establish real engine-control operation.

The subsequent G05 work should focus on actual consumer/profile admission and documentary/ROM evidence rather than adding unsupported hardware assumptions. A candidate's delayed-response/timeout choice must be individually justified before use outside this fixture.

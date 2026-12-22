# COORDINATOR_AUTO_IACK01 — scoped native PASS (2026-12-18)

Parent: ECU-Test-Bench ecu/05-cpu16-emulator at 1545561054ffef7cb638ba7a481c93f2e32d4a09.
Original TIMER_MMIO01 archive SHA-256 b732f17f1434840b42fa9bba373ee46ff89bce44cc2f6a685702993904fc2fab; all 54 parent payloads verified before and after extension. Original core, adapters and parent reports untouched.

## Contract

An opt-in AutoIACK subclass of TimerMMIO/LowPower/IARB/UnifiedAudit accepts an exact immutable tuple of per-module Response records. Public auto_acknowledge(ticket) is the explicit host event at await_iack; the caller does not supply responder identity, vector or outcome. The active immutable timer snapshot and canonical IARB winner determine the configured AVEC, device vector, normalized BERR or pending response. Public manual acknowledge is denied. No implicit fetch or clock progression; CPU entry, logical ACK and routed vector fetch remain separate operations.

- AVEC projects 0x10 + selected IRQ level; device configuration passes the configured 8-bit number to the existing IACK contract. Uninitialized and user vectors are admitted; reserved/reset/other out-of-scope device vectors block. BERR uses the existing normalized spurious-vector contract (0x18). A configured BERR has no asserted responder identity on the bus; audit separately records the chosen module.
- Zero IARB contention can only produce spurious under the existing host contract; duplicate positive or mixed zero/positive contenders deny with unchanged pending state, not a guessed winner. Empty/unqualified contention is denied by the code but not reached through legal timer transitions in this stage.
- Pending is a stable no-response configuration. Every explicit call records an attempt but adds no logical IACK, fetch, retirement, bus access, or clock tick. It does not autonomously complete later; dynamic responses and pending-phase clock progression remain separate work.
- Exact ticket identity and epoch required. Retired/foreign/reset tickets or manual response attempts cannot consume the transaction. RESET archives owner state and retains the immutable response policy and append-only attempt history; parent reset flag/enable policy unchanged.
- Attempt records include epoch, ticket/owner revision, level, selected module, normalized origin, kind, vector input, contention classification, outcome phase and logical IACK count. Fingerprint covers configuration and attempt history. Audit receipts preserve ordered attempt identity; routed vector fetch remains recorded separately.
- IACK does not clear timer STATUS. Actual emulator handlers perform W1C. Sequential same-level and mixed-level IRQ fixtures execute distinct handlers; clearing one source preserves the other, with no artificial tick or pin sample for the same-level handover.

## Native results

Linux Python native emulator execution, not Windows or ECU hardware:
- 191 executed fixtures (including 2 tamper fixtures), 10,270 assertions (including 9 separate invalid-configuration controls).
- 191 IRQ entries, 197 admitted automatic response attempts, 161 logical IACK completions (including 42 out-of-scope vectors which block), 36 pending attempts.
- 111 routed vector fetch attempts (18 blocked incl odd handler and route faults), 80 handler returns, 4 sequential two-source delivery fixtures, 16 pending RESET fixtures.
- 6 zero-IARB spurious cases, 6 ambiguous arbitration denials, 4 blocked wakes, 1,157 denied operation controls, 764 explicit ticks and 695 checked CPU cycles.
- Repeated TIMER_MMIO01: 78 / 4,865; PERIPHERAL_CLOCK01: 50 / 3,520; LOWPOWER01: 211 / 2,758; WAI01: 168 / 4,116 = 507 / 15,259 prior distinct fixtures/assertions. New plus prior = 698 / 25,529. All PASS. No new ISA forms or semantic/nominal coverage credit, no observed or physical CLT; retain established 793/793 semantic and 826/842 nominal forms.

These are synthetic register/configuration and host scheduling decisions, not evidence of a particular silicon/ECU peripheral map, bus cycles, vector electrical response or timing. Multiple independently progressing clocks while awaiting IACK or vector fetch remain unqualified. No physical ECU testing.

## Reproduction

Unzip exact package, verify SHA256SUMS.txt, run python run_auto_iack01.py and compare report/auto_iack.json. The parent manifest is preserved at TIMER_MMIO01_SHA256SUMS.txt (all listed parent payloads unchanged). Prior reruns and environment record are in auto_rerun/.

Next: isolate explicit pending-phase peripheral tick semantics from CPU retirement, define frozen vs refreshed IARB owner boundary, add stale-owner controls and RESET/fetch ordering. Keep this adapter opt-in; real register and timing claims require documentary/ROM/hardware evidence.

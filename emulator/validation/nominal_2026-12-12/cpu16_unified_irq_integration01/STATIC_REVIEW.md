# Unified IRQ integration — independent static preflight

Reviewed source: 6fddf1708052e56812287dd03886550a05071917, run_unified.py Git blob 7f85c493bb4e9fa40134e987c6d19f5da83edc74. Status: STATIC PREFLIGHT REVIEWED / NATIVE PENDING. No execution or coverage admission by this review.

The coordinator register at de22abbcc1bceda1338b83409280b21e06404caf already admits scoped IRQ arbitration, IRQ7 entry integration, IACK contract and IACK integration without additive coverage. No repeat requested. The unified runner was found in concurrent group work; review it rather than create a competing implementation.

Reviewed exact prior source interfaces: run_arbitration.py blob 224920ceb5c1b8a3565272848614ac69b86a6b5c, isolated entry adapter via prior reviewed bridge blob 59847cef112420bc0884b0128830ed64cefc5423, vector integration Transaction blob 47b71c4341bd5c7190044572836be3ff57b96fde. Existing dependency pins are retained by the new runner. Static inspection only, not an independent SHA-256 verification of all dependencies.

Integration seam: arbitration commit consumes exactly one current offer before frame writes; entry updates CCR/IP without incrementing retirement; higher_exception window while IACK/fetch pending; first_handler_instruction window after transfer; only successful NOP/RTI retirement advances arbiter boundary. Ready parent transaction retained during nesting; RTI removes the current transaction. Blocked host vector policy closes dispatch and latches synthetic fault; no rollback inferred.

Independent enumeration of proposed case matrix (not observed runtime): 29 level/IP pairs per core, five named additional cases per core. 68 unique keys across CPU and RawFrameCPU. Per-level matrix row totals: 2,4,6,8,10,12,16. Totals independently derived from scenario paths: 70 entries, 70 terminal acknowledges, 68 logical fetch calls, 128 successful retirements, six blocked cases. Match runner's expected totals. The fetch count includes four injected/odd-target fetch attempts across two cores; the two reserved-vector paths perform no fetch.

Review limitations and follow-up:
- Session.state serializes logical recognition and transaction state but not cpu.suspended, per-Transaction poisoned flag or offer session object identity. Do not claim complete rejection/poison/foreign-session state qualification from these records.
- Session.start handles unexpected entry exceptions by setting failed. Unexpected exceptions raised by Transaction.ack/fetch/step are not uniformly reflected in Session.failed; no qualification of unexpected internal errors, recovery or continuation after such errors. Treat any uncaught error as terminal for the run. A separate guarded-error qualification is needed before generalizing this fixture into a scheduler.
- Native report must preserve partial output on failure, source pins, exact expected-vs-observed counts and distinct CPU variant rows. Independently review ordered frame/IACK/read/transfer/retirement, nested stack restoration, stale offer and blocked cases. No hardware IACK, IARB, reset/wake, timing, stock ROM or additive ISA credit.
- Native execution is not confirmed. Container Git access tested in this review failed at DNS resolution. Use existing group runner and pinned sources; do not repeat prior matrices.

No core or main modifications; coordinator admission separate.

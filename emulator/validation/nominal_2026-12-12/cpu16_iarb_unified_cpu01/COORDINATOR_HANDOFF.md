# Group 05 coordinator handoff — 2026-12-12

Documentary handoff only; group branch does not edit the shared registry or merge main. Rechecked at group 165b45dc81f2e22b759c70e321ddb4ebce5ae338 and main 8b72d6196c07fa3845eb3eb16f69a462bf2d19fb: diverged, group ahead 6 / behind 2 before this handoff. Coordinator must refresh actual HEAD/ancestry and avoid duplicate admission.

| Scoped evidence | Status | Primary report |
|---|---|---|
| Unified IRQ processing | NATIVE PASS / REVIEWED; 56 cases, 872 events | [RESULT](../cpu16_irq_unified_integration01/RESULT.md) |
| Entry fault containment | OWNER NATIVE PASS / REVIEWED; 24 cases, 556 events; host containment only | [RESULT](../cpu16_irq_entry_fault_integration01/RESULT.md) |
| Same-level IARB selection | CONTRACT UNIT PASS; 1904 matrix rows, 9649 checks | [RESULT](../cpu16_iarb_contract01/RESULT.md) |
| IARB triple audit | independent 28672 ordered assignments, 286720 checks PASS, no base rerun | [REVIEW](../cpu16_iarb_contract01/independent_triple_audit/REVIEW.md) |
| IARB -> IACK ownership | CONTRACT UNIT PASS; 154 cases, 2514 runner checks | [RESULT](../cpu16_iarb_iack_integration01/RESULT.md) |
| Ownership documentary matrix | 2200 predicates PASS; 6/6 manifest hashes; no execution credit | [REVIEW](../cpu16_iarb_iack_integration01/INDEPENDENT_MATRIX_REVIEW.md) |
| Unified CPU + IARB | PREPARED / NATIVE PENDING; no execution result | [README](README.md) |

All primary report paths read back from the group branch at the stated pre-handoff revision. Reuse previously admitted evidence rather than counting it again. No new ISA forms or nominal/observed/physical CLT credit; no stock ROM execution; no claim that IARB reference mapping is the SBEC3 silicon mapping. Actual peripheral-generated responses, wake, hardware reset/recovery and timing remain separate open gates. Current launcher requires owner run or exact pinned local source staging; report readiness does not close native qualification.

Next action for group 05: run the pinned composite runner, ingest original ZIP, independently reconcile the complete event stream and publish scoped native result. Coordinator may synchronize documented changes under its own merge/registry policy; this handoff is not permission to mark pending work PASS.

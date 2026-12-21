# CPU16-G05-LIFECYCLE-AUDIT-01-20261212 — DOCUMENTARY AUDIT PASS / PRODUCTION COMPOSITION OPEN

Reviewed immutable group 05 revision 7b4466939470b15840d03aa6af0ba28cd60823f3. This is a documentary reconciliation of existing synthetic fixtures, not a new native run. All reviewed reports identify firmware revision afa7bdb4043e2b3341a329a5c1bcca48dba3304e. Existing native case counts remain separately scoped; they are not summed into new ISA coverage.

| Area | Existing evidence | Limit retained |
| --- | --- | --- |
| MMIO fault lifecycle | [16 cases](https://github.com/DDex89/ECU-Test-Bench/blob/7b4466939470b15840d03aa6af0ba28cd60823f3/validation/nominal_2026-12-12/cpu16_mmio_fault_requal01/RESULT.md) | Serialized host policy; partial effects retained; no atomic rollback or hardware fault qualification |
| Maskable IRQ recognition | [26 cases](https://github.com/DDex89/ECU-Test-Bench/blob/7b4466939470b15840d03aa6af0ba28cd60823f3/validation/nominal_2026-12-12/cpu16_irq_recognition_integration01/RESULT.md) | Eligibility only; no IRQ entry |
| IRQ entry fault handling | [24 cases](https://github.com/DDex89/ECU-Test-Bench/blob/7b4466939470b15840d03aa6af0ba28cd60823f3/validation/nominal_2026-12-12/cpu16_irq_entry_fault_integration01/RESULT.md) | Fresh independent fixture is not hardware reset; no production recovery |
| IARB/IRQ composition | [100 cases](https://github.com/DDex89/ECU-Test-Bench/blob/7b4466939470b15840d03aa6af0ba28cd60823f3/validation/nominal_2026-12-12/cpu16_iarb_unified_cpu01/OWNER_REVIEW_161425.md) | Serialized synthetic composition; no actual module-to-pin mapping |
| RESET composition | [56 cases](https://github.com/DDex89/ECU-Test-Bench/blob/7b4466939470b15840d03aa6af0ba28cd60823f3/validation/nominal_2026-12-12/cpu16_reset_cpu_integration01/RESULT.md) | Host projection and epoch fixtures, not hardware reset |
| WAI | [112 cases](https://github.com/DDex89/ECU-Test-Bench/blob/7b4466939470b15840d03aa6af0ba28cd60823f3/validation/nominal_2026-12-12/cpu16_wai_wake_integration01/OWNER_REVIEW_165805.md) | Normalized wake inputs; physical behavior unqualified |
| LPSTOP | [160 cases](https://github.com/DDex89/ECU-Test-Bench/blob/7b4466939470b15840d03aa6af0ba28cd60823f3/validation/nominal_2026-12-12/cpu16_lpstop_cpu_integration01/RESULT.md) | Separate saved IP domain; explicitly deferred IRQ7; no production scheduler |
| Repeat RESET | [48 cases](https://github.com/DDex89/ECU-Test-Bench/blob/7b4466939470b15840d03aa6af0ba28cd60823f3/validation/nominal_2026-12-12/cpu16_reset_epochs01/RESULT.md) | Explicit synthetic reset episodes only |
| RESET terminal fixture | [128 cases](https://github.com/DDex89/ECU-Test-Bench/blob/7b4466939470b15840d03aa6af0ba28cd60823f3/validation/nominal_2026-12-12/cpu16_reset_bdm_terminal01/RESULT.md) | Terminal-state fixture labels only; no physical debug behavior |
| TDP/LPSTOP composition | [256 cases](https://github.com/DDex89/ECU-Test-Bench/blob/7b4466939470b15840d03aa6af0ba28cd60823f3/validation/nominal_2026-12-12/cpu16_tdp_lpstop_seam01/RESULT.md) | Logical admission check; no complete wake dispatch through combined arbiter |

## Independent readback of new existing TDP/LPSTOP evidence

Read the entire [seam.json](https://github.com/DDex89/ECU-Test-Bench/blob/7b4466939470b15840d03aa6af0ba28cd60823f3/validation/nominal_2026-12-12/cpu16_tdp_lpstop_seam01/seam.json) (406048 ASCII characters, Git blob 577e1ac28a8bc83ba260f2ec89756b8065af3a7f). Parsed 256 distinct cases, checked domain, before/after mode and saved-IP consistency, retirement and delay fields, outcome categories, all 128 cross-core pairs, matrix size and reported counter arithmetic: 1923 documentary predicates PASS, no discrepancy. Recorded outcomes 96 logical admissions, 128 inhibited cases, 32 remain stopped. The 2690 owner assertions are reported counters, not a second independent execution. This readback did not rehash the original ZIP or execute the test runner. The local archive publication is not established by the report alone.

## Remaining scope

The existing combined arbiter still explicitly gates LPSTOP according to the seam report; isolated admission PASS does not establish global runtime qualification. No universal production state machine or end-to-end lifecycle proof is established by these fixtures. Preserve existing fixture evidence and keep unresolved physical timing, derivative-specific behavior, actual hardware reset and physical debug behavior OPEN. Before a further technical test, reconcile the existing publication and qualification records, then define a narrowly scoped non-overlapping software-state consistency test separately. No changes to emulator core, firmware or main. No new native execution or additive coverage.

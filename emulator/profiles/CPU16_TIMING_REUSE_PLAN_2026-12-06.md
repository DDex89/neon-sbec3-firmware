# CPU16 timing qualification — consolidated reuse plan (2026-12-06)

Status: static inventory complete; nominal execution integration partial; independent timing OPEN. This plan supersedes piecemeal standalone nominal fixture expansion as the default workflow, not the historical evidence.

## Pinned evidence to reuse

- [CPU16 reference closure](https://github.com/DDex89/neon-sbec3-firmware/blob/main/docs/en/cpu16-timing-reference-13.md), blob b0d661c880303e5e121a1065802fed9f06d93573: 842 classified, 826 rule-screened, 16 restricted/N/A. No repeated documentary checks without new authoritative evidence.
- [Reference v1](https://github.com/DDex89/neon-sbec3-firmware/blob/main/docs/en/cpu16-timing-reference-v1.json), blob 5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14: 793 fixed, 49 other. Exact-catalogue accounting owner PASS 856/856; [validator parity](https://github.com/DDex89/neon-sbec3-firmware/blob/main/docs/en/cpu16-nominal-reference-accounting-09.md) owner PASS 68 cases, 13 accepted/55 rejected. Do not rerun unchanged tests solely to add counts.
- [Joined semantic/reference matrix](https://github.com/DDex89/ECU-Test-Bench/blob/main/profiles/CPU16_SEMANTIC_TIMING_REFERENCE_MATRIX_2026-12-06.csv), blob 27309ffd8cdf965194bd5b1c0f3ac9f238263fa4. Static recount: 793 fixed rows with targeted suite observations, 792 selected whole modeled CCR, one selected defined-field-only. Selected inputs, not exhaustive states.
- [Owner nominal immediate PASS](https://github.com/DDex89/ECU-Test-Bench/commit/bbe04eb62e0f0ed9e7c235a453bb49b9f7354e9b): cumulative 41 distinct fixed forms, 88 completed synthetic steps, 248 nominal CLT, observedClt null, zero new unique semantic forms.
- FCC [timing audit](https://github.com/DDex89/neon-fcc-firmware/blob/main/enhanced/tools/timing_verify.py), blob 4eb1b6bf5492ec5a293dcfebc0e62f394a29c998; [HC11-67](https://github.com/DDex89/ECU-Test-Bench/blob/main/profiles/HC11_OPCODE_TIMING_67.md), blob d2f7df44b7a3dc4662ef0105fda2c380391751b4; [HC11-69](https://github.com/DDex89/ECU-Test-Bench/blob/main/profiles/HC11_OPCODE_ADC_SBC_69.md), blob 5eb3b2b859186e1f2ec7fcafbbfc84002cdb92e6; [HC11 clock partition and batch replay](https://github.com/DDex89/ECU-Test-Bench/blob/main/profiles/HC11_CORE_QUALIFICATION_13.md), blob bae27c612f655c50563e7bcdc9f0f55de27ae55a. Reuse test organization, provenance, separation of clock domains and regression batching only, not HC11 cycle constants or physical accuracy claims.
- ReCore main simulator blob 846555170312d2d32e26dc85693668efe4f6f562; dinofuel-128k simulator blob 6d3b53e241085d4f686af59a06cb5a3c05315d37. Both explicitly exclude timing. No separate timing implementation established in inspected branches. Wiki is an index, not independent evidence. Prior targeted 17-repository search does not prove absence in every branch.

## Static routing inventory

| Addressing mode grouping | Fixed | Prior nominal | Remaining |
|---|---:|---:|---:|
| IMM8/IMM16 | 59 | 40 | 19 |
| INH | 125 | 1 | 124 |
| IND8/IND16 | 411 | 0 | 411 |
| E-indexed | 96 | 0 | 96 |
| EXT | 82 | 0 | 82 |
| Other | 20 | 0 | 20 |
| Total | 793 | 41 | 752 |

All counts are unique catalogue forms, not new execution cases. Addressing mode alone does not establish ordinary suitability; specialized forms are to be classified separately.

## Acceptance gates

1. Reuse existing pinned ordinary semantic fixtures in a consolidated nominal trace batch. Preserve historical semantic counts; deduplicate completed form identities against the 41 prior forms. Report planned, attempted, completed and unsupported separately; no assertion of completeness from catalogue lookup alone.
2. Keep documentary nominal totals distinct from model time. A sum of the same reference values is not independent timing validation. Unknown/restricted entries must stay explicitly unqualified; no zero or guessed fallback.
3. For a separate ordinary timing model, require independent reference evidence and scoped validation, retain model identity and clock domain, and distinguish simulated observations, nominal CLT and physical measurements. Start with ordinary data/register operations and keep specialized or device-dependent cases separate.
4. Reuse the FCC instruction-boundary clock-consumer regression methodology at the abstract contract level. Its E-cycle constants and hardware-specific assumptions are not CPU16 evidence. Independent peripheral and physical qualification remain separate.
5. Consolidate replay into larger version-pinned batches and retain binary-safe Git blob extraction on Windows. No repeated owner invocation solely for evidence already recorded. Physical work deferred until software gates have been assessed.

No new CPU execution, firmware case, timing measurement, or semantic coverage in this static routing pass. No core, firmware, calibration, CI or hardware changes. S01/B03/B04 remain OPEN.

## Historical closure and measurement evidence disposition

Updated after historical reuse and closure reports: [fixed reference historical closure](https://github.com/DDex89/ECU-Test-Bench/blob/8496e176d540b1a278a58bcaa00f2933f0ea5fc0/profiles/CPU16_FIXED_REFERENCE_HISTORICAL_CLOSURE_2026-12-06.md) links all 793 fixed identities to historical evidence. This supersedes the need to locate additional historical fixed-form records on unchanged inputs. Confirmed nominal integration remains 41/793; remaining integration and independent timing gates remain open. The historical weighted ledgers are retrospective arithmetic, not measured elapsed time.

The existing [B04/S02 capture projection](https://github.com/DDex89/ECU-Test-Bench/blob/09530c25f207cc52ae6dea38acabda82d93f0ff5/validation/nominal_2026-12-06/measurement_evidence_b04/README.md) supplies a scoped synthetic measurement metadata precedent: 972 histories, 4884 grouped checks, 24 rejected controls, no physical qualification. It distinguishes acquisition/publication and explicit clock/session/epoch identity, but standalone Node replay, multi-record integration and physical alignment remain open. Reuse only its evidence-reporting conventions where applicable, not its ADC data or counts as CPU16 timing observations. No separate evidence format is required at this documentary stage. Independent timing evidence must be supplied before an observation can be marked qualified; missing observations remain null.

Documentary historical inventory CLOSED; integration PARTIAL; independent timing OPEN; physical DEFERRED. No new test, CPU execution, or source modification in this update. S01/B03/B04 OPEN.

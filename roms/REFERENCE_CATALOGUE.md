# SBEC3 reference identity and profile intake

All 12 catalogue entries, exact sizes and SHA-256: [machine-readable manifest](reference-identities.json). This supplement does not include ROM payloads or qualify runtime profiles.

| Part | KiB | Owner-local identity receipt | Inert base constructor | Candidate metadata |
|---|---:|---|---|---|
| 04887050 | 128 | Reported match | HOST_PASS / 988 symbols | Not assessed |
| 04887051 | 128 | Reported match | HOST_PASS / 0 symbols | CANDIDATE_HOST_PASS |
| 05007038 | 128 | Not in this receipt | Not assessed | Not assessed |
| 05032017AA | 256 | Not in this receipt | Not assessed | Not assessed |
| 05269833AH | 256 | Not in this receipt | Not assessed | Not assessed |
| 05269833AI | 256 | Not in this receipt | Not assessed | Not assessed |
| 05269834AJ | 256 | Not in this receipt | Not assessed | Not assessed |
| 05269854 | 128 | Reported match | HOST_PASS / 124 symbols | Not assessed |
| 05293013AC | 128 | Reported match | HOST_PASS / 1066 symbols | Not assessed |
| 05293014AC | 128 | Reported match | HOST_PASS / 0 symbols | CANDIDATE_HOST_PASS |
| 05293148AA | 128 | Not in this receipt | Not assessed | Not assessed |
| 05293190AC | 256 | Not in this receipt | Not assessed | Not assessed |

Five owner identity receipts, five inert host constructors (95/95 reported checks, zero CPU steps), two sibling candidate host results (56/56 reported checks, zero CPU steps). The latter overlap earlier host checks; do not add them as independent native coverage. Two individual fault tables differ from parent; no family substitution. Unknown mux destinations remain unresolved. Other catalogue entries are not evaluated by these receipts; absence of an intake row is not a failure. No physical acceptance.

Sources:
- [ROM-PROFILE-01-owner-image-intake-receipt-2026-12-17.json](https://github.com/DDex89/neon-sbec3-firmware/blob/8aceb503811e94151c1c9a357a65a2078ac130d9/docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-01-owner-image-intake-receipt-2026-12-17.json) — `1100a6db3fc94e353400ff446be4dc2edc946a6a`.
- [ROM-PROFILE-05-owner-constructor-admission-receipt-2026-12-17.json](https://github.com/DDex89/neon-sbec3-firmware/blob/8aceb503811e94151c1c9a357a65a2078ac130d9/docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-05-owner-constructor-admission-receipt-2026-12-17.json) — `a7d3b60a9a87ca49b78e89546d4ced7e828c1250`.
- [ROM-PROFILE-06-sibling-candidate-admission-owner-receipt-2026-12-17.json](https://github.com/DDex89/neon-sbec3-firmware/blob/8aceb503811e94151c1c9a357a65a2078ac130d9/docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-06-sibling-candidate-admission-owner-receipt-2026-12-17.json) — `2d60c707dbae7f5e584ad55ea4524763076b3290`.

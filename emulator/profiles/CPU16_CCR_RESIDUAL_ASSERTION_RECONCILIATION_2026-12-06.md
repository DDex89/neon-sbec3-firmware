# CPU16 residual modeled CCR assertion reconciliation — 2026-12-06

Documentary audit, not a new execution. Existing evidence owners remain the Q01/Q03 qualification records. Candidate implementation and fixtures pinned by [Q01 manifest](https://github.com/DDex89/neon-sbec3-firmware/blob/aa1984f1721dd60c5e3ed302baf710b3c7124658/docs/en/cpu16-qualification-01-manifest.json). Baseline [Q03 matrix](https://github.com/DDex89/neon-sbec3-firmware/blob/136d0ecc936036a99c825054f12b746162805665/docs/en/cpu16-qualification-03-transfer-integer-ccr-opcodes.csv) has 805 selected whole modeled CCR forms and 37 marked see suite assertions.

## Ordinary data forms: eight reconciliation candidates

The pinned cpu16_gap_data_regression.py (blob f00c8f153ddab89673d5a49afb07a2b4f3301e49) exited 0 in Q01. LDED/STED directly assert complete modeled CCR preservation (720 cases per form). Six MOVB/MOVW forms assert N/Z/V independently and preservation under 0xF1FF (600 cases per form). The mask complement is 0x0E00, exactly the three modeled N/Z/V bits in pinned cpu16sim.py (blob f5c4cfb51094d65720a95ce361888025dac3b65c). Thus all modeled CCR bits are checked for these selected ordinary cases. Existing 5,040 steps, not new steps. DAA is excluded from this reconciliation: its selected assertions do not check V.

## DSP forms: sixteen reconciliation candidates, with scope restrictions

- DSP state: CLRM, TEDM, TEM, TMXED, TDMSK, LDHI; full snapshot comparison includes modeled CCR. 299,008 historical steps; blob 1976a53eef5c126da1a73a21b040bdbad43f2b3f.
- DSP arithmetic: ACE, ACED, ASLM, ASRM; complete CCR equality; LBMV/LBEV check upper 12 bits plus expected next PC including PK. 48,160 historical steps; blob b90d55ec76cf0f8550c37e227c802276298c2f11. Keep the separately reported 8,556 model-policy conflict cases explicitly tagged, not architecture-verified.
- DSP stack: PSHMAC/PULMAC directly compare whole CCR for selected ordinary model states. 32,768 historical steps; blob 58ff815600fbe569b00e5f4fd135e5c42f1ef065. Provisional section-11 stack layout remains model policy.
- DSP conversion: TMER/TMET check non-NZ CCR bits and separately N/Z for defined results (657,808 and 658,240 historical defined cases). Blob fc8831965423a8a1caa169e2a8f82233fe6dfe30. Exclude 2,592 undefined-result cases from whole-CCR credit; retain the 684 TMET glossary-policy subset label, not additional steps. No claim for unspecified result states.

Each suite is pinned in Q01 and has exit code 0. The two frame classes share the interpreter. No independent oracle validation beyond the existing fixtures is asserted.

## Disposition

24 of the 37 residual forms have documentary candidates for selected whole modeled CCR credit; 13 remain outside this audit: NOP, DAA, MAC/RMAC and nine system/control-transfer forms. No new executions or unique forms are added. If the qualification owner accepts these scoped reconciliation candidates, the historical selected whole modeled CCR matrix would move from 805/842 to 829/842. This report does not change the authoritative matrix or close architecture/timing/hardware qualification. Do not add historical case counts to global totals. No source, firmware, calibration, CI or hardware changes.

# ROM-PROFILE-02 delta — recovered baseline qualification (2026-12-12)

Group 03. Inspection HEAD 2e615eaf559567e1e15f043b8131b571e66b1e24; Stock main 35837c85ba4ac53a92dad7a71772edfdd5b27ca6. This is a documentary delta to docs/en/eeprom-128k-audit.md (blob a43154673fcdb2d7c50c693a565c1e91ee88d182), not a new profile loader or authoritative identity catalogue. Historical run pin 804af3afbc053940aba680dd3c234df2c558ce55.

Reopened B01_EVIDENCE_RECOVERY_V2_20261212_143841_985717.zip (SHA256 e5c32d8a0a2c9966e75a6976298a87a7b57bb9b54a167535e912162ae18be2c7). Outer and 7 nested CRCs pass, all seven original SHA256 equal recovery manifest. On 22 result records, including repeated observation baselines, independently checked 14 predicates each: 308/308 PASS. Predicates cover reported identity, status, option byte, cold/warm marker, two supplied seed values, preservation across four boundaries, VSS inverse, first foreground counter, queue flags, reset flag, rekey count, early/held distinction, presence of two checksum observations, positive foreground model clocks. Checksum presence is not independent recomputation.

| Exact ROM | Option 0324 | Direct observations | Distinct baseline keys in this package | Foreground model clocks | Checkpoints 10/11 |
|---|---|---:|---:|---|---|
| 04887050 | 72 | 3 | 1/4 | 160634 | PASS scoped for early/032F; historical 10 documents 4/4, not in this recovery package |
| 04887051 | 32 | 6 | 4/4 | 160632–160642 | PASS scoped, 09B raw archive |
| 05293013AC | 32 | 7 | 4/4 | 152696–152718 | PASS scoped, 10A raw archive; replaces prior OPEN |
| 05293014AC | 72 | 6 | 4/4 | 152718–152720 | PASS scoped, 09B raw archive |

All four exact images have archive-supported selected cold-to-warm-first-Main histories; 13 distinct (ROM, scenario, synthetic SRI seed) keys directly represented, not 22 independent cases. For 04887050 the historical 10 intake reports four successful rows; this package contains one distinct baseline in 11B/12A/12B, so the three other historical rows are not independently reopened here. No reason to rerun them solely for this documentary gap. 01–09 remain at previously established scope (including locally reported sibling evidence 03/04/07–09); no blanket promotion. Checkpoint 12 PARTIAL; 13 hardware deferred. ROM bytes not freshly hashed; exact profile config/automatic selection still OPEN.

## Checkpoint 12: latest parallel evidence

15C01-intake.md at inspection HEAD records 16/16 directed nominal serialization cases (4 each ROM), 32 modeled transactions. Runtime ReCore pin 4a426d6b0c7ed3193f4f6c0f95e2f3a85dce7e2b, distinct from the Stock historical fixture. Original ZIP not present in this chat; documentary reuse of published intake only. Nominal scope closed by owner, natural admission, competition, interruption and warm restart remain open. Do not repeat these 16 cases. Preserve distinct fixture pins and no automatic model equivalence.

B02 05269854 remains independent; published B02 archive index contains 269 historical series credit and 15/15 scoped ASD attribution. No transfer of A/B checkpoint results to B02.

## Group 05 dependency and next gate

Read current central JSON blob f748b652f351eadd4d1f382c20b58523d8240025, 670 records. CPU16-G05-RESET-CONTRACT-01-20261212 reports 22607 pure synthetic assertions, zero CPU executions. Reset integration remains prepared/open at that evidence pin. IARB Guarded owner audit records 42 cases but overlapping adapter scope and primary verification pending. Do not claim these close stock reset, autonomous watchdog delivery, or physical EEPROM retention. Next group03 gate: reconcile remaining checkpoint 12 with the latest parallel 15C/15D producer evidence before selecting an uncovered ordinary lifecycle test. Do not run existing successful matrices or rewrite central catalogue. No new native executions or aggregate credit; historical 148+269=417 unchanged. Shared register remains group 01 responsibility.

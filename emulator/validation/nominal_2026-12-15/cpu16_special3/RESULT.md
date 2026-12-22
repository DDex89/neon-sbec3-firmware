# SPECIAL3 — scoped disposition complete; CPU16 catalogue 842/842 reconciled

Existing native SYSTEM4 and MAC1 evidence was reused; no new execution. Exact pinned reference, fixtures, core, reports and MAC log were checked. LPSTOP (27F1): two S=1 stop-inhibited cases and ten S=0 entry cases, 12 existing completions; 2*4+10*20 = 208 reference-derived entry CLT. Distribution derived from the successful original fixture, not independently emitted telemetry. Published 512 additional S=0 LPSTOP histories retained separately; no residence/wake timing credit. RMAC (FB): 2524 prior completions, 142594 model iterations derived from the original loop and checked against the combined MAC/RMAC log (149162 iterations including 6568 MAC); six RMAC policy stops excluded. Model projection 6*2524+12*142594 = 1726272 CLT. At E=0x8000 the model uses 32769 iterations versus 32770 in the cited section 11; changing only those two fixture cases yields 1726296. Neither projection accepted as nominal timing; atomic-model and interruptibility restrictions retained. BGND (37A6): 160 existing synchronous-exception and three BDM suspension completions. Ordinary nominal scalar N/A, not zero clocks.

Accounting JSON blob 09e72c782becfd2190426cf84a0bcd932a1b957c, commit 45cfe13aeea32539e6c51136661eb81aa0c07044. Final exact-domain disposition JSON blob 86f75c954e3bf24de8be11fed893ab8074f56ff9, commit 7b80c4b0ab65a9a58380f8b04de53f873e5bedf7. All 842 identities checked against pinned timing-reference v1 5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14, zero duplicate/missing/extra forms.

| Scope | Forms | Disposition |
|---|---:|---|
| Fixed | 793 | Group-native evidence; central admission pending |
| Conditional | 30 | Scoped model-outcome PASS |
| Parameterized | 2 | Reused native reference accounting PASS |
| LPSTOP | 1 | Entry-only reference accounting PASS |
| Bit branches | 14 | Source-order restricted |
| RMAC | 1 | Iteration restricted |
| BGND | 1 | Ordinary scalar N/A |
| Total | 842 | Disposition complete with restrictions |

826 scoped reference-accounting forms, 15 restricted and one N/A. Fixed aggregate unchanged: 1615092 completed instructions, 10366128 reference-derived nominal CLT. Central admission still 739/793 at a4c99e614dd7d69fbaa5a2050acb9d56919884c7. No observed or physical CLT, no new CPU executions, no new semantic credit. Separate reference projections are not additive to fixed totals. Next: audit existing dynamic timing/clock ledger evidence and isolate a concrete remaining validation gap, retaining restricted/null states. Main, central register, firmware and core unchanged.

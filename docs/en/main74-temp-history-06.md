# MAIN-74 / TEMP-HISTORY-06 — conditional slow reference convergence

2026-12-15. **MATHEMATICAL REFERENCE PASS; native long-duration convergence OPEN.** Scope explicitly restricted to 05269854 by owner. Inspection base db1296b819e0928ff6bb9813aec37b0480cfcf4c. Reopened TEMP03 (35d7648f266c8900cc56ab031987fbec2348bfc8), TEMP05 (a6e762c020d1807fec0a67dcd6caab6dfa9d85a6), MAIN56 (d8e26f71ddfe599cf8894d26d2a4aacbb9d4fba3). Pinned source bank0 a29905d26d99f79d36cf41ae991b0f764dea5b11 lines 9196–9290 reread; integer equality skips the selected ordinary update. ROM SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38 previously directly verified TCC45. No fresh ROM hash or archive analysis in this cycle. Reuse TEMP04/05 four observed updates with coefficient13, not new native coverage.

## Conditional arithmetic
Use the existing MAIN56 mathematical reference with coefficient13 and constant integer target T. Distance d is the positive distance of a word outside the target interval [256T,256T+255] to its nearest endpoint. At each admitted opportunity the distance decreases by 13*ceil(d/256) until reaching the interval. Integer equality holds the word. Since the last positive distance is at most13, a trajectory entering from below has final fraction 0..12; entering from above has fraction243..255. A word already within the target interval may retain any fraction0..255; exact equality of the entire word to 256T is not required. This is not a claim of measured physical error.

Actual JavaScript arithmetic in tool runtime evaluated all 65280 positive distances using an increasing-distance dynamic program, checked strict reduction and terminal overshoot range, then evaluated six direct word trajectories. No interpreter or archived code executed. MAIN56 already covers the abstract constant-coefficient domain; do not count this subset as new general filter coverage. At coefficient13 maximum118 admitted updates, for distances in the maximal class with first62102 and last65280. Terminal overshoot into interval 0..12. Nominal interval from TEMP03 is 3.08642578125 model seconds under uninterrupted eligible scheduling. Conditional maximum 364.1982421875 model seconds measured as N periods with first opportunity one period after initial state; not a bound from actual boot or changing input.

| Initial integer:fraction | Fixed target code | Updates | Final integer:fraction | Nominal N periods (s) |
|---|---:|---:|---|---:|
|153:0|217|92|217:9|283.951171875|
|219:0|153|92|153:243|283.951171875|
|156:181|217|91|217:9|280.86474609375|
|215:88|153|91|153:243|280.86474609375|
|153:0|219|92|219:4|283.951171875|
|156:181|219|91|219:4|280.86474609375|

Targets217 and153 are observed final working codes of TEMP05/04, respectively, not assumed future equilibrium; 219 is a separate conditional comparison. These are fixed-input continuations and hypothetical initial states, not reconstructed heating/cooling histories. The final high byte is exactly the fixed target. Fractional residual relative to 256T is 0..12/256 for entry from below or 243/256..255/256 for entry from above. Relative to the corresponding boundary of the target interval the overshoot is at most12/256 in either direction. Do not confuse these two error definitions or claim a universal residual below 0.05 code. No guarantee of eventual convergence when target/coefficient changes or opportunities are skipped.

## Disposition
Close selected constant-target mathematical interpretation only. Native full settling, varying-target behavior, retention and physical qualification remain open; long repetitive native runs deferred, not necessary to establish this mathematical property. Zero new native cases and zero additive global coverage. Next priority exact-image MAP/TPS representation and existing consumer evidence reconciliation, without expanding to other ROMs. Preserve IAC REGULATION07 failure and lifecycle dependencies. No firmware, calibration, XDF, emulator, CI, hardware, other groups or central registry edits.

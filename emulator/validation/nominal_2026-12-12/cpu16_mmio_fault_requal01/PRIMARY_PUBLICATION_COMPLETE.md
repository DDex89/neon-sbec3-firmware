# MMIO-FAULT-REQUAL01 — exact primary publication complete; retrospective time accounting

On 2026-12-15 the already published original owner ZIP was fetched from group 05 HEAD 74bbac14e2a7c8b4ba8c7d350d8cb0b7905e82ab. Archive 9031 bytes, Git blob ef97bd7f131764fa3e29f1ee3bcb2ab44b3e92cd, independently recomputed SHA-256 441549e0580731ea9d24d5b15f5ea0019131d70668dc9661e94652aff1a4ea92. Decompressed four exact members, verified CRC 4/4, manifest 3/3 (original ./ filename prefix retained), exit 0. No new CPU run or reconstruction of native report text. Exact extracted bytes published at 2196661a57657df35ec14a80b365f170fa1fc758; all four remote member SHA-256 values independently recalculated and matched.

| Member in report/ | Bytes | Git blob | SHA-256 |
|---|---:|---|---|
| native.json | 165875 | b1ab43afea3b60734f9fc9a711f1b1eafe8ce12c | f2a73c38cd47b3148db23609997ca47b7e942397a623ce8cd487f386e3b8c283 |
| launcher.log | 912 | cb4baa103c95beaf83ce64386b900560ce0d547a | eb47fdeb3291be515e86992d65cd61ee29b30ba557ba05d0ce990bc0e8101e39 |
| exitcode.txt | 2 | 573541ac9702dd3969c9bc859d2b91ec1f7e6e56 | 9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa |
| SHA256SUMS.txt | 242 | 1abbf24ba522aac990690f8c4a25563a0cf6a599 | 8e10f8c98cf2c2994867ab32e0e80e09bb23486384dafefe03272e06a90f7c28 |

Separate retrospective evidence accounting in validation/nominal_2026-12-15/cpu16_access_time_contract01/mmio_evidence_accounting.json, commit 60e87ee232e8e4d2e333badcaecb0384d23e5101, blob dd15d2f647c0d7d22e267d7af8c788d847c05b51. 335 documentary checks PASS over 16 existing scenarios, eight matched variant-pair aggregates, 42 decisions: 4 completed, 14 incomplete, 24 no dispatch. Eight appended trace records, four separate reset records with 16 trace entries. Six device snapshot changes have no appended trace record. These are existing model observations; absence of appended trace is not absence of effects. No absolute origin, per-access timestamps, nominal CLT, observed CLT or physical CLT inferred. Zero new CPU executions or ISA credit. No live adapter or scheduler validation.

This supersedes primary-publication-pending wording in original RESULT.md only for the requalification archive and its extracted primary members. Earlier unavailable historical fault originals remain separate and unrecovered; no claim of byte-identical historical recovery. Coordinator admission is separate. Main at a4c99e614dd7d69fbaa5a2050acb9d56919884c7, unchanged by this cycle. No other-group, core, firmware or CI modifications. Next: design bounded synthetic clock-boundary/epoch contract with explicit unknown time and no automatic reanchoring; live peripheral integration remains OPEN.

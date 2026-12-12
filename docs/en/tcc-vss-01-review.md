# TCC-VSS-01 — owner evidence admission (2026-12-12)

**Scoped NATIVE VSS CHAIN PASS**. One new owner trajectory; offline review only, no repeat execution or additive global count.

Source c1c27611af370f5a1e6a0342215c2caac6e066d6. Runner revision fcc17d4ce24af4141c124b4d410d722d8981d1d1. Owner WSL Python 3.14.4. Fixture blob 095e72114092887429cb8c0abbbee068cd15514f. Owner log reports nine pinned dependency checks and exact 05269854 ROM SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38 PASS. Underlying ROM and dependencies not supplied in ZIP; not independently rehashed.

## Primary evidence

Archive 07_TCC_VSS_01_20261212_020505_696136.zip SHA-256 392a8aa6c67dc95760b0ba54bde360b554d94f200ca131d67e9b823385b9e943. All five CRCs PASS. Independently computed member hashes:

| Member | SHA-256 |
|---|---|
| summary.json | ced0915a078d8b0c700423b474c849200dcda201dc32f32204a100d38746c6cb |
| full.log | 3da210b771432ddaa671aa7eabbcefeb048280a2d1a427cee5427ef8f68e3fa3 |
| trace.csv | dfdb4446abf63af043ca4b77c9d4001855f130649660d475b2003c4dc9cb869f |
| run.py | 8e33897286338627a9f504d3e20c7fea5b673e3ed9043c5a7cd5afc4e2b62b44 |
| run_07_tcc_main_observation_01.py | 6714997a4edafd6586d2bd9e46989ab678a2ecfcbac060237f5d1c1a43afab7a |

Runner/support Git blobs 226eebd7b8e058c3be3df040ec1c8163537a1007 and de790eccdbe5f472991e1d3540c50c1940f8d662 match independently fetched pins. FINAL log equals summary. Offline review log 07_TCC_VSS_01_REVIEW_20261212.log SHA-256 9ee849109ba19a90b11657b651b51f5d7e88795e839565d38dc5a5b3e3b87cb4.

## Trace review

1229 chronological rows, 627 control entries, 300 captures, 300 IC3 entries, BOOT and END. All 300 captures have falling pin level, edge select 2, IC3 enabled and pending flag set. All 300 paired IC3 entries retain the captured TIC3 word; entry latency 16–1266 approximate model clocks. Distance word at IRQ entries advances 0..299; END 300. Owner reports 600 edges, 300 pulse updates, 300 vector returns and all 8 runner criteria PASS, no cam errors or division overflow. No independent re-execution.

| Stimulus | Selected control samples | Speed code min–max | Median |
|---|---:|---:|---:|
| Quiet | 38 | 0–0 | 0 |
| 50 Hz | 54 | 42–42 | 42 |
| 100 Hz | 54 | 85–86 | 85 |
| Stopped, 6.5–7.5 modeled s | 83 | 5–78 | 21 |

All 627 sampled control entries show logical Release and delay zero. Final speed code 5, not full zero settling. Selected windows match summary. No physical km/h interpretation, continuous command/output or moving Apply/Hold/Release claim. The IC3 extension is test-only; stock emulator unchanged.

Next: qualify P/N input path and ECT admission (observed coolant code 154 below stock minimum 185), then integrated moving trajectory. Phase-reset provenance still OPEN. Physical DEFERRED. No firmware, calibration, shared emulator or CI changes.

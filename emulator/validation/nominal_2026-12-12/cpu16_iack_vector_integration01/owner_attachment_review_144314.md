# IACK vector integration — owner attachment documentary review, 2026-12-12

Status: OWNER NATIVE PASS / DOCUMENTARY REVIEW PASS; primary JSON repository publication pending. No new ISA or historical coverage credit.

Owner attachment: 05_CPU16_IACK_VECTOR_INTEGRATION_20261212_144314_805696307.zip, 104137 bytes, SHA-256 a5fa3a0d53e121a284d4a218b9f8deba8a01c3b6f5b25ce026d4fd3bd65cec8b. Direct ZIP inspection: CRC PASS, 3/3 manifest hashes PASS, exit code 0. Both Git fetches succeeded via recorded DNS fallback after initial resolution failure. Runner 16642ed9aa7161b6360e210d620260a853354cc8, SHA-256 f5842342513020c71726bf47e0c61934f59b1be2e809b138d8308250fef96d71; firmware afa7bdb4043e2b3341a329a5c1bcca48dba3304e. Three runner pins logged OK; core pins recorded in JSON. Python 3.14.4.

| Attachment member | Bytes | SHA-256 |
|---|---:|---|
| native.json | 4765639 | d5cbc557261d36db47286a0e477963f7b7f2059d32e38a37c49fce16db456a83 |
| launcher.log | 1018 | 80eae8ac3a075f183bcf10618bbc7dfd47faab8aaac65b429b73e3d22db03d29 |
| exitcode.txt | 2 | 9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa |

Original native JSON Git blob SHA-1 computed from bytes: b25214dd59560e7d3b06720d42f20f7981581c4e. This is a calculated identity, not proof of repository publication. Original ZIP remains owner attachment.

Independent offline review of serialized report: 3518 grouped documentary checks PASS: 580 final-to-last-event equalities, 580 no-poison checks, 580 reported register-preservation checks, 580 pending-state equalities, 290 identical cross-core records, 290 reported restored-state checks, 290 NOP/RTI label checks, 290 blocked-without-dispatch checks, 18 guard state equalities, 18 digest syntax checks, 1 complete unique case matrix, 1 exact totals recount. Guard memory digests were not recomputed from memory bytes. No reviewer CPU rerun or independent instruction semantics replay.

Recount: 580 cases, 18 guards, 3596 events, 580 frame events, 1160 IACK events (580 pending + 580 terminal), 348 fetch events, 58 fetch fault events, 406 logical fetch attempts, 290 transfers, 290 blocked transactions, 580 completed instruction events (290 NOP + 290 RTI). No physical IACK, IARB, wake, stock ROM or CLT qualification; no silicon fault recovery claim. Main and aggregate registry not changed by this review. Primary JSON exceeds 4 MB; not uploaded through this connector in this review. Do not count this as complete primary evidence publication.

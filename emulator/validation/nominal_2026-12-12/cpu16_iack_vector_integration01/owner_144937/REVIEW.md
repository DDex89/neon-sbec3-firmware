# IACK/vector CPU integration — owner 144937 — NATIVE PASS / REVIEWED

Original attachment 05_CPU16_IACK_VECTOR_INTEGRATION01_20261212_144937_794170207.zip, 103966 bytes, SHA256 eda5801f700bc4a45964c1619afc3281d869e687d5acf52e2157560056527cd5. Direct local ZIP read: CRC PASS; 3/3 SHA256 entries PASS; exit 0. Both pinned Git fetches succeeded, three runner hashes OK in launcher. Runner 16642ed9aa7161b6360e210d620260a853354cc8 SHA256 f5842342513020c71726bf47e0c61934f59b1be2e809b138d8308250fef96d71; firmware afa7bdb4043e2b3341a329a5c1bcca48dba3304e.

Independent Python replay from original uploaded JSON: 4485 grouped checks PASS (3596 complete event comparisons, 580 final states, 290 CPU/RawFrameCPU pair comparisons, 18 admission guards including SHA256 of zero-initialized synthetic memory, one exhaustive matrix check). Recomputed frame writes, CCR/IP/PC/SP, normalized pending/terminal IACK, logical fetch addresses and word traces, all ready/blocked outcomes, NOP/RTI restoration, read/write footprints and register snapshots. No reviewer CPU rerun. Observed 580 cases, 18 guards, 580 frames, 580 pending plus 580 terminal acknowledgements, 348 successful word reads (including 58 odd targets), 58 injected read faults, 290 handler transfers, 290 blocked transactions, 290 NOP and 290 RTI retirements. All 290 CPU/RawFrameCPU pairs identical after excluding variant label. No new ISA forms, physical IACK, hardware wake, timing or stock ROM.

Original native.json 4765639 bytes, SHA256 d5cbc557261d36db47286a0e477963f7b7f2059d32e38a37c49fce16db456a83, Git blob b25214dd59560e7d3b06720d42f20f7981581c4e. Single large blob upload failed (HTTP/2 transport); preserve exact bytes in six ordered segments. Each segment was reconstructed from independently checked data, compared to original archive segment Git blob ID and read back byte-identical. Segment publication complete at bc2b84d630b5cf278c895cad1ecb5b743fad73ab. Original launcher.log, exitcode.txt and SHA256SUMS.txt in this directory are also exact byte matches after Git readback. Separate owner provenance retained; concurrent owner_native manifest differs and was not overwritten.

| Segment | Bytes | SHA256 |
|---|---:|---|
| native.json.part00 | 800000 | b02485ace7e25c051ecdd571df83a59122da3dc0d15f4b5ed159e0c24b4fb55f |
| native.json.part01 | 800000 | 391ff4d44cc5ca577b6c7b79d608b63b30e9a0e0cf5d9fa5c05a0b243a43308b |
| native.json.part02 | 800000 | 3ff0e4f56f56ee7defcd511c7d929783fbce4861a0bada0bb6b9c788bcca09e1 |
| native.json.part03 | 800000 | 0ddd8ebc772cd84f29b4ff1d9d34e1d10007206ca1bb836d1290b0d5a3a190bb |
| native.json.part04 | 800000 | 7b80b7d9ec5a4061b15033570e1597ac85b5828a1e9963f812d7211ce6b07456 |
| native.json.part05 | 765639 | 16719edc245c5fa6d085aa5bfb0c16ccd7e21b80ca6028c4f0b02d16c7020182 |

Reassembly in a temporary copy: cat native.json.part0{0,1,2,3,4,5} > native.json ; sha256sum -c SHA256SUMS.txt. Original ZIP remains owner attachment.

Scope: caller-selected IRQ1..7, flat synthetic memory, frame/IP then normalized IACK and bank-zero logical vector word fetch, handler transfer or conservative blocked state. No recognition-to-IACK binding, real IARB, physical bus errors, hardware recovery, reset or wake. In-case negative admission checks are runner assertions not separate serialized receipts. Main untouched; no aggregate coverage increment. Next: integrate already qualified recognition/arbitration with ordered logical IACK/vector transaction before handler execution, preserving scope and explicitly distinguishing pending entry from instruction retirement.

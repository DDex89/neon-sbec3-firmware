# CPU16-G05-IRQ-UNIFIED-INTEGRATION-01-20261212 — NATIVE PASS / REVIEWED

Original owner attachment 05_CPU16_IRQ_UNIFIED_INTEGRATION01_20261212_152815_997930543.zip, 59512 bytes, SHA256 f1088ab814783eacf090d2931e3f2c4a4f50f18ad26a6179bbd048b2b43ec78d. Direct Python ZIP read: CRC PASS, 3/3 manifest hashes PASS, exit 0. Both pinned Git fetches succeeded; seven dependency checks OK in owner launcher. Runner cf15f62772cea1d27f748172f3a6253316f31923, reported SHA256 7afa2f4beff41645064b8654fb8bd5b9c7a5569460f82ff8cda2da0ee4b49f46, firmware afa7bdb4043e2b3341a329a5c1bcca48dba3304e, Python 3.14.4.

| Metric | Observed |
|---|---:|
| Cases / matched CPU pairs | 56 / 28 |
| Events | 872 |
| Samples / offers | 226 / 106 |
| Frames | 58 |
| Pending / terminal logical IACK | 58 / 58 |
| Vector fetch attempts | 56 |
| Handler transfers / blocked transactions | 52 / 6 |
| NOP / RTI | 52 / 52 |
| Rejected operations | 206 |

Independent Python replay of the actual archive: 1662 grouped checks PASS: 872 full event states, 206 recomputed rejection memory digests, 116 IACK ordering, 106 offer recomputations, 104 retirement admission/opcode checks, 58 frame admissions, 56 fetch ordering, 56 fetch receipts, 56 final states, 28 matched CPU pairs, three archive hashes and one exhaustive case matrix. Additional aggregate and exclusion checks PASS. Reconstructed synthetic memory, frame words, stack and CPU register snapshots, IRQ sample history, candidate sets, level selection, boundary/revision, normalized IACK state, vector lookup/word traces, NOP/RTI and nested restoration; compared full serialized state. Rejection state and memory are corroborated; token object identity and actual rejected invocation cannot be independently replayed from the log. No reviewer CPU rerun.

Primary publication: original native.json 1919411 bytes, SHA256 b32f8c846b1ee11f3df121df10317a5b2e866f45c12444d224f3a8e4ea6c9f71, original Git blob 1a5af9305e56a9f6af2215b53808b036efc9cdd2. For manageable connector transfers, text reconstructed from the checked deterministic event data and each ordered segment matched against original attachment's Git blob ID, then fetched back byte-identical. [launcher.log](owner_native/launcher.log), [exitcode.txt](owner_native/exitcode.txt), [SHA256SUMS.txt](owner_native/SHA256SUMS.txt) also match original member blob IDs and exact readback. Evidence commit a522d9b1fe54ae5c282376bb5d04a347a525a67f. Original archive remains owner attachment.

| Segment | Bytes | SHA256 |
|---|---:|---|
| native.json.part00 | 600000 | 0d4ba820863f1aec286b8d9532797c598399b8fb3cadf13c7c9a5fc2e2e79cbc |
| native.json.part01 | 600000 | 5fc3371fedf9c92e8c67e5d8edc522e9af536c3680f764f94fe59fddab999da1 |
| native.json.part02 | 600000 | dd5b2b66b57f8475f20b0251988796244a8e904c6a07413c0e2ab774200fe102 |
| native.json.part03 | 119411 | ad740fb022e35340c4aa1d7c64ea9d93500b78c3f48f3ee1505bc5782b6ce78e |

Reassemble in a temporary copy of owner_native: cat native.json.part0{0,1,2,3} > native.json ; sha256sum -c SHA256SUMS.txt.

Scope: synthetic running-boundary IRQ1..7, explicit normalized device/AVEC/BERR response, supplied synthetic vector table, host bookkeeping for NOP/RTI fixtures, conservative blocked partial-entry state. No actual physical IACK, same-level IARB, peripheral-generated vector response, reset, wake, physical bus faults/recovery, CLT or stock ROM. New ISA forms zero. No coverage increment or previous matrix rerun. Main untouched by this review; coordinator admission separate.

Next recommended: separately qualify logical same-level IARB/source ownership against the reference and derivative documentation before binding any device-generated vector; do not infer physical timing or recovery.

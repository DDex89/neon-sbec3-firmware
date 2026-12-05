# CAL-DISCOVERY-45 — actual-file scope reconciliation and identity usage

2026-12-05. CAL42–44 documentation and both register entries verified by re-reading the repositories. Retained Linux scratch inputs available. Recomputed local Git blob identities of final integrated wrapper e5464ae369b91e234f824cb9a15dcd1e3d37a7c3, identity helper 7eecbe1480421a912086b589f7c0741a6bd0f6b5, and integration test cb7a82435e9262fcdf499d687d043faa6f243ff4; all match the preceding committed versions.

## Reproducible identity workflow

From repository root, with the exact original ROM named 05269854.bin available locally, choose new, nonexistent paths under out/research:

```sh
python tools/research_caltables_05269854.py roms/05269854.bin --xdf out/research/first.xdf --init-identity-ledger out/research/identity.json
python tools/research_caltables_05269854.py roms/05269854.bin --xdf out/research/second.xdf --identity-ledger out/research/identity.json
python tools/research_caltables_05269854.py roms/05269854.bin --check out/research/second.xdf --identity-ledger out/research/identity.json
```

The first two commands are the previously qualified CAL42–43 modes, not newly executed in CAL45. Preserve and back up the same ledger for later generations; do not reinitialize for each run. A separate ledger is required for an independent allocation history. The ordinary no-ledger mode is unchanged. Scratch output is not a release. Preserve the seed XDF; do not silently replace the pinned baseline. Check filesystem hard-link support; inspect stale lock state before manual recovery. Per-file atomic publication is not a two-file transaction.

## CAL45 native actual-file checks

Recomputed stock ROM SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38, CAL43 integrated XDF SHA-256 1c8460f6e8ddeb070abdf2224deb4060020660629925e4e948b9ceb3f38f97d8, ledger SHA-256 9a51f299a283d871d46a6534e9324b2a2234ddd75794ef8c705fd55b739beb5e. Native integrated --check with the retained ledger: 424 matching IDs, 424 elements, zero errors and warnings, exit 0.

Exact local CAL24 manifest Git blob a168bbb0b6328da56cfb37b2b141df8383c2dfa5, geometry checker 096f9e76026db4a57f832fd2ef5040971c2ced4d, envelope checker 3e233397ef9c3d1f2652df020b4da4ec05f8e03a. Native envelope PASS 424 elements, 90 categories, 656 references; native geometry 347/347 matched, no missing or geometry errors, one extra, strict FAIL unchanged.

Retrieved CAL21 layout blob da5ea92d533dfed58c02ee6e79b4d79b6bff6023 via connector and transcribed the 39 address/count/size tuples into an independent local Python scratch audit; the full CAL21 file was not independently hashed locally. Exact original ROM header count agrees with all 39 projected records. All spans in bounds and sizes equal declared header plus payload; 173 records, 731 bytes. No individual condition interpretation or changes. The actual extra XML node's storage geometry matches its separately inventoried class: exact addressed cells, width, dimensions, flags, display index counts and contiguous label indices. Independent diagnostic predicate: 11/11 checks (one actual positive, ten negative mutations: address, width, row count, column count, type flags, major stride, x/y count and x/y label index). Scratch predicate not published or integrated; it is a class-shape check, not an alternative release gate.

## Disposition

Separate structure classification is corroborated by native ROM and XML readback, not only manifest arithmetic. Original strict table gate remains FAIL; no filtering, waiver, new editable admission or change to diagnostic controls. No fresh generator run, no DNS probe, no native CPU16 or physical/TunerPro tests. CAL41 supplementary union remains 588 spans/8180 bytes; no new inventory. Physical scalar qualification and adaptation persistence remain OPEN. No code, ASM, FLASH, stock values, published XDF, generators, CI or hardware modified in CAL45. S01 OPEN.

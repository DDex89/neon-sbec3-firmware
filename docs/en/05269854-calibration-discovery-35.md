# CAL-DISCOVERY-35 — native generation and validation with reconstructed local inputs

2026-12-05. Continuation of CAL34, not a replacement of its evidence. DNS resolution and git ls-remote still fail; connector and user-uploaded archive/ROM permit local native execution. Python 3.13.5.

## Exact published inputs and native execution

Git blob verification: canonical XDF 0ef7d849e58220534e1a12b098b00951192a890a; curated XDF 5dcd713b2381518a030f12671e5039688b766122; full geometry manifest a168bbb0b6328da56cfb37b2b141df8383c2dfa5; geometry checker 096f9e76026db4a57f832fd2ef5040971c2ced4d; envelope checker 3e233397ef9c3d1f2652df020b4da4ec05f8e03a. Native envelope canonical 37 items PASS; curated 121 items PASS. Native curated geometry 45/45 PASS, missing/extra/errors zero. Full-mode negative control on curated 45/347, 302 missing, exit 1.

Local ROM recovered from user-uploaded 131072-byte stock flash; freshly computed SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38 matches previously recorded stock hash, unchanged after generation. Local repository archive extracted separately. Exact current research generator blob 1e2e825afbb32eefef0d5b2c765ca1e5efd62ead and its two discovery manifests 0d1a684c21d54be9ad52092c3aef00d952d7dd96 and cdf7ecb9a956ba81853492c78f4e69c1d870c017 restored locally and verified.

## Native generated output comparison

| Local run | Actual XML tables | Constants | Flags | xdfcheck | Known geometry matched | Missing | Extra | Geometry errors |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| Archive baseline generator | 320 | 4 | 0 | PASS | 319/347 | 28 | 1 | 0 |
| Current research generator, archive annotations | 348 | 4 | 0 | PASS | 347/347 | 0 | 1 | 0 |
| Current research generator, exact current tables.json | 348 | 49 | 27 | PASS | 347/347 | 0 | 1 | 0 |

Counts are actual XML nodes, not the generator's pre-filter summary. Third run uses verified current tables.json blob ea56a326628d9e155341c434a9171307f70fd275, but archive RAM/other ancillary annotation inputs: not a fully synchronized current checkout. Native generation exit 0, research --check exit 0 (424 items, zero errors/warnings), independent envelope exit 0 (424 items, 90 categories, 656 references, zero errors). Strict geometry gate exit 1 due solely to one extra condition-list structure outside the 347-table geometry manifest. Extra also present in archive baseline; no reclassification or admission authorized. No bypass or suppression. Scratch output SHA-256 b88e4be84a1c5bde03c3c848569cc3f2eb6dd0c8abbe317ab383c8236a22b480.

## Disposition

Actual native generation and checker execution established for reconstructed inputs; all 347 known table geometries matched. Strict full PASS remains open; extra classification and fully synchronized dependency rerun remain pending, as do TunerPro, physical qualification, adaptation lifecycle and completeness of undiscovered structures. Scratch generated XDF not published. Inventory unchanged. No changes to ASM, FLASH, stock calibration values, published XDF, either generator, CI or hardware. S01 OPEN.

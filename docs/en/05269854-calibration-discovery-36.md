# CAL-DISCOVERY-36 — synchronized native generator inputs

2026-12-05. CAL35 existing native execution report and both register commits verified. Independently reran native actual curated envelope/geometry checks (121 items, 45/45 tables, zero errors), original regression 13/13 + 19/19, and full-mode negative control (302 missing; exit 1). These repeat runs are not new unique cases. DNS still fails. Used an isolated scratch copy of recovered archive, no production file changes.

## Exact dependency synchronization

Remote tree 7428a4e6eae9d7240fb83045a0dc41db566094ad, recursive response not truncated. Compared 30 selected generator/checker inputs (tools, two discovery manifests, top-level and 05269854 port annotations) against Git blob SHA. Initially 29/30 matched after restoring current tables, RAM and bit annotations and stock-options dependency; restored variants.json and verified its SHA, bringing the selected set to 30/30 exact. Current port tables ea56a326628d9e155341c434a9171307f70fd275, RAM 128f5ed0053711ef4667502d00882ae8c6a080f6, bits 507b25eb350141522c68b69593fdeb3c07f4f3ac; stock_xdf_options.py 886ee8441b508c3935c61735427da891b09098ab, variants.json e5cead655c90cdac57c6ca1ba98438218b63825d. Original research generator unchanged (1e2e825afbb32eefef0d5b2c765ca1e5efd62ead); both discovery manifests exact. Python audit hook during a preliminary synchronized run identified 15 repository files opened outside pycache, all within checked set. This verifies the selected dependency closure, not an entire current git checkout.

## Native scratch output

Two separate CLI generation runs after synchronization, exit 0, byte-identical. Output length 478283 bytes, Git blob 018d75fd1a891bd22151de9999c58668f1a2a02f; SHA-256 ad4e29470fb3ea59821b4b8630d846c1405b97402608a9c1208caeaba6f6d645. Original ROM SHA-256 after run aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38, unchanged.

Actual XML 348 XDFTABLE + 49 XDFCONSTANT + 27 XDFFLAG = 424 items (generator prefilter counts are not XML counts). All 424 item IDs preserved from CAL35 archive-ancillary run; 13 table bodies and 27 flag bodies differ after synchronized metadata restoration. No added/removed IDs.

- Native research --check exit 0: 424 elements, 0 errors, 0 warnings.
- Native envelope exit 0: 424 items, 90 categories, 656 category references, 0 errors.
- Independent full geometry exit 1: 347 expected, 347 matched, 0 missing, 0 geometry errors, 1 extra condition-list node, already separately inventoried in CAL21. Strict failure preserved; no waiver, filtering, or new admission.
- Previously published curated XDF: exact native envelope and 45/45 geometry PASS.

## Disposition

Full native generation with selected synchronized inputs and complete expected geometry established. Strict gate scope discrepancy still OPEN; separate condition structures must not be confused with ordinary/special calibration tables. No generated XDF or ROM published. No new calibration structure admission or runtime/physical qualification. TunerPro and adaptation persistence remain open. DNS/complete checkout still unavailable. No ASM, FLASH, stock values, published XDF, either generator, CI or hardware modifications. S01 OPEN.

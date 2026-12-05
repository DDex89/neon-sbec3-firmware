# CAL-DISCOVERY-32/33 — published XDF reconciliation and independent envelope gate

2026-12-05. CAL31 documentation/register commits found. Main tree returned 414 entries without truncation in this pass. Local /mnt/data empty; Python 3.13.5 available; getent for github.com, api.github.com and raw.githubusercontent.com produced no IPv4 results, and git ls-remote failed with could not resolve host. GitHub connector read/write remained available.

## CAL32: actual published XDF comparison

Canonical xdf/05269854.xdf blob 0ef7d849e58220534e1a12b098b00951192a890a (6 tables, 4 constants, 27 flags) and curated candidate blob 5dcd713b2381518a030f12671e5039688b766122 (45 tables, 49 constants, 27 flags) fetched. Both table sets are subsets of the 347-address geometry manifest by Z address. All 37 canonical item kind/title pairs and IDs are retained in curated. 33 item bodies unchanged after whitespace normalization; four table bodies differ in display labels, with compared embedded axis attributes and formula strings retained. Curated adds 39 tables and 45 constants, no new flags. Canonical 6/347 and curated 45/347 coverage are relative to known inventory, not proof of exhaustive discovery or native full generation.

CAL23 scalar metadata blob 363d54ed236c20c253d69147d2cfa6936b5ef393 retains 194 rows. 58 rows use raw units; 50 are CAL23 physically pending entries, the other eight are earlier preserved entries. Do not treat all 58 as newly unqualified physical parameters. CAL29's 583-span inventory unchanged.

## CAL33: local native regression and complementary gate

Fetched geometry module and test sources, reconstructed locally and verified exact Git blob SHA 096f9e76026db4a57f832fd2ef5040971c2ced4d and a2c4229a7861d3f60569f1d13919104ee1cfa9b6. Python 3.13.5 py_compile and original regression executed: 19/19 PASS. Seven extra independent synthetic probes showed the geometry comparator accepts duplicate indexcount, duplicate title, changed display label value, unexpected root, changed equation, and nonzero base offset; duplicate table negative control rejected. These are scope limitations, not evidence that the actual published XDF contains these defects.

Added separate read-only stock-profile XML envelope checker and synthetic test driver:
- tools/research_xdf_envelope_05269854.py, commit 1432c8cc3150f6c8da5bee8574b40145ebe0632d, blob 3e233397ef9c3d1f2652df020b4da4ec05f8e03a.
- tools/test_research_xdf_envelope_05269854.py, commit cba8a92416318bc658d88f8cb3507da29b34133d, blob 805a3ec86f4f9496eb417fb40b2d92e673045a87.

Both local files compiled; native test 13/13 PASS (one positive and twelve negative controls). Remote blobs re-fetched and both match tested local files exactly. New gate checks root/version, unique header, zero base offset, stock 128 KiB ROM region, category indices and references, unique IDs and titles, axis structure, single positive x/y indexcount, nonempty label values. It complements geometry checks; it does not validate label numeric correctness, formula semantics, item byte spans, flag masks, ROM identity or actual TunerPro behavior. It is not a general XDF schema validator.

Independent JS stack-tokenizer check of actual canonical and curated published text for equivalent envelope scope: both PASS, zero errors. Canonical: 37 items/4 categories/37 references/12 indexcounts/54 labels. Curated: 121 items/14 categories/121 references/90 indexcounts/93 labels. Native Python envelope and geometry tests ran against synthetic data only; native execution on actual published or newly generated full XDF remains pending. No fresh ROM hash in this pass.

## Open work

CAL31 lifecycle/retention qualification remains open; this pass prioritized reproducible XDF controls and did not establish new reset or persistence semantics. No additional calibration structures admitted. No ASM, FLASH, stock values, XDF, either generator, CI or hardware changes. Original geometry checker/test unchanged. New tools and documentation only; no CI trigger intentionally requested. S01 OPEN.

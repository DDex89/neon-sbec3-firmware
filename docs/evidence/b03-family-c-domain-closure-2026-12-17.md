# Group 04 — B03 Family C admission-domain closure (scoped native PASS)

Date 2026-12-17. Repository DDex89/neon-sbec3-firmware; group branch ecu/04-sbec3-stock-b03-b04. Input commit 5727a09a52372e7e90ea4d02606fefc776e0c22f; preceding documentary HEAD 0cb81aec310021ab11b8c7585012a57b54421f22. This supersedes the preflight's execution-pending status, not the historical evidence.

## Intake and independent reproduction

Received 04_FAMILY_C_MATRIX_20261217_065029_590037Z.zip, SHA-256 b09ef79e0c53e42d00eb4ff98ffc90f87f9a97fc09063686baea692e72bbb5cf. ZIP CRC and all 10 manifest entries PASS. Embedded runner SHA-256 9a1d297200803242bb5c038449588f1f3d8e603d638573093815136c325996ae matches preflight. All seven process exits 0; Python 3.14.3 Windows. All 5,056 expanded rows independently checked for full, disjoint domain, endpoint, count, step distribution, and cross-ROM equality; 1,724,148 reported steps.

Cloud Linux Python 3.12.16 independent reproduction: fetched ten tool files and six assembly files via GitHub connector at exact input commit; computed Git blob SHA-1 from decoded bytes and matched all 16 reported blobs. Assembled both images using unchanged build.py; size 131072 each, SHA-256:
- 05007038: 82581758ea9cfbe3f45e01e27b425a1569caa99b6170c1f88fd6cdab9694f651
- 05293148AA: 1c39aaef1f4702d2c4aeb1c35612083495a25a243705c62e99df11ba4ecb3951

Ran all four unchanged baseline suites (s01, eeprom_write, eeprom_fault, rekey) and exact embedded expanded runner --worker. All five stdout datasets exactly matched Windows logs after removing command header and normalizing line endings. No replay coverage credited twice. Baselines per ROM: marker 32, restore 89, admission 2048; EEPROM write tuple (1024,128,32,2,8), failure timeout (521,3,5), pending 48, repeat 2; selected rekey milestones through first Main reproduced. Tuple component meanings overlap; do not sum indiscriminately.

## New native execution

New standalone audit stock_family_c_domain_closure.py, SHA-256 afaff5abbe4448afc7ea715f6102ac591fc26ecb4b62d076593df9e8c524a46b. Fresh CPU per case, original ROM/CPU interpreter unchanged. Source blob and ROM hash checks, no skipped assertions. An initial test-only expected flag address was mistaken (label SystemFlags00A is offset 0x2A, not 0x0A); corrected oracle using the exact equate and repeated from the beginning. No firmware change.

| Scope | Historical per ROM | Windows extension per ROM | Cloud new per ROM | Total per ROM |
|---|---:|---:|---:|---:|
| Reset marker affine seeds x valid/invalid | 32 | 480 | 0 | 512 |
| Reset marker additional background and one-bit corruption | 0 | 0 | 238 | 238 |
| Shutdown admission simulated input domain | 2,048 | 2,048 | 126,976 | 131,072 |

Admission: remaining 248 reference high-byte values x 256 delay values x 2 key states; earlier cohorts cover the other eight reference high bytes. Thus full 8-bit ref-high x 8-bit delay x Boolean key-off Cartesian domain for native entry 0x75FC through admission endpoint 0x762C or return endpoint 0x7762. This is not full raw I/O byte or arbitrary machine-state coverage. Each case verifies endpoint, resulting delay, expected step count, and unchanged ROM. Each new reference has 512 cases, one admission, 2819 executed steps; per-reference SHA-256 over all actual ordered outcome rows independently recomputed from expectation and matched for all 496 ref/ROM groups. All equivalent results across both ROMs.

Marker: 14 distinct fixture RAM backgrounds (uniform, alternating, exact overflow, eight boundary offsets) x valid and every one-bit corruption of the 16-bit expected checksum = 238 cases per ROM. Includes total exactly 0x10000 and all-FF 80070 (modulo wrap), 34 wrap cases per ROM; checks flag at RAM offset 0x2A, calculated checksum, marker, cleared excluded gap and unchanged ROM. Only synthetic entry to marker commit, not a complete reset.

| ROM | New admission | New marker | New steps | Result |
|---|---:|---:|---:|---|
| 05007038 | 126976 | 238 | 1121282 | PASS |
| 05293148AA | 126976 | 238 | 1121282 | PASS |
| Total | 253952 | 476 | 2242564 | PASS |

New unique cloud fixtures = 254428. Windows extension = 5056 other scenarios. Cumulative admission domain 262144 across two ROMs (512 admissions); marker coverage 1500 across two ROMs (1024 affine seed scenarios + 476 new). Neither count includes replays. Raw cloud output has 974 JSONL records, SHA-256 98347e042b797fc1d6c740fa23767c905ba58f97b731e62125edbd570f1c9d18. All 238 marker rows and 248 reference-group rows per ROM identical barring ROM ID; summary durations differ. New fixture time 15.132s and 15.903s in cloud.

## Integration limits and handoff

Scope remains Family C stock B03. No electrical QSPI, physical timing/IRQ, complete shutdown/restore lifecycle, ADC model, or natural Main scheduling proven. Group 05 branch advanced 14 commits from 9592870ef296d07c985f8f60faf1d6e79ed0fcf9 to checked HEAD 1545561054ffef7cb638ba7a481c93f2e32d4a09; TIMER_MMIO01 claims only synthetic timer mapping and explicit tick/line projection. Do not substitute that for derivative ADC/QSPI or mark E2.4 closed. Next independently available group04 test: rekey admission-to-first-Main timing-window matrix and complete selected restore/EEPROM composition on Family C; then compare sibling Family D/E/F/G startup slices using separate hash gates. Group 00/01 can ingest scoped results independently; no shared model, ROM source, calibration, CI, main, or other group branch modified. Original Windows ZIP retained in Library; not copied to public repository because its command headers include local user paths. Cloud evidence contains no ROM binaries or local Windows paths.

## Published reproduction paths

- [New audit](../../tools/stock_family_c_domain_closure.py)
- [Native JSONL results](b03-family-c-domain-closure-2026-12-17.jsonl)

Run from repository root after verifying the pinned source/tool identity and building both images: `python3 -E tools/stock_family_c_domain_closure.py`. Compare each ordered outcome digest and all non-duration fields.

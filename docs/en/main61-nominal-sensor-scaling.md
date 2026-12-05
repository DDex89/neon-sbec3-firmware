# MAIN-61 — nominal sensor scaling
2026-12-05. Actual local Python 3.13.5, using the retained MAIN-46 workspace, original ROMs and five separate CPU16 revisions. Independently verified all 12 image SHA-256 values against the archived ROM manifest before execution on each core. Only isolated nominal sensor arithmetic routines executed, not complete firmware startup or a scheduler. No Lookup2D execution; disputed evidence remains deferred.

RawScaleF4: all 256 input bytes, two initial B values (0 and 255), two shared-interpreter frame modes and 12 ROMs per core. RawScale69: same fixture population in the five 256-KB variants, whose routine is the arithmetic-only alternate scaling form. Other routines bearing that label are excluded. The runner checks decoded nominal routine shape and matching bytes for source variants using shared labels. Independent integer formulas compare both output bytes; selected register preservation, normal return, monotonic high-byte output and unchanged ROM checked. No complete CCR or memory-access contract, physical units or actual timing claim.

| Matrix | Calls per core | Across five cores |
|---|---:|---:|
| RawScaleF4 | 12288 | 61440 |
| RawScale69 (256-KB only) | 5120 | 25600 |
| Total | 17408 | 87040 |
| Overflow saturation cases, subset | 440 | 2200 |

All five processes exited 0. All substantive stdout lines match baseline after excluding four core identity headers. There are 4352 routine/ROM/input combinations, repeated with two initial B patterns, two frame modes and five revisions. These are not wholly new unique cases relative to prior MAIN/CAL work. The selected cores share an interpreter lineage; agreement is not independent hardware validation. RawScaleF4 model distinguishes high-byte saturation from the G variant's full-word saturation; the G overflow branch was not exercised with its unchanged stock coefficients. All 11 other ROMs exercise overflow. Nominal instruction counts 5–6 for RawScaleF4, 4 for the tested RawScale69. Not E-cycles. Independently hashed the complete 14-byte RawScaleF4 routine in the verified 05269854 image: 2774a01138e9806eff5a4465b3286ba70b3f0450000d73b43c87ac357c01cef7, matching CAL53 normalization fragment pin. This corroborates that specific fragment's provenance only; no inference about CAL53's other fragment or disputed Lookup2D.

Published exact executed script tools/stock_main61_scale_nominal.py at 8b01257959cbfe1acfbd3f28fb23adf3edb41021. Local and re-fetched Git blob b54953896fe6183ad81d5f7a8228c287ca65b275. SHA-256 81272fdfc0c7853f984a1d14f2a29b720afaa6c949376d351d59de927cae07af. Python py_compile PASS. Core pins match prior MAIN-52 and MAIN-55 (five core blobs 6d3b53e241085d4f686af59a06cb5a3c05315d37, 4c23b87f4f9ed409f62b1309eb7bd9e23971dfb9, 7d4edc3511a0177bd98369b7634f050c3a9b608f, 2e7424c9cb766cd9333f76c53e867a03e84d201d, 977d31657202d6f74bb3558934840b47d6336d89; common decoder, frames and ISA pins unchanged).

| Core | Local stdout SHA-256 |
|---|---|
| Baseline | 8e24ef85ea7d54b67edb31ca7ab115d47737209cf0f6dfa1da58c26e529983ee |
| Division candidate | 22f69f49f5fc0aba1da05a032415a7c02f38b39c162bb7745eef19f0298e1471 |
| CLOSURE-02 | a69a51a1b02c3589ef6e5c20917bda7a1493aff656f010a722377e31c281f525 |
| CLOSURE-04 | 8726a48c608ffb2895bfb2f9b6ca519bb9620fda2155b6f6304736c06bf39ab3 |
| CLOSURE-05 | eedcbad8b2af02c0e8d26e0e09eee3acc15182a1ff7be9cd21e2e0e080e23f7a |

Aggregate reported MAIN executions 1,144,640 = previously reported 1,057,600 + actual new 87,040. Prior aggregate not independently rerun. Local getent hosts github.com returned exit 2, connector available. No full Git network retest. No firmware, ASM, FLASH, calibration, XDF, emulator, CI or hardware changes; CI not intentionally invoked. MAIN-61 nominal byte-domain contract PASS. Actual scheduling, other auxiliary routines, adaptation lifecycle, physical retention and B03/B04/S01 remain OPEN.

# Group07 — TCC MAPDROP14: negative working MAP difference and relative TPS path

2026-12-18 (execution timestamp UTC). **NATIVE_TCC_MAPDROP14_SCOPED_PASS; INDEPENDENT_TCC_MAPDROP14_PASS.** Stock 05269854 only; exact historical CPU16 source c1c27611af370f5a1e6a0342215c2caac6e066d6, 9/9 pinned blobs, original ROM SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38. No modifications to stock binary, RAM forcing, shared model, or calibration. Original 9-second RATIO08 R2/ACCESS12 running scenario, two new isolated host raw MAP drops 77→20→77 at 3.0–4.5 and 6.0–6.7 model seconds; same VSS/crank/cam/P-N and TPS input plan. These are synthetic model times and raw codes, not measured voltage/manifold pressure.

Original `07_TCC_MAPDROP14_20261218_170227_614329.zip`, 394356 bytes, SHA-256 `64481f8c33c68bd49b0764c4ddc7d107e02d92cee2124ec9a3e7cd23c4cba078`, Git blob `38bdf66c06ec17c4ac22ccd6e236f507700e1e03`. Runner SHA-256 `1d652560e9c4bf6eae9581c86430b36cdbdcf24f72ac034aada299ab12e49997`, Git blob `736e86c46d1d7e236749ea75685bb06a58048943`. Independent archive CRC, unique members and 6 member SHA-256, input-stage crosswalk, pinned ROM identity, chronology, observed byte/CPU registers and C/Z comparisons checked.

| Selected PC | Meaning | ACCESS12 | MAPDROP14 |
|---|---|---:|---:|
| 16774 | Working MAP load | 93 | 93 |
| 167AC | Working MAP load | 468 | 468 |
| 167D0 | Previous MAP minus working MAP | 0 | 19 |
| 167E2 | Relative TPS load | 0 | 6 |
| 16830 | Compare relative TPS | 414 | 409 |
| 1684E | Compare relative TPS | 315 | 223 |
| 168AE | Monitor relative TPS | 377 | 377 |

All seven selected sites now have native observations for this stock ROM. 1595 selected reads, 9410 actual branch observations, 753 completed control calls, 377 monitor calls. Low-speed negative difference branches 167B4→167CC 19 times, all in raw MAP drop stages; reverse subtraction 95−67=28, 67−40=27 or 95−40=55 (digital bytes). 167D4 falls through 19/19; first relative TPS classification uses actual 37 or 82, with 167EA taking its lower branch once and fallthrough five times. 16800 rejects five and passes fourteen. Observed command byte 047E transitions E7→C7 once and C7→E7 once; this is a model RAM command bit, not proof of transmission engagement or pressure.

VSS capture chain 780/780, no capture overruns, CAM errors or division overflows. 377+377 blend results agree with reference; 98 downward ratio stores. This is one new actual native simulation, not an additional global coverage credit; reused arithmetic self-test 14/14 is not new. No claim of all branch directions: high-speed route 167AA→167CC and reverse-borrow path 167D4→16804 remain unreached, as does lower-table rejection. Physical mapping, complete ADC conversion lifecycle, hardware and sibling runtime validation remain OPEN.

Replay: `python run_07_tcc_mapdrop14.py --pinned-local <exact-source-and-ROM-root> <output-dir>`. Independent audit: `python audit_tcc_mapdrop14.py originals/07_TCC_MAPDROP14_20261218_170227_614329.zip`.

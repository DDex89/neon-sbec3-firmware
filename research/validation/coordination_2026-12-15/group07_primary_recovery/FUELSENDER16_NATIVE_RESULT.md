# Group07 — FUELSENDER16: signed battery correction and persistent filter

2026-12-19. **NATIVE_FUELSENDER16_SCOPED_PASS; INDEPENDENT_FUELSENDER16_PASS.** Exact stock 05269854 only. Nine source blobs pinned to c1c27611af370f5a1e6a0342215c2caac6e066d6, original ROM SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38 verified. No editing ROM, shared model, RAM seeding or counter forcing. Natural reset to MainLoop, no crank/cam edges. Four consecutive 64-pass stages vary only the unresolved raw mux key $0328 and existing model input BatteryVolts. Two independent from-reset executions, trace and reference: 256/256 matching boundary snapshots, 512 model loop passes total, zero CAM/division-overflow events. Entire ROM immutable.

Natural fuel processing occurs at zero-based passes 31,95,159,223. Both signed tables (3D4D and 3D41) produce the expected digital corrections, both output tables 3D65/3D59 publish saturation-limited values, stock blend coefficient 32. Filter state retained across stages:
 
| Pass | Raw mux | Working battery byte 0317 | Signed correction | 046C / 046B | 024B old → new |
|---:|---:|---:|---:|---:|---:|
| 31 | 240 | 180 | +47 | 255 | 0 → 32 |
| 95 | 0 | 236 | -7 | 0 | 32 → 28 |
| 159 | 128 | 227 | 0 | 128 | 28 → 41 |
| 223 | 100 | 232 | -3 | 97 | 41 → 48 |

Independent interpolation from stock signed points 180:47,204:17,227:0,236:-7, integer magnitude truncation toward zero, clamp raw+correction to [0,255], then Blend16 old+sign(delta)*ceil(abs(delta)*32/256). Actual 8 fuel routine raw reads (both positive/nonnegative and negative paths), plus 9 same-key reads at 14B90. All 32 natural mux reads (selector7/channel2, $10FDC) and dynamic stores ($10FE0) paired, live-producer lifetime checked. 256 direct ch3 read/store pairs at 10F54/10F58 into $0337. Additional 895 actual watched stores at $05588 into $0337 (stock preceding instruction LDAA RJURR3_L at 05584), all match requested code; the IRQ MMIO reads themselves were not traced in this run. 64 actual $0317 stores at 121B2 on passes 1 mod 4; each observed work value matches latest raw writer in this fixture. First archive-only reviewer incorrectly expected exactly 256 total writes to 0337; corrected by separating MainLoop and observed second writer. Native archive and runner unchanged; no native rerun and no extra coverage credit.

Original: 07_FUELSENDER16_20261219_071043_922383.zip; 106234 bytes; SHA-256 0c1717232548b704767b88460748cab0646ea99bf1f8fb6e6be1bf17221ee886; Git blob 0ba79b34d53469ca0aac18f70e4ef34520b9b724. Runner SHA-256 abc9ca64110c91db79d15ce6d52d0aa696b8b3a4bc4700b84fbc0595aa7cf15c, Git blob 1ad93d4b55114571640d78eca28559a6de3b408d. CRC, 3 member digests, full trace/reference boundaries and reference transitions verified on original.

Replay: `python run_07_fuelsender16.py --pinned-local <exact-source-and-ROM-root> <output-dir>`. Audit: `python audit_fuelsender16.py <archive>`. Raw codes are not voltage or fuel liters. Battery gain variants, sensor physical curve/calibration, sender diagnostics and sibling runtime remain open; no alias promotion or new historical global coverage.

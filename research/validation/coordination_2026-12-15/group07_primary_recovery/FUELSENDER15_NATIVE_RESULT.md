# Group07 — FUELSENDER15: independent fuel-processing role witness

2026-12-19 Israel / 2026-12-18 UTC. **NATIVE_FUELSENDER15_SCOPED_PASS (5/5); INDEPENDENT_FUELSENDER15_MATRIX_PASS.** Responds to Group03 ROM-PROFILE-11 at 3924cf1bd95d6d5520726a700317cf7d9af377f9: selector 7 channel 2 -> 0328 and exact 05269854 consumer. Five fresh exact-stock natural 40-pass sessions, trace + reference for each, setting only the existing raw model key $0328 after boot. Nine pinned source blobs, exact 131072-byte ROM SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38, base c1c27611af370f5a1e6a0342215c2caac6e066d6. No ROM patch, RAM forcing, crank/cam edges, core edit or alias promotion.

Each case: 5 actual natural channel2 selector7 ADC reads at 10FDC and dynamic STAB at 10FE0 into 0328 (passes 4/12/20/28/36); actual same-pass consumer 14B90 once, actual fuel routine reads 1100C and 11054 once each at pass 31, cross-pass provenance from pass 28. 25 raw producer observations, 15 consumer reads, 5 complete fuel-processing calls in traced sessions. 200/200 paired full boundary states (memory SHA, registers, clock/step metrics, fault observations) identical; 10 accepted native runs, 400 total model loop passes. All independent archive checks pass.

The actual input byte at both compensation tables 3D4D/3D41 is 224; independently verified segment 204:17 to 227:0 returns +3. Both output tables 3D65/3D59 are identity in the observed domain. 046C/046B get saturated corrected code, and 024B is filtered with coefficient 32, starting at zero in all five independent cases.

| Raw digital code | 046C | 046B | 024B after first observed update |
|---:|---:|---:|---:|
|0|3|3|1|
|16|19|19|3|
|128|131|131|17|
|240|243|243|31|
|255|255|255|32|

Code 255 demonstrates upper saturation; raw code 0 yields 3 due to +3 correction. Only one default battery input, one first filter transition per case; negative signed compensation, downward filter transitions, lifecycle retention, physical sender curve/pin, calibration, diagnostic qualification and sibling runtime remain open. Preserve unresolved raw alias; strong digital fuel processing candidate, not hardware semantics or liters. No global historical coverage increment.

Exploratory run used 5 successive 32-pass stages; 160 traced + 160 untraced boundaries completed but host coverage gate failed (not all codes reached FuelLevelProcess). No accepted archive or coverage. First retry had a host variable-shadowing error at entry, fixed before final runs; no credit. Final runner summary's legacy free-text fixture description says '32-loop stages'; actual final evidence and code independently establish 40 passes at constant code per fresh session, so that string is stale; preserved original archive/runner bytes. See exploratory log and host retry failure example. No changes to model or stock inputs except raw key.

## Exact originals
| Archive | SHA-256 | Git blob |
|---|---|---|
|07_FUELSENDER15_CODE0_20261218_222930_209305.zip|038606b60397551c0614b40cd071714baa0f671e4a5c7a9e1eb24c2bd5fdb860|79404bee3d7448d2513bca780508e4d3aab54185|
|07_FUELSENDER15_CODE16_20261218_222836_019135.zip|82ca0a312d318248eab9d00082a0a93bcb2a3adfcaef8bc49b6cb7a5c163f685|033246e1b2fdb92390ae4cb9b7393b1ed11a14dd|
|07_FUELSENDER15_CODE128_20261218_222844_144730.zip|e785b4bf5663a5af21226e7ba78ef663ae685d58d4a338e3a0204b2f92c02042|933588ed9998db95aba70c4886f125b8c29b8888|
|07_FUELSENDER15_CODE240_20261218_222842_608889.zip|c7272dcdc8ef863c22ab5de1cd3548b340fe1a91ff9c80c0562be9f284b0482c|998c63d96855bee68313869e34d0643ed83ea374|
|07_FUELSENDER15_CODE255_20261218_222945_595489.zip|a18c89691762a59e68009da07272a89d2cde0837cbbcb0ae55d6513db90c7157|32c1571f0823ddb479a2c17d6554cfb156084793|

Runner SHA-256 319ae99d0df0fab5b8430b5a85bee9de5f10f4b9fb3ef8f8da1b4aba6a7e7534; Git blob 4c82bdcdd78bd1b7e9b8f58055a26683831bf0e7. Replay one case: `python run_07_fuelsender15.py --pinned-local <exact-source-and-ROM-root> <output-dir> --code 255` (choices 0,16,128,240,255). Independent audit: `python audit_fuelsender15.py <archive>`. Group03/00: accept digital witness, not alias or physical calibration. Group05 HEAD 02458402a57cf058c4e6c24fa4f1c527ec218b37 was inspected for branch status; no new IAC or ADC physical completion credit granted. Prior gates remain.

Next: test battery raw compensation with negative/zero/positive table outputs and repeated naturally reached filter updates; don't seed registers/counters. TCC high-speed gate/reverse borrow, TPS restart and IAC EDIVS remain separate.

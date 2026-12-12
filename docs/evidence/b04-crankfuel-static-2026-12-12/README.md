# B04 — CrankFuel structural characterization (2026-12-12)

Evidence ID B04-CRANKFUEL-STATIC-20261212. Group 04. Base 77214e9d8cb31ed74c493ef83109e92368b9953f; main c1c27611af370f5a1e6a0342215c2caac6e066d6. Actual static comparison of pinned GitHub assembly sources and AJ labels. This is not original-ROM native execution or semantic qualification.

## Boundaries

| ROM | Reset call site (prior Late Join exclusive stop) | Callee entry | RTS | Callee exclusive end | Static instructions |
|---|---|---|---|---|---:|
| AI 05269833AI | 0DA90 | 1211C | 123CE | 123D0 | 223 |
| AJ 05269834AJ | 0DA90 | 1211C | 123CE provisional | 123D0 | 223 expected, unverified |
| F 05293190AC | 0DA96 | 123C0 | 1267E | 12680 | 225 |
| G 05032017AA | 0DAC4 | 121E6 | 12498 | 1249A | 223 |

Bank0 explicitly shows the adjacent CalcDeadTime / CrankFuel JSRs for AI/F/G, at lines 16242/17283/16753 respectively (first JSR). The proposed caller return PCs are 0DA94, 0DA94, 0DA9A, 0DAC8, contingent on confirming the 4-byte direct JSR in original images. AJ labels establish CrankFuel and next routine entry; AJ assembly is absent from src at this ref. AJ instruction count, RTS and equivalence are not accepted as measured facts.

| Source | Git blob SHA-1 | Callee lines |
|---|---|---|
| src/05269833AI/bank1.asm | 06d72876c488f0d376cc1d8ad6eaeb06f13c86ab | 3192–3448 |
| src/05293190AC/bank1.asm | b003e072bf333feed1619c8fa11b446e1aab0979 | 3478–3737 |
| src/05032017AA/bank1.asm | 265b30db5755fc8c68ceeb4980597dae072f1896 | 3270–3526 |
| annotations/ports/05269834AJ/labels.json | d0d99637c347299715791583cfde83524fcfd324 | label map |

## Static comparison actually executed

Removed comments and blank lines, separated labels from instructions, canonicalized internal branch targets to instruction indices and normalized the one ROM-specific event table pointer. AI and G normalized instruction sequences identical (223/223). F has two additional conditional instructions involving crank segment-time validity; after suppressing local label addresses, all remaining instruction text aligns with AI. F branch targets and semantic equivalence must be qualified separately, not inferred from mnemonic alignment.

All three available assembly bodies contain one RTS and 13 direct lookup call sites (11 Lookup2D and 2 Lookup3D); these are static sites, not dynamic invocation counts. Lookup labels 0C08E and 0C214 confirmed in all three bank0 sources and AJ label map. Static direct RAM store/clear instruction forms match across AI/F/G.

CrankFuel is substantially larger than the previous CalcDeadTime slice. The nominal arithmetic includes coolant and ethanol table processing, event-index arithmetic, RPM/barometric/vacuum corrections, battery-temperature correction and pulse calculation. A separate Lookup3D contract and correct multiply/divide flag semantics are required before claiming a native oracle. Preserve all original inhibitions, startup conditions and calibration; no output actuation or changes to controller logic. The initial native test matrix should exercise original nominal paths, table endpoint behavior, arithmetic boundaries and F-specific segment validity independently, with unchanged ROM, RAM-only writes, stack balance, and guarded offline execution. Only after isolated qualification extend the original Late Join on the same CPU/RAM instance.

## Next gate

Published tools/b04_crankfuel_preflight.py in 94615f912a535b9e13f39365f8d4c9af29b63dba (blob 5c8333e2aaaffacb3b5c3cadf9b4bd3b96c1c4ac). It pins the decoder and four full original ROM hashes, checks the actual Reset call, linearly decodes each routine, checks its exact static instruction/lookup count, validates internal branch boundaries, and checks structural graph reachability. The AJ shape is deliberately an assertion to test, not prior evidence. This script has not been executed on the original images in this environment. A failing assertion must be retained and investigated, not silently relaxed. Run with Python 3 from the pinned repository checkout: python3 tools/b04_crankfuel_preflight.py PATH_TO_PRIVATE_ROM_DIRECTORY. No private ROM bytes are included in output.

Static characterization 3/3 available assembly variants PASS for the stated comparison, AJ metadata only. Original-ROM structural admission OPEN, native arithmetic and joined execution OPEN. B03/B04/S01 OPEN; physical DEFERRED. No modification to firmware, calibration, canonical core, CI, main or common registry.

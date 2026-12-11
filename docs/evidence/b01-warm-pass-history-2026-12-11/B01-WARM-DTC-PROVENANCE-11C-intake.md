# B01-WARM-DTC-PROVENANCE-11C — owner-run intake, 2026-12-11

**2/2 observational NATIVE PASS** on 04887051 and 05293014AC; two selected early histories, synthetic SRI seed 032F. Together with 11B, first-report provenance is NATIVE PASS on all four exact A/B ROMs in the selected histories (4/4 histories, eight target report events). Additive independent history count 0: local B01 148, B02 269, total 417. Full B01/B02 remain OPEN.

## Artifact verification

- B01_WARM_DTC_PROVENANCE_11C_NATIVE_20261211_170201_149918.zip SHA-256: b1960ff8b37f4d50b206330ba558062d4027fb538d7c327f8f1900ddab1fce19
- result.json SHA-256: 913f162403f5e25d4acf26b5176f7b93db5d75a0abd160c5b5388eb3071ed2a5
- full.log SHA-256: 145e320d2d9c3d2301fdb44b5430c23f73e578f2d16004ef49ff448e3c193697
- runner.py SHA-256: 28380582ab3317f02dd24088db97ac6d7a3276b520c866793344432d69b841ca; Git blob b9468cd224ad92c099202a5ef34b634c87e57266 at 95ac905ebe7780904f69c0e45284f606117e839a.
- base_runner.py SHA-256: cfe2eb88eae9bbd5efdefcf6504c74ea8b115e0c734077338c514daa8a56d743; Git blob d6bffd9430d3c6cbb4c5c68e8383b094477ec845.
- Intake independently verified ZIP CRC 4/4, all three declared member digests, both runner Git blob hashes against published tree, and equality of all four structured log events to JSON reports.
- Pinned source 804af3afbc053940aba680dd3c234df2c558ce55; 122 reported path/blob pairs reproduce previously independently verified canonical manifest SHA-256 b5efc25ecb7a5edd4ddcbc695c43578df5c1e3095236e20bf371476d33d40975 (sorted path + space + blob SHA, LF between rows, no trailing LF).
- Owner WSL2, Python 3.14.4. Both cases report EXACT_ARCHIVE_MATCH with 25/25 baseline fields each against the original 09B archive SHA-256 31633f4f56064b355b1223041f5e1685f0953b1d67c508850cf2a431b7465357. The original 09B ZIP and raw ROMs are not included in the 11C archive; these runtime checks are reported by the runner, not independently repeated during intake.

## Results

| ROM | First P1495 clock | First P0412 clock | Interval | Foreground model clocks |
|---|---:|---:|---:|---:|
| 04887051 | 3740324 | 3763588 | 23264 | 160642 |
| 05293014AC | 3754350 | 3777046 | 22696 | 152720 |

| ROM | P-code | Caller PC | Descriptor | Attr | Disposition | Entry-to-exit-branch model clocks |
|---|---|---|---|---|---|---:|
| 04887051 | P1495 | 1A2F4 | 3C2B | 83 | pending slot 1 allocated | 230 |
| 04887051 | P0412 | 13E26 | 3703 | 03 | attribute gate reject | 32 |
| 05293014AC | P1495 | 1EEDC | 3C56 | C3 | pending slot 1 allocated | 230 |
| 05293014AC | P0412 | 17048 | 372E | 03 | attribute gate reject | 32 |

P1495: pending ID 00->B7, count 0->1, threshold 27. P0412 leaves both pending slots and counters unchanged. Both target FaultMem/FaultSet bits clear; MilFaultCount, FreezeFrameFault and DiagStatusFlags zero at recorded boundaries. No confirmation path reached. Slot 1 persists in RAM to the second MainLoop entry; no physical persistence claim. Immediate selected feedback reads zero, consistent with the idealized model rather than a qualified physical fault.

11C CLOSED. First-report provenance on all four A/B ROMs CLOSED for selected early histories only. Parent DTC provenance PARTIAL: natural repeated admissions, confirmation threshold evolution and retained-state lifecycle remain OPEN. No forced calls or fault-state injection counted. No independent native rerun during intake. Firmware, calibration and emulator unchanged. Original 11C ZIP retained outside Git; this commit registers its checksums and observations only. Next: bounded observation of naturally occurring repeated P1495 requests without forcing counters or changing diagnostic gates; distinguish threshold reached from blocked by monitor conditions. Group 01 registration pending.

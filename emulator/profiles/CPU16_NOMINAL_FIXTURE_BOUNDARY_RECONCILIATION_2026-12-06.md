# CPU16 nominal fixture boundary reconciliation — 2026-12-06

Research ID: CPU16-NOMINAL-FIXTURE-BOUNDARY-20261206. Owner: ECU-Test-Bench/main. Scope: documentary projection of existing ordinary synthetic fixture duration records; no CPU execution or measured clocks.

Preflight MD 34d2f9612072f5aea83345e1047e735bd0dd7b80, JSON c30f4627e8149275c881fcaaaf927b041645c1e9 (428 researchDeltas), worklist 4704b1fc232ddc6cfcc673e22be8bb60f7382cb6, SBEC3 references 0dfa4f059134d65aee3c0fffa391fc802ab38c86, ReCore dinofuel-128k references 15e85b7bf5f0d32fb96fd866f5b064d11701bab7. Recent changes in four repositories inspected; no same-scope fixture-boundary result identified in inspected records.

## Pinned evidence

- [Ordinary trace owner report](https://github.com/DDex89/ECU-Test-Bench/blob/2626b3b67e6c100047f5c80ac9c7647de452eb74/profiles/CPU16_ORDINARY_NOMINAL_TRACE_2026-12-06.md), blob f7ca16a21af974315aef1472196bf25f9a63e28e; [runner](https://github.com/DDex89/ECU-Test-Bench/blob/2b13c6e3d4d187f941fbb56a274366269e1128d3/tools/cpu16_ordinary_nominal_trace_regression.py), blob 5d8e1ef6405a2ab12ea6877e76b621eedaa41485.
- [Immediate owner report](https://github.com/DDex89/ECU-Test-Bench/blob/bbe04eb62e0f0ed9e7c235a453bb49b9f7354e9b/RESEARCH_REGISTER.md), blob 6b71cfb79f54124c243af2c86693f92d76a5a1f6; [runner](https://github.com/DDex89/ECU-Test-Bench/blob/6ce779ab3bdf99be5f1205e3f6f1f96f3d5a20bd/tools/cpu16_ordinary_nominal_immediate_regression.py), blob 22d2600ba33d55c63e8a488ee08f7744e2dbb845.
- [Nominal projection](https://github.com/DDex89/ECU-Test-Bench/blob/5c74dcc5be6ee0791bfce4a6a679c3b0b9ce61f0/tools/verify_generic_nominal_duration_projection.mjs), blob 7304b92aff464614171dfeb0d0e427568b2d795a; [reference v1](https://github.com/DDex89/neon-sbec3-firmware/blob/6f97cc22f0b00ac8c9cd21c15f5dfc1bd760270f/docs/en/cpu16-timing-reference-v1.json), blob 5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14.

## New documentary computation

Connector JS evaluated the exact matching published projection function against reconstructed supplied durations, compared every prefix to a BigInt sum, verified source identities and owner aggregate reconciliation. 360/360 checks PASS. No standalone native replay or CPU execution performed in this pass.

| Fixture class | Independent histories | Reconstructed coordinates | Aggregate nominal CLT |
|---|---:|---:|---:|
| Continuous within one fixture | 4 | 24 | 56 |
| Fresh instance per isolated fixture | 64 | 64 | 192 |
| Total | 68 | 88 | 248 |

The earlier straight-line test uses a fresh instance per program/mode; the immediate test uses a fresh instance per case/mode. Every local history begins at nominal zero by reporting convention. No shared absolute coordinate across fixtures; observed coordinate null. 88 reconstructed points are derived from published fixture definitions, not recovered per-step measurements or newly executed traces. Aggregate 248 CLT is an accounting sum only. No new semantic coverage or CPU executions, nominal integration unchanged 41/793.

Next: reporting compatibility with existing S02 evidence conventions, preserving scope and separate origins; independent timing, peripheral and physical validation OPEN. No changes to emulator/core, firmware, calibration, XDF, CI or hardware.
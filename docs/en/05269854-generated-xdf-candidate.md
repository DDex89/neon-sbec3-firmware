# 05269854: generated XDF candidate (2026-12-22)

[Candidate](../research/05269854-generated-candidate.xdf) built entirely by `tools/xdf.py` from the
source and annotations of 05269854. Since `tools/caltables.py` knows the word-step lists
(`LookupWordStep`) and follows table addresses passed through descriptors, callers and calls that
keep X, it finds all tables of the exact-ROM geometry manifest
([discovery 24](05269854-calibration-discovery-24-geometry.json)); no raw `Unidentified_<address>`
entries remain. The published [xdf/05269854.xdf](../../xdf/05269854.xdf) (37 entries) is unchanged;
this candidate is not approved for flashing.

| Check | Result |
|---|---|
| All 37 published entries | present at the same address with the same title |
| `tools/research_xdf_full_geometry_05269854.py` | 347 of 347 manifest tables match; fails only on three extra tables: KnockRpmSteps, CondList2FF1, FaultTable (below) |
| `tools/research_xdf_envelope_05269854.py` | no errors |
| `tools/xdfcheck.py build/05269854.bin` | 428 elements, 0 errors, 0 warnings |

Resolved on 2026-12-22: the $119A overlap (EventCorrections reads it with `LookupWordStep`: a count
byte $01 and one entry, 4 bytes; now EventCorrStepsIdleFlare, together with EventCorrStepsMisfire,
-AcLoad, -Base and -Aux at $266D/$1148/$1166/$1176), and the generator gap (5 word-step lists and
the 19 tables reached indirectly; the 19 still carry generic Tab2D_ names and unknown units).

Open before it can replace the published XDF:

1. **Tables outside the manifest.** `KnockRpmSteps` ($1C75), `CondList2FF1` ($2FF2) and `FaultTable`
   ($3505) are not in the 2D-table manifest, so the strict geometry check counts them as extra; extend
   the manifest or the check, or keep them out of the research comparison.
2. **Names and units** for the 19 indirectly found tables (O2ResetStart descriptors $1224/$122C/
   $1286/$128E, speed control $2210-$2266, the structures at $8714/$878C with $1204-$121C, $1F2C/$1F36,
   the battery temperature EEPROM fallback $403E).
3. **TunerPro.** Open the candidate in TunerPro and compare a few edited cells with `tools/fixsum.py`.

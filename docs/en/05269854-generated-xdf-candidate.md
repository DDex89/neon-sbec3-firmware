# 05269854: generated XDF candidate (2026-12-22)

[Candidate](../research/05269854-generated-candidate.xdf) built entirely by `tools/xdf.py` from the
source and annotations of 05269854. Since `tools/caltables.py` knows the word-step lists
(`LookupWordStep`) and follows table addresses passed through descriptors, callers and calls that
keep X, it finds all tables of the exact-ROM geometry manifest
([discovery 24](05269854-calibration-discovery-24-geometry.json)); no raw `Unidentified_<address>`
entries remain. The published [xdf/05269854.xdf](../../xdf/05269854.xdf) (37 entries) is unchanged;
this candidate is not approved for flashing.

On 2026-12-23, 159 constants and 103 RAM names of 04887050 were carried to 05269854: each one sits at
the same address in both images, and aligned identical routines read it there.

| Check | Result |
|---|---|
| All 37 published entries | present at the same address with the same title |
| `tools/research_xdf_full_geometry_05269854.py` | passes: 347 of 347 manifest tables match; CondList2FF1, KnockRpmSteps, FaultTable and the 17 non-empty condition lists of the monitor table are the declared extras; geometry (against the layout manifest) and ROM evidence checked |
| `tools/research_xdf_envelope_05269854.py` | no errors |
| `tools/xdfcheck.py build/05269854.bin` | 765 elements, 0 errors, 0 warnings |

Resolved on 2026-12-22: the $119A overlap (EventCorrections reads it with `LookupWordStep`: a count
byte $01 and one entry, 4 bytes; now EventCorrStepsIdleFlare, together with EventCorrStepsMisfire,
-AcLoad, -Base and -Aux at $266D/$1148/$1166/$1176), and the generator gap (5 word-step lists and
the 19 tables reached indirectly; the 19 still carry generic Tab2D_ names and unknown units).

Open before it can replace the published XDF:

1. **Tables outside the manifest**: done 2026-12-22. The full-geometry check now declares the two
   structures that are not 2D tables, next to CondList2FF1. They are optional, so the CAL81 snapshot
   still passes, but when present each must have exactly its geometry:
   - `KnockRpmSteps`: 5 words at $1C75. KnockThresholdCalc and KnockCylinderRetard walk the list up to
     `CPX #$1C7D`, an instruction found twice in the ROM; the words are ascending.
   - `FaultTable`: 208 rows of 10 bytes at $3505. The first byte of each row is its index, 0 to 207.
   `tools/test_research_xdf_full_geometry_05269854.py` covers both structures with 10 rejection cases
   on the candidate: duplicate, wrong address, row count, display count and broken ROM evidence.
2. **Names and units**: done 2026-12-22. All 40 tables that still had generic `Tab2D_` names are now named, together with the same tables on 04887050 and 05293013AC, read from each image's code. This covers the 21 indirect tables and the 19 that are read directly:
   - O2 offsets O2OffsetLean1/Rich1/Lean2/Rich2 from descriptors $8714/$878C. The O2 offset timer that drives them starts at 0 here, so they have no effect in this calibration.
   - Reset start values O2StartTimerCoolant, O2OffsetTimerCoolant, O2DownDelayCoolant and O2SlowDelayCoolant.
   - A/C clutch kick IacAcOnSteps/-Drive and IacAcOffSteps/-Drive, with their scale and hold bytes. IacAcOnSteps/-Drive are also used by IacRollingControl.
   - Speed control error terms and apply/vent pulse curves.
   - BatteryTempDefaultCurve, then EGR, knock learning, speed damping, dashpot, coast, P0125 time, throttle substitute, fuel system limits and misfire.
   Units stay raw where the scaling is not established. The four named descriptor bytes are new constants (432 elements then; 449 since the monitor condition lists were added).
3. **TunerPro.** Open the candidate in TunerPro and compare a few edited cells with `tools/fixsum.py`.

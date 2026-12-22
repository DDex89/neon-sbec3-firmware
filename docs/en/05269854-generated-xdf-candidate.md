# 05269854: generated XDF candidate (2026-12-22, regenerated the same day)

[Candidate](../research/05269854-generated-candidate.xdf) built with `tools/xdf.py` from the source
and annotations of 05269854, plus the 24 tables of the exact-ROM geometry manifest
([discovery 24](05269854-calibration-discovery-24-geometry.json)) that the generator does not find,
added as raw `Unidentified_<address>` tables with the manifest geometry. The published
[xdf/05269854.xdf](../../xdf/05269854.xdf) (37 entries) is unchanged; this candidate is not approved
for flashing.

| Check | Result |
|---|---|
| All 37 published entries | present at the same address with the same title and description |
| `tools/research_xdf_full_geometry_05269854.py` | 347 of 347 manifest tables match; fails only on four extra tables: EventCorrSequenceA, KnockRpmSteps, CondList2FF1, FaultTable (below) |
| `tools/research_xdf_envelope_05269854.py` | no errors |
| `tools/xdfcheck.py build/05269854.bin` | 429 elements; 24 errors, all "no calibration item of this name" for the 24 manifest tables that `tools/caltables.py` does not discover |

Open before it can replace the published XDF:

1. **$119A.** EventCorrections reads it with `LDX #$119A` / `JSR LookupWordStep`. LookupWordStep takes a
   count byte, then that many 3-byte entries (key byte, word result). $119A holds count $01 and one
   entry ($24, $0001), so the table is 4 bytes and the manifest's word-step geometry is right; the
   10-byte `EventCorrSequenceA` grid of the 05269854 annotations is wrong. $1148, $1166, $1176 and
   $266D are read the same way. Fix with item 3 (word-step support), then drop the 10-byte grid.
2. **Tables outside the manifest.** `KnockRpmSteps` ($1C75), `CondList2FF1` ($2FF2) and `FaultTable` ($3505) are not in the
   2D-table manifest, so the strict geometry check counts them as extra; extend the manifest or the
   check, or keep them out of the research comparison.
3. **Generator gap.** Since the pointer-table fix `tools/caltables.py` finds the four O2 spark trim tables
   ($1A50-$1A7A), which now carry their names in the candidate. Teach it the word-step form (5 tables)
   and the short 2D form (19 tables) of the remaining 24 manifest
   tables, so `xdfcheck` knows them (the groups' review describes the 14-instruction backward walk).
4. **TunerPro.** Open the candidate in TunerPro and compare a few edited cells with `tools/fixsum.py`.

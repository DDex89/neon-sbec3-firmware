# B04 Lookup3D — unsigned CrankFuel table contract and native admission

Base b2196fcc7ee1dacb16f5fc0ac5fabe24662091bd. Group 04. CrankFuel structural admission already closed; no repeat. Compared pinned assembly for Lookup3D, Lookup3DNorm, shared tail and Interpolate8 in AI/F/G: 161 instructions and 17 labels, identical normalized text after comments/whitespace removed (AI bank0 lines 14009–14198, F 14844–15035, G 14525–14714). This is source-text identity, not original byte identity. AJ has no checked-in assembly; original bytes to be hashed by runner.

Existing tools/simtest.py uses a floating bilinear reference with tolerance 1 on other maps; reused axis conventions, not credited as a new run. New independent integer reference uses explicit column axis, row position A normalized over 0–255, B raw column; column fraction floor(256*(B-axis_lo)/(axis_hi-axis_lo)), row index/fraction divmod(A*(rows-1),256), clamping at column endpoints. Each of the three successive interpolations rounds magnitude to nearest with half ties away from zero, consistent with unsigned Interpolate8 MUL/ADCA. Exact byte expected, no tolerance. A=B=result and LookupResult RAM at Z+C5D expected. Stack and E/Y/K/Z preserved; X clobber not asserted. Only nonzero unsigned tables with repeated rows addressed here. Signed, zero-dimension, general varying-row and Lookup3DNorm entry not qualified.

| ROM | CrankBasePulse pointer | CrankEthanolCoolant pointer | Source evidence |
|---|---|---|---|
| AI | 0A05 | 0AC0 | assembly + annotations |
| AJ | 0A05 | 0AC0 | annotations; table bytes provisional |
| F | 0A91 | 0B4C | assembly + annotations |
| G | 0A8F | 0B4A | assembly + annotations |

Available assembly has 9x9 base and 5x5 ethanol tables, sign byte zero, rows identical within each table. AI/F same contents; G differs. Runner requires exact expected original table bytes for every ROM, especially AJ. No assumption of equal calibration solely from routine identity. New scripts tools/b04_lookup3d_native.py and tools/b04_lookup3d_local.py. Native matrix planned: 4 ROMs x 2 tables x 8 row positions x 256 column inputs = 16384 cases. Four RAM fill values distributed deterministically, not a Cartesian seed grid. Full non-stack RAM, output registers, stack, preserved registers, IPL, unchanged ROM and read/write/PC guards. Original images never distributed. Per-case records in full log; ZIP includes scripts/core and manifest; failure retained. No physical output, no modifications to firmware or core.

Static characterization complete for available source; oracle specified, native execution NOT RUN in receiving environment. The script's self-test will run before native execution. Any failure must be investigated without relaxing exact-byte oracle or original image pins without evidence. B03/B04/S01 OPEN; physical DEFERRED. No main/common registry changes; group 01 owns registration.

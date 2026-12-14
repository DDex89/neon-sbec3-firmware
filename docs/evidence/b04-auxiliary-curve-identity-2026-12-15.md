# B04 D/E/F/G — auxiliary sensor curve identity

Evidence ID B04-AUXILIARY-CURVE-IDENTITY-20261215. Group 04. Baseline 7908f3d964aa5e62ce4dc1f12a454183097a5e3f. Local owner-provided AH/AI/AJ/F/G original FLASH files, 262144 bytes each; all five SHA-256 identities reverified against roms/README.md. No firmware distributed. Data-only analysis using Python integer and Fraction arithmetic.

Three auxiliary curves checked against existing catalogue metadata for AH/AI/F/G, with AJ checked at the AI layout and corroborated by exact table identity. Each of the 15 table headers, lengths and increasing input axes passed. All 12 AH-to-peer raw-table comparisons passed; three unique tables. Independent rational and integer interpolation models agree for all 768 input coordinates; all 19 nodes and 765 adjacent monotonic comparisons passed. Directional truncation and endpoint clamping are mathematical assumptions only, not native CPU behavior.

| Curve | Nodes | Abstract output range | Distinct codes | Raw table SHA-256 |
|---|---:|---|---:|---|
| Thermistor3Curve | 10 | 71..213 | 140 | 4c195845d82a13e78d8e237a4dfa20aa0d032e5ddea6e06d72fbe71c9edfcd3a |
| Thermistor3CurveAlt | 7 | 88..228 | 130 | 382a1b18b755868fbc2744174a2923abd6e23866f86a012f0121822dee9d5a45 |
| AcSensorCurve | 2 | 0..255 | 232 | 1ec3ba8c19c5e27d59df5d51f868b0bb9eeecb776947491c70293468da3dad4c |

The two temperature curves and the auxiliary pressure curve have identical raw data across the five supplied revisions. This does not establish caller equivalence, sensor units, ADC selection, physical sensor accuracy or the battery-temperature model's dynamics. No execution or new native credit. Historical AH auxiliary-temperature 524-case evidence remains separate and not newly verified.

## Archive placement

All five original images are available locally and match the already-published inventory. Repository metadata reports public visibility, and the existing NOTICE and roms/README.md expressly exclude ROM distribution. Keep the original binaries in a separately authorized private archive; no binaries or change to the public distribution policy in this commit. Direct container Git access failed DNS resolution. No changes outside this group evidence report; full Reset-to-First-Main and matched EEPROM remain OPEN, physical DEFERRED.

# Group 03 — ROM-PROFILE-14: natural QSPI / P1487 lifetime

2026-12-20 local. Source HEAD `da1767ddd6690b3823257e72de47f3850be827c1`.

40-cycle 150-to-1500 rpm candidate ramp on all five exact stock ROMs, stock instructions and fault frames, no host RAM/ROM edits, forced counters or direct fault routine calls. Research-only QSPI and CKP/CMP model; no hardware or physical phase qualification.

## Natural observations

| ROM | Attribute | QSPI gate visits | P1487 entries | Blocked (two slots occupied) | Pending increments | Target aging decrements | Peak / final pending | Latched |
|---|---|---:|---:|---:|---:|---:|---:|---|
| 04887050 | C3 | 35 | 35 | 11 | 24 | 1 | 23 / 23 | no |
| 04887051 | 03 | 35 | 35 | 0 | 0 | 0 | 0 / 0 | no |
| 05293013AC | 03 | 35 | 35 | 0 | 0 | 0 | 0 / 0 | no |
| 05293014AC | C3 | 35 | 35 | 11 | 24 | 1 | 23 / 23 | no |
| 05269854 | 03 | 35 | 0 | 0 | 0 | 0 | 0 / 0 | no |

Original run: 279 MainLoop passes per ROM, 1395 total across 5 sessions. 1706 natural ReportFault entries overall, 140 target entries, 175 QSPI variant visits. All natural frames returned. Rows 03 return without target mutation; 05269854 skips the target before ReportFault because option `$031D` bit 0 is set. For enabled rows the first 11 attempts meet a full two-slot queue (rows 183 and 44 for attempts 1–7, then rows 18 and 44 for attempts 8–11, corrected on 2026-12-21 from the original snapshots); subsequent 24 increments minus one observed decrement give 23. Actual stock FaultPendingAge decrement from 7 to 6 at A $1BA22 / B $1E33E. Threshold 27 was not reached: no successful target carry, target active/latched transition or target freeze-frame call. General MIL state can reflect other DTCs and is not target proof.

## Independent revalidation and preservation

Original result **55/60**, with only one failing prefix event-digest assertion per ROM. Exact extended timeline contains one extra scheduled cam edge at candidate 3650 degrees before the next MainLoop boundary, unlike the shorter stage-13 stimulus. Separate replay runs first 45 natural passes of the long schedule on each of 5 ROMs (225 native passes). It reproduces the complete recorded long prefix exactly, independently reproduces the short event digest, then compares every remaining event field after removing only that one future edge (floating point angle tolerance 1e-9 degrees). Exact prefix memory, registers, clocks, steps, IRQ and OC hashes agree. Replays all watched state byte writes and every ReportFault entry/return snapshot; confirms pending-slot blocking, increments and age decays from actual observations. **60/60 corrected checks, 56/56 additional observation checks.** Original results and original runner are unchanged. Earlier exploratory failure (zero completed sessions) excluded: caller YK can be 1; stock routine clears it before the row gate. Revalidator distinguishes the actual caller and gate state.

Total 10 new model-execution sessions (5 long + 5 prefix replay), 1620 MainLoop passes, of which 225 intentionally repeated. Historical native coverage 417 unchanged; additive qualification 0, qualified runtime profiles 0. ZIP CRC, internal SHA-256 manifest, original input summary and runner pins checked. See [receipt](ROM-PROFILE-14-qspi-fault-lifetime-2026-12-20.json) and exact retained originals in [originals/](originals/).

## Handoff

Continue with 46–48 cycle native runs on 04887050 and 05293014AC; observe actual queue competition, threshold crossing and target latch/carry/MIL/freeze changes, not an assumed increment per attempt. Keep disabled/variant controls. Then independently characterize remaining changed DTC monitor prerequisites. Do not infer physical QSPI failure or vehicle behavior from candidate model alone. No group boundary changes.

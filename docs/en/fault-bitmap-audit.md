# Fault bitmap and DTC audit

Russian version: [../ru/fault-bitmap-audit.md](../ru/fault-bitmap-audit.md).

## Confirmed from ReportFault and image-local FaultTable metadata

| Image | FaultTable | FaultMem base (Z offset) | FaultSet base (Z offset) | ReportFault |
|---|---:|---:|---:|---:|
| 04887050 | $3505 | $0077 | $0133 | $1BD48 |
| 05293013AC | $3530 | $0078 | $0163 | $1E68C |
| 05007038 | $385F | $014D | $021C | $19EE4 |
| 05293190AC | $4052 | $0122 | $0500 | $245CC |

The fault descriptor is ten bytes: row index, trigger count, blink code, attributes, one-bit mask, bitmap byte offset, two P-code bytes, two remaining bytes. ReportFault adds byte +5 to each bitmap base and ORs byte +4 into it. Attribute bit 7 gates reporting; bit 6 increments MilFaultCount when the stored bit is newly set, and bit 5 requests the charge lamp. Bit 3 suppresses the freeze-frame path checked in this routine. The actual writer is not evidence that every row is reachable.

The two 128 KB tables above contain 208 sequential rows each; all 208 have unique bitmap positions and one-bit masks. 21 rows differ in at least one byte; six change P-code:

| Row | Bitmap offset/mask | 04887050 | 05293013AC |
|---|---|---|---|
| C0 | 19/01 | P0751 | P0133 |
| C1 | 19/02 | P0705 | P0153 |
| C2 | 19/04 | P0753 | P0139 |
| C3 | 19/08 | P0758 | P1484 |
| C8 | 18/01 | P0117 | no P-code |
| C9 | 18/02 | P0118 | no P-code |

The same bit position can therefore have different meanings in different images. P0000 is not a real code in these descriptors.

## Generator correction

Read the fault table address from the selected image's special-table annotations, bound the table by complete numbered rows, and use that same mapping in bitmap comments, fault maps, word tables and monitor descriptors. Invalid, unaligned, out-of-range and ambiguous mappings are not assigned invented P-codes. Without image-specific annotations the decoder does not fall back to the reference address.

Run the synthetic regression tests with `python3 tools/test_fault_helpers.py`. Four tests were run on the isolated helper implementation. Full source regeneration and byte-for-byte assembly verification remain outstanding; CI was not requested because of its quota limits. No firmware instructions have been edited by this change.

## Pending-report logic is not yet the two-trip MIL policy

ReportFault in the inspected families uses two pending index/count slots. It looks for a matching index or a free slot, increments its counter and compares it with descriptor byte +1 before setting the bitmaps. The 128 KB A/B and 05007038 routines bypass this on count == 1, whereas 05293190AC bypasses it for count <= 1. In 05293190AC, FaultPendingAge decrements the nonempty pending counters and clears a pending index when its count reaches zero. These counters cannot be named two-drive-cycle counters without checking the scheduling and OBD monitor state machine.

Still to audit: full two-trip MIL/readiness flow, ReportPass and OBD fault process; remaining family bitmap bases and row contents; MonEnableFlags2 producers/consumers; reference-specific constants.py fault-code inventory. Do not apply row meanings from one image to another.

## Documentation audit checklist (TODO 118-120)

Cross-project pass on faults and OBD, started 2026-12-19 (ReCore dinofuel-128k, neon-sbec3-firmware
2aba2a7, turbonator-wiki 9b60711). Scripts were run locally and not committed.

| Check | Scope | Result | Status |
|---|---|---|---|
| `Fault*` / `Obd*` / `Mil*` name followed by a $ address in prose | Markdown of all three repositories, DokuWiki pages, reference and port annotations | 75 pairs flagged; all are call or read sites inside generated catalogue rows, RAM ranges written from their first byte (for example Z+$009D-$009F), values, or shorthand in a dated log. No wrong address. | done |
| Per-image rows (FaultTable, FaultSet base, ReportFault) in this document and fault-report-pass-state.md | 04887050, 05293013AC, 05007038, 05269833AH/AI, 05032017AA, 05293190AC annotations | FaultTable, FaultSet00 and ReportFault match every row | done |
| FaultMem base column | same | Only the reference named its FaultMem bytes (FaultMem00-1B at Z+$0122). On 04887050/04887051 and 05293013AC/05293014AC every byte of the 26-byte bitmap is now named FaultMem00-19 by offset (neon-sbec3-firmware 2ed4756; 05293013AC already had FaultMem05/07 at the same offsets). On 05007038/05293148AA (224 FaultTable rows, 28 bytes) the bytes besides FaultMem03/04/05/07 are now FaultMem00-1B by offset, and the nine unnamed FaultSet bytes FaultSet08, 0C, 0E, 10, 11, 14, 15, 18, 1B (neon-sbec3-firmware e1da914; BusModuleFlags and SensorFaultFlags2 at base+$0D/$12 kept). | done |
| FaultSet names on families A/B | 04887050, 05293013AC (26 bitmap bytes, offsets 0-$19 used by the 208 FaultTable rows) | 16 bytes carry names by the reference byte they match in code, not by offset: base+5 is `FaultSet12`, base+$0D `BusModuleFlags`, base+$12 `SensorFaultFlags2`. Owner decision 2026-12-20: keep these for now (TODO entry for a possible correction); the eight unnamed bytes were named by offset (FaultSet08, 0C, 0E, 11, 14, 15, 16, 18). Sources rebuild byte-identical. Owner decision later on 2026-12-20: rename by offset; done in neon-sbec3-firmware 0615e2a and mirrored here: `FaultSet12` -> `FaultSet05`, `BusModuleFlags` -> `FaultSet0D`, `SensorFaultFlags2` -> `FaultSet12` on 04887050/04887051 and 05293013AC/05293014AC; on 05007038/05293148AA the last two. All 26 (A/B) and 28 (C) bitmap bytes now carry FaultSetNN/FaultMemNN by offset. | done |
| Fault/OBD names in prose missing from the annotations | all three repositories | none for SBEC3 (only wildcards such as FaultMem*, FaultSet*, ObdRec*; the remaining hits are FCC wiki pages, another controller) | done |
| Fault flag bit texts | flag bytes with bit texts in the A/B annotations; diagnostic-condition-flags.md | The A/B annotations have no bit texts for fault or OBD flag bytes. diagnostic-condition-flags.md checked 2026-12-20: MisfireFlags2, MonStatusO2Heater and DiagStatusFlags offsets match the annotations of all six images; each list address is the count byte of the list (the reference XDF exports MisfireEnableCheckConds from $3C32; on the other images gen_source.py names lists CondList<address> by design, e.g. CondList2FF1 on 04887050, and skips empty lists). On 04887050/05293013AC DiagStatusFlags bits 0/1 have only direct BRSET tests (the writes come through the ObdMonitorMain descriptors, as stated) and MonStatusO2Heater has no direct access (empty heater lists, as stated). A full per-bit producer/consumer check of the other fault flag bytes is not done. | partly done |
| Per-bit DTC comments on bitmap bytes in the sources (2026-12-20) | every BSET/BCLR/BRSET/BRCLR and LDAA/LDAB+AND/BIT on a FaultSet/FaultMem byte in src of 04887050 (329 sites), 05293013AC (331), 05007038 (285), 05293190AC, 05269833AH/AI, 05032017AA; P-codes decoded independently from each image's FaultTable (10-byte rows, offset/mask) | 256 KiB images and 05293190AC: no mismatch. 128 KiB images: `tools/fault_helpers.py` `fault_bits` names bitmap bytes `FaultSetNN` by offset, so the byte named `FaultSet12` (offset 5 on A/B) gets the rows of offset $12 in every comment and in the equates: 26 wrong sites on 04887050, 27 on 05293013AC (for example MapSensorMonitor tests P0107/P0108, the comments say P0137/P1391; IdleMonitorEnable and SurgeSparkControl test P0500, the comments say P0131). The bytes named `BusModuleFlags` (offset $0D) and `SensorFaultFlags2` (offset $12; A/B/C) get no DTC at all and show the reference bit texts of two unrelated reference bytes: 18 sites on 04887050, 19 on 05293013AC, 29 on 05007038. Wrong examples: SensorFaultFlags2 bit 0 is P0703 (read in BrakeSwitchMonitor), bits 1/2 are P1493/P1492 (BatteryTempInputs), BusModuleFlags bit 6 is P0133 (O2HeaterMonitor). Fix tried in a scratch copy only: name each byte by the image's RAM annotation at FaultSet00/FaultMem00 + offset; then 0 mismatches and 0 conflicting texts on all three images, 76/78/54 comment lines change (04887050/05293013AC/05007038), 0 on the 256 KiB images, test_fault_helpers passes, instructions unchanged. Direct writers outside ReportFault listed: Reset (A: P1296 bit, B: P0106 bit), SpeedCtlSwitchRead, CcdReceive, FuelSenderMonitor, ChargeHighMonitor, TransMilRequest, FaultPendingAge/CheckPowerDown (pending slots). Per-routine DTC sets are plausible after the fix. 05269854 has no FaultTable annotation (not checked). Owner decision 2026-12-20: fixed in neon-sbec3-firmware 0615e2a and mirrored here. `fault_bits` takes the RAM names and finds each byte by address (new unit test); with the renames above the names also equal the offsets. Family texts replace the reference ones that named the old bytes: O2ActiveFlags bits 3-0 (cleared on P0131 FaultSet12.3, P0151 FaultSet17.5, P0137 FaultSet12.4, P0157 FaultSet17.6; same code on A/B/C) and ControlFlagsC39 bit 4 (producers per family; the reference meaning is not confirmed). FanIdleBusTempMax now names FaultSet0D bit 0 (P1698). Recheck: 0 mismatches and 0 conflicting texts on 04887050, 05293013AC, 05007038 and 05293148AA; 9 images byte-identical in neon, 8 here. | done |

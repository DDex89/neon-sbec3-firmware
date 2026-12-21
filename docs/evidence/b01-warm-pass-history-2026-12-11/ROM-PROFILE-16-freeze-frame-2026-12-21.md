# Group 03 — Freeze-frame ownership and the Mode 02 response word

Source commit `77333e6c171730d8830ee4ddff116d49349963b4`. Group 03 B01/B02. Five original ROMs. The stock scheduler ran from boot over 54 cycles of the candidate 150 to 1500 rpm ramp. The first 332 MainLoop boundaries and shared diagnostic writes reproduce the corresponding stage 15 observations. Each run adds 40 further passes. Historical coverage stays at 417 with zero additional qualification and zero qualified runtime profiles.

## Natural execution

| ROM | Capture arguments in pass order | Stored owner | Last request | Isolated Mode 02 word |
|---|---|---|---|---|
| 04887050 | 88 P0443, 306 P1487 | P0443 | P1487 | 0443 |
| 04887051 | 88 P0443, 307 P1490 | P0443 | P1490 | 0443 |
| 05293013AC | 53 P1495, 88 P0443, 307 P1490 | P1495 | P1490 | 1495 |
| 05293014AC | 53 P1495, 88 P0443, 306 P1487 | P1495 | P1487 | 1495 |
| 05269854 | none | empty | none | 0000 |

The first capture in each populated run wrote all 14 bytes. Later requests carried priority 3, equal to the existing priority. Each took LBLS and wrote zero frame bytes. FreezeFrameFault tracks the request. FreezeFrame00 and FreezeFrame01 hold the stored priority and owner index. On 05293014AC, the intermediate request for row 18 did not displace row 183. At the final boundary on both P1487 profiles, row 139 remained the request, with 66 further complete MainLoop passes after pass 306.

The 14-byte blocks start at RAM offsets $CF and $D7. The two layouts differ internally. Request offsets are $BA and $C2. The count remained zero at pass boundaries. Diagnostic bit 2 stayed set from the first request onward in the four populated traces. The observed ObdFaultProcess, FreezeFrameSelect and FreezeFrameClear entry points did not run in this window. The traces preserve each watched write, snapshots at pass boundaries and capture events, and read counts grouped by PC, offset and value.

## Controlled execution

Five separately booted sessions tested 72 combinations per ROM. Each case begins with the stock clear routine. The fixture populates an initial frame through stock Capture when needed, using X=$F000 or $F006 as in the corresponding ReportFault path. No host RAM seeding. The exploratory run with X=$F000 for both families is excluded.

- Per ROM, 56 cases made no frame writes. Priorities 5 through 7 and values at or below the stored priority were rejected.
- Ten higher-priority requests for a different row replaced all 14 bytes. Six requests raising the priority of the same row wrote only the priority byte.
- After clearing, controlled ReportFault sequences for rows 18 and 139 preceded ObdResetInit and MonitorFlagsClear. ObdResetInit cleared bit 2 where set and left the sampled frame and request intact. MonitorFlagsClear zeroed all 14 bytes and the request and count. This test invokes routines directly. Power cycling, retention across ignition cycles and physical storage remain unverified.

A further five isolated sessions used ReportFault to build competing requests and entered the DTC response block at $1DF24 or $17E68 with EK=0. Execution stopped immediately after the STD to $F8263 or $F827D. In populated cases the code read FreezeFrame01 and the stored owner's FaultTable bytes at offsets 6 and 7. No request-byte read occurred in the isolated response block. The empty profile returned zero. The probe covers the observed table path and empty case only. Alternate transmission paths, complete request dispatch, physical SCI/OBD transport and hardware timing remain open.

## Reproduction

From the repository root, pass a directory containing exact catalogued images. Use a new output directory. Each script also accepts repeated --rom-dir arguments.

```sh
python tools/qualification/run_group03_freeze_frame.py --rom-dir ROM_DIR --out OUT
python tools/qualification/test_group03_freeze_priority.py --rom-dir ROM_DIR --out OUT/G03_FREEZE_PRIORITY.zip
python tools/qualification/test_group03_freeze_response.py --rom-dir ROM_DIR --out OUT/G03_FREEZE_RESPONSE.json
python tools/qualification/verify_group03_freeze_frame.py --rom-dir ROM_DIR --traces OUT --out receipt.json
```

For offline verification use the [originals](originals/) directory as OUT for the last command only. The [receipt](ROM-PROFILE-16-freeze-frame-2026-12-21.json) records individual checks, SHA-256 hashes, ownership transitions, reset and clear evidence.

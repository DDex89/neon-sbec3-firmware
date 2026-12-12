# B01-DTC-FREEZE-FRAME-14A — static payload provenance

**STATIC PASS** for the primary A/B source layouts and P1495 capture admission path; **NATIVE OPEN** for actual payload capture, overwrite/retention and OBD presentation. No new full-history or directed test count. Local B01 148, B02 269, total 417; 13A directed 6548 executions / 6468 unique ROM-input tuples remain separate.

## Source identity and evidence

Stock pin 804af3afbc053940aba680dd3c234df2c558ce55. Inspected exact src/04887050 and src/05293013AC bank1.asm, bank0.asm and 00_equates.asm and the pinned CPU16 implementation of TPD/TBXK/TBYK. Prior group HEAD 65cb399b75529e289650ad229272fdd4892e66a3; no newer freeze-frame result in its tree. Sibling layout is a family hypothesis to verify on exact sibling images, not an independent static disassembly claim.

Reopened actual 12B and 12C result ZIPs, CRC and all four declared member hashes match for each:
- 12B SHA-256 17ebd010349b1b08ba4168e50bed3a7c02861f2d1328dd9b1434bbf1aac868c1
- 12C SHA-256 1827f0d719b50e2457816d58d6c0dac0008ce34e08c56b733bf9607d38265952

All four P1495 confirmation records found. A attr 83, handler 438 model clocks to exit branch, FreezeFrameFault remains zero. B attr C3, handler 1364 model clocks to exit branch, FreezeFrameFault 0->B7, count 0, DiagStatusFlags 84 then 80 at warm entry. Neither result samples FreezeFrame00..0D. The rekey routine tracing window begins after confirmation, so absence of a Capture entry in that window does not establish absence of the earlier call. Do not promote the recorded identifier to a qualified payload.

Also directly inspected the private exact 05293013AC image already supplied in 03_B01_10A_PRIVATE_INPUT(2).zip (CRC OK, image 131072 bytes, SHA-256 e2cd98527a32d0618d0c3f0bc0b637440d3a10e3447f93a51ae2fff49e539f23). Descriptor B7 attr C3 verified at 3C56. ReportFault sets X=F006; capture uses TPD/TBXK/TBYK to select bank 1, reads pointer at 1F016 = F132. Thus the special F132 branch is statically selected by that descriptor pointer **if execution reaches payload capture**. No private ROM or archive uploaded to Git.

## RAM layout and producers

Offsets below are hexadecimal relative to F8000. Both payloads have 14 contiguous bytes, but physical order of last fields differs. Do not assume suffix is physical byte index. Separate metadata bytes: A count B9, fault BA; B count C1, fault C2.

| Logical field / role | A offset | B offset | Producer |
|---|---|---|---|
| FreezeFrame00 | CF | D7 | input A (capture priority) |
| FreezeFrame01 | D0 | D8 | input B (captured row ID) |
| FreezeFrame02 | D1 | D9 | FuelSystemStatusPid |
| FreezeFrame03 | D2 | DA | FuelSystem529 |
| FreezeFrame04 | D3 | DB | LoadValue |
| FreezeFrame05 | D4 | DC | Lookup2D(CoolantRaw, selected thermistor table) |
| FreezeFrame06 | D5 | DD | ShortTermTrim1 |
| FreezeFrame07 | D6 | DE | O2AdaptValue1 |
| FreezeFrame08 | D7 | DF | ShortTermTrim2 |
| FreezeFrame09 | D8 | E0 | O2AdaptValue2 |
| MAP-derived raw byte | D9 (0B) | E1 (0A) | A: RawScaleF4(RAM 0269); B special path: RawScaleF4(MapRaw) |
| ManifoldVacuum | DA | E2 | ManifoldVacuum |
| RPM-derived byte | DB (0A) | E3 (0C) | EngineRpm first byte in A and B special path |
| FreezeFrame0D | DC | E4 | VehicleSpeed |

A RAM 0269 is populated from RJURR0_L in the analog acquisition code (near 10F36); preserve literal offset rather than inventing a symbol or physical unit. B general path (Y != F132) uses RAM offsets loaded through descriptor at Y+2 and Y+4 for fields 0C and 0A respectively; these are not automatically equivalent to instantaneous EngineRpm and MapRaw. Capture uses RawScaleF4(x) = min(255, floor((244*x + 0x15DC)/256)), derived from MUL, ADDD, carry saturation. ThermistorCold is selected when IoCtl12 bit 3 is set, else ThermistorHot; record actual table pointer and lookup result before claiming numerical temperature conversion. Stored bytes are internal encodings, not direct engineering units.

## Capture admission and ownership

Capture entry A 1F85A, exit epilogue 1F8D0; B 1F904, exit epilogue 1F99A. Both compare A against 5 and old priority: A>=5 or A<=old priority returns without payload update. If A is accepted, priority is written first; if input B equals stored FreezeFrame01, the rest is not updated. Otherwise ID and remaining payload are written. This proves priority-only update is possible and a call is not synonymous with full capture. FreezeFrameFault metadata is separate from FreezeFrame01 payload ID.

ReportFault A 1BD48, B 1E68C: after confirmation, bit3 set skips capture, bit6 clear skips capture. A P1495 attr83 therefore skips this call; B C3 has bit3 clear and bit6 set, uses priority C3&7=3 and ID B7, sets metadata/count/flag bit2 then invokes Capture. Existing native confirmation records prove branch outcome/metadata, not the stored 14-byte snapshot. ObdFaultProcess A 1F982/B 1FA50 has two separate capture sites, different descriptor handling and priority values 1/2 and 3/4. Do not conflate those paths with ReportFault.

FreezeFrameClear A 1F42E/B 1F4A8 explicitly clears all fourteen payload bytes; selection A 1F240/B 1F25E. FreezeFrameCount and FreezeFrameFault are not part of the fourteen-byte clear routine itself. Existing warm-rekey observations do not prove payload retention. OBD response path separately tests priority/availability and retrieves DTC from row ID, then scales stored bytes (e.g. temp subtract 58 hex with floor zero, MAP multiply 69 hex high byte with carry, RPM shifts packed word). OBD response format and physical units remain distinct qualification items.

## Next bounded item 14B

Instrument naturally reached Capture in existing 52-loop confirmation history using exact images, no injected frame state or forced call; verify original 12B/12C confirmation clocks and final boundary. For B record actual caller, input A/B/X, prior header, descriptor pointer, exact fourteen-byte pre/post snapshots and actual write source values (including lookup result and table pointer). Compare priority-only, rejected and full-write behavior by actual observed branch; verify A target does not invoke Capture from ReportFault. Keep other capture calls separate. Capture at entry and epilogue/return, and at the five existing rekey boundaries if extending retention. Treat a blocked/partial observation as such, no synthetic values substituted. Directed branch matrix, OBD readout and cold EEPROM persistence separate. No stock firmware, calibration or emulator edits. No new native execution in this stage.

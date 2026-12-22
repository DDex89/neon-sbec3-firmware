# FM22 — static DTC lifecycle checkpoint, 2026-12-21

Source: neon-sbec3-firmware ad00ed9cdadcbedd02a4c4e3d37b2f8486296159, src/05269854/bank1.asm, verified blob d52ae25c07425b84b3b70d4dba4e6aa60cfc4d26. Static only; no new native or hardware coverage. FM20/21 evidence Bench commit 0ce5458a7682f0797a938fc59b1fa1721cf7c03e.

## Verified source semantics
- FuelSenderMonitor (lines 12776–12899): checks calibration enable, timing and battery window; filtered ADC below calibration $3D35 calls ReportFault with Y=$3AD7, ADC at or above $3D36 with Y=$3AE1. Third plausibility path uses $3AEB. No direct ReportPass call in this routine.
- ReportFault $1BD48 (lines 17410 onward): Y+3 mask 0x80 enables reporting. FaultBitTest checks current bitmap first; already-set bit bypasses new registration. Y+0 is identifier, Y+1 confirmation threshold (1 bypasses debounce), Y+4 bit mask, Y+5 byte index. Two debounce slots $014D/$014F and $014E/$0150. On registration calls FaultListAdd, ORs mask into $0077+index and $0133+index. Y+3 bit 0x40 gates history count increment and freeze-frame path; bit 0x20 sets $0414 mask 1; bit 0x08 skips freeze-frame path; low three bits passed to FreezeFrameCapture. Carry set on accepted/already-current path, clear on rejection.
- ReportPass $1BAB0 (lines 17104 onward): checks current bitmap; uses $0151 identifier and $0152 countdown; clears only selected current bitmap bit when countdown expires. Does not directly clear history bitmap. Shared countdown slot, not a per-DTC counter.
- FaultBitTest $1BE62: reads $0133+Y[5], tests Y[4].
- FaultListAdd $1BE24: manipulates list near $0091–009B; $0098 receives identifier, $009B cleared.
- ClearFaultHistoryAndCurrentState $1BB34 (lines 17174 onward): clears physical $8077–809B and $8133–8150 inclusive (37 and 30 bytes), $E9, words $EA/$EC/$EE, $026A; clears $017B mask 1 and $0110 mask 0x10. Does NOT directly clear $0151/$0152. These ranges include non-bitmap bookkeeping, not exclusively DTC bits.
- FuelSenderMonitor tests $0146 masks 0x40,0x20,0x80 and clears 0x80 at L18D14. FM21 observed 0x04 cannot yet be assigned to either fuel DTC without actual row bytes.
## New caller analysis
Five direct clear calls in bank1: L12FBA (RefPeriod > 0x30, clears $0472, calls MonitorFlagsClear, returns SCI byte E0); L13202 (calls MonitorFlagsClear); MilLampUpdate (list nonempty, $009B >= 0x32, $BA zero, plus outer gates); L1E0F4 (RefPeriod > 0x30, $0253 == 5, writes $0260=44, calls MonitorFlagsClear, response 05); L1F428 (misfire path, upstream gates pending). Do not equate these paths with a verified external protocol command until dispatch is traced.
## Open
Actual ROM bytes at $3AD7/$3AE1/$3AEB, precise bit mappings and row length (10-byte spacing alone does not establish all field semantics), indirect ReportPass callers, protocol dispatch, native lifecycle observation. FM21 ReportFault call count is not count of new registrations. No direct RAM injection planned. No new coverage.

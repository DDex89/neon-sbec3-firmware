# A/B reset and exception record semantics (2026-11-26)

Russian version: [../ru/reset-128k-context.md](../ru/reset-128k-context.md).

Scope: 04887050 and 05293013AC, source review. The two context words have distinct path-dependent meanings. At F8002, historical UnexpectedIrqStack4 is now UnexpectedEventContextWord0; at F8004, historical UnexpectedIrqStack6 is now UnexpectedEventContextWord1. Both 16-bit words. Ordinary unexpected IRQ pushes D,X,K, TSX sees D at +4, CCR/PK at +6; copies these words respectively then RTI. Exception entry does not push those registers: TSX +0 is saved CCR/PK, +2 raw low PC, stored respectively, then shared reset continuation. Six named stores per ROM (two per ordinary IRQ, exception, cold reset copy); no direct named reads in reviewed banks. Raw PC is not necessarily faulting instruction or bus address. Cold copy transfers Scratch0/2/4 to flags/word1/word0, replacing accumulated flags; normal reset initializes scratch to zero. Warm branch skips that copy. Physical exception behavior and complete indirect reader inventory not proven.

ResetCheckWord F8006 holds the running VSS low byte and complement, the
shutdown NvChecksum or the transient reset marker 4AB4/5/6. Normal Reset
compares NvChecksum. Exception processing checks the VSS complement.
Marker 4AB5 selects warm startup, 4AB4 bypasses one diagnostic setup and 4AB6
selects the IacResetBaro path. Ordinary IRQ and exception processing OR a mask
into UnexpectedIrqFlags F8000. The cold copy can replace it.

Migration: stock [24d85a8](https://github.com/DDex89/neon-sbec3-firmware/commit/24d85a866641cb2b62ab62d8bbc44cacae9d8ff5), ReCore [7e585ad](https://github.com/DDex89/recore-sbec3/commit/7e585ad43d1ddc24b0a951d6cc6898a37fb0cc8d) (private ReCore repository). Twelve direct source operands migrated, four port maps and two hand overlays, equates unchanged in value; exact inverse name substitution restored banks/equates. No binary or XDF edits, no new ROM execution.

## O2SwitchState address context

The four A/B images switch ZK to bank 0 before the five zero-offset reads.
XGDZ loads the first calibration pointer into IZ and the four LDZ instructions
load the remaining addresses. PULM restores Z, Y and their bank context.
The generator uses numeric $00,Z operands only in the verified ranges.

| Images | Context range, end excluded |
|---|---|
| 04887050, 04887051 | $097C0–$097F6 |
| 05293013AC, 05293014AC | $098BC–$098F2 |

An exact-ROM test exercised two descriptor bases, four rows and both
condition flags on each image. All 64 cases read five bytes from bank 0,
published their expected values and restored the saved context. $F8000
remained outside the access footprint. The hand analysis entries flow through
port.py to both images of each family. Existing IRQ and reset references retain
UnexpectedIrqFlags. [Context regression](../../research/audits/stock/stock_o2_context_audit.py) · [CPU16 reference manual](https://www.nxp.com/docs/en/reference-manual/CPU16RM.pdf)

## Service-mileage restore

On the four family A/B images, the cold path refreshes the EEPROM ring
and publishes its first word to SriMileage. The $4AB5 branch bypasses
this copy. On the next mileage event the foreground applies the separate
circular predecessor rule. The exact-ROM audit covers four slot positions
and supplied whole-word and mixed-byte outcomes. Actual persistence after
power loss remains a bench check. [EEPROM and SRI results](eeprom-128k-audit.md#sri-restart-at-a-write-boundary)

The SRI scan's live Scratch0/1 pair survived 768 supplied ordinary PIT
interleavings across the four ROMs. The separate ordinary EEPROM queue
test confirmed 19 readback destinations in the family B upper RAM page.
Include these bytes in the global stack and reset ownership review.
[PIT and readback results](eeprom-128k-audit.md#pit-during-sri-ring-selection)

## RAM clear boundaries

Executed the stock marker check and the complete zeroing loop from four
exact ROMs. Marker $4AB5 enters the warm path. The audit verified the
$4AB4 and $4AB6 fall-through and resumed at the final cold setup after
the intervening initialization. Both paths clear consecutive words.

| ROMs | Warm clear, inclusive | Cold clear, inclusive |
|---|---|---|
| 04887050, 04887051 | $F810A–$F86FF | $F8032–$F86FF |
| 05293013AC, 05293014AC | $F813A–$F8725 | $F8034–$F8725 |

All 16 slices cleared $F85F2–$F85FF and preserved the bytes immediately
outside the corresponding clear range. The test supplies the marker and
bank context, and ends before the following reset actions. It establishes
initialization coverage. Runtime ownership of the range remains open.
[Exact-ROM reset regression](https://github.com/DDex89/recore-sbec3/blob/dinofuel-128k/patches/spark/v2/reset_validity_audit.py) (private ReCore repository)

## Idle oxygen monitor descriptor writes

`O2ResponseMonitorBank2` and `O2ResponseMonitorBank1` select two descriptor rows in ROM bank 1.
The shared code and four local helpers use their words as `E,Z` offsets
from the stock $F8000 base. Both byte lanes were included for word stores.

| ROM | Descriptor rows | E-indexed store sites | Distinct destination bytes |
|---|---|---:|---:|
| 04887050 | $17F2C, $17F62 | 23 | 26 |
| 05293013AC | $1ADA8, $1ADE4 | 28 | 30 |

All 102 descriptor/store pairs were executed as short load and store
probes. Neither the GPT compare words nor $F85F2–$F85FF overlaps these
destinations. Sixteen full wrapper controls confirmed that the entry
selects the descriptor bank and restores caller X, Y, K and SP. This
covers the pinned descriptor writes with intact bank and stack context.
[Descriptor and bank regression](https://github.com/DDex89/recore-sbec3/blob/dinofuel-128k/patches/spark/v2/stock_rom_table_store_audit.py) (private ReCore repository)

## SelectCell3x3 local state

On 04887050, the incoming-cell values 0–2 in the checked low-MAP path
reach $0E980, which reads local `$03,Y` before the current call has
written it. The actual `EventCellSelect` and O2 cell argument producers
were used with stock calibration. Controlled changes to the reused
byte affected the published cell in 12 tested input groups. Across 32
accepted IC1 captures the same ROM read that inherited byte twice,
with zero in both cases. The 05293013AC routine initializes its locals
and its 144 seeded caller tests showed no dependence on the old content.
These are exact-ROM simulator results with supplied inputs. Field
frequency and impact on engine operation remain open.
[Cell stack-frame regression](../../research/audits/stock/stock_select_cell_frame_audit.py)

A follow-up kept RAM and the stack intact across 16 consecutive accepted
IC1 captures per profile. In 04887050, 23 inherited reads per fuel mode
used $00 left at $F87DD by `PSHM E` at $07834 three captures earlier.
Three more reads per mode used a byte from four captures earlier. Stock
`PSHA` at $0E618 left $0B. The in-memory DinoFuel Q11 `BSR` at $0FCDE
($0FCE0 before the 2026-12-01 lookup change) left $60 from the stacked CCR/PK word. All 32 paired `EventCellIndex`
publications per ROM matched across the two fuel modes.
[Stack writer regression](https://github.com/DDex89/recore-sbec3/blob/dinofuel-128k/patches/spark/v2/stock_cell_stack_provenance_audit.py) (private ReCore repository)

## Closed-loop oxygen reset and OC4

With the supplied inactive-upstream state and stock `Options031E=$A2`,
`ClosedLoopManager` read all four timer offsets from the bank-0 descriptor
table and wrote one byte at each resolved address.

| ROM | Table | Timer byte destinations | Spark delay byte aliases |
|---|---|---|---|
| 04887050 | $086DC | $F85A7, $F85AE, $F8513, $F8534 | $F8064, $F8065 |
| 05293013AC | $087CA | $F85B7, $F85BE, $F8522, $F8543 | $F8065, $F8066 |

With `FaultSet17.5` set, X at bank 1 flag publication was $F805E or
$F805F. The following `CLR $06,X` and `CLR $07,X` zeroed `SparkOcTime2`
and `SparkOcTime3` after IPL had dropped to zero. With both reset flags
clear, or with only `FaultSet12.3` (P0131; named `SensorFaultFlags2` before 2026-12-20) set, the same instructions
preserved the spark delay bytes. All tested paths avoided
$F85F2–$F85FF.

The accepted OC4 interrupt used the original `SparkOcTime3` before or
between the two clears. After the second clear it used zero. In 96
paired exact-ROM and in-memory Q11 trials, the word written to $FF91A
was the previous compare plus $109A plus eight times the delay byte
read by OC4, modulo 65536. The test supplied the fault flags and
interrupt entry points. Peripheral interrupt acceptance and coil
timing remain open.

On all four A/B ROMs the `FaultSet17.5` descriptor is P0151 (row $B5).
The cold oxygen monitor's second channel is skipped with stock
`Options031E=$A2`, and `ReportFault` rejects the row because attribute
$03 leaves bit 7 clear. A completion slice with both gates enabled
in memory sets the current and retained bits. Two explicit
`ReportPass` calls with the row supplied clear the current bit and
preserve history. This identifies the normal reporting gates for the
conditional OC4 trace. Other ways to reach the live state remain open.
[Closed-loop and OC4 regression](https://github.com/DDex89/recore-sbec3/blob/dinofuel-128k/patches/spark/v2/stock_o2_closed_loop_alias_audit.py) (private ReCore repository)

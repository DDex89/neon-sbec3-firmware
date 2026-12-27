# Step-by-step RAM audit for ReCore

Russian version: [../ru/ram-audit-progress.md](../ru/ram-audit-progress.md).

## Part 1. Writes through X in the O2 loop

**Result:** the static check passed on four archived A/B ROMs. The image SHA-256 values and the
instruction addresses in the export were compared. For 04887050 and 05293013AC the RAM bases,
offsets and pointers from ROM were checked again. On 04887051 and 05293014AC the bytes of the two
entry wrappers and of the four checked routines, the Options031E setting and the descriptor pointer
fields matched.

`O2UpTrim`, `O2DownTrim`, `O2SwitchState` and `O2FlexOffset` hold 68 writes per image. One was
already excluded by the general check. Another 67 are excluded under the checked call context: 62
with an 8-bit offset from X, four with a 16-bit offset from X and one through E,X. Sixty byte
addresses in the O2 groups do not overlap $F85F2–$F85FF.

The consolidated export still has 249 instructions to reconcile on the family A ROM and 275 on the
family B ROM. Of these, 69/71 are writes with an 8-bit offset from X, plus three purge positions
each whose result holds for synchronous execution only. The reconciliation trusts the checked call
context. Asynchronous register integrity, the overall stack limit and ownership of the range are
still open.

Details on bases and pointers are in the [architecture description](architecture.md). The
consolidated numbers are in the [RAM map](ram-map-128k.md).

## Part 2. E,Z writes through the O2 idle descriptors

**Result:** the static check passed on four archived A/B ROMs. For each write the loads from both
ROM descriptors that reach it were checked, and both lanes of a word write. All entries into the
checked block from the decoded graph go through the two stock wrappers.

| ROM | Writes | Descriptor / write pairs | Bytes touched | Address bounds |
|---|---:|---:|---:|---|
| 04887050 / 04887051 | 23 | 46 | 26 | $F80AD–$F82D1 |
| 05293013AC / 05293014AC | 28 | 56 | 30 | $F80B5–$F82EB |

On each ROM all listed writes are excluded with the stock base Z = $F8000 and the checked
descriptor choice. The summary has 226/247 positions left per A/B image. Hardware timing and
register integrity under nested interrupts remain separate checks.

## Part 3. The stack at the stock interrupt priorities

**Result:** a static walk of the sources confirmed conditional bounds on 04887050 and 05293013AC.
The initial SP is $F87FE. The minimum SP below is computed for the paths taken into account.

| ROM | Stock IRQs | With one extra IRQ7 | Minimum SP with one IRQ7 |
|---|---:|---:|---:|
| 04887050 | 138 bytes | 148 bytes | $F876A |
| 05293013AC | 140 bytes | 150 bytes | $F8768 |

From setting SP at start-up to the first entry into the main loop the bounds were 104 and 114 bytes
respectively for the stock IRQs and for the case with one IRQ7, on both ROMs. The computed minima
lie above $F85F2–$F85FF. This is a result for the checked paths with intact return frames and the
stock priorities.

**The global bound is on hold.** It needs proofs for the remaining indirect jumps, paths that
reload SP and repeated exceptions. Three purge writes are counted separately. Their synchronous
addresses are known; whether the diagnostic PIT can coincide with a live `Scratch0` at stock
timing remains open.

The next independent parts: the remaining X/Y writes, then the other descriptor E,Z writes. Each
part keeps its own bound on what it concludes.

## Part 4. ClosedLoopManager writes

The static reconciliation passed on four archived A/B ROMs. The offsets from X and Y were checked
with the write size, the ranges of the two clearing loops and the pointer fields from the
descriptors. On the sibling images the routine bytes and both tables matched.

The routine holds 81 computed writes per image. Two were already excluded by the general address
check. Another 79 are excluded from overlap with $F85F2–$F85FF under the checked bases, intact
saved registers and the stock tables. Of these 79 writes 40 use X, 38 use Y and one uses E,Z. The
bounds also cover the checked addresses of the clearing branch after a sensor fault. Reachability
of that branch and register integrity under interrupts need separate conclusions.

147/168 instructions per A/B image are left to reconcile. The next reconciliation can start with
the other writes at an offset from X or Y.

## Part 5. The local frame of SelectCell3x3

On four ROMs the SHA-256 values, the two stock entries through JSR and all paths to the 12 write
instructions per image were compared. After four bytes are allocated, `TSY` sets Y relative to the
stack. Y keeps this base up to the writes. Family A writes local bytes 0, 1 and 3, family B bytes 0
and 1. The registers family B saves with PSHM are restored right before the return.

With the stock stack page another 10 writes on ROM A and 12 on ROM B are excluded. Two other A
writes are already counted by the general check. 137/156 instructions per image are left. The read
of an inherited local byte in A and the global stack depth remain separate questions.

## Part 6. The EventCounters address tables

On four ROMs the SHA-256 values, the start pointers, the steps and the bounds of the two loops were
compared. Two `STAB E,Z` instructions take their addresses from 40 bytes of ROM. One loop goes
through four addresses, the other through eight. In each pair of sibling images the write
instructions and all 12 addresses matched.

With the stock base Z = $F8000 no byte falls into $F85F2–$F85FF. In family A the nearest address
from the tables is $F85E3, in family B $F8603. Two more instructions per image are excluded in the
summary. 135 writes are left on A and 154 on B.

Next, small X/Y groups are checked separately, `CcdReceive` and `FaultListAdd` among them, then the
remaining descriptor writes.

## Part 7. The CcdReceive buffers

On all four A/B ROMs the branches leading to the three word clears through Y were traced
statically. Both stock bases of the receive buffers were checked. With both bytes of each word the
writes are confined to $F844C–$F8457 on A and $F8466–$F8471 on B.

Three instructions per image are excluded from overlap with $F85F2–$F85FF with the stock Z bank
and with Y and its bank preserved by the stock calls. The reconciliation covers the buffer clears.
The timing of the exchange and of interrupts remains a separate question. The summary has 132
writes left on ROM A and 151 on family B.

## Part 8. The indexed FaultListAdd writes

On all four A/B ROMs the start value of X, the conditions of the backward search and the end of
the list shift were checked. Three byte-write instructions through X were reconciled. With the
stock Z bank they write $F8091–$F809A on A and $F8098–$F80A1 on B.

These ranges cover ten possible addresses per ROM and lie outside $F85F2–$F85FF. The summary has
129 writes left on ROM A and 148 on ROM B. The reconciliation concerns the routine's internal
addresses with intact registers.

## Part 9. IC1 writes to the GPT compare registers

On four A/B ROMs ten word-write instructions through X were reconciled. The pointer source was
traced from each write back to one of four loads, including a temporary move of X through E. Both
cells of the ROM table at $4816 and $4818 and both bytes of each write were checked.

With the stock choice of channel 0 or 1, X bank = F and intact registers, all ten instructions
access the GPT words $FF918 and $FF91A. These addresses lie outside the RAM range being checked.
The check confirms the write address. The moment of the write and of the compare on the board
remains open. The summary has 119/138 writes left per A/B image.

## Part 10. Writes through X in small routines

On four ROMs the start values of X, the addresses from ROM tables and the loop bounds were
compared. 17 instructions per A image and 19 per B image are excluded. In each family pair the
instruction addresses matched. The bounds below include both bytes of word writes.

| Routine or group | Addresses A | Addresses B |
|---|---|---|
| O2 adaptation loops and FlexCellCheck | $F803F–$F805D | $F8040–$F805E |
| O2CellUpdate | $F803F–$F814F | $F8040–$F8150 |
| ClearFaultHistoryAndCurrentState | $F8077–$F8150 | $F8078–$F8186 |
| FilterWord | $F8329–$F8332 | $F8343–$F834C |
| PeriodChangeTrack | $F8356–$F840F | $F8370–$F8429 |
| InjectorFuelAccount | Words $F8824/$F8828/$F882C/$F8830 | The same words |

The reconciliation relies on the stock settings, Z bank = F and intact saved registers. 102/119
writes per A/B image are left.

## Part 11. The frames of Blend16Signed, CcdA4StatusBytes and MisfireSegmentStore

On four ROMs nine writes per image that had not been counted before were checked.

| Routine | Writes per ROM | Write bound relative to the caller's SP |
|---|---:|---|
| Blend16Signed | 2 | From SP−16 to SP−13 |
| CcdA4StatusBytes | 1 | SP−3 |
| MisfireSegmentStore | 6 | From SP−26 to SP−11 |

In CCD the restore of Y after CollectBits was checked. For Misfire both bytes of each word in the
array of four records were checked. With unchanged indexes and the stock cylinder count SP ≥
$F861E in bank F is enough. This threshold applies to that particular call. The overall lower SP
bound and index integrity under interrupts remain open. The summary has 93/110 writes left per A/B
image.

Addendum 2026-12-19 (`audit_misfire_segment_nesting` in ReCore
`patches/spark/v2/ram_o2_indirect_audit.py`, run locally on both main ROMs). MisfireSegmentStore
calls nothing and is reachable only from the IC1 vector. A walk from IC1 that tracks the call stack,
the A constant and the IPL, including the IPL saved by PSHM CCR and restored by PULM CCR, reaches
it only at IPL 3. The top of the stack is then 22 bytes below the IC1 frame, so the caller's depth
is 18 bytes.

Only IRQ4–IRQ7 can interrupt it and then return. The levels come from the checked stock
initialisation. Exception handlers reload SP and restart the firmware; `RTI` is unreachable after
that.

IRQ4–IRQ7 have no direct writes to $F80F4–$F80FF. A walk of each of these handlers along exact
paths bounds all computed writes: low words of Y $8428–$8551 on 04887050 and $8442–$856B on
05293013AC. This overlaps neither this working area nor $F85F2..$F85FF.

On 05293013AC `SparkOutputOc2` (IC4/OC5, level 3) also writes this area. It does not lower the
mask, so it cannot run inside IC1, and IC1 cannot interrupt it.

By the conditional stack estimate the caller's SP is not below $F8770 / $F876E, well above $F861E.
Assumptions: the checked interrupt levels, handlers that restore registers, branching on the A
constant in the IC1 walk, the main loop peak values and a normal initial SP from that estimate. The
decision of 2026-12-01 stands: the overall stack bound remains a bench condition, no RAM is
allocated.

## Part 12. The O2 heater descriptors

On all four ROMs four descriptor rows and the fields that feed index E for the writes through Z
were checked. The setting of the descriptor bank, the step and the walk limit and the entries into
the routines were traced. For each instruction all four rows were checked.

10 write instructions per A image and 23 per B image are excluded. The addresses lie in sparse
sets inside $F809F–$F82E8 for A and $F80A7–$F8316 for B. Variant B includes writes to the shared
scratch bytes $F81F0/$F81F2/$F81F4/$F81F6. Their addresses are outside the candidate range;
overlap in time with other owners of these bytes needs a separate check. 83/87 writes per A/B
image are left.

## Part 13. Write addresses of the ADC, the CCD queue and QSPI

On four ROMs another five instructions per image were checked. The two ADC writes are bounded by
16 address words from ROM for eight index values. The bound includes every table row regardless of
the conditions that start the auxiliary conversion.

| Routine | Instructions A | Instructions B | Address bounds A / B |
|---|---|---|---|
| ReadAnalogInputs | $10FD4, $10FE0 | $10ED4, $10EE0 | $F8000–$F852C / $F8000–$F853B |
| BusTxQueue | $14E54, $14E60 | $1979C, $197A8 | $F8428–$F8449 / $F8442–$F8463 |
| QspiCommandInit | $13E58 | $1707A | $FFD40–$FFD4F on both |

The CCD queue writes two words into one of six slots. QSPI writes eight words with a step of two.
Both bytes of word writes are counted. With the stock Z base and intact pointers the range
$F85F2–$F85FF is excluded. 78/82 writes per A/B image are left.

## Part 14. Writes of the knock and misfire monitors

On four ROMs six knock instructions and six misfire instructions per image were checked. In the
knock processing the loop bounds, the four stock cylinder slots and the upper address bound of
KnockSample, even for any byte from the table, were reconciled.

| Group | Instructions A | Instructions B | Address bounds A / B |
|---|---|---|---|
| KnockLearn, KnockSample and the correction update | $1D134 $1D172 $1D1DC $1D2E8 $1D3AE $1D5D8 | $15296 $152D4 $1533E $1544A $15510 $1573A | $F8067–$F8475 / $F8068–$F848F |
| MisfireThreshold, MisfireCylMarkByte and MisfireDevCalc | $1912C $1924E $19268 $19C18 $19CC0 $19CC4 | $1C15A $1C286 $1C2A0 $1CD06 $1CDAE $1CDB2 | $F8016–$F8239 / $F8018–$F84E5 |

For misfire the fixed bases of the callers, the index of the first set bit from 0 to 7 and the
preservation of pointers on the checked paths were reconciled. Both bytes of word writes are
counted. With the stock banks and intact registers overlap with $F85F2–$F85FF is excluded. 66/70
writes per A/B image are left.

## Part 15. Local writes of the spark calculation

On four ROMs seven write instructions through Y in SparkHook, SparkBaroCorr, FlexSparkCalc and
DwellCalc were checked. The frame bounds and the restore of Y and of its bank register on return
from Lookup2D, Lookup3D and the internal normalisation were reconciled.

| Routine | Instructions A | Instructions B |
|---|---|---|
| SparkHook | $1C028 $1C02A $1C064 $1C066 | $1418A $1418C $141C6 $141C8 |
| SparkBaroCorr | $1C150 | $142B2 |
| FlexSparkCalc | $1C8FC | $14A5E |
| DwellCalc | $1C9AA | $14B0C |

The writes land in four-byte local frames. For these instructions the stock stack bank and a
caller SP not below $F8700 are enough. The options that enable the checked branches of
FlexSparkCalc and DwellCalc are clear in all four images. 59/63 writes per A/B image are left.

## Part 16. Writes of the O2 activity monitors

On four ROMs another 11 write instructions through E,Z per image were checked. For each the stock
calls, the row selection and the pointer fields from ROM were checked. Both branches of the sensor
conditions are included in the bound.

| Group | Instructions A | Instructions B |
|---|---|---|
| O2 activity at the catalyst | $186B4 $186C0 $186E4 $186F0 | $1B5E0 $1B5EC $1B610 $1B61C |
| O2ActivityWarm | $1ADBE $1ADE2 $1AE9A $1AEB2 | $1D676 $1D69A $1D760 $1D778 |
| O2NoActivityCold | $1B68C | $1DF5A |
| O2CrossCheck | $08CA2 $08CD2 | $08D90 $08DC0 |

The nearest O2CrossCheck addresses are $F85E8/$F85E9 in family A and $F8608/$F8609 in family B.
All checked addresses lie outside $F85F2–$F85FF with the stock Z base and intact pointers. 48/52
writes per A/B image are left.

## Part 17. The EEPROM mirror and O2 initial state tables

On four ROMs another three instructions per image were checked. EepromReadInit walks aligned ROM
pointers with a step of two. EepromWriteQueue uses the same table at the stock even offset. In A
the table holds 51 addresses, in B 80.

| Write | Instructions A | Instructions B | Addresses A / B |
|---|---|---|---|
| EEPROM mirror | $140C2 $14106 | $17358 $1739C | $F8062–$F84B8 / $F8353–$F8723 |
| O2ResetStart | $08CF8 | $08DE6 | $F8542 $F8545 $F8546 $F8547 / $F8551 $F8554 $F8555 $F8556 |

The EEPROM ranges in the table show the minimum and maximum. Every value was checked, and no
address lies inside $F85F2–$F85FF, B included. For O2ResetStart four ROM rows and the preservation
of the index and bank in Lookup2D were reconciled. The conclusion holds for stock addressing and
intact saved registers. 45/49 writes per A/B image are left.

## Part 18. Fuel monitor conditions and the stock IacLearn option

On four ROMs three FuelSysConditions2 instructions and one IacLearn instruction per image were
confirmed. For the fuel monitor nine direct calls with five start X pointers were reconciled. The
+2, +4 and +6 fields of the descriptors give 15 addresses in each family.

| Routine | Instructions A | Instructions B | Condition |
|---|---|---|---|
| FuelSysConditions2 | $1F8E6 $1F8F0 $1F906 | $1F9B4 $1F9BE $1F9D4 | Addresses in $F80BC–$F80CE / $F80C4–$F80D6 with Z = $F8000 |
| IacLearn | $0A79A | $0A89A | The write branch is closed with the stock Options031E = $A2 |

For IacLearn the conclusion rests on a reachability check with the stock option. If bit 2 is
turned on, the address has to be checked separately. 41/45 writes per A/B image are left.

## Part 19. The injector control word and the knock noise filter

On four ROMs three instructions per image were checked. In StartInjectorPulse the stock option
limits the index to four values. The target words from the ROM table are $F8824, $F8828, $F882C
and $F8830.

| Routine | Instructions A | Instructions B | Address bounds |
|---|---|---|---|
| StartInjectorPulse | $078AA | $078D8 | Four peripheral words, both bytes counted |
| KnockCylinderRetard | $1D746 $1D74A | $158AA $158AE | $F8011–$F8015 / $F8013–$F8017 |

For the knock filter five positions of the rpm table, the start Y base and the walk step were
reconciled. With the stock banks and intact registers overlap with $F85F2–$F85FF is excluded.
38/42 writes per A/B image are left.

## Part 20. Word moves between buffers in BusTxByte

On four ROMs both word-write instructions were checked. All incoming paths from the buffer choice
and the setting of the Y bank were traced. The loop goes through the three offsets 0, 2 and 4 and
stores or clears a word at offsets 0 and 6 from the current pointer.

| ROM | Instructions | Range written |
|---|---|---|
| 04887050 / 04887051 | $14F1A $14F1E | $F8428–$F8457 |
| 05293013AC / 05293014AC | $19862 $19866 | $F8442–$F8471 |

With the stock Z bank both ranges are outside $F85F2–$F85FF. 36/40 writes per A/B image are left.
The write through Y in PeriodChangeTrack stays on the list. On one of the paths the value of Y
passes through a call before its last setting. A conclusion needs a separate confirmation of its
origin on that path. The writes of this routine through X that were already checked are counted in
part 10.

## Part 21. The Y pointer in PeriodChangeTrack

On all four ROMs nine direct calls were traced. On the disputed path the second call receives Y
after the first call of the same routine. It was checked that the routine returns the low word of
Y and sets its bank from Z before the write. In a backward walk of the graph all nine paths reduce
to two stock settings of Y.

The instruction at $0E530 in A and $0E630 in B writes one byte at $F80F0 or $F81F0 with the stock
Z bank and intact saved registers. 35/39 writes per A/B image are left.

## Part 22. Writes of the spark timer, KnockSample and the fuel correction

On all four ROMs the stock entries of OC2, OC3 and OC4 into the common compare handler were
checked. All three X bases and both bytes of each word write were reconciled. In KnockSample the
stock cylinder count is four, so the write covers exactly four bytes.

| Routine | Instructions A / B | Possible addresses |
|---|---|---|
| Common OC2/OC3/OC4 handler | $05D1E / $05D2A | GPT words $FF916, $FF918, $FF91A |
| KnockSample | $1D5F2 / $15754 | $F8376–$F8379 / $F8390–$F8393 |
| EventFuelScaleApply, B only | — / $08780 | $F8700–$F8707 |

For the fuel correction the bound covers any nonzero one-byte mask. The conclusion concerns the
write address with the stock Z bank. Timing and ownership of the scratch area at each moment need
separate checks. 33/36 writes per A/B image are left.

## Part 23. The KnockLearn write through Y

On four ROMs the remaining byte write in KnockLearn was checked. A backward walk of all branches
leads to setting Y from Z, a fixed base and adding a one-byte index. It was checked that Lookup2D
and KnockEventDecayStep preserve the pointer needed on a stock return.

For the instruction at $1D238 in A the bound is $F8067–$F8166. For $1539A in B it is
$F8068–$F8167. The bounds cover all 256 index values and, with the stock bank and intact
registers, lie outside $F85F2–$F85FF. 32/35 writes per A/B image are left. The OBD handlers and
the monitors tied to them are deferred in parts 21–23.

## Part 24. Buffer fill on the IC4/OC5 event in family B

The write at $0601E belongs to the Isr_GPT_IC4OC5 handler, which starts at vector $48 at address
$05E68. The link to SparkOutputOc2 in the export came from the nearest named label.

In 05293013AC bit 7 of Options0323 is clear, and the checked branch is closed. In 05293014AC the
bit is set. With the stock Z bank and an unchanged counter in the checked section four writes fill
$F8700–$F8703. The start index, the step and the limit from the stock cylinder count were checked.
There is no overlap with $F85F2–$F85FF under these conditions. Timing and the shared use of the
$F8700 area are considered separately.

32/34 writes per A/B image are left. OBD, the related monitors and the SCI diagnostic handlers
remain deferred.

## Part 25. Conditional stack bounds on the sibling ROMs

The static stack calculation for 04887050 and 05293013AC was run again. For all four ROMs the
SHA-256 values, the vectors and the initial stack setting at $F87FE were compared. In each family
pair the addresses and bytes of the decoded instructions matched, as did the targets of the
checked indexed jumps. The stock MisfireOptions value is $08 in all images.

| Family pair | Matching instructions | Indexed jumps | Differing bytes outside decoded instructions |
|---|---:|---:|---:|
| 04887050 / 04887051 | 30 374 | 17 | 939 |
| 05293013AC / 05293014AC | 31 836 | 18 | 955 |

Under the conditions of part 3 the main loop bounds apply to both ROMs of each pair. For A that is
138 bytes with the ordinary IRQs and 148 with one extra IRQ7. For B it is 140 and 150 bytes. From
the stock SP setting to the main loop the limits are 104 and 114 bytes on all four images. The
minimum SP taken into account, $F8768, lies inside the $F8700 page. This confirms the premise about
that page for the paths considered.

Different calibrations can change which branches actually run. The conclusion extends to the
previous walk conditions. Hardware timing, repeated exceptions and the global bound remain open.
The list of unconfirmed writes stays at 32/34 per A/B image.

## Part 26. Clearing OBD records through the stock descriptors

On all four ROMs six write instructions per image were checked. In 13 rows with a 20-byte step the
+$02 field and the reference to the secondary descriptor were reconciled. The +$02, +$04 and +$06
fields of the secondary descriptors give 16 different addresses.

| Routine | Instructions A | Instructions B |
|---|---|---|
| ObdRecordClear | $1F278 $1F27E $1F284 | $1F2B2 $1F2B8 $1F2BE |
| MisfireFaultRecord | $1F410 $1F422 | $1F486 $1F498 |
| ObdClearRecordBits | $1FC58 | $1FE48 |

In A the addresses fall within $F80AB–$F81F6, in B within $F80B3–$F81F6. Every value from the
tables was checked. With the stock banks and X on an aligned table row there is no overlap with
$F85F2–$F85FF. For ObdRecordClear this conclusion holds for the two stock calls from ObdResetInit
and ObdFaultAging with the pointer preserved. Asynchronous pointer integrity remains a separate
check. 26/28 writes per A/B image are left.

## Part 27. Bitmap writes of ReportPass and ReportFault

On each of the four ROMs 208 aligned fault table entries were checked. The indexes from the +$05
field span 0–25. Three write instructions and both bitmap bases were reconciled.

| ROM | ReportPass and ReportFault instructions | Addresses of the two bitmaps |
|---|---|---|
| 04887050 / 04887051 | $1BAF2 $1BDC8 $1BDDC | $F8077–$F8090 and $F8133–$F814C |
| 05293013AC / 05293014AC | $1E40E $1E70C $1E722 | $F8078–$F8091 and $F8163–$F817C |

All addresses with the stock Z base lie outside $F85F2–$F85FF. Even with the arithmetic bound
widened to every value of the index byte, it stays outside that range. This is a conclusion about
write addresses. It does not establish that all read pointers are valid or that E survives an
interrupt. 23/25 writes per A/B image are left.

## Part 28. Write addresses at OBD reset and flag update

On four ROMs another three instructions per image were checked. The two ObdResetInit writes use
the primary +$02 field and the +$06 field of the secondary descriptor. ObdRecordFlags updates the
primary field in each of the 13 rows. It was reconciled separately that the stock call to
FreezeFrameSelect preserves E.

| ROM | Two ObdResetInit writes | ObdRecordFlags write |
|---|---|---|
| 04887050 / 04887051 | $1FB7A $1FBA6 | $1F5D2 |
| 05293013AC / 05293014AC | $1FCBA $1FCE6 | $1F652 |

The primary addresses lie in $F80AB–$F80B7 for A and $F80B3–$F80BF for B. All six secondary
addresses of each family were checked too. With the stock Z bank and the scratch Scratch0/Scratch2
preserved there is no overlap with $F85F2–$F85FF. This result concerns the addresses of the stock
walk. Integrity of the scratch bytes under interrupts remains open. 20/22 writes per A/B image are
left.

## Part 29. The local words of O2MonDataUpdate

On four ROMs two word writes each were reconciled. The routine saves X and K and allocates four
bytes. TSX sets the frame base. Before each write X and K are restored after a calibration read.
All paths to the writes go through the pointer restore.

| ROM | Write instructions |
|---|---|
| 04887050 / 04887051 | $18368 $18396 |
| 05293013AC / 05293014AC | $1B238 $1B266 |

Both words lie from SP−10 to SP−7 relative to the caller's SP before the call. With the stock stack
bank, intact saved registers and SP from $F8700 the range $F85F2–$F85FF is not touched. 18/20
writes per A/B image are left.

## Part 30. Status bytes in the OBD scheduler and the aging loop

On four ROMs another three instructions per A image and two per B image were reconciled. In the
scheduler Y gets the address of a status byte from the +$02 field of one of the 13 stock rows. In A
the restore of Y and K on a stock return from ObdRunMonitors was also checked. All selected table
jumps return through the common epilogue with intact frames.

| ROM | Scheduler instructions | Aging instruction | Possible aging loop addresses |
|---|---|---|---|
| 04887050 / 04887051 | $1F1C8 $1F214 | $1FD40 | $F80B2–$F80B6 |
| 05293013AC / 05293014AC | $1F206 | $1FF30 | $F80BA–$F80BE |

The aging loop walks the last five rows. It was checked that ObdRecordClear restores Y and K before
returning. With the stock Z bank, intact frames and Scratch6 preserved the checked writes lie
outside $F85F2–$F85FF. The writes after ObdFaultProcess need a separate reconciliation. 15/18
writes per A/B image are left.

## Part 31. Write addresses of ObdFaultProcess and of the calling scheduler

On all four ROMs the stock branches between the entry of ObdFaultProcess and its return were
checked, including the preservation of Y and the banks in frames and the restore of the pointer
from Scratch0. With an aligned row the source status byte is chosen from 13 primary addresses. The
update through E uses the +$06 field of one of six secondary descriptors.

| ROM | Inside ObdFaultProcess | After the return | Graph states |
|---|---:|---:|---:|
| 04887050 / 04887051 | 8 | 1 | 146 |
| 05293013AC / 05293014AC | 10 | 1 | 188 |

On B the branches return a pointer to the primary byte. For A the 26 possible low words of the
pointer from the stock ROM descriptors on the alternative return were reconciled as well. None of
them falls into $85F2–$85FF in any bank. This conclusion checks the exclusion of the range
$F85F2–$F85FF. Whether the write in the alternative branch of A hits the expected status byte needs
a separate check.

The bounds hold with the stock banks, an aligned row, intact frames and Scratch0/Scratch8 preserved
between write and read. Integrity of these data under interrupts remains open. 6/7 writes per A/B
image are left.

## Part 32. The SCI buffers and the fixed adaptation clear

On four ROMs three instructions per image were checked. The fixed adaptation clear writes 35 bytes
with a step of one. In SCI the receive index is limited to seven positions. For transmit the
arithmetic bound for every value of the index byte and the restore of E from the stack before the
write were checked. This bound checks the address and does not assume that every value forms a
valid frame.

| Write | Addresses A | Addresses B |
|---|---|---|
| Adaptation clear | $F803F–$F8061 | $F8040–$F8062 |
| SCI receive buffer | $F8254–$F825A | $F826E–$F8274 |
| Arithmetic bound of the SCI transmit write | $F825C–$F835B | $F8276–$F8375 |

With the stock Z bank and intact saved registers all addresses are outside $F85F2–$F85FF. 3/4
writes per A/B image are left.

## Part 33. Fuel conditions and the MonTaskC table

On four ROMs five stock calls of FuelSysConditions were reconciled. Both instructions write the
state through the +$06 field of the secondary descriptor. In A these are five addresses from $F80BE
to $F80CE with a step of four, in B from $F80C6 to $F80D6 with the same step.

| ROM | FuelSysConditions | MonTaskC |
|---|---|---|
| 04887050 / 04887051 | $1FDA6 $1FDB2 | — |
| 05293013AC / 05293014AC | $1FFAA $1FFBC | $18AB4 |

In B four MonTaskC rows with a 12-byte step and the +$0A field were reconciled. The write is
confined to the bytes $F84EB–$F84EE. With the stock Z and intact pointers all addresses lie outside
$F85F2–$F85FF.

One instruction per image is left in the summary. It belongs to the service RAM write, which needs
a separate proof of its destination area. The global stack depth and the integrity of scratch data
under asynchronous interrupts are open as well.

## Part 34. The bound of the service RAM write

On all four ROMs the bytes were compared with the archive SHA-256. The entry into the service write
branch and the limit applied to the address were checked statically. With the stock Z base and the
service write enabled the limit covers all 14 bytes of $F85F2–$F85FF.

The last instruction on each ROM in the summary of computed writes is now classified. The stock
reset and the service write overlap the candidate range. The other conclusions are bounded by the
conditions of the respective audit parts, including the integrity of pointers, scratch data and the
stack. The classification is complete for the export. Ownership of the range for Spark V2 remains
open.

## Part 35. Spark V2 state between events

On 04887050 and 05293013AC the full Q4 word was compared with a one-byte signed remainder relative
to the matching stock angle. In 288 paired scenarios per ROM the results matched, the late IC1
phases included. On each ROM two different remainders were live at the same time in 62 scenarios.
In 128 reads after a new background calculation the remainder of the event already started was
used.

A full reconciliation of the stock maps gave 131 072 MAP/RPM combinations per ROM. The
interpolation remainder relative to the stock result stays within ±8 Q4 units. The angle contract
was also checked on 104 064 fractional cases with clamping at the limits and a fallback to the
stock value in special modes.

Intermediate parameters stay in local frames. For the two angles two separate bytes and one shared
status byte are provided. Tracking the offsets of the two GPT channels would take two more bytes.
The two offset validity flags fit together with the publication flags. That is a budget of three
bytes for the angles and five bytes with the GPT history. The model keeps the remainders on the PC
and uses the stock publications as the reference. Consistency of the new publication under
interrupts and RAM ownership remain open.
[ReCore regression](https://github.com/DDex89/recore-sbec3/blob/dinofuel-128k/patches/spark/v2/spark_state_lifetime_audit.py) (private ReCore repository)

## Part 36. An extra IRQ7 in the stack estimate

A repeated local run on the two main ROMs confirmed 20 bytes for the publication frame and up to
34 for the timer guard check. In 16 paired runs with a nested IRQ4 during publication the minimum
SP was $F87C4.

| ROM | Conditional composition of stock code and adapter | With one stock IRQ7 | Margin from the minimum SP to $F8700 |
|---|---:|---:|---:|
| 04887050 | 192 bytes | 202 bytes | 52 bytes |
| 05293013AC | 194 bytes | 204 bytes | 50 bytes |

The calculation adds the previous conditional bound of the stock paths to the checked frame sizes.
An extra stock IRQ7 costs 10 bytes including the entry. This is a calculated estimate, not an
observed maximum over all interrupts. A repeated run of the ordinary PIT in the purge window on
four ROMs confirmed that the scratch bytes survive in 864 accepted entries. Another 1296 entries
were rejected by the model because of the mask.

The global stack bound, actual IRQ delivery and coincidence of purge with the diagnostic PIT remain
open. The checks were run locally.

## Part 37. Consistent write of the compact Spark V2 state

On the CPU16 model 6 656 direct write and read checks and 79 296 attempts of a maskable interrupt
at instruction boundaries were run. 4 704 entries before the critical section and 16 968 after it
were accepted. The current IPL excluded 44 604 entries, and the critical section excluded another
13 020.

The reader gets a consistent set of the stock angle byte, the signed Q4 remainder and the flags. A
cancel before the write blocks publication of the new exact background angle. A read of an event
already published keeps its result. Updates of the angle flags preserve the two neighbouring
validity flags of the GPT channels. On the 04887050 and 05293013AC references rebuilt byte for
byte the 288 paired checks of the earlier lifetime model passed again on each.

Two locally checked tests were added to the ReCore CI. GitHub Actions was not run. Placement of the
new state in RAM, the global stack bound, actual IRQ delivery and GPT update timing need separate
checks.
[ReCore regression](https://github.com/DDex89/recore-sbec3/blob/dinofuel-128k/patches/spark/v2/compact_publication_machine.py) (private ReCore repository)

## Part 38. Spark hook points on the two main ROMs

On 04887050 and 05293013AC five four-byte stock instructions were checked locally. In the
simulator a call temporarily ran in their place; it repeats the original write and returns to the
next instruction.

| Write | 04887050 | 05293013AC |
|---|---:|---:|
| Background angle `SparkValueD0F` | $1BFE8 | $1414A |
| Event angle `SparkAdvanceD11` | $1D106 | $15268 |
| `Temp4F4` word, IC1, phase 1 | $049BE | $049BE |
| `Temp4F4` word, IC1, phase 2 | $04BCA | $04BCA |
| `Temp4F4` word, IC1, phase 3 | $04DD0 | $04DD0 |

288 paired runs with stock fuel or DinoFuel Q11 passed, plus 120 separate checks around the phase
2 and 3 thresholds. The pairs kept the GPT writes, the final processor state and RAM outside the
four-byte frames of the temporary calls. In the sample the largest stack depth was 50 bytes in
both variants. Both firmwares were rebuilt byte for byte in both repositories. CI was not run.

This confirms that the stock instructions can be moved in the model. Placement of the full Q4
implementation, RAM ownership, IRQs inside the temporary calls and real GPT timing remain open.
[ReCore regression](https://github.com/DDex89/recore-sbec3/blob/dinofuel-128k/patches/spark/v2/stock_spark_detour_audit.py) (private ReCore repository)

## Part 39. Passing Q4 on the stack under the stock CCD IRQ4

On 04887050 and 05293013AC all seven instruction boundaries inside each of the five test calls
were checked. In 420 paired runs per ROM the stock CCD IRQ4 handler entered at an allowed IPL and
returned to the interrupted instruction. The checks covered stock fuel and DinoFuel Q11. Another 35
attempts per ROM at IPL 7 were rejected by the model before the handler was entered.

One temporary argument was passed through the stack. For the angles it is the signed Q4 remainder
and a ready flag. For the three IC1 phases it is a signed correction of the computed word. The test
computed the correction inside the call and then performed the original write. IRQ4 preserved the
argument, the live frames and the bytes $F80F0–$F80FF. The GPT writes and the final processor
state matched the paired control. The minimum SP was $87C6, 56 bytes from $87FE.

The simulator supplies the argument from values captured on the stock paths. Preparing the argument
in code, permanent Q4 publication, other vectors and GPT update timing remain open. Both ROMs were
rebuilt byte for byte in both repositories. CI was not run.
[ReCore regression](https://github.com/DDex89/recore-sbec3/blob/dinofuel-128k/patches/spark/v2/stock_spark_detour_irq_audit.py) (private ReCore repository)

## Part 40. Preparing the Q4 arguments and the ordinary PIT

The CPU16 test code computes the argument from the stock value and the supplied Q4 result. For an
angle write it subtracts the scaled stock byte and adds the ready flag. For the IC1 phases it
computes the difference of the computed words. `PSHM D` puts the argument on the stack, and the
nested routine reads it at an offset from SP. After the return the original write is performed.

On each of 04887050 and 05293013AC 816 paired runs passed at all boundaries of the two routines in
each of the five points. CCD IRQ4 entered 408 times. The ordinary PIT entered 96 times in the
background call, and the current IPL blocked 312 attempts in IC1. The checks included stock fuel,
DinoFuel Q11 and 48 separate edge cases per ROM.

The stack frames and the data at $F80F0–$F80FF survived an accepted PIT. The pairs matched in GPT
writes and in the final processor state. Preparation and the nested call take 26 bytes of stack.
The minimum observed SP was $87BC under CCD IRQ4 and $87CC under the ordinary PIT.

The simulator supplies a ready Q4 result to check the argument preparation. Still open: connecting
to the real Spark calculations, permanent publication in RAM, other interrupts and GPT timing. Both
ROMs were rebuilt byte for byte in both repositories. CI was not run.
[ReCore regression](https://github.com/DDex89/recore-sbec3/blob/dinofuel-128k/patches/spark/v2/stock_spark_argument_producer_audit.py) (private ReCore repository)

## Part 41. Q4 calculation and result passing on one CPU16

On each of 04887050 and 05293013AC 320 paired runs passed with stock fuel and DinoFuel Q11. On the
CPU that executes the ECU code the map interpolation, the event corrections and the calculation of
the corrections for the three IC1 phases ran. A machine instruction wrote the result into a
temporary word on the stack. The next call read that word and prepared the argument for
processing. The stock branch that falls back to the whole angle was checked too.

In each ROM 80 CCD IRQ4 entries inside the calculation and 80 during result passing passed. The
ordinary PIT entered 16 times in the background; another 16 entries inside IC1 were blocked by the
IPL. The GPT values and the final processor state matched the control. The local frame of the
calculation with its arguments took up to 34 bytes; the deepest SP observed was $87C0.

The combination passed the same runs again after being placed in the simulator at $06056–$06303.
It took 686 bytes outside the active ranges of Q11 and Spark V1.1. 252 bytes are left up to the end
of the shared erased area at $063FF. Separately built publication, read and state transitions
would take 240 of those 252 bytes by simple addition. A working layout still has to account for
accesses to stock data and the timer guard checks.

In both repositories seven stock sources were rebuilt byte for byte. For 04887051, 05293014AC,
05293148AA and 05269834AJ the ASM was generated in a temporary folder and also rebuilt byte for
byte. All 11 XDFs were parsed as XML. The checks of the annotated options and the calibration
change test with checksum recalculation passed.

On each main version 131 072 Spark grid checks and 7 776 synthetic interpolation cases passed. For
DinoFuel V2 the full grid of 131 072 inputs and 1 792 option checks passed on each version. The
largest deviation of the Q11 base pulse width inside the map was 0.692% on PT and 0.468% on WOT.
For all 11 ROMs 22 528 checks of the cut and resume thresholds were repeated. The GPT restore
checks confirmed 2 160 compare windows and 960 cases of a following write on each of the two main
ROMs. The calculated stock stack bound with two PITs stayed at 202/204 bytes. Whether such nesting
can actually happen depends on timing on the ECU.

The simulator still prepares the inputs and chooses branches from the stock state. Before
integration starts, RAM ownership, the actual stack maximum and GPT update timing have to be
confirmed on a suitable ECU. The commands of the ReCore consolidated `audit` profile passed
locally. GitHub Actions was not run.
[ReCore regression](https://github.com/DDex89/recore-sbec3/blob/dinofuel-128k/patches/spark/v2/stock_spark_live_arguments_audit.py) (private ReCore repository)

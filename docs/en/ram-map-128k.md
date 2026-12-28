# A/B stock SBEC3 RAM map

Russian version: [../ru/ram-map-128k.md](../ru/ram-map-128k.md).

The byte inventory covers the 2,048-byte working SRAM window on each
of four exact 128 KiB ROMs. It records mapped use and evidence for each
address. RAM ownership for Spark and the global stack bound remain open.
The other SBEC3 families have separate RAM maps.

| Per ROM | 04887050 / 04887051 | 05293013AC / 05293014AC |
|---|---:|---:|
| SRAM window | $F8000–$F87FF | $F8000–$F87FF |
| Initial SP, with SK=$F | $F87FE | $F87FE |
| CPU16 instructions checked at base Z | 9,874 | 10,562 |
| EXT instructions excluded from the Spark candidate at every EK | 1,917 | 1,966 |
| Distinct bytes with direct Z access | 1,277 | 1,387 |
| Named SRAM offsets in the port | 834 | 912 |
| Byte destinations in EEPROM restore table | 51 | 80 |
| Bytes with a symbol, direct reference, EEPROM restore or fault bitmap evidence | 1,344 | 1,452 |
| Other bytes in this inventory, before accounting for reset and computed paths | 704 | 596 |

Both siblings match the decoded stock instructions within their own
family. The four ROM hashes, EEPROM destinations and fixed Z references
were checked separately. The export includes names and flag descriptions
from the matching port annotations and DTC bits decoded from each ROM.

## Address ranges and shared use

| Use | 04887050 / 04887051 | 05293013AC / 05293014AC |
|---|---|---|
| `NvChecksum` input | $F8008–$F8109 | $F8008–$F8139 |
| Cold clear loop | $F8032–$F86FF | $F8034–$F8725 |
| Warm clear loop | $F810A–$F86FF | $F813A–$F8725 |
| Retained fault bitmap / current fault bitmap | $F8077–$F8092 / $F8133–$F814E | $F8078–$F8093 / $F8163–$F817E |
| Event scratch / shared foreground and diagnostic scratch | $F80F0–$F80FF / $F81F0–$F81FF | $F80F0–$F80FF / $F81F0–$F81FF |
| Spark candidate, cleared at both resets and writable in service mode | $F85F2–$F85FF | $F85F2–$F85FF |
| Upper SRAM page used by the stack and diagnostics | $F8700–$F87FF | $F8700–$F87FF, overlaps reset-cleared data through $F8725 |

The B EEPROM restore table includes 19 byte destinations between
$F870F and $F8723. The upper page is excluded from persistent ReCore
allocation. $F8800 is the start of the configured external CS2 window.
Board wiring and physical standby RAM behavior require a matched ECU.
[Reset evidence](reset-128k-context.md) · [EEPROM evidence](eeprom-128k-audit.md)

On both main ROMs, the accepted PIT diagnostic path can overwrite
`Scratch0` while the foreground has a live value. Two modeled
`ObdRecordFlags` reentry cuts per ROM also carried that change past
the resumed loop guard. The run checked return to the original PC
and stack frame. Peripheral interrupt acceptance and the occurrence
of the seeded foreground/diagnostic overlap in service remain open.
[SCI/PIT evidence](sci-obd-128k.md)

## Byte inventory export

With the four archived ROMs available under `roms/`, run
`python tools/ram_map_128k.py ram-map-ab.csv` (`--family-c` maps 05007038 / 05293148AA instead). The CSV has one row per
physical address and ROM. The direct-reference columns list ROM
instruction addresses for modeled reads and writes, including both
lanes of word accesses. The decoder skips the known interval where Z
selects bank-0 calibration. A separately labeled column records the
warm or cold clear loop. The EEPROM column lists the source address
in EEPROM. An unclassified row can still be reached through a pointer
or the stack and gives no allocation decision.

The same command checks EXT operands separately from the CSV columns.
On all four ROMs, the 7,766 instruction sites have no candidate lane at
any EK bank. The check covers ordinary byte and word operations and all
four bytes of each long `LDED` operand. The five Z-relative reads in
the separately tested O2 context select bank 0 on each ROM.
[CPU16 instruction reference](https://www.nxp.com/docs/en/reference-manual/CPU16RM.pdf) · [O2 address context](reset-128k-context.md#o2switchstate-address-context)

## Computed accesses

The ReCore audit tracks low address words and bank registers through
the decoded ROM graph. It uses the stock ROM byte values only when all
possible operand bytes are in the image. Both byte lanes and 20-bit
address wrap are included. Read-modify-write sites appear in both counts.

| ROMs, counts per image | Computed reads | Reads excluded from candidate | Computed writes | Writes excluded from candidate | Further reads / writes excluded with stack-page premise |
|---|---:|---:|---:|---:|---:|
| 04887050 / 04887051 | 1,161 | 369 | 421 | 35 | 32 / 23 |
| 05293013AC / 05293014AC | 1,258 | 382 | 442 | 34 | 26 / 19 |

Counts as of 2026-12-19. Indexed `CLR`/`CLRW` now count as writes only, because they do not read their operand
(CPU16 Reference Manual 8.2.2.2). That removed 76 and 78 read sites; the write columns are unchanged. Before,
the reads were 1,237 / 379 and 1,336 / 392, with 35 and 29 further reads under the stack premise. The 248 below
comes from the 2026-11-29 run, which still counted them as reads.

The bank-aware pass excludes 248 more read sites and four more write
sites across the two images. The additional stack column assumes the
physical SP stays in $F8700–$F87FE whenever `TSX`, `TSY` or `TSZ`
copies the stack pointer. In 128 modeled IC1 captures and 192 nested
CCD IRQ4 entries, the lowest observed physical SP was $F87BE. The
observed minimum covers those scenarios. The global stack bound
remains open.

Use `python patches/spark/v2/stock_spark_index_domain_audit.py --ram-csv computed.csv`
in ReCore to list each computed operand, the possible physical address
ranges, and the base and stack-conditional candidate results. The
possible-overlap group includes the known
reset clear and sites covered by individual controls. Review that group
against the ROM tables and caller state when narrowing the bounds.
[Computed address regression](https://github.com/DDex89/recore-sbec3/blob/dinofuel-128k/patches/spark/v2/stock_spark_index_domain_audit.py) (private ReCore repository)

Add `--include-siblings` to audit and export all four ROMs. Independent
decoding and ROM table reads reproduced all 1,536 computed sites in
family A and 1,652 in family B for each sibling. Within each family,
the instruction bytes, operands, widths and low and physical bounds
match at every site, with and without the stack-page premise. Each
sibling also passed 32 IC1 captures and 48 nested CCD IRQ4 entries.

### EGR and purge address domains

The four decoded EGR call sites per ROM load one of two fixed descriptors
and the helper sets XK to bank 1. The audit followed the descriptor
fields through E/Y exchanges and checked each resulting address with
the stock Z base. On every ROM, 20,160 supplied-state executions
covered all 25 computed byte-write and 15 computed read sites on both
descriptor rows. None of those accesses reached the candidate.

| Images | Helper | Descriptor rows | Byte-write ranges |
|---|---|---|---|
| 04887050 / 04887051 | $15AF4 | $15AD0 / $15AE2 | $F827D–$F8283 / $F8285–$F828B |
| 05293013AC / 05293014AC | $12DCE | $12DAA / $12DBC | $F8297–$F829D / $F829F–$F82A5 |

The four exact ROMs have `Options031E.6` clear. The second descriptor
row was exercised by supplying its guarded call sites directly.
[EGR address regression](https://github.com/DDex89/recore-sbec3/blob/dinofuel-128k/patches/spark/v2/stock_egr_ram_domain_audit.py) (private ReCore repository)

Another 2,304 synchronous purge calls covered both stock call sites
on each of the four ROMs. The indexed `MaxStore` writes were at or below
$F805E. The two other indexed stores executed on 04887050 and 05293014AC
and were bypassed by the stock option on 04887051 and 05293013AC.
`MaxStore` saves and restores X through `Scratch0` at $F81F0–$F81F1.
[Purge address regression](../../research/audits/stock/stock_purge_ram_domain_audit.py)

### Purge while interrupts are enabled

In 448 exact-ROM runs from the stock `MainLoop` call to
`CalcEngineRpm`, the reached `MaxStore` windows ran at IPL 0 when
$000E < `RefPeriod` < $7F00. The short and long period bypasses
kept IPL 7. Eight modeled cold and warm starts from the stock reset
vectors passed the purge call at IPL 7 before the later IPL clear.
The supplied warm case reached the saved-X window. The cold case
cleared the rich flags and bypassed `MaxStore`.
[RPM and startup mask regression](../../research/audits/stock/stock_purge_mask_audit.py)

Ordinary interrupt fixtures exercised all five live instruction
boundaries after the save through the reload, for both X bases on
each of the four ROMs. The 864 accepted PIT entries preserved both
scratch bytes and the saved X. Another 1,296 attempts at IPL 7
were rejected by the model. The additional fixtures passed
30,720 SCI entries, 120 received CCD frames through IRQ4 and IRQ2,
2,560 IC1 entries and 320 IC3 or OC2/OC3/OC4 entries. They verified
live frames at return and the restored 20-bit X. None of the observed
interrupt stores reached either scratch byte or the candidate.
[PIT regression](../../research/audits/stock/stock_purge_pit_audit.py) · [Other interrupt regressions](../../research/audits/stock/stock_purge_irq_audit.py)

The stock diagnostic PIT path already shown to write `Scratch0` while
a foreground value is live remains a separate liveness question at the
purge call. The new cases cover ordinary service with supplied states
and accepted entries. Untested states, nesting and physical IRQ
recognition remain open.
[Earlier PIT overlap evidence](sci-obd-128k.md)

The period guard on the diagnostic PIT path compares the high byte
of `RefPeriod` with $30. If the word stays unchanged during the
foreground window, the period and IPL guards can both admit values
from $3100 through $7EFF. The native foreground traces reached
`MaxStore` with `CrankFlags2` cleared when the high byte was at
least $20. In the isolated `HighRpmTimerPit` check, it updates the
low-RPM blocker only when bit 7 is set and bit 6 is clear. With both
bits clear the blocker remains clear through that helper. Therefore
neither the period threshold nor the low-RPM check proves exclusion
at the live save. The tests exercise guards and the ordinary RPM
path independently. The diagnostic state, arrival order of interrupts
and actual overlapping write remain unverified for purge.
[Period and RPM latch checks](../../research/audits/stock/stock_purge_mask_audit.py)

## Remaining computed stores

Cross-checking the computed-store export by instruction address against the
cruise frame and EGR descriptor audits accounts for another 43 rows per image.
The counts below are disjoint and apply to each image in the named pair.

| Computed store sites | 04887050 / 04887051 | 05293013AC / 05293014AC |
|---|---:|---:|
| Total in the export | 421 | 442 |
| Excluded by general address bounds | 35 | 34 |
| Excluded with the stack-page premise | 23 | 19 |
| Cruise-control local frame with intact saved state | 18 | 18 |
| EGR descriptor stores under the reviewed caller context | 25 | 25 |
| O2 trim stores under the reviewed caller context | 67 | 67 |
| Idle O2 descriptor stores under the reviewed caller context | 23 | 28 |
| ClosedLoopManager stores under the reviewed caller context | 79 | 79 |
| SelectCell3x3 stores in the local stack frame | 10 | 12 |
| EventCounters stores from stock ROM tables | 2 | 2 |
| Purge slots, bounded for synchronous execution | 3 | 3 |
| Expected reset clear of the candidate | 1 | 1 |
| CCD receive buffer clear stores | 3 | 3 |
| Fault-list indexed stores | 3 | 3 |
| IC1 stores to the stock GPT compare words | 10 | 10 |
| Small X-relative routines with reviewed bases and limits | 17 | 19 |
| Blend16Signed, CCD A4 and misfire stack-relative stores | 9 | 9 |
| O2 heater monitor descriptor stores | 10 | 23 |
| ADC destinations, CCD transmit queue and QSPI initialization | 5 | 5 |
| Knock corrections and non-stack misfire monitor stores | 12 | 12 |
| Local frames in stock spark calculation helpers | 7 | 7 |
| O2 activity and cross-check descriptor stores | 11 | 11 |
| Aligned EEPROM mirror and O2 reset-table stores | 3 | 3 |
| Fuel monitor descriptor stores and stock-disabled IacLearn write | 4 | 4 |
| Injector timer destination and knock noise-filter stores | 3 | 3 |
| Word transfers in BusTxByte | 2 | 2 |
| PeriodChangeTrack Y-relative store from reviewed callers | 1 | 1 |
| Shared GPT compare, knock sampling and fuel scaling | 2 | 3 |
| KnockLearn learned-cell store through Y | 1 | 1 |
| IC4/OC5 event-buffer store in family B | 0 | 1 |
| OBD record-clear and misfire record descriptor stores | 6 | 6 |
| ReportPass and ReportFault bitmap stores | 3 | 3 |
| OBD initialization and record-flag stores with stable scratch | 3 | 3 |
| O2 monitor stack-local words with intact saved registers | 2 | 2 |
| OBD scheduler and aging status-byte stores | 3 | 2 |
| ObdFaultProcess and post-return stores under stock pointer premises | 9 | 11 |
| Ordinary SCI buffer writes and fixed adaptation clear | 3 | 3 |
| Fuel-condition and MonTaskC table stores | 2 | 3 |
| Service RAM write whose address domain overlaps the candidate | 1 | 1 |
| Unclassified stores in this export | 0 | 0 |

The service-write address domain includes all 14 candidate bytes on
each ROM at the stock Z base when service writing is permitted.
The export is fully classified under the stated routine assumptions.
Purge remains bounded for synchronous execution, with its interrupt
overlap open. The global stack bound and candidate ownership remain open.

## Foreground and interrupt stack depth

### Speed control frame

The stock `SpeedCtlControl` branch and return walk covered all four A/B
ROMs. Eighteen previously unresolved computed stores per ROM write
within a six-byte local frame selected by Y. The walk followed saved
Y and K through nested calls and checked both byte lanes of word
stores. At the reviewed main-loop caller SP $F87FE, the addresses
are $F87F6–$F87FB. The deepest computed stack use was 42 bytes
including the caller frame, in agreement with the source depth audit.
The address bound relies on a coherent stack bank and intact saved
register and return slots. Other pointers and asynchronous writes
remain outside the walk.
[Exact-ROM frame regression](https://github.com/DDex89/recore-sbec3/blob/dinofuel-128k/patches/spark/v2/stock_speedctl_y_frame_audit.py) (private ReCore repository)

### Foreground and interrupt depth

The stock source audit tracks stack depth by interrupt priority across
20 handlers per primary ROM. With IRQ4 eligible at IPL 3, the combined
interrupt cost, including both entry frames, is up to 82 bytes for
IC1 plus IRQ4 and 64 bytes for PIT plus IRQ4. The reviewed main-loop
paths give conditional totals of 138 bytes on 04887050 and 140 on
05293013AC. One supplied IRQ7 frame and its handler add 10 bytes.
This calculation uses the reviewed stock branch guards, valid tables
and intact return frames. It ends at paths leading to reset or
external RAM code.
[Source stack and priority regression](https://github.com/DDex89/recore-sbec3/blob/dinofuel-128k/patches/spark/v2/stack_direct_cfg_audit.py) (private ReCore repository)

In each A/B family pair the sibling ROM has byte-identical decoded
instructions, the same vector and reviewed indexed-transfer targets,
and the same stack anchor and MisfireOptions value. The conditional
source-derived bounds apply to both ROMs in each pair under the same
premises. [Report, part 25](ram-audit-progress.md#part-25-conditional-stack-bounds-on-the-sibling-roms)

| Exact-ROM case | Lowest physical SP on both primary ROMs | Depth from $F87FE |
|---|---|---:|
| Main-loop call to `ObdMonitorMain` | $F87E2 | 28 bytes |
| Foreground, IC1, then IRQ4 | $F87A2 | 92 bytes |
| Foreground, PIT, then IRQ4 | $F87BE | 64 bytes |
| Single IRQ7 frame supplied over a live IRQ4 | $F8798 | 102 bytes |

The simulator used stock code with supplied monitor state and accepted
interrupt entry. Across 24 foreground controls, 144 nested runs and
eight supplied IRQ7 frames, the tested paths preserved the live caller
frames and the Spark candidate. A matching ROM PC and caller SP were
both required at interrupt return. Actual IRQ acceptance timing,
recurring exceptions and the global stack limit remain open.
[Exact-ROM stack regression](../../research/audits/stock/stock_foreground_stack_audit.py)

A follow-up supplied the two raw frame words to each of six stock
exception vector targets on all four A/B ROMs. In 1,728 runs, the code
read the old frame and made no further pushes before resetting SP to
$F87FE at IPL 7. The old frame and the candidate range remained
unchanged through the first shared startup store. Complementary
`ResetCheckWord` bytes selected $4AB5 and the other cases selected
$4AB4. The four-byte frame is supplied by the test. Hardware entry,
repeat exceptions before the SP reset, and downstream startup timing
are outside these results. The later reset clear still touches the candidate.
[Exception boundary regression](../../research/audits/stock/stock_exception_boundary_audit.py) · [CPU16 exception frame](https://www.nxp.com/docs/en/reference-manual/CPU16RM.pdf#page=384)

The stock BERR vector targets are $0C6D4 in A and $0C7D4 in B.
The ROM decoder counted 30 instructions before the SP write at
$0C746/$0C846. The CPU16 clears the BERR latch on the first handler
instruction. The double-bus-fault halt rule covers the interval
before that first instruction and does not establish a bound through
the later SP write. Physical recurrence in the intervening prefix
remains unmeasured.
[CPU16 Reference Manual §9.7.1.2](https://www.nxp.com/docs/en/reference-manual/CPU16RM.pdf#page=394)

On both primary images the source graph covers normal reset from the
new SP and the shared exception startup to the first `MainLoop`
instruction. The stack contribution is up to 24 bytes at IPL 7 and
22 at IPL 0. With the reviewed stock priorities and intact frames,
the conditional startup bound is 22 + 82 = 104 bytes with normal IRQs
and 114 bytes with one additional IRQ7. Paths that reach `MainLoop`
arrive with the original startup SP. Unobserved exceptions and
asynchronous frame changes remain outside the calculation.
[Startup and IRQ stack audit](https://github.com/DDex89/recore-sbec3/blob/dinofuel-128k/patches/spark/v2/stack_direct_cfg_audit.py) (private ReCore repository)

## Closed-loop restart flags

The earlier ReCore checks exercised the backward O2 learning path with
forced flags and verified the P0176/P0178/P0179 reporting gates, reset
clears and restore destinations. The follow-up starts at the real
main-loop calls with the three watched bits clear. On each of the four
A/B ROMs, 12 stock `FlexSensorCheck` calls bypassed `ReportFault` and
64 `ClosedLoopMain` calls returned with balanced SP. Each of the 32
engine-running cases reached the fault check once. Every tested
instruction left the watched bits clear.

For each computed writer, the primary-ROM graph now checks both the
destination byte and whether the operation can set a watched bit from
zero. Among the sites that could address the byte, 136/141 cannot set
`FaultSet0B & $30` and 142/147 cannot set `FaultSet0D & $10` (P0176; named `BusModuleFlags` before 2026-12-20) on
04887050/05293013AC. Address and value bounds still allow other sites.
Some already have individual guards. The caller tests cover synchronous
execution with supplied stock state. Async producers and the global
stack bound remain open.
[Flag writer and caller regression](https://github.com/DDex89/recore-sbec3/blob/dinofuel-128k/patches/spark/v2/stock_closed_loop_gate_audit.py) (private ReCore repository)

Remaining checks are computed X/Y/E,Z reads and writes, unresolved
descriptor consumers and bank assumptions, stack high-water under
interrupts and exceptions, and hardware timing. Code supplied in RAM
at run time falls outside the stock ROM inventory. The 14 candidate
bytes have no direct Z or EEPROM restore hit in these four images.
They remain unallocated.


## Additional Family A ROM 05269854

The four-ROM inventory above does not include 854. Its [independent port RAM annotations](../../annotations/ports/05269854/ram.json) contained 15 entries before ADC-RAM-07, including EEPROM state $F8486–$F848B. See [854 catalogue](../catalogue/05269854.md) for evidence and outstanding RAM ownership; the existing four-ROM coverage count must not be extended by assumption.

### 854 ADC and CCD RAM slice (ADC-RAM-07)

[Source and descriptor evidence](../en/05269854-adc-ccd.md). All 19 unique direct or descriptor-selected destinations of ReadAnalogInputs are recorded below, including shared scratch. The new port dictionary has 40 explicit names (25 additions, including derived fuel-level/CCD state and the selector counter). These are source-verified names, not a new 2,048-byte native inventory.

| Z offset | Symbol | Producer |
|---|---|---|
| 0269 | AdcSequence0Raw | sequence RJURR0 |
| 050B | O2DownBank1Raw | sequence RJURR1 |
| 0319 | AcSensorRaw | sequence RJURR2 |
| 0337 | BatteryVolts | sequence RJURR3; other writers exist |
| 0501 / 06CA | O2UpBank1Raw / AdcO2UpBank1Snapshot | sequence RJURR4 |
| 0522 / 06CB | O2UpBank2Raw / AdcO2UpBank2Snapshot | sequence RJURR5 |
| 031A | ThrottleRaw | sequence RJURR6 |
| 0327 | ReadAnalogA4B | sequence RJURR7 |
| 0316 / 0312 | BatteryTempAdcRaw / AirTempRaw | mux 0 |
| 0314 / 031E | CoolantRaw / FlexSensorAdcRaw | mux 1 |
| 0345 / 0346 | AdcMux2Result1 / AdcMux2Result2 | mux 2; physical meaning open |
| 052C / 03B0 | O2DownBank2Raw / LookupResult | mux 3 |
| 03B0 / 0328 | LookupResult / FuelSenderAdcRaw | mux 4 |

03B0 is shared scratch, also written by Isr_IRQ2 and arithmetic routines; it is not a dedicated sensor value. 010B Count3s selects the mux slot, 024B FuelSenderFiltered, 046B FuelLevelScaled, 046C FuelSenderScaled, 0425 CcdTxId and 0462 CcdTxIndex are the related named consumers/state. Raw ADC names do not imply volts, temperature, physical connector mapping or independently qualified analog scaling. The original four-ROM native map and its coverage counts are unchanged.


### Mass Family A source-context reconciliation (RAM-DELTA-08)

[Machine-readable inventory](05269854-ram-delta.json), source pin `78170222ee05d9f2b2c03671917e41e1491691cd`. All 877 reference port names classified: 32 existing, 165 strict matched-read-write, 156 other matching contexts, 481 different, 43 no comparable direct operand. The 854 port dictionary now has 205 explicit names (40 prior + 165 inherited aliases; eight prior names are outside the reference dictionary). Matching resolves numeric/symbolic Z operands and compares multisets of five-instruction windows; local branch targets are normalized. Strict candidates also match bank and nearest non-local label, have at least two sites including read and write, avoid selected ambiguous owners/record prefixes and name collisions. This is a source navigation aid, not byte-lane or CFG equivalence, complete semantic validation, or proof that Z always points at RAM. The prior four-ROM native byte inventory remains unchanged. Remaining: native byte-lane/indexed/alternate-Z qualification and review of 680 reference names (156+481+43).


### Full static 854 SRAM byte-lane inventory (RAM-LANES-09)

[Machine-readable inventory](05269854-ram-lanes.json) covers all 2,048 SRAM offsets, with 1,277 offsets referenced by direct numeric/symbolic Z operands including word lanes (11,069 lane occurrences); 771 offsets have no such direct reference, not free space. The earlier count of 877 reference dictionary entries includes 43 offsets outside SRAM (peripheral/I/O namespace), not 877 SRAM names. Corrected classification: 197 previously named reference offsets, 18 additional matched normalized owner-block aliases, 327 matching lane/owner/operand multisets without full-block match, 292 lane deltas, 43 outside SRAM. 223 names now in target dictionary (215 reference and eight target-specific). Width inference uses revision.WORD and W-suffix; no native decoding/execution, computed/X/Y/alternate-Z ownership or complete CFG equivalence. The earlier four-ROM native inventory is unchanged. Remaining reference SRAM aliases: 619, not 662. Keep candidates separate until role/ownership checks support import.

## Family C stack room (05007038 / 05293148AA)

Unlike A/B, family C keeps RAM cells in the top 128 bytes of the SRAM window:
$F8700–$F877A (`CcdRxFlags`, `CcdByteIndex`, the CCD transmit and receive buffers
$F8702–$F8731, the development-port cells, `SparkEvent907/908`, `FinishFuel911`, `IacTarget`, the
O2 states, `FuelSysWork`, the option copies, `FuelLevel6C6`, `ClosedLoopMonDelay`, `MonTask657` and
`O2HtrCountDone` at $F877A). Reset clears up to $F877A (`CPX #$877B` at $06E2A). SP starts at
$F87FE and a push writes SP and SP+1, so 133 bytes of stack fit above these cells.

The interrupt levels are the A/B ones (PIT, GPT and SCI at level 3; IRQ2 and IRQ4 pins). A context
walk of the stock code, which restores the IPL saved by `PSHM CCR` at `PULM CCR`, gives: deepest
main-loop root `ObdMonitorMain` 54 bytes, all of them at IPL 0; `Isr_GPT_IC1` 52 bytes, all at IPL 3,
so IRQ4 can enter at the deepest point; `Isr_IRQ4` 22 bytes, masked. The conditional worst case is
54 + 4 + (52 + 4) + (22 + 4) = 140 bytes, which writes down to $F8774: seven bytes into the cells
(`Options033FCopy` to `O2HtrCountDone`). It needs a CCD receive interrupt at the deepest IC1 point
while IC1 interrupted the deepest `ObdMonitorMain` point; without IRQ4 the bound is 114 bytes. These
are upper bounds of independent peaks, not an observed overflow: the full-firmware model reached
SP $F87AC (82 bytes). The PIT tail at IPL 0 ([pit-tail.md](pit-tail.md)) would add 32 bytes, but the
stock `IacChargeStep` table ($2445) is a one-point zero table, so it does not arise.
[Nesting and room check](https://github.com/DDex89/recore-sbec3/blob/research/q11-kernel-20261226/patches/spark/v2/pit_tail_stack_audit.py)
· [source checks](https://github.com/DDex89/recore-sbec3/blob/research/q11-kernel-20261226/targets/05293148AA/stack_cfg_audit.py)
(private ReCore repository)

# Stock 128 KiB SBEC3: SCI/PIT diagnostic state machine

Russian version: [../ru/sci-obd-128k.md](../ru/sci-obd-128k.md).

The protocol audit covers stock 04887050 (1996) and 05293013AC (1997). The linked period and RPM latch checks also cover 04887051 and 05293014AC.

| Existing symbol | 04887050 | 05293013AC | Meaning |
|---|---|---|---|
| SciInterrupt | $1E464 | $186BC | SCI ISR body |
| ObdRequest | $1D904 | $17794 | PIT diagnostic state machine |
| SciTimer | $F824D | $F8268 | state index, not elapsed time |
| SciReplyState | $F8251 | $F826C | saturating service-call age, reset by SCI ISR |
| SciPointer | $F824F | $F826A | timeout countdown reloaded to $0AE7 |
| ObdRequestId | $F8253 | $F826D | received-byte count, not service identifier; saturates at 7 |
| Receive buffer | $F8254–$F825A | $F826E–$F8274 | seven slots; last overwritten after saturation |
| Scratch0 | $F81F0 | $F81F0 | shared scratch byte, also high byte of saved Y word |

The table uses the existing labels. State $0D initializes receive, enables RIE and clears age and count. State $0E waits for or dispatches a request. Each error-free SCI receive resets age and timeout. After the last receive, the first 12 allowed service calls wait. The 13th can dispatch if the other gates pass. Successful clear advances to $0F. The clear path rejects a high byte of RefPeriod at or below $30. CrankFlags2.1 and DiagBusFlags.4 block service before the age increments. Family A also checks Options0325.6 at ObdRequest entry. Both SCI and PIT are nominal IPL3. [Period and RPM latch evidence](ram-map-128k.md#purge-while-interrupts-are-enabled)

CrankFlags2.6 latches raw EngineRpm reaching $1900. Bit 1 is not a reliable current-RPM predicate after this latch: isolated stock timer tests yield $82/$C0/$C0 from $80 for below/at/below threshold.

## Conditional scratch conflict — open

Foreground ObdFaultProcess saves Y in Scratch0. PIT MonitorFlagsClear calls ObdRecordFlags, which leaves $0D in the high byte. PIT restores registers but not that byte. Conditional erroneous Y addresses for 13 descriptor offsets: $F0DAB–$F0DB7 / $F0DB3–$F0DBF. Not all row liveness is proven. No hardware defect or safe allocation claimed.

[Detailed pinned audit](https://github.com/DDex89/recore-sbec3/blob/a97cbced64ccabc62c4eed17a68cbaf1b05c6880/patches/spark/v2/INTEGRATION_GATE.md) (private ReCore repository); [CI 45710722294](https://github.com/DDex89/recore-sbec3/actions/runs/45710722294) (private ReCore repository) resource jobs [1996](https://github.com/DDex89/recore-sbec3/actions/runs/45710722294/job/139544225166) (private ReCore repository) and [1997](https://github.com/DDex89/recore-sbec3/actions/runs/45710722294/job/139544225694) (private ReCore repository) passed the exact-ROM synthetic receive-init, five received bytes and 13 service-call sequence and four negative controls each (checksum, period, crank and diagnostic blockers), plus isolated timer/clear tests. Physical handshake, IRQ delivery, actual foreground overlap and invalid-address behavior remain open. No production or calibration changes.

2026-11-26 follow-up: exact-ROM scripted state-0 initialization passed [CI 45713933073](https://github.com/DDex89/recore-sbec3/actions/runs/45713933073) (private ReCore repository) in both images (1083/1268 service calls for two paths, four controls each). 1996 state 6 ($1DAF8) now named SciHandshakeSendKeyByte2 instead of misported IacTestToggle; actual IAC output test is $136C8. 1997 and reference IAC labels are unchanged. No hardware timing proof.

## SCI indexed RAM access — verified 2026-11-26

Scope remains exactly 04887050 and 05293013AC, with stock Z=$F8000.

| Access | 04887050 | 05293013AC |
|---|---|---|
| RX indexed write, inclusive | $F8254–$F825A | $F826E–$F8274 |
| TX indexed read, inclusive | $F825D–$F835B | $F8277–$F8375 |

The RX store uses the previous count for values 0–6; for count >=7 it overwrites slot 6 without normalizing the count. TX indexed access is read-only; the range above is a conservative bound across arbitrary byte index and limit, not the nominal frame length. Neither domain overlaps the reviewed scratch regions or ReCore candidate $F85F2–$F85FF under the stock Z premise.

[ReCore CI 45714450145](https://github.com/DDex89/recore-sbec3/actions/runs/45714450145) (private ReCore repository), resource jobs [04887050](https://github.com/DDex89/recore-sbec3/actions/runs/45714450145/job/139557032063) (private ReCore repository) and [05293013AC](https://github.com/DDex89/recore-sbec3/actions/runs/45714450145/job/139557032236) (private ReCore repository), passed 768 isolated exact-ROM indexed cases per image (1536 total). All 30 jobs in that run completed successfully. See the SCI label and indexed access section of the [ReCore integration gate](https://github.com/DDex89/recore-sbec3/blob/dinofuel-128k/patches/spark/v2/INTEGRATION_GATE.md) (private ReCore repository).

These are runtime RAM domains, not ROM calibration offsets; do not add them as editable stock XDF entries. Arbitrary Z, PIT/GPT computed writes, physical IRQ timing and global scratch/RAM ownership remain open. No stock code or calibration change.

## PIT response and fault-history bounds — 2026-11-26

| Stock ROM | Checksum write (inclusive) | Fault-list payload write (inclusive) |
|---|---|---|
| 04887050 | $F8261–$F8267 | $F8261–$F8266 |
| 05293013AC | $F827B–$F8281 | $F827B–$F8280 |

Checksum addresses are derived from the reviewed response lengths 5, 7, 8, 9, 10, 11 (not every byte in the envelope is a checksum destination). The two fault-list loops in each ROM initialize ObdWork to zero and bound repeated word stores to three entries while IPL is raised. [Consolidated exact-ROM CI 45716139993](https://github.com/DDex89/recore-sbec3/actions/runs/45716139993) (private ReCore repository), [job log](https://github.com/DDex89/recore-sbec3/actions/runs/45716139993/job/139562557938) (private ReCore repository): 18 checksum cases and two scan controls per ROM passed; full regression jobs were skipped by scope.

Both real ROM fault tables have 208 entries (00–CF). 04887050 primary scan checks CF; 05293013AC scans to byte wrap. In 1997 the extra groups D0/E0/F0 read $F8092–$F8097, after the 26-byte real fault bitmap and before the separate list at $F8098. A forced nonzero extra group can cause a read of a post-table attribute at $3D53; the machine fixture confirms the conditional read, not a field defect. Source review shows these six bytes are cleared by ClearFaultHistoryAndCurrentState/cold reset, retained by warm reset, included in NvChecksum, and outside all aligned real ReportFault history offsets. Their normal nonzero liveness and other computed writers remain unproven. Do not reserve them or treat them as calibration offsets.

[Detailed pinned ReCore audit](https://github.com/DDex89/recore-sbec3/blob/e919251fdc800c2d0ca603ea68405af3888f0330/patches/spark/v2/INTEGRATION_GATE.md) (private ReCore repository). No stock executable or XDF calibration changes.

### Local exact-ROM follow-up

On 05293013AC, seeded bytes $F8092–$F8097 contributed to NvChecksum. Isolated execution of the reset branch and clear loop preserved the seed with the warm marker and cleared it with the cold marker. Calling ClearFaultHistoryAndCurrentState also cleared the six bytes. The reset test isolates those instructions from peripheral initialization. It leaves the source of a nonzero value during normal operation open.

FreezeFrameSelect on 05293013AC reads eight pointers from the Bank 1 list at $1F144 before its zero terminator. The final three pointers are $3BFC, $3C06 and $3C74. Isolated execution cleared a matching freeze frame for each of the eight IDs, preserved a nonmatching frame on that list path, and cleared a nonmatching frame for the direct row $F01A. On 04887050, three selected rows each cleared a matching frame and preserved a nonmatching one. These tests do not establish that a given row is reached from a stock drive cycle.

The final ObdFaultAging row's first word is $0042, and the Bank 1 byte at $10042 is $17 in both exact ROMs. The effect on reachable fault history still depends on the caller state.

An additional exact-ROM scan of decoded instructions found no fixed Z-relative or fixed absolute store covering $F8092–$F8097 in 05293013AC. The scan included word overlaps and fixed MOV destinations. It leaves indexed and pointer-computed writers open.

The aging search only follows the fault descriptor when its attribute has bit 3 set. The last row compares against $17 in both stock ROMs, but fault ID $17 has attribute $03. An isolated test of $17 took the earlier branch to mark the freeze frame for update and advance its counter. An eligible nonmatching ID reached the final read and left the counter unchanged. With a stable fault ID and stock table, the final row cannot match. The separate cleanup loop at count $50 has its own row and status guards.

A bounded trace of an earlier match (fault ID $77) reached the secondary-word load with YK still zero. 04887050 read $05E0 from Bank 0 at $0F10A, where the corresponding Bank 1 field is $00C2. 05293013AC read $2901 from Bank 0 at $0F110, where the Bank 1 field is $00CA. The trace stops before the subsequent Z-relative read. The resulting physical access and effect in a running ECU are unverified. CPU16's LDY loads the low 16 bits of Y and leaves YK unchanged (CPU16 Reference Manual, Table 5-26). [Reference manual](https://www.nxp.com/docs/en/reference-manual/CPU16RM.pdf)

In the 05293013AC F01A caller slice, ObdFaultProcess clears a nonmatching frame when primary status bit 4 is set, bit 5 is clear, and Scratch4 bit 7 is clear. Five cases cover the clear and the blocking controls. The F01A row has attribute bit 7 clear, so ObdResetInit skips its clear branch. The aging cleanup starts at F0A6 and does not visit F01A. The stock monitor sequence producing the seeded status at the caller is still open.

All four ConditionTable predicates ran locally against the masks and thresholds from the stock lists. There were 773 isolated cases for 04887050 and 768 for 05293013AC. The tests cover all-clear and all-set masks and strict unsigned comparisons above and below the threshold.

### Stock monitor gating and history producers

F01A is the second-bank catalyst row for 05293013AC. Selector $0006 dispatches to $1B9A6, and the primary status is MonStatusCatBank2 at Z+$00B4. The option record at $1F5D4 requires $032C.5, which is clear in stock. Six exact-ROM cases initialized the status with bit 7 set or clear. ObdRecordFlags cleared bit 7 in every case and the stock row scheduler skipped the monitor. The previously demonstrated direct frame-clear behavior requires a status already admitted to ObdFaultProcess. Stock re-arm and intact row state exclude that predecessor. A whole-vehicle trace and possible indirect status changes remain unverified.

ReportFault was run for all 208 aligned descriptors in each of 04887050 and 05293013AC with empty and primed pending states, for 832 calls. The history bit was set in 122 and 114 cases respectively. No tested 05293013AC call wrote $F8092–$F8097. The 80-byte EepromReadInit restore loop for 05293013AC also completed in the simulator with a successful mocked byte service. It left those six bytes intact. Other computed writers and asynchronous state remain open.

The earlier match in 04887050 uses bit 1 of PurgeVaporEstimate at $F85E0 to decide whether to advance the freeze-frame counter. Two isolated calls seeded that byte and the descriptor-selected status byte with opposite bit values. The counter followed PurgeVaporEstimate in both cases. This confirms the effect on the isolated 1996 path. The corresponding 1997 trace remains bounded before the computed read and its physical effect is unknown.

See [stock bench validation](sbec3-bench-validation.md) for the verified reset configuration, local exception coverage and evidence to collect on the available boards.

### Verified software paths and bench limits

On 04887050 and 05293013AC, each of 17 FaultListAdd cases covered a possible first match, empty slot or full window. Accesses stayed within the corresponding 11-byte list window (apart from the call stack). All 208 aligned ReportPass rows per ROM were tested with a primed pending expiry. Each path left the history bitmap intact. On 05293013AC both paths exclude $F8092–$F8097. These results close the regular list and report/pass producer checks for aligned stock descriptors and intact register state.

EepromReadInit was traced on 04887050 (51 byte destinations), 05293013AC (80), 05007038 (88) and 05293148AA (88). A supplied byte service modeled a successful restore and a carry-set failure at every possible read position, for 311 cases. Every failure left the failing and subsequent destinations untouched. The 1997 history padding, the 128 KiB ReCore RAM candidate on 04887050/05293013AC, and the two watched family C latch bytes were preserved in their respective cases. The tests stop before QSPI startup and leave peripheral behavior, other computed writers and asynchronous ownership open.

### Computed OBD record destinations

All 13 aligned ObdRecordClear entries per ROM were executed on 04887050, 05293013AC, 05007038 and 05293148AA. Each call zeroed exactly the three byte destinations selected by its secondary descriptor and balanced the stack. The four ROMs each have 16 distinct secondary clear destinations. The protected domains for this run were the 128 KiB ReCore candidate Z+$05F2–$05FF on A/B, history padding Z+$0092–$0097 on 05293013AC, and Z+$00B6/$02CF on the family C ROMs.

ObdResetInit preserved the applicable protected domain in 364 isolated cases per ROM (13 individual rows, seven primary status values, and four secondary counter values). ObdRecordFlags and clean-state ObdResetInit also preserved those bytes. The run covers these descriptor-driven paths with intact CPU state. An additional 1,248 cases per ROM covered every pair of rows with status $02/$22 and counter 0/3 on each row. All preserved the protected bytes. Larger combinations, other computed writers and asynchronous interrupt overlap remain open.

### Readiness publication and pass-side writes

On each of four exact ROMs, all 256 values were supplied to each of 13 primary status rows one at a time. The A/B routines at $1F63E/$1F646/$1F6CE and $1F6A6/$1F6AE/$1F778 gave 9,984 calls per ROM. The family C routines at $1FC8A/$1FD34 gave 6,656 per ROM. Excluding the stack window, observed writes stayed within ReadinessIncomplete, DiagStatusFlags, the three MonStatusBits bytes and, where used in A/B, Scratch2. The 33,280 calls preserved the relevant 1997 history padding, family C latch bytes or A/B candidate RAM.

For ObdFaultProcess, all 13 stock descriptors were also tested with an intact primary X/Y pointer pair and completed pass-side status $40/$50/$60/$70. Across 208 calls the primary record was written and the protected bytes were preserved.

### Freeze-frame capture and misfire aging

On 04887050, 05293013AC, 05007038 and 05293148AA, 2,188 isolated FreezeFrameCapture calls covered priority and duplicate-ID guards, live and saved inputs where applicable, and all 256 raw coolant values on both stock thermistor curves. A higher priority with a duplicate ID updates only the priority byte. A full capture writes the 14-byte frame and the LookupResult byte at $F83B0, $F82FE or $F8627, respectively. The frame spans $F80CF–$F80DC on 04887050, $F80D7–$F80E4 on 05293013AC and $F8100–$F810D on both family C images. Four FreezeFrameClear calls zeroed their frames. Four family C FreezeFrameStore calls at $1F71A checked the ID match, which clears the frame. All these calls preserved the watched history, candidate RAM or latch bytes.

ObdMonitorMain calls MisfireFaultRecord before ObdFaultAging on all four images. In 44 isolated calls, the threshold path took effect with a pending freeze-frame fault, both MIL guards clear, and the low seven age bits at $28. It cleared the frame and ran ClearFaultHistoryAndCurrentState, which zeroed $F8092–$F8097 on 05293013AC. Its descriptor loop cleared bit 5 in 13 primary status bytes and bit 3 in six secondary bytes per ROM. On family C the subsequent MonitorFlagsClear also zeroed $F80B6 and $F82CF. Other tested misfire branches preserved the watched bytes, and all 44 calls preserved the ReCore candidate on A/B. The simulator used supplied inputs and intact descriptors. It leaves full drive-cycle reachability, untested producers and interrupt timing open.

Run `python research/audits/stock/stock_freeze_frame_audit.py` with the four stock ROMs in `roms/`. [Regression script](../../research/audits/stock/stock_freeze_frame_audit.py)

### Failure-side writes with stock descriptors

ObdFaultProcess was executed with a pending test failure, the aligned primary row in X and its RAM status pointer in Y. The 15,568 isolated cases cover all 13 rows on each ROM, combinations of status bits, MIL and condition gates, and the drive-valid gate where present. They include empty and occupied pending slots, a count one short of its threshold, an already-current fault, and selector inputs that exercise multiple reports in one call.

The 13,568 calls to ReportFault in that grid selected aligned rows in the stock FaultTable. Outside the call stack, writes stayed in the row-selected primary and secondary status bytes, selected fault-bit bytes, pending/list state, diagnostic and freeze-frame state, and the documented working bytes. The 05293013AC row $F056 sets bit 7 at $F870E through ObdFaultCondition. The trace counted this as a data write, separately from stack pushes. On all applicable ROMs the cases preserved the 1997 history padding $F8092–$F8097, the A/B candidate RAM $F85F2–$F85FF, and family C latches $F80B6/$F82CF. These checks use seeded routine entry states and leave caller reachability, other routine families and asynchronous timing open.

Run `python research/audits/stock/stock_obd_failure_audit.py` with the four stock 128 KiB ROMs in `roms/`. [Regression script](../../research/audits/stock/stock_obd_failure_audit.py)

## Memory read and RAM download commands

Stock 04887050 and 05293013AC (also checked on 05293148AA). Moved from the ReCore bench validation
notes on 2026-12-21; the bench procedure that uses these commands stays in ReCore.

**`$26` memory read.** The request is `26 BB HH LL`: bank `BB`, then the address high and low
bytes. Banks `$00` and `$01` read flash, bank `$0F` reads RAM and registers; other banks get no
answer. The command does not check the security unlock and writes nothing outside the SCI request
state. Every received byte is echoed, then the answer byte follows. `BusDataRequest` handles the
request in the main loop, so one answer takes about one main-loop pass (about 12.5 ms) after the last
byte. The same command reads flash, one byte per request.

| ROM | Handler | Receive / dispatch |
|---|---|---|
| 04887050 | $133E0 | SciRequestReceive $129BA, BusDataRequest $12D28 |
| 05293013AC | $16600 | SciRequestReceive $15B8E, BusDataRequest $15EFC |

`research/audits/stock/stock_sci_memory_read_audit.py` runs the stock receive and dispatch code
of both ROMs and of 05293148AA in the CPU16 model with a synthetic SCI register block: 14 RAM bytes,
two seed values each, unlock bit clear and set (56 requests per image) all answered with the echo
and the seeded byte; bank $02 got no answer, a bank $00 read returned the flash byte, and RAM writes
stayed in the SCI request state (local run 2026-12-01, no CI). `tools/sci_peek.py` sends only this
command through a ChryslerScanner.

**`$2B` / `$2C` unlock.** `$2B` returns a 16-bit seed from TCNT with a checksum. `$2C` takes the key
and a checksum; the code accepts key = seed × 4 + $9018 (16 bits) and answers $00. A wrong key
answers $01 and blocks further keys for about 10 s (100 passes of the 100 ms phase; answer $02);
after three wrong keys every key gets $03 until the next reset. A checksum error answers $02.

**`$1F` RAM write.** After the unlock, `$1F index value` writes one byte at $F8700 + index and
answers $E5. This is the stack page (SP starts at $87FE and grows down). In the model, seed $1234 →
key $D8E8 unlocked, 51 pattern bytes were written at $F8701..$F8733 and read back with `$26`.
Reset clears RAM up to $8700 on 04887050 and up to $8726 on 05293013AC, so only on 05293013AC does a
reset also clear $F8700..$F8725. `$20` (`DiagRunRamCode`) executes code from this page after its
checksums.

## Documentation audit checklist (TODO 118-120)

Cross-project quick pass, 2026-12-20 (ReCore dinofuel-128k, neon-sbec3-firmware, turbonator-wiki 9b60711). Scripts were run locally and not committed; generated catalogues are excluded because they are produced from the annotations.

| Check | Scope | Result | Status |
|---|---|---|---|
| SCI, CCD, bus and QSPI names followed by a $ address in prose | Markdown of all three repositories, DokuWiki pages | 16 pairs flagged; all are option-byte addresses next to their readers (05269854), RAM operands next to a routine name, the bank 1 data block before SciRequestReceive, QSPI register addresses or a fault descriptor address. No wrong address. | done |
| Such names in prose missing from the annotations | same | none for SBEC3 | done |
| Bit meanings of SCI/CCD/bus flags | flag bytes | checked in the per-family row below | done |
| Bit meanings of SCI, CCD, bus and diagnostic flags, per family (2026-12-21) | bit instructions (BSET/BCLR/BRSET/BRCLR) on every flag byte of 04887050, 05293013AC and 05007038, compared bit by bit with 05293190AC: for each bit with a carried-over text, which routines use it here and in the reference; a bit whose reference routines use another bit here is reported with that bit | The bit texts are carried from the reference, but the bit layout differs on the 128 KiB images. SCI/bus/diagnostic bytes with wrong or stale texts: BusMsgFlags (A/B/C: "$B2 sent, answer awaited" is bit 4 here, set by BusTxStart and cleared by Irq4BusHandler; bit 1 is a CcdReceive state, on C also SecurityExchange; bit 2 unused); DiagRamFlags bits 7-4 (session type 2 and key bits: unused on all three, there is one RAM session); SciLogFlags bit 1 (A/B: not an SCI log bit but set at Reset and cleared by Isr_GPT_IC1 on the first crank edge after MonStartDelay, read by CalcEngineRpm and CamSensorMonitor; C: unused); EventSparkFlags bits 7, 6, 0 (bus spark report bits: unused on all three); IacAcFlags bits 3-0 (bus A/C request bits: unused on A/B; on C bit 1 is set by BusRpmHold, bit 0 unused); FuelLevelFlags2 (A/B: bus level received is bit 5, sender fault reported is bit 6, bit 1 is set by BaroUpdate and read by the brake, MAP, P/N and idle monitors, bit 2 set at Reset and read by IdleRpmMonitor, bits 7 and 0 unused; C: bits 4 and 3 unused, bit 6 a second FuelSenderMonitor state); ControlFlags944 (A/B: bit 7 CruiseLampOutput, bit 1 MilRequestControl, bit 0 MilLampOutput; C: bit 1 ChargeLampRequest, bit 0 MilLampOutput, bit 7 unused; the texts describe the reference DiagModeInit, ActuatorTestMain and StarterCut bits); DiagStatusFlags bit 3 (A/B: set by ObdMonitorRecords with ControlFlagsC39 bit 4, read by MilRequestControl, not by MisfireCount). The same check flags other bytes outside SCI (36 bytes and 58 bits on 04887050, 30/48 on 05293013AC, 24/37 on 05007038 in total, for example AcPressureFlags, CatMonFlags, EgrMonFlags, IdleFlags5, MisfireFlags, O2ResetFlags, O2TestFlags, SpeedCtlFlags, TMSK1/TMSK2); some of these are routines that use several bits and need reading before a text changes. Update, same day: done (owner approval): family texts written in neon-sbec3-firmware 9fa9365, 6895988, e796084 and mirrored here; `tools/flag_xref.py --all` reports both an untouched bit with a carried text and a moved layout (44de99c). Written from the code: the SCI/bus/diagnostic bytes above; 86 bits that no instruction touches marked "not used in family X" with the reference text kept in brackets; SensorFaultFlags of A/B as built by SensorFaultCollect from the fault bitmap (new name for the mis-carried EmptyHook10898 at A $1B8AE / B $1E1CA; A: bit 7 P0117/P0118, bit 6 P1297/row $26, bit 5 P0107/P0108/P1296, bit 4 P0122/P0123/P1295; B: bit 7 coolant, 5 MAP, 4 throttle, 3 air temperature); IdleFlags5 bits 6/7 swapped on A/B; MisfireFlags4 shifted down one bit on A/B (bit 7 is the rpm-limit hold of reference MisfireFlags5 bit 0); FuelModeFlags bit 6 on A/B/C set by WotModeDelay (WOT above the speed limit, waits for WotDelayTimer); MonitorDisableFlags on C (bit 3 fuel empty at $2BEB, bit 2 fuel window, bits 5-4 unused); ControlFlags943 bit 7 on A/B is a speed control output; ControlFlagsC39 bit 2 unused on A/B/C. Closed the same day (neon 4bb11e6, af3ad6a): family A/B EGR monitor (EgrMonFlags, MonStatusEgrFlow, O2ResetFlags 5-4; A $158AE renamed EgrOutputControl, it drives the EGR output and the two monitor phases), catalyst CatMonFlags and LDP LdpFlags2 (on B their RAM bytes $0217 and $02B5 were unnamed and are now named), O2TestFlags (learn-cell reset bits 5-4, edge latch bit 3, monitor-done bits 1-0), MonStatusPurge.1 unused on A. `flag_xref --all` now reports 0 layout items on A/B/C. ControlFlags943 bit 5 on B, O2TestFlags bit 2 and EgrMonFlags bit 1 were written from the code with the per-family bit texts (2026-12-31/2027-01-01: 0 bits used without a text on the 128 KiB images). 05269833AH: its 12 layout items were resolved on 2026-12-22 (ObdRec65B/Tcc65C at $065B/$065C, LdpFlags3 kept, hand texts in annotations/hand/05269833AH/bits.json, see TODO.md); its remaining bits without a text are part of the 256 KiB bit texts. | done; open items listed |
| SciLogFlags bits 0-3, all families (2026-12-27) | `SciLogReceive` of every source image; the A/B tables checked by `tools/sci_tables.py --check` (557/557/558 requests on 04887050, 05293013AC, 05269854) | 128 KiB A/B/C and 05269854: `$F4` sets bit 0 (requests through table F4), `$F5` bit 3 (table F5), `$F6` bit 2 (the next byte is the RAM index for SciRxIndex); `$F2` and `$FE` clear bits 0, 2, 3; bit 1 is not touched there (A/B and 05269854: the crank start bit of Isr_GPT_IC1, Reset, CalcEngineRpm and CamSensorMonitor; C: unused). The texts said bit 0 = `$F6`. 256 KiB 05293190AC, 05269833AH/AI, 05032017AA: `$F6` bit 0, `$F4` bit 1, `$F5` bit 2, `$F3` bit 3 (tables F4 $379FC, F5 $37BFA, F3 $377FE on 05293190AC). Texts corrected in annotations/bits.json, the hand files of 04887050, 05293013AC, 05007038 (also its SciLogReceive note: $0E17A is the F4 list, $0E378 the F5 list), the six 128 KiB ports and 05269854; sources regenerated, byte-identical; `tools/flag_xref.py --flag SciLogFlags` ok on six images | done |

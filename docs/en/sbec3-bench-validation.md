# SBEC3 stock bench validation

Russian version: [../ru/sbec3-bench-validation.md](../ru/sbec3-bench-validation.md).

The first pass uses stock firmware on an isolated bench, with no firmware writes and no powered injector or ignition loads. The ROM archive is enough for CPU16 instruction tests. A physical capture applies to the firmware and board identified in that capture.

| Hardware available | Highest-value first pass | Evidence that stays open |
|---|---|---|
| Exact 05293013AC | Establish reset-to-first-normal-SCI baseline and collect any naturally occurring reset or exception observation. With suitable trace, correlate execution milestones with external timing. | Hardware response to the aging read remains unknown unless an ordinary run reaches it and there is adequate board-level evidence. |
| Exact 04887050 | Use the same baseline and capture format. The simulated aging read for this ROM lands in SRAM. | Board behavior of 05293013AC remains open. |
| Only a different 128 KiB SBEC3 | Use the unit for capture setup. Compare PCB revision, MCU marking and ROM ID before using any timing as reference evidence. | Both exact-target board outcomes remain open. |
| Only 256 KiB SBEC3 or no ECU | Run exact-ROM local fixtures. Keep physical results pending. | Board mapping and timing for the 128 KiB targets remain open. |

## Evidence to record

1. Record controller part number, PCB revision and MCU marking if visible, installed ROM identifier and SHA-256 when a verified read-only image is available. A housing label alone does not establish firmware or PCB identity.
2. Start with passive observation. Record the conditions at power-up, the reset reference, and the first normal diagnostic response when it is observable. Record which channels share a timebase and their sampling resolution. Record clock or bus signals only when the board and probe access are known. Keep stimuli and calibration consistent across controllers.
3. Distinguish external timing from internal execution evidence. Reset and SCI edges can time the external response. A stack depth, specific IRQ overlap or memory access needs suitable CPU state or bus evidence. Use a known compatible read-only trace method if available. Do not infer an internal event from an external gap alone.
4. Keep the stock comparison separate from experimental integration. Begin from the known stock image, record the complete initial state and report the observed interval. Use model tests for conditions that available hardware cannot observe. Avoid forced memory accesses, diagnostic writes, active fault injection and cross-flashing variants for this pass.

## Local results

The 2026-11-29 recheck reproduced all eleven archived ROMs in both repositories. The four additional variants also passed fresh annotation porting and assembly. The eleven stock XDFs passed with five known axis warnings. The regenerated SRAM inventory and computed-access list matched the published exports byte for byte. [Diagnostic symbols](diagnostic-symbol-canonicalization.md) · [TunerPro validation](tunerpro.md) · [A/B RAM map](ram-map-128k.md)

Exact-ROM decoding pinned 31 nominal reset register values on each target. Under those values, the 04887050 earlier-match aging address is in SRAM. The 05293013AC address is outside the nominal SRAM and enabled external chip-select windows. The firmware's vector and exception prefix also passed isolated tests with supplied frames. The local tests establish the programmed map and firmware response to an already supplied frame. The board response, acknowledgements, interrupt arrival time and real frame contents remain unmeasured. [NXP M68HC16 Z-series manual](https://www.nxp.com/docs/en/data-sheet/MC68HC16ZUM.pdf)

For ReCore release evidence, the remaining artifacts are a stock timing reference on the available board, then independently reviewed RAM ownership, stack coverage and compatible DinoFuel V2 / Spark V2 integration traces. Report the observed stack maximum with its exact scenario. A global bound also requires coverage of unobserved states and nesting.

A compact capture record should include ECU/PCB/MCU identification, ROM hash, stock or experimental status, test scenario, inputs and initial state, timebase and sample rate, capture filename, observations and unresolved assertions.

## External protocol references

- **CCD capture and framing.** Chrysler manual PF-8219 describes 7,812.5 baud, frame boundaries, bus bias and termination. Its description of the CCD transceiver's SCI host interface applies to the microcontroller-to-transceiver link. The bench checklist uses SCI for the PCM diagnostic link. CCDLibrary provides monitor and filter examples for an Arduino Mega with a CCD transceiver. [Chrysler PF-8219 manual](https://chryslerccdsci.wordpress.com/wp-content/uploads/2020/05/880586-ccdbususersmanual.pdf) · [CCDLibrary examples](https://github.com/laszlodaniel/CCDLibrary/tree/master/examples)
- **CCD reference trace.** The local CPU16 check seeded telemetry values from the published trace and scanned all 128 transmit slots on each of `04887050`, `05293013AC` and `05293190AC`. On each ROM the stock RAM transmit queue reproduced frames `$E4`, `$24` and `$8C` byte for byte, including the additive checksum. This verifies the queued bytes in the model. Measuring wire timing and reception remains part of bench capture. [Published CCD trace](https://chryslerccdsci.wordpress.com/2019/09/29/replaying-ccd-bus-messages/) · [Local reference check](../../research/audits/stock/stock_bus_reference_audit.py)
- **SCI scanner log.** The high-speed SCI example contains millisecond timestamps added by the scanner and shows how it presents returned values. Use it for offline log parsing. Capture the PCM line directly for wire timing and use the exact ROM to identify its addresses. [High-speed SCI log](https://chryslerccdsci.wordpress.com/2019/09/27/sneak-peek-into-the-high-speed-realm-of-the-sci-bus/)
- **PCI/J1850 VPW.** The stock `Options032E.2` selector chooses PCI on `05032017AA` and CCD on `05293190AC`, `05269833AH`, `05269833AI` and `05269834AJ`. The two 128 KiB bench targets above use CCD and diagnostic SCI. For the PCI bench target, J1850VPWCore offers a receive-only initialization and implements the wire CRC-8/SAE-J1850. The PCM's internal QSPI receive buffer has its own additive checksum. Identify the bench board before choosing the physical interface. [Local ROM check](../../research/audits/stock/stock_bus_reference_audit.py) · [J1850VPWCore source](https://github.com/laszlodaniel/J1850VPWCore/blob/main/src/J1850VPWCore.cpp)
- **DRB III metadata.** DRBDBReader can inspect an external `database.mem` offline and obtain field offsets, scales and units from a matching module profile. The reader repository does not provide that database. Verification against the exact PCM profile is pending. [DRBDBReader](https://github.com/MWisBest/DRBDBReader) · [Conversion record format](https://github.com/MWisBest/DRBDBReader/blob/master/DRBDBReader/DB/Records/DADRecord.cs)

## CCD receive and completion in the CPU16 model

The four family A/B ROMs passed 56 ordinary body-status sequences,
224 supplied IRQ4 byte entries and 80 supplied IRQ2 completion entries.
The test followed the stock vectors and the real foreground call to
CcdReceive. IRQ4 set CcdBusFlags.5 during ordinary reception and staged
each byte. IRQ2 cleared the in-progress state and published a receive
buffer only when length and additive checksum matched. Short or
bad-checksum frames left the foreground timeout and body state intact.

When both accepted buffers were ready, CcdReceive emptied buffer 2
before buffer 1. In the two-message cases this let the earlier message
in buffer 1 supply the final body-status value. A third message with
both buffers occupied preserved the two queued frames. The A-family
buffers start at $F844C/$F8452 and the B-family buffers at $F8466/$F846C.
The tests supply already-accepted interrupts and bytes. Physical
delivery, frame spacing and arbitration remain bench items.

Run `python research/audits/stock/stock_ccd_receive_audit.py` with
`04887050.bin`, `04887051.bin`, `05293013AC.bin` and `05293014AC.bin`
in `roms/`. [Exact-ROM receive audit](../../research/audits/stock/stock_ccd_receive_audit.py)

### Engine-off time and transmission status

The same four ROMs passed 192 engine-off time cases for CCD $A9 and
64 transmission status cases for $A1. For $A9, CcdReceive clears the body
timeout and stores the received byte. It updates the separate accumulator
once while EngineOffTimeStart is below the stock $32 threshold and
FuelModeFlags2.0 is clear. It adds EngineOffTimeStart to that accumulator
with saturation at $FF. With two queued $A9 frames the older frame supplied
the final received byte and the accumulator updated once.

For $A1, CcdReceive clears the transmission timeout and FaultSet0D.0 (P1698; named BusModuleFlags before 2026-12-20),
then stores the first payload byte in BusIdleByte. The second byte's $08
branch takes priority over $10 when both are set. The resulting gear flags
and shift delay also depend on the local in-gear bit in DriveFlags. The
test supplied both local states on each ROM. Frame cadence, equipment
availability and gear-state timing are still bench observations.
[Exact-ROM receive audit](../../research/audits/stock/stock_ccd_receive_audit.py)

### Single-byte messages $02 and $DC

The four A/B ROMs passed all 256 payload values for each of $02 and $DC
through IRQ4, IRQ2 and CcdReceive. In the 2,048 cases, $02 stored
`(payload & 7) * $24` at $F8467 in family A and $F8481 in family B.
Family B also cleared the transmission timeout at $F847B. The family A
timeout stayed at its starting value. $DC copied the complete byte to
BusFlags9CE at $F8469/$F8483 and preserved both timeout bytes in both
families. The exact-ROM test establishes storage and scaling. Physical
interpretation of the $02 payload remains open.
[Exact-ROM receive audit](../../research/audits/stock/stock_ccd_receive_audit.py)

## Spark compare and force-output boundaries

### Timer reference and capture fields

All four A/B ROMs program `SYNCR=$7F80` and `TMSK2=$12` on startup.
The stores are at $0C77A/$0C8F2 in family A and $0C87A/$0C9F2 in
family B. Three stock register-check slices per ROM restored the
GPT divide-by-16 setting for all 256 starting values of TMSK2,
for 3,072 CPU16 cases. With a 32.768 kHz reference and a locked PLL,
the calculated system clock is 16.777216 MHz, one TCNT count is
0.953674 µs, and the counter wraps every 62.5 ms. Use the measured
timebase for the identified board. *Update 2026-12-24:* the SCI rates,
the rpm constant and the misfire segment dividend only fit a 31.25 kHz
reference, so 16.000 MHz, one TCNT count 1.000 µs and a wrap every
65.5 ms ([fcc-crosscheck.md](fcc-crosscheck.md#the-system-clock-is-16000-mhz-not-16777-mhz));
the model tools use 16.000 MHz since then. The first bench run with a
stock 128 KiB ECU settles it: the coil dwell of B1 at constant speed is
4.250 ms at 16.000 MHz and 4.053 ms at 16.777 MHz (an SCI bit time,
128 against 122 µs, works too).

**S02 A/B evidence identity reconciliation (2026-12-05).** The linked ReCore audit (blob `8633fe52530456c77bf66df0ba9522ee24d489ba`) identifies four images: 04887050, 04887051, 05293013AC and 05293014AC. The current stock catalogue lists a fifth A/B image, 05269854, whose separately published [GPT-TIMING-01](../catalogue/05269854.md#gpt-clock-and-selected-tcnt-path-timing) provides selected divider evidence. Thus all five currently catalogued A/B identities have a documentary reference for the nominal divider, but the original four-image audit is not a five-image audit. This reconciliation adds no execution cases and does not establish physical clock frequency or broader synchronization coverage.

**S02 nominal timebase reconciliation (2026-12-05).** The values above agree with the stock and ReCore architecture documents and the selected 05269854 GPT report. The nominal arithmetic gives 1,048,576 TCNT counts/s and 0.95367431640625 us/count, conditional on the documented reference frequency and locked PLL. The architecture documents are related evidence, not independent hardware measurements. The existing selected A/B evidence must not be generalized to C–G without separate revision evidence. No additional execution or physical qualification is claimed; S01 remains active. See the [common research register](https://github.com/DDex89/ECU-Test-Bench/blob/main/profiles/ECU_RESEARCH_REGISTER.json) (private bench repository).
[Clock check](../../research/audits/stock/stock_gpt_clock_audit.py) · [NXP manual §§D.2.3 and D.8.12](https://www.nxp.com/docs/en/data-sheet/MC68HC16ZUM.pdf#page=447)

| Evidence available | Fields to capture |
|---|---|
| External signals on a common clock | Crank and cam references when available, both logic-level ignition outputs, channel mapping and polarity, sample rate and timestamp uncertainty. Record time from the reference to each ignition edge and time between the two edges of each logic pulse. |
| Suitable read-only internal trace | TCNT samples and GPT prescaler, interrupt source and entry/RTI timestamps, TOC3/TOC4 and TFLG1 accesses, and CFORC write timestamps. Mark which internal events can be correlated with the external trace. |

A logic pulse gives command timing. Coil current and energy require
loaded measurements in a later session. A pin edge alone cannot identify
an IRQ entry or distinguish a timer match from a forced compare.
CFORC force bits read back as zero, and a forced compare does not set
the compare status flag.
[NXP manual §11.8.3.2](https://www.nxp.com/docs/en/data-sheet/MC68HC16ZUM.pdf#page=278)

### Stock compare decisions

On 04887050 and 05293013AC, the first IC1 phase checks the lead compare
against TCNT after subtracting $007F at $04A30. On its late path the
firmware loads the event timer word into the output compare and checks
it against TCNT again at $04A58. This second decision can request a
further CFORC write. Later IC1 phases also have separate signed TCNT
checks. Supplied counter sweeps exercised $04C76, $04E86 and $04ED0.

At $04CE2 and $04EC4 the two ROMs keep the already programmed compare
if `(new word - programmed word) & $FFFF` is below $0040 and $0010,
respectively. The signed checks at $04CEE and $04ED0 then use the word
actually in the compare register to decide whether to write CFORC.
Tests of both output channels captured the compare, CFORC and TFLG1
writes. A correction could change the force decision while preserving
the replacement decision. These slices use a supplied TCNT value and
start after the compare-channel selection.
[Compare replacement and force regression](https://github.com/DDex89/recore-sbec3/blob/dinofuel-128k/patches/spark/v2/timer_window_guard.py) (private ReCore repository)

Phase one also programs the other output compare at $04AA0 using the
event timer word, the low reference period and the other channel's lead.
On the route that reaches $04AF8, the firmware subtracts $007F and TCNT
from that compare word. The sign controls the additional CFORC write.
Four directed exact-ROM cases changed this decision while preserving the
earlier phase-one branch trace. Capture both channels when measuring the
phase-one comparison and force sequence. The audit exercised both outputs
in all three phases with supplied port, compare and timer states.
[Stock scheduling slices](https://github.com/DDex89/recore-sbec3/blob/dinofuel-128k/patches/spark/v2/stock_spark_prewrite_audit.py) (private ReCore repository)

The phase-two and phase-three replacement checks also depend on the
compare word left by a preceding phase. In 16 linked exact-ROM slice
tests, increasing the phase-one compare by one count preserved its branch
trace. The later phase used the same event word in both runs. At the
threshold, its unsigned difference decreased by one and the firmware
kept the programmed value. At zero, the difference wrapped to $FFFF and
the firmware replaced it. Both channels and both primary A/B ROMs
reproduced these effects with supplied capture states. Actual exposure
in running-engine traces is open.
[Linked phase regression](https://github.com/DDex89/recore-sbec3/blob/dinofuel-128k/patches/spark/v2/stock_spark_machine_guard_audit.py) (private ReCore repository)

The OC3 and OC4 handlers can carry the prior word forward. On the
qualified path they add `$109A + 8 * timing byte` to the current compare
word at $FF918 or $FF91A and clear the channel's output-mode bit. On the
tested bypass paths the compare word is retained. The actuator-test slices
instead write `TCNT + $0FA0` on a qualifying foreground pass. The
stationary-engine path in `OcOutputsReset` clears six words at
$F8824/$F8828/$F882C/$F8830/$F8834/$F8838 and leaves the two GPT compare
words intact. For bench correlation, record the OC3/OC4 update between
IC1 phases and the compare word entering the next phase when observable.
[Compare writer and retained-word audit](https://github.com/DDex89/recore-sbec3/blob/dinofuel-128k/patches/spark/v2/stock_spark_compare_provenance_audit.py) (private ReCore repository)

In the tested vector-to-RTI paths, phase four can change TCTL1 and write
CFORC while retaining both GPT compare words. IC1 entries that bypass
phase dispatch also preserved the words. Active phase one writes both
compare channels before any of its tested compare reads. Its long-period
bypass skips those stores. The tested Reset and CheckPowerDown control
sequences preserved both words through their CFORC writes. These sequences
show firmware register accesses with supplied inputs. Hardware reset and
coil edge timing require separate measurements.
[IC1 overwrite and bypass audit](https://github.com/DDex89/recore-sbec3/blob/dinofuel-128k/patches/spark/v2/stock_spark_terminal_overwrite_audit.py) (private ReCore repository)

Phase two can establish a fresh compare at $04CCC. In the tested stock
path, timed spark is enabled, the selected PORTGP bit is high, the
selected TCTL1 mode is clear and the signed event angle is below $30.
The routine then writes the current TCNT to that channel without reading
its previous compare. Both channels and both ROMs reproduced the
overwrite. The store at $04CA0 instead adds the lead to the prior compare
on its qualified path and can carry an earlier offset forward.
[Phase-two compare-store audit](https://github.com/DDex89/recore-sbec3/blob/dinofuel-128k/patches/spark/v2/stock_spark_compare_recovery_audit.py) (private ReCore repository)

The decoded address audit excluded 32 of 421 computed-store sites on
04887050 and 31 of 442 on 05293013AC from overlapping either GPT compare
word. The exclusion uses the low address word and includes both byte
lanes of a word store, so it holds for any upper address bank. In 64
vector-to-RTI IC1 captures, all 105 observed computed-store sites agreed
with the decoded bounds. Six of those sites, three per ROM, wrote the
reviewed GPT addresses. Remaining computed addresses and RAM-resident
code require separate coverage.
[Computed address audit](https://github.com/DDex89/recore-sbec3/blob/dinofuel-128k/patches/spark/v2/stock_spark_index_domain_audit.py) (private ReCore repository)

The four IC1 channel loads read a word from bank 0 at $04816 or
$04818. TPD/TBYK select the ROM bank for Y, and TZX gives X the same
upper bank as the live Z register. With the stock $F8000 Z base, the
two loaded X addresses are $FF91A and $FF918. Both selectors passed at
all four sites on both ROMs with varied incoming index banks. The full
IC1 captures exercised six of the eight site/selector pairs per ROM.
[ROM table and bank audit](https://github.com/DDex89/recore-sbec3/blob/dinofuel-128k/patches/spark/v2/stock_rom_table_store_audit.py) (private ReCore repository)

For a matched stock ECU, capture the relation between the crank
reference and the actual coil compare/force-output transitions, and
record elapsed time on the same clock reference. Use the exact ROM to
identify the branch and timer operands if they are observable. The
model controls use supplied counter values and give conditional
branch evidence. The dwell time and interval between a software
decision and the hardware compare remain bench measurements.
[Exact-ROM timer boundary regression](https://github.com/DDex89/recore-sbec3/blob/dinofuel-128k/patches/spark/v2/stock_spark_q4_adapter_audit.py) (private ReCore repository)

For the oxygen reset case, correlate `FaultSet17.5` and inactive
upstream status with the programmed OC4 compare and the coil edge.
Record when OC4 is accepted relative to the two delay-byte clears if
the matched ROM can be traced. The simulator exercised all four
instruction cuts with a supplied flag.
[Closed-loop reset evidence](reset-128k-context.md#closed-loop-oxygen-reset-and-oc4)

### S02 C–G clock-documentation coverage (2026-12-05)

A targeted documentation check covered seven stock image identities in families C–G. Five catalogue pages were readable; the remaining two identities were reviewed through their published comparison documents. Neither those seven documents nor the general image and revision overviews supplied explicit revision-specific absolute clock confirmation in the searched frequency terminology. This is a limited documentary coverage result, not proof that the clock differs or that evidence is absent elsewhere. A/B nominal calculations remain conditional; C–G applicability and physical clock verification remain open. No new ECU execution or test count.

| Family | Image | Reviewed document |
|---|---|---|
| C | 05007038 | [catalogue](../catalogue/05007038.md) |
| C | 05293148AA | [comparison](../diffs/05293148AA_05007038.md) |
| D | 05269833AH | [catalogue](../catalogue/05269833AH.md) |
| E | 05269833AI | [catalogue](../catalogue/05269833AI.md) |
| E | 05269834AJ | [comparison](../diffs/05269833AI_05269834AJ.md) |
| F | 05293190AC | [catalogue](../catalogue/05293190AC.md) |
| G | 05032017AA | [catalogue](../catalogue/05032017AA.md) |

### S02 manufacturer timebase reference (2026-12-05)

The manufacturer MC68HC16Z Series User's Manual (Motorola 1997), [section 5.3.2, printed page 5-7](https://www.nxp.com/docs/en/data-sheet/MC68HC16ZUM.pdf#page=113), defines the slow-reference system clock relation. Applying the previously documented A/B nominal configuration gives a multiplier of 512. [Table D-48, printed page D-73](https://www.nxp.com/docs/en/data-sheet/MC68HC16ZUM.pdf#page=447) confirms the selected divide-by-16 GPT ratio. Independently recomputed nominal values: 16,777,216 Hz system clock, 1,048,576 Hz timer clock, 0.95367431640625 us/count, 62.5 ms per 16-bit counter cycle. This confirms the manufacturer's arithmetic, conditional on the applicable MCU configuration, slow reference and locked PLL. It is not physical oscillator verification or C-G revision qualification. No new execution or stage advance.

### S02 reset versus configured timebase (2026-12-05)

The [Motorola MC68HC16Z Series User's Manual, printed p. 5-7](https://www.nxp.com/docs/en/data-sheet/MC68HC16ZUM.pdf#page=113) describes a different default power-on synthesizer configuration from the documented A/B operating configuration. At the same assumed 32,768 Hz slow reference, the manual's default yields 8,388,608 Hz by arithmetic, whereas the established configured nominal value is 16,777,216 Hz. These are distinct nominal states; neither establishes the actual board clock trajectory during startup. Do not apply the configured timer tick to the entire reset/startup interval without evidence that both the clock and timer configuration are applicable. No new runtime or physical evidence; C–G applicability remains open.

**Power-on reset qualification boundary:** [MC68HC16ZUM/AD, printed pp. 5-7–5-8](https://www.nxp.com/docs/en/data-sheet/MC68HC16ZUM.pdf#page=113) specifies that power-up reset release in the synthesizer-clock configuration is conditional on PLL lock. This is a manufacturer power-up condition, not measured board stabilization time and not proof that a software restart follows the same electrical reset process. Keep power-on, other hardware resets and software re-entry evidence separately classified. The nominal clock and GPT endpoint calculations remain unchanged. No new execution or physical measurement.

### S02 default and configured GPT arithmetic (2026-12-05)

Manufacturer manual MC68HC16ZUM/AD, printed pages [5-7](https://www.nxp.com/docs/en/data-sheet/MC68HC16ZUM.pdf#page=113), [D-72](https://www.nxp.com/docs/en/data-sheet/MC68HC16ZUM.pdf#page=446) and [D-73](https://www.nxp.com/docs/en/data-sheet/MC68HC16ZUM.pdf#page=447), confirms the default divider and configured divider relationships. Conditional on the slow 32,768 Hz reference, the MCU default nominal system clock is 8,388,608 Hz, GPT divider 4, nominal timer frequency 2,097,152 Hz and tick 0.476837158203125 us; its nominal 16-bit cycle is 31.25 ms. The documented A/B operating state has 16,777,216 Hz, divider 16, timer frequency 1,048,576 Hz, tick 0.95367431640625 us and cycle 62.5 ms. These endpoint calculations do not establish actual startup transitions, timer availability, physical clock, or C–G applicability. No new execution or global stage advance.

### S02 PLL lock evidence boundary (2026-12-05)

The manufacturer manual [printed page 5-7](https://www.nxp.com/docs/en/data-sheet/MC68HC16ZUM.pdf#page=113) distinguishes an output-divider change from changes within the PLL feedback loop. The former does not by itself require reacquisition of lock. Actual initial lock duration depends on the external reference and filter circuit. Retain separate evidence categories for nominal clock arithmetic, MCU specification and measured board startup. Do not infer a physical lock delay or startup trace from nominal endpoint frequencies. The previously documented reset and operating arithmetic is unchanged; no new execution, C–G applicability or hardware qualification is claimed.

**Reference-mode clarification:** The [manufacturer manual, printed pp. 5-7 and 5-8](https://www.nxp.com/docs/en/data-sheet/MC68HC16ZUM.pdf#page=113) describes different feedback/output-divider assignments for slow and fast reference MCU implementations. In particular, Y belongs to feedback in the slow-reference implementation but to output division in the fast-reference implementation. Interpret lock behavior in the context of the actual MCU implementation; nominal clock arithmetic alone does not establish the board mode or startup trajectory. The conditional endpoint calculations remain unchanged.

### S02 clock-source identity boundary (2026-12-05)

Manufacturer MC68HC16ZUM/AD, [sections 5.3.1–5.3.2, printed pp. 5-5 to 5-8](https://www.nxp.com/docs/en/data-sheet/MC68HC16ZUM.pdf#page=111), distinguishes slow-reference PLL, fast-reference PLL and direct external system clock configurations. The nominal 32,768 Hz and 4,194,304 Hz reference examples can both yield an 8,388,608 Hz default system clock. Agreement with nominal system-clock arithmetic therefore does not independently identify the oscillator or board clock-source mode. Record the installed MCU variant and board clock-source identity separately during physical qualification. Existing slow-reference arithmetic is retained as conditional, with no C–G generalization or additional execution claim.

### S02 nominal angular-resolution comparison (2026-12-05)

Reuse the [FCC nominal timebase record](https://github.com/DDex89/ECU-Test-Bench/commit/958ab456970f9f2cbff0746fa87801cdfb20b110) (private bench repository) and the SBEC3 A/B configured nominal clock above. At constant rotational speed, angular increment in crank degrees per timer count is `360 * RPM * tick_us / 60000000`. FCC tick is 2 us; SBEC3 configured nominal tick is 0.95367431640625 us.

| RPM | FCC deg/count | SBEC3 deg/count |
|---:|---:|---:|
| 850 | 0.010200 | 0.004864 |
| 3000 | 0.036000 | 0.017166 |
| 5500 | 0.066000 | 0.031471 |
| 6000 | 0.072000 | 0.034332 |
| 6600 | 0.079200 | 0.037766 |

The SBEC3 nominal angular increment is 52.3162841796875% smaller (ratio FCC/SBEC3 2.097152). This is quantization arithmetic only, not measured synchronization accuracy or a claim about actual engine operation, startup transitions, C–G clock applicability, or physical qualification. No new execution.

<a id="pre-bench-model-expectations-2026-12-23"></a>

## Pre-bench model expectations (2026-12-23, model at 16.000 MHz since 2026-12-24)

Expected values from the full-firmware CPU16 model (Reset, main loop, PIT and GPT interrupts, CPU16RM
instruction timing with one flash/CS2 wait state, `tools/cpu16_timing.py`, system clock 16.000 MHz:
1.000 us per TCNT count; the figures were rerun on 2026-12-24 after the clock was corrected from 16.777 MHz) on the vendored
NEON_420A_CANDIDATE_01 crank/cam pattern, for 04887050 and 05293013AC. They are model observations for
the stated inputs, not bounds; each scenario says what the bench can observe without a trace. Stock
firmware, no writes, unless the row says otherwise. Generated tables:
[interrupt timing and stack](irq-timing.md), [PIT tail at IP 0](pit-tail.md),
[spark events](spark-events.md).

| # | Scenario | Stimulus | Observe | Model expectation |
|---|---|---|---|---|
| B1 | Coil edge timing (checks the timing model and the spark arithmetic) | Pattern at constant 800, 3000, 6000, 7200 rpm; stock inputs (closed throttle), then part throttle (TPS about 2 V, MAP about 2.9 V) | Both coil outputs (logic level) and the crank signal on one timebase; SparkAdvanceD11 by SCI $26 (04887050: `26 0F 86 12`, 05293013AC: `26 0F 86 20`), signed half degrees | Falling edge = TDC - (D11 / 2 + 60 GPT counts = 60 us at that speed), within -0.12..+0.06 degrees; OC3 at the profile TDC 0/360, OC4 at 180/540; four falling edges per 720 degrees; dwell 4.250 ms (rise to fall) |
| B2 | Speed ramps | 1500 to 6000 rpm and back over 20 cycles, 800 to 7200 rpm | As B1 | Spark up to 3.4 degrees late while accelerating, up to 2.4 degrees early while slowing down (angle converted with the last reference period); dwell 3.3-6.0 ms |
| B3 | High-speed sync | 6800 and 7200 rpm for at least 30 s | CrankSyncFlags bit 7 by $26 (04887050 `26 0F 83 A1`, 05293013AC `26 0F 83 BB`), stored faults, missing coil edges | No sync loss, no cam/crank fault, no missing edge: the IC1 service chain keeps at least 262 us before the next reference at 7200 rpm; no IC1 overrun after sync in the model |
| B4 | Sync acquisition | Start of cranking from stop, 200 rpm then 800 rpm | Time from the first crank edge to the first coil edge | Not timed by the model in this form; during acquisition the IP 7 window of CalcEngineRpm's stopped path lasts up to 660-692 us and the IC1 handler up to 867-880 us (irq-timing.md) |
| B5 | Candidate RAM polling (option 2 step 2) | During B1-B4 and after scan-tool modes | $F85F2..$F85FF by $26 | $00 after Reset, no write in any model run |
| B6 | Stack watermark (option 2 step 3; diagnostic writes, only with the owner's approval) | Fill below the deepest expected SP, run B1-B4, read back | Lowest overwritten byte | Model lowest SP $F87AC (82 bytes below $F87FE); static envelope 138/140 bytes ($F8774/$F8772). The PIT tail at IP 0 is excluded by the stock IacChargeStep (y = 0); with a nonzero step the model came within 11 us of a second nested PIT at 16.000 MHz (it reached one at the 16.777 MHz assumed before 2026-12-24; pit-tail.md), the 202/204-byte case |
| B7 | Edited-calibration cases (needs a modified image: owner's approval first) | PartThrottleSpark and WotSpark at $7F; PT at $80 | As B1 | 63.5 degrees with the B1 relation up to 3000 rpm; at 800 rpm dwell cut to 0.88-1.72 ms; at 6000 rpm a second pulse of about 6 us up to 1.8 degrees after each spark; at 7200 rpm 2.9-6.0 degrees late (the stock scheduler keeps the spark on time up to about 56 degrees at 7200 rpm, spark-events.md); PT $80 gives the lower clamp (sign extension in CalcSpark) |

B1 is the first check of the timing model itself: if the measured edges keep the B1 relation, the
spark arithmetic and the GPT clock (1.000 us per count at 16.000 MHz) are confirmed on the board; an offset
that grows with speed points to the lead or the clock, a constant offset to the TDC of the pattern.
IC1 handler durations, masked windows and stack depth need a read-only trace or the watermark;
external edges alone do not show them.

## ReCore differential bench inputs

[ReCore stock/Q11 differential procedure](https://github.com/DDex89/recore-sbec3/blob/a1b413d604ae0099fb56d457a588b2b07cabc703/docs/en/sbec3-bench-validation.md) (private ReCore repository)

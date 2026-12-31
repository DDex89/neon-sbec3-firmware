# The errors of the FCC OEM Bugfix, checked in the SBEC3 (2026-12-24)

[Русская версия](../ru/fcc-bugfix-crosscheck.md)

The analysis of the 1995 FCC (neon-fcc-firmware, [stock findings](https://github.com/DDex89/neon-fcc-firmware/blob/main/docs/en/stock_findings.md))
found errors in that program that its [OEM Bugfix](https://github.com/DDex89/neon-fcc-firmware/blob/main/enhanced/oem-bugfix/README.md)
build repairs. Its TODO ("For the SBEC3 project") asks whether the 1996 program still has them. This page answers that
for every image with source here: family A 04887050 and 05269854, family B 05293013AC, family C 05007038 and 05293148AA,
and the 256 KiB images 05032017AA, 05269833AH, 05269833AI and 05293190AC. 04887051, 05293014AC and 05269834AJ have the
same bytes as 04887050, 05293013AC and 05269833AI in every routine named below.

Evidence: **[code]** read in the stock image; **[model]** the stock routine run in the CPU16 interpreter
(`tools/cpu16frames.py`) by `tools/fcc_bugfix_crosscheck.py`. Nothing was measured on a controller.

## Result

| FCC finding | In the SBEC3 | Images |
|---|---|---|
| 4: a step of knock retard is lost when the main loop steps the retard down while the crank interrupt adds a step | **Yes, the same error** [code, model] | all |
| 4: the start delay of idle control is lost when the crank interrupt sets it during the main loop's countdown | No counterpart: the idle control delays are main-loop only [code] | all |
| 6: scan tool command `$14 $4B` jumps past its table | No: both tables of `$14` hold exactly what the bounds let through [code] | all |
| 7: bit 7 of the second byte of CCD message `$A4` comes from a stale address | No: unused and always 0, on family C the A/C pressure flag [code] | all |
| 14: the freeze frame of a pending fault stays when the monitor passes, because the compare reads the wrong byte | **Yes, for the leak detection record of family A** [code, model]; the same routine has two other errors (below) | A (dormant on 05269854) |
| 14, other errors of the same routine | Family B erases the frame of any fault; 05269833AH erases at random (repaired in 05269833AI) [code, model] | B, 05269833AH |
| 16: an OBD-II service `$03` routine returns with the register the timer interrupt uses as I/O base changed | No: the only base is Z, and it stays $F8000 [code] | all |
| 17: the driveline shock retard is multiplied by what the map routine left in B, the lower row without interpolation (added 2026-12-31) | No: both lookup routines return the result in A and B, and the 3D lookup interpolates between the rows [code, model] | all |
| 18: when the crank interrupt sets the spark time again, the time goes into the multiplication with its high byte only (added 2026-12-31) | No: both spark time calculations multiply the full 16-bit time; at most 0.02 and 0.19 degrees from the exact product [code, model] | all |

## Knock retard step lost

KnockSample runs in `Isr_GPT_IC1`. When the knock signal is above the threshold it adds a step from KnockRetardStep to
the retard slot of the cylinder (KnockRetardSlot0-5) and, unless Options0325 bit 4 is set, copies the slot to all slots.
KnockLearn runs in the main loop (CalcSpark, IPL 0: see [isr_races.md](isr_races.md)) and steps every slot down by one
(every 32 passes on 04887050, MainLoopCounter against a calibrated mask; on 256 KiB images when KnockSampleCount reaches
its maximum):

    LDAA E,X      ; slot
    DECA
    BPL  ...
    CLRA
    STAA E,X      ; slot - 1

The interrupts are not masked. If IC1 adds its step between the LDAA and the STAA of a slot, the STAA writes the old
value minus one over it, and the step is lost for that slot. [code] KnockEnrichment, also in the main loop, does mask
them (ORP #$00E0) before it reads the slots; KnockLearn does not.

`tools/fcc_bugfix_crosscheck.py` runs the decay loop and calls the knock step of KnockSample at every instruction
boundary of the loop, with registers saved and restored as the interrupt does: [model]

| Image | Decay loop | Slots | Knock step in the model | Boundaries that lose the step |
|---|---|---|---|---|
| 04887050, 05269854 | $1D1C4-$1D1E4 | $F8376, 4 | 4, 8 | 12 of 30 |
| 05293013AC | $15326-$15346 | $F8390, 4 | 4 | 12 of 30 |
| 05007038, 05293148AA | $0A8C8-$0A8E8 | $F85A5, 4 | 8 | 12 of 30 |
| 05032017AA | $1F0D2-$1F0F2 | $F8DA5, 4 | 6 | 12 of 30 |
| 05269833AH, 05269833AI, 05293190AC | $1F0D2-$1F0F2 | $F8DAC, 4 | 4 | 12 of 30 |

With all slots at 10 and a step of 4 the slots end at 13 when the interrupt comes before or after the loop; when it
comes inside the read and write of a slot, that slot ends at 9. The window is three instruction boundaries per slot,
only on a decay pass and only while the engine knocks, so it is rare; the next knock adds a step again. It acts on the
spark (SparkEventCalc reads the slot of the cylinder in IC1), as in the FCC, where it is the only confirmed race that
does. `tools/isr_races.py` does not see it because the slots are accessed through X and E.

## Start delay of idle control

In the FCC the crank interrupt sets a countdown at the start-to-run transition and the main loop counts it down with a
load, decrement and store; a set in between is lost. The SBEC3 delays of idle control are written only by routines of
the main loop: IdleRunTimer and IdleRampDelay (IdleRpmTarget), IdleMapLearnDelay (IdleMapLoop), ShiftIdleDelay
(GearStateUpdate, IdleTargetControl, CcdReceive). [code] The one counter of the start that IC1 and the main loop share,
AfterStartSparkPass (spark, not idle), is in [isr_races.md](isr_races.md): increments between the read and the clear
are lost, so the after-start spark steps come a few events late.

## Scan tool command `$14`

BusDataRequest jumps into a table of four-byte jumps for the commands from `$10`. The `$14` handler sends a value by
number: `$40`-`$4B` through a second jump table, the other numbers through a table of RAM offsets ($FFFF = no value). [code]

| Image | Commands, table | `$14` handler | `$40`-`$4B` | Other numbers |
|---|---|---|---|---|
| 04887050, 05269854 | `$10`-`$2D`, $12700 | $12E3E | 12 jumps at $12778 | up to `$5B`, words at $128C0 |
| 05293013AC | `$10`-`$2D`, $158C0 | $16012 | 12 jumps at $15938 | up to `$63`, words at $15A84 |
| 05007038, 05293148AA | `$10`-`$2E`, $1A71A | $1AE66 | 12 jumps at $1A796 | up to `$66`, words at $1A8E2 |
| 05032017AA | `$10`-`$37`, $35000 | $357B6 | 12 jumps at $350A0 | up to `$69`, words at $35228 |
| 05269833AH/AI, 05293190AC | `$10`-`$36`, $35000 | $357AA/$357D4/$357E8 | 12 jumps at $3509C | up to `$69`, words at $35224 |

In every image the command table ends where the `$14` jump table begins, the `$14` jump table has exactly the twelve
jumps that the bound `$4C` lets through, and every word of the offset table is a RAM offset or $FFFF; the words after
the last number (`$0000 $0010 $1000`) belong to the next table in all families. The FCC error is not there.

## CCD message `$A4`

The two status bytes come from CollectBits descriptor tables (RAM byte, mask, bit). Bit 7 of the second byte: [code]

- families A and B, 256 KiB: the descriptor has mask 0, so the bit is always 0;
- family C: AcPressureFlags bit 2 (A/C pressure switch).

Bit 7 of the first byte is set from the manual transmission option. On family C and the 256 KiB images bit 6 of the
second byte comes from bit 0 of CatTemp6B1, which is a flag, not a temperature: the catalyst temperature monitor sets
it above CatTempOverheat and clears it below CatTempOverheatOff.

## Freeze frame of a pending fault

When a monitor record that had failed once (pending, record bit 4) passes, ObdFaultProcess clears the pending bit and,
if the fault is not confirmed (bit 5), calls FreezeFrameSelect; ObdFaultAging and ObdResetInit do the same for
unconfirmed records. FreezeFrameSelect should erase the stored frame (FreezeFrameClear) only if FreezeFrame01, the
fault number stored with the frame, is a fault of that record. For most records that is the byte at offset 0 of its
fault descriptor; for the records with several descriptors (misfire, O2 heaters, purge, leak detection pump, B's
catalyst rows) the record points to a list of descriptors. [code]

The check sets a pending frame, once with the fault number the frame would carry for each record and once with an
unrelated fault, and calls FreezeFrameSelect: [model]

| Image | Records | Own pending frame kept | Unrelated frame erased |
|---|---|---|---|
| 05007038, 05293148AA, 05032017AA, 05269833AI, 05293190AC | 13 or 16 | none | none |
| 04887050, 05269854 | 13 | leak detection pump ($1F078) | none |
| 05293013AC | 13 | none | 9 records |
| 05269833AH | 16 | 8 records | 13 records |

**Family A (04887050, 04887051, 05269854).** FreezeFrameSelect walks the descriptor list only for misfire ($F0F0) and
the O2 heaters ($F08C). The leak detection record ($F078) is also a list, and ObdFaultProcess stores the frame with the
first LDP fault through it ($A0, P0442 on 04887050), but FreezeFrameSelect compares the byte at the list itself ($2B):
the two never match and the pending LDP frame stays. That is the FCC error. For the purge record ($F050) neither
ObdFaultProcess nor FreezeFrameSelect reads through the list: the pending frame carries $37 (fault table row P0209)
on 04887050 instead of P0441 or P1486, and is erased again by the same wrong byte. A pending frame (priority 1 or 2) is not sent by
service `$02`, which needs priority 3 or 4, but while it stays, FreezeFrameCapture does not store a later pending frame
of the same or a lower priority. A confirmed fault replaces it, and clearing the codes erases it. On 05269854 the purge
and leak detection monitors are off ([obd-monitors-by-family.md](obd-monitors-by-family.md)), so it does not happen there.

**Family B (05293013AC, 05293014AC).** FreezeFrameSelect compares only for its four list records. For the nine others
it loads the fault number and calls FreezeFrameClear without a compare:

    CLRB
    TBYK
    LDAA $00,Y           ; fault number, never compared
    LBSR FreezeFrameClear

So every such monitor that passes after one failed trip, or ages out unconfirmed, erases the stored frame whatever
fault it belongs to, also the frame of another, confirmed fault, which service `$02` would report. Family C and the
256 KiB images have the compare in FreezeFrameStore; family A has it inline.

**05269833AH.** After the third CPX the code has `BEQ` to the next instruction ($20884: `B7 FC`) where 05269833AI has
`BNE` to the single-descriptor path (`B6 12`). Every record is then treated as a list: the loop reads the bytes behind
the descriptor address in bank 2 as pointers, hundreds of them, until it meets a zero word, and erases the frame when
any byte they point to equals FreezeFrame01. Whether a frame is erased is then a matter of chance. The next revision,
AI, has the branch right.

## Service `$03` and the base register

The SBEC3 reaches RAM, the on-chip registers and the external output drivers through Z = $F8000. Only O2SwitchState
changes Z, with interrupts masked, after PSHM Y,Z,K and before PULM K,Z,Y; Reset, Exc_SoftwareInterrupt and
HardwareCheck set it to $F8000. Interrupt handlers save D, E, X, Y and K. On the 128 KiB images the PIT calls
ObdRequest and afterwards only writes PORTC and ADCTL1 through Z. [code] The FCC error has no place here.

## Driveline shock retard and the lower map row (FCC finding 17)

In the FCC the retard is multiplied by what its map routine happened to leave in B. In the SBEC3 both lookup routines end
with TAB or TBA before they store LookupResult, so A and B hold the result on return, and Lookup3D interpolates along the
columns in each of the two rows and then between the rows (three calls of Interpolate8). [code] SurgeControl reads 13
tables (12 on 05032017AA): SurgeJerkGain, SurgeJerkLimit and SurgeDecay through Lookup3D, the rest through Lookup2D.
Each was run through its lookup routine with a test pattern written into the table in the model memory: A equals B on
every return, and half way between two rows the result is the mean of the two rows to within one count, on all nine
images. [model] Stock maps: on 05269854 and 05032017AA all rows of the three 3D maps are equal (SurgeJerkGain and
SurgeJerkLimit zero), so there is nothing between the rows to lose; on 05007038 and 05293148AA SurgeJerkLimit has equal
rows (05293148AA: SurgeDecay zero); the other images have different rows, and they are interpolated. The FCC error has
no place here.

## Spark time set again (FCC finding 18)

At the reference edge Isr_GPT_IC1 forms the delay to the spark as ($8A − SparkAdvanceD11) × $B6 (MUL, 16 bits) times
RefPeriodLow (16 bits, the time of 180 degrees) with EMUL and keeps the high word, rounded by ADCE. It sets the spark time
once more at a later edge: on families A, B and C while SparkFlags bit 5 is set and RefPeriodLow is at least $2710 counts
(10 ms per 180 degrees, below 3000 rpm), on the 256 KiB images while SparkFlags bit 5 is set and SparkPeriod is at most
$5DC0. There it multiplies the time of 80 degrees (RefPeriodLow × $1C71 × 4 / 65536, 16 bits in E) by the share
($62 − SparkAdvanceD11) × $CD × 2, rounded to 8 bits and placed in the high byte of D (CLRB). The time keeps its 16 bits
and the share has 8: the order the FCC meant, without the exchange. [code] Run in the model for periods of 4000 to 40000
counts and every angle, the result is at most 0.02 degrees from the exact product at the reference edge and 0.19 degrees
when set again (the rounding of the share), against 2.8 and 6.7 degrees if the time went in with its high byte only.
The same code and figures on all nine images. [model]

## What follows

- ReCore TODO: the knock retard race on the images ReCore builds on (04887050, 05293013AC), and the missing compare
  in FreezeFrameSelect on 05293013AC. A repair would mask the interrupts around the read and write of a slot (the FCC
  C4 does the same) and compare before FreezeFrameClear. Not done: the owner decides.
- The leak detection record of family A only matters where that monitor is on (04887050, 04887051).
- 05269833AH: a Chrysler error repaired in the AI revision; nothing to do.
- [isr_races.md](isr_races.md): its summary now names the knock slots, which are outside that tool.

## Reproduce

```sh
python3 tools/build.py
python3 tools/fcc_bugfix_crosscheck.py                  # all nine images, about five seconds
python3 tools/fcc_bugfix_crosscheck.py 04887050 --json out.json
```

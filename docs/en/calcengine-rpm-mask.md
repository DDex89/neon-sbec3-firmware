# CalcEngineRpm leaves the interrupt mask at IPL 7 (2026-12-27)

Russian version: [../ru/calcengine-rpm-mask.md](../ru/calcengine-rpm-mask.md).

A stock defect of the 128 KiB SBEC3 code, found in the ReCore spark research and checked here
on the stock images. No firmware byte is changed.

## What the code does

`CalcEngineRpm` raises the mask to IPL 7 (`ORP #$00E0`) before it reads `RefPeriod`, and lowers
it again with `ANDP #$FF1F` on the normal path. Two branches jump past that `ANDP`:

- `RefPeriod >= $7F00` (`BCC`): the stopped value, before the first references of a start and
  after a stall;
- `RefPeriod <= ` the minimum period word (`BLS`): a 180-degree period of 3839 us or less, that is
  7812 rpm or more. The word is `$000E` on all five 128 KiB images (04887050 and 05269854 at
  $51D4, 05293013AC at $51E0, 05007038 and 05293148AA at $FD4A).

After either branch the mask stays at 7. With the ASD relay on (engine turning or key-on prime)
the routine returns through the `RTS` at the end without lowering it, and the main loop then runs
masked until the next `ANDP` of some later routine. With the ASD relay off the stall path has its
own `ORP`/`ANDP` pair and ends at IPL 0.

## Which images have it

| Family | Images | Result |
|---|---|---|
| A, B, 05269854 | 04887050, 05293013AC, 05269854 | both bypasses skip the `ANDP` |
| C | 05007038, 05293148AA | both bypasses skip the `ANDP` |
| D, E, F, G (256 KiB) | 05269833AH, 05269833AI, 05293190AC, 05032017AA | fixed: the stopped branch jumps to the `ANDP` itself; there is no low-period branch (an `EDIV` overflow test `BVC` takes its place) |

Chrysler fixed it in the later 256 KiB code. Checked in the sources of all nine source images
(05269834AJ, 04887051 and 05293014AC share their family's code).

## What it costs, in the full-firmware model

Exact stock images from Reset with the main loop, CPU16RM timing, `tools/crank_cam_fixture.py`
(at the pinned fixture revision 0191be75 for the ReCore runs):

| Case | Image | Longest masked foreground window from CalcEngineRpm | IC1 overruns |
|---|---|---|---|
| Start, first references (stopped value) | 04887050 / 05293013AC | 0.69 / 0.66 ms ([irq-timing.md](irq-timing.md)) | 0 |
| Start at 800 rpm | 05269854 | 0.70 ms; one IC1 edge waited 0.68 ms | 0 |
| Start at 800 rpm | 05007038 / 05293148AA | 0.74 / 0.72 ms | 0 |
| Start at 800 rpm (control) | 05269833AI | no window over 0.1 ms | 0 |
| Cold and hot starts at 100-300 rpm, stalls, restart | 04887050, 05269854 | 0.65-0.86 ms at each start | 0 |
| Free rev to 7000 rpm (normal path) | 04887050, 05269854 | no running window from CalcEngineRpm | 0 |
| 8000 rpm steady | 04887050 / 05269854 | 1.19 / 1.27 ms | 3 / 3 |
| Missed downshift 5000 to 8300 rpm | 04887050 / 05269854 | 1.19 / 1.23 ms | 8 / 8 |

An IC1 overrun is a crank reference captured over a previous one that was not yet serviced: a
lost reference. At a start the windows do no harm (references are at least 20 degrees and many
milliseconds apart). Above 7812 rpm they do, but that speed is above the fuel cut of every image
(6720 rpm on 05269854; 6464 to 7520 rpm across the others, [calibration.md](calibration.md#rev-limiter-thresholds-by-rom)),
so it takes a mechanical overrev such as a missed downshift. The 05007038 calibration cuts at
7424/7520 rpm, closest to the threshold.

The ReCore runs are in the private ReCore repository: the Spark V2 lifecycle check
(`patches/spark/v2/SV2_LIFECYCLE_CHECK.md`, branch research/q11-kernel-20261226, native rows) and
the earlier composed-image matrix cited in [TODO.md](../../TODO.md).

## Stall, key-off, rekey and overspeed against a model-only fix (2026-12-31)

`tools/stock_rpm_mask_keyoff_audit.py` runs the exact stock 05269854 image (Reset, main loop, PIT,
GPT, CPU16RM timing, clock 16.000 MHz as in [architecture.md](architecture.md)) and the same image
with a model-only fix: the join at $11DB0 (`TDE` / `ADDD >EngineRpm`) calls a helper in the erased
$10E80 that runs `ANDP #$FF1F` and the two displaced instructions (6 hook bytes, 14 helper bytes,
checksum corrected). The fix is the control that shows what the leak changes, not bytes for a car.
800 rpm crank/cam profile of `tools/crank_cam_fixture.py`, from power-on
([results](../evidence/CALCENGINE_RPM_MASK_KEYOFF_2026-12-31.json)):

| Case | Stock | Fix | Same otherwise? |
|---|---|---|---|
| Start (first second) | 6 masked windows from CalcEngineRpm, longest 0.72 ms | none | yes |
| Stall, key on, 3 s after the last reference | no window from CalcEngineRpm (the ASD relay drops: its own path has its own ORP/ANDP); ASD and pump off flags 787 ms after the last reference; no IC1 overrun | the same | yes |
| Key off while running, references stop 0.3 s later, power-down to its key wait, key back, Reset to MainLoop | no window from CalcEngineRpm; the power-down hold loop ($0D35C) runs 2.06 s at IPL 7 by design and 7 references of the coasting engine overrun there; same main calls, polls, checksum stores, NV checksum words and Reset markers | the same, the same 7 | yes |
| Key off for four main calls and back on before power-down qualifies | no window, no overrun | the same | yes |
| Ramp to 8000 rpm, 40 cycles held (a missed downshift; above the 7812 rpm threshold and the fuel cut) | 45 windows, longest 1.10 ms, 45.9 ms masked in 0.6 s; 17 IC1 overruns, 624 IC1 interrupts for 640 references | no window, no overrun, 641 interrupts | yes |

So the leak changes nothing at a stall, at key-off, at rekey or in a cancelled power-down: there
the engine is stopped (the stopped branch runs with the ASD relay off, whose path ends at IPL 0) or
the power-down code masks on its own. It costs the start windows, harmless, and above 7812 rpm it
loses references, all of them caused by the leak in this model. The ReCore overspeed sweep with
the composed images and the research detour (`sv2_overspeed_sweep.py --unmask`) shows the same:
05269854 at 7800-8400 rpm loses no spark on either scheduler, where without the detour it loses
sparks from 7900 rpm (private ReCore repository, `patches/spark/v2/SV2_LIFECYCLE_CHECK.md`).

The shutdown audit (`tools/stock_05269854_shutdown_audit.py`) assumed a 2^24 Hz clock until
2026-12-31; with it an "8000 rpm" timeline reaches the ECU as 7629 rpm (RefPeriod $000F5C), below
the threshold. Both audits now use 16.000 MHz; the shutdown audit's assertions hold on either clock
(only the timing-dependent checksum words and output-compare flags differ).

## Every 128 KiB family against the model-only fix (2027-01-01)

`tools/rpm_mask_family_audit.py` runs the same comparison without the address list of the
05269854 audit, so it runs on every 128 KiB family. It finds the fix in each image (the join
where the `BCC` after `CPE #$7F00` lands, the `TDE` / `ADDD EngineRpm` there moved into a helper
that runs `ANDP #$FF1F` first, in an erased block), drives the key through `IoInputs0` bit 3 and
logs the ASD and fuel pump relay bits (`ControlFlags943` bits 4 and 3) and every Reset entry. The
cases are shorter: 12 cycles at 800 rpm, a stall watched for 1.5 s, key off 0.3 s before the last
reference and back on 3 s later (after the power-down hold, in its key wait), a key-off of 50 ms
with the engine stopped, and the same 8000 rpm overrev
([results](../evidence/CALCENGINE_RPM_MASK_FAMILIES_2027-01-01.json)):

| Image | Join / helper | Start windows, longest | Stall: ASD and pump off | Key-off: ASD and pump off / Reset, key back at 3000 ms | 8000 rpm: windows, longest, IC1 overruns |
|---|---|---|---|---|---|
| 05269854 | $11DB0 / $10D60 | 6, 0.72 ms | 785.0 ms | 362.1 / 3000.6 ms | 45, 1.10 ms, 17 |
| 04887050 | $11DB0 / $10D60 | as 05269854 (same code) | not run | not run | 43, 1.05 ms, 12 |
| 05293013AC | $11CCE / $0C6A0 | 6, 0.67 ms | 784.4 ms | 361.4 / 3001.3 ms | 46, 0.96 ms, 11 |
| 05007038 | $13F84 / $1FF00 | 6, 0.75 ms | 784.2 ms | 361.1 / 3001.4 ms | 48, 1.02 ms, 11 |

With the fix: no window from CalcEngineRpm and no IC1 overrun at 8000 rpm (641 interrupts for 641
references) in every image, and in every case the relay changes, the Reset entries and the
ResetCheckWord agree with stock to 1 ms. The 7 overruns at key-off are the power-down hold loop
at IPL 7 by design, the same with and without the fix. 04887050 shares the code of 05269854 in
CalcEngineRpm, Reset and CheckPowerDown (the only differences there are three JSR instructions
in Reset to routines that sit at other addresses in 04887050), and
05293148AA that of 05007038; their stall and key-off were not run separately. The 05269854 rows
match the detailed audit above (45 windows, 1.10 ms, 17 overruns; ASD off 785 against 787 ms
with 12 instead of 40 cycles before the stall).

So on all 128 KiB families the leak changes nothing at a stall, at key-off, at rekey or in a
cancelled key-off, and the fix removes the lost references above 7812 rpm.

## Fix, not applied

Route both bypasses through the `ANDP`, as the 256 KiB code does. This is an OEM bugfix
candidate and needs the owner's decision; the ReCore research has an experimental detour
(`--rpm-unmask`). Checked in the model: stall, key-off, rekey and a cancelled power-down are not
affected (sections above), on 05269854 and on every 128 KiB family. Still open: a bench check,
and the owner's decision.

## Reproduce

```sh
python3 tools/irq_timing_survey.py --rpm 800          # 04887050, 05293013AC, needs roms/
python3 tools/stock_rpm_mask_keyoff_audit.py --json out.json   # 05269854 stall/key-off/rekey/overrev, needs build/05269854.bin
python3 tools/rpm_mask_family_audit.py --json out.json     # every 128 KiB family, needs build/; about 20 min per image and case on one core
```

The other rows come from the ReCore lifecycle check (see above) and from short runs of
`crank_cam_fixture.Bench` with `--main` timing on 05269854, 05007038, 05293148AA and
05269833AI at 800 rpm for 6 cycles (the fixture looks up the ADC and fault tables in all banks
since 2027-01-01, which the 256 KiB images need).

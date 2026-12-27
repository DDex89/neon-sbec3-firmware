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

## Fix, not applied

Route both bypasses through the `ANDP`, as the 256 KiB code does. This is an OEM bugfix
candidate and needs the owner's decision; the ReCore research has an experimental detour
(`--rpm-unmask`). Still open: key-off and rekey through this path, and a bench check.

## Reproduce

```sh
python3 tools/irq_timing_survey.py --rpm 800          # 04887050, 05293013AC, needs roms/
```

The other rows come from the ReCore lifecycle check (see above) and from short runs of
`crank_cam_fixture.Bench` with `--main` timing on 05269854, 05007038, 05293148AA and
05269833AI at 800 rpm for 6 cycles (05269833AI needs the ADC and fault tables looked up in
all banks, not only bank1).

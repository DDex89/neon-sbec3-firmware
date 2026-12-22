# Edited calibrations (R&D)

[Русский](README.ru.md)

**Research and development only.** The folders here hold calibrations that we change ourselves,
kept apart from the original images and from the byte-identical sources. Nothing here is an
original Chrysler or Mopar Performance file, and nothing here has been tested on an engine.
Do not flash a vehicle with these images.

Each folder is named after the calibration it tries to produce, with the suffix `-edited`. It
holds the build script, the byte patch against the original image, the simulation results and a
description. The `.bin` files are built locally and are not committed (the original ROMs are not
part of this repository either, see [roms/README.md](../roms/README.md)).

| Folder | What it is | State |
|---|---|---|
| [05007037-edited](05007037-edited/README.md) | Approximation of Mopar Performance P5007037 (1997–99 Neon 2.0 SOHC, manual), two variants | Built and simulated; not tested on hardware |
| [mix-sohc-mp-egr](mix-sohc-mp-egr/README.md) | Stock Neon SOHC + Mopar recipe + EGR on, manual (MT) and automatic (ATX) | Built and simulated; ATX = 31TH with PCM lock-up, lock-up simulated; decisions open |

Planned and possible later work: [TODO.md](TODO.md).

When a variant proves itself, it can move to [ReCore](https://github.com/DDex89/recore-sbec3) (private ReCore repository).
ReCore uses its own map formats (DinoFuel V2, Spark V2), so the maps will be converted there, not
copied.

## Before flashing a car

Read the car's ECU first and identify the dump: `python3 tools/dumpcheck.py <dump.bin>`. The
calibrations here are built for the program of 05293148AA (family C); they fit only if the tool
reports identical code. For a program that is not among the stock images, `python3 tools/newimage.py
<dump.bin>` gives annotated source and an XDF for it (docs/en/tools.md).

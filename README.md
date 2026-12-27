# neon-sbec3-firmware

Analysis of the Chrysler **SBEC3** engine controller firmware (Motorola 68HC16, 1996 and later),
with the goal of an annotated, rebuildable source and editor definitions (TunerPro XDF) for the
calibration. The main target is the 1996+ Dodge / Plymouth Neon; the 2G Mitsubishi Eclipse / Eagle
Talon with the 420A engine uses the same controller family and helps as a reference.

[Русская версия](README.ru.md)

Links marked "private … repository" lead to DDex89 repositories that are not public (ECU-Test-Bench, recore-sbec3, dinofuel); only the owner and the research groups can open them.

Companion project: [neon-fcc-firmware](https://github.com/DDex89/neon-fcc-firmware), the fully
rebuilt and annotated firmware of the 1995 Neon controller (FCC, 68HC11). Much of the SBEC3 control
logic and the units of its values descend from it.

## Status

Stage 6 of 6: TunerPro definitions (first version, not yet tried in TunerPro). The ROM inventory now lists twelve images, including the independently rebuilt 05269854; the reference image
is **05293190AC** (1999 Eclipse, manual), chosen because outside reference addresses exist for it.
Its annotations are carried over automatically to the other six families, and one image per family
has its source in the repository; 05269854 and the recovered 05293148AA also have independent source.

| Stage | Content | |
|---|---|---|
| 1 | Survey: images, memory layout, checksum, families | done, see [docs/en/images.md](docs/en/images.md) |
| 2 | Tools: CPU16 disassembler, assembler, source generator, byte-identical build, CI | done, see [docs/en/tools.md](docs/en/tools.md) |
| 3 | Program skeleton: reset, interrupts, main loop, scheduler, communication | done, see [docs/en/architecture.md](docs/en/architecture.md) |
| 4 | Calibration: table formats, finding and naming the tables | done, see [calibration notes](docs/en/calibration.md), the [catalogue](docs/catalogue/05293190AC.md), and the [fuel cut and resume thresholds for 11 ROMs](docs/en/calibration.md#rev-limiter-thresholds-by-rom) |
| 5 | Detailed annotation, documentation in English and Russian, porting to the other families | first pass done, see [docs/en/porting.md](docs/en/porting.md); naming continues |
| 6 | Editor definitions: TunerPro XDF generated from the annotations | first version, see [docs/en/tunerpro.md](docs/en/tunerpro.md); to be tried in TunerPro |

What is still open, and the checks run on the annotations: [docs/en/open-questions.md](docs/en/open-questions.md).
The base fuel pulse routine and what a replacement must keep, with an instruction-level simulator: [docs/en/fuel-pulse.md](docs/en/fuel-pulse.md).
Byte-level RAM map for the four SBEC3 A/B ROMs and remaining ownership checks. [RAM map](docs/en/ram-map-128k.md)
What the FCC analysis says about the SBEC3: system clock 16.000 MHz, crank tooth, processor reserve, idle dead band. [Cross-check](docs/en/fcc-crosscheck.md)
Whether the SBEC3 still has the errors that the FCC OEM Bugfix repairs: a knock retard race in all families, freeze frame errors on A, B and 05269833AH. [Bugfix cross-check](docs/en/fcc-bugfix-crosscheck.md)
Historical ROM space and RAM reference survey. [Revision notes](docs/en/revision.md)
Full-firmware model on A/B with CPU16RM instruction timing (pre-bench input for ReCore): [interrupt timing and stack](docs/en/irq-timing.md), [PIT tail at IP 0](docs/en/pit-tail.md), [spark events end to end](docs/en/spark-events.md); scenarios for the bench in [stock bench validation](docs/en/sbec3-bench-validation.md#pre-bench-model-expectations-2026-12-23).
Stock defect in the 128 KiB families: CalcEngineRpm returns at IPL 7 at a start and above 7812 rpm (fixed in the 256 KiB code). [CalcEngineRpm mask](docs/en/calcengine-rpm-mask.md)

Logging fuel and spark parameters from a running PCM over SCI (read-only, `tools/sci_peek.py log`): [fuel and spark logging](docs/en/fuel-logging.md).

## 05269854 (1996 Neon SOHC ATX)

[Stock research catalogue](docs/catalogue/05269854.md) — byte-identical source, exact-ROM option branch checks, differential EEPROM analysis, calibration and RAM annotation progress, and remaining qualification. See [option branches](docs/en/05269854-option-xrefs.md), [additional readers](docs/en/05269854-option-readers.md), [descriptors and CCD](docs/en/05269854-option-descriptors.md). The [854 XDF](xdf/05269854.xdf) now has 37 research entries (27 reviewed option flags); full exact-ROM validation is pending. Do not treat the DOHC definition as interchangeable. The shared register tracks remaining work.

## Layout

```
docs/en, docs/ru        documentation
registry/               local research register (JSON + generated Markdown, split from the bench register 2026-12-22)
src/<part number>/      generated source, one file per 64 KB bank; one image per family
annotations/            names and notes the generator uses: labels, RAM, flag bits, registers, vectors, tables
annotations/ports/      the same, carried over to the other images by tools/port.py
edited/                 R&D: calibrations we change ourselves, kept apart from the originals (edited/README.md)
annotations/hand/       hand names for ported images (05007038, 04887050) where the port leaves gaps
docs/catalogue/         generated calibration catalogue of each image
docs/diffs/             generated calibration differences inside each family
xdf/                    generated TunerPro definitions, one per image
tools/                  CPU16 opcode table, decoder, assembler, analysis, generator, build, survey
roms/                   place for the flash images (not distributed, see roms/README.md)
research/               stock research and exact-ROM audits (research/audits/stock/), some moved from ECU-Test-Bench and ReCore
emulator/               CPU16 emulator runs, regression scripts and notes from ECU-Test-Bench (the core is tools/cpu16sim.py)
docs/migration/         what was moved here from other repositories, with source hashes
TODO.md                 open tasks on the original firmware
third_party/            SBECBootLoader by Dino Yancey: reading and reflashing on the bench
```

Every reference document in docs/en has a Russian version in docs/ru, and each page links to the other language at the top (generated reports excepted). Dated research records stay in English only: the 05269854-calibration-discovery-NN, mainNN, tcc-*, cpu16-*, s01-* and b04-* logs and the JSON evidence files. They are append-only logs with pinned links, and other repositories link to their English anchors.

## Building

```sh
python3 tools/build.py   # assembles src/ and checks the SHA-256; no ROM image needed
```

## Reading and reflashing a controller

`third_party/SBECBootLoader` contains Dino Yancey's reflash kernels and scripts. They load a small
kernel through the SCI line in bootstrap mode (voltage on SCI RX at power-on) and can then read and
write the flash and the EEPROM. Programming needs 20 V on SCI RX. See its
[README](third_party/SBECBootLoader/README.md) for the wiring and the commands.

## Credits and legal

- Original firmware and calibrations: (c) 1995-1998 Chrysler Corporation.
- SBECBootLoader: Dino Yancey (dino2gnt).
- Table addresses and unit conventions were checked against the 2GNT calibration pages and table
  viewer (https://www.2gnt.com).

This is a non-commercial, educational and interoperability project for owners of these cars. The
project's own tools and documentation are released under the MIT license (see [LICENSE](LICENSE));
that license does not apply to the firmware content or to `third_party/`. See [NOTICE](NOTICE).
Rights holders who object can open an issue and the material will be removed.

Modifying engine controller firmware can damage an engine and may affect emissions compliance. Use
at your own risk.


## Shared research references

See [RESEARCH_REFERENCES.md](RESEARCH_REFERENCES.md) for architecture-scoped research evidence and the cross-project register.

[Current Stock-first S01 worklist](https://github.com/DDex89/ECU-Test-Bench/blob/main/STOCK_S01_WORKLIST.md#sbec3--cpu16) (private bench repository): remaining A/B/854/C/256 KiB software qualification, without duplicating prior exact-ROM evidence.

# Group 04 — Family D/E/F/G: CPU16 candidate Reset → first Main
Date: 2026-12-18. Scope: SBEC3 stock B04 siblings, no calibration or emulator-core modifications.
Status: **CANDIDATE_SCOPED_PASS** (software fixture only).

## Provenance and reproduction
- Stock constructor source: DDex89/neon-sbec3-firmware, `5727a09a52372e7e90ea4d02606fefc776e0c22f`, group branch `ecu/04-sbec3-stock-b03-b04`; pre-publication HEAD `66899ab65611b2efc53a6ac01592ee029ff557c9`.
- CPU16 core from DDex89/ECU-Test-Bench, group 05 pinned commit `bf6a804c0e9af3b5ea749ce8025ea31cb3d4ba02`, branch `ecu/05-cpu16-emulator`, exact archive `validation/nominal_2026-12-18/cpu16_coordinator_auto_iack01/original_archive/05_CPU16_COORDINATOR_AUTO_IACK01_NATIVE_20261218.zip`, blob `060141849eca2383247771cbb2935a2f1ae80876`, SHA256 `ae7c02999ccef7b735241aca2ebfb582e92fed769d60215e6c6c1f55c4bcc1d3`. Reuse of prior independently verified extraction; runner rechecks all four core file hashes. No replacement of legacy core.
- Build: `python tools/build.py 05269833AH 05269833AI 05293190AC 05032017AA 05007038 05293148AA`; these are the six available source folders. Initial unqualified build could not find the other source folders (partial checkout); this was superseded by explicit six-variant build, not a claim about all repository variants.
- Extract the G05 archive separately; run `python stock_b04_sibling_g05_reset.py /path/to/stock-repo /path/to/g05-extracted ROM` once per ROM, redirect stdout to ROM.jsonl and stderr to ROM.stderr. Then `python verify_sibling_reset.py /path/to/evidence /path/to/stock-repo/build`. Requires Python 3 and assertions enabled. Runner and verifier are independent of prior Group04 audit modules.

## Native scenarios
| Family | ROM | Rows | Warm + cold cases | First Main | Nominal warm/cold instructions |
|---|---|---:|---:|---|---:|
| D | 05269833AH | 101 | 206 | 0x0DCA6 | 47,355 / 49,644 |
| E | 05269833AI | 102 | 208 | 0x0DC18 | 47,658 / 49,945 |
| F | 05293190AC | 105 | 214 | 0x0DC36 | 47,784 / 50,071 |
| G | 05032017AA | 103 | 210 | 0x0DC50 | 49,213 / 51,668 |
| Total | 4 | 411 | **838** | 838/838 | |

8 nominal, 822 individual row timeouts, 8 all-row timeouts. Executed 8 native prefixes once, with exact in-memory snapshots at EepromReadInit and independent native suffix execution per case; no assertion of 838 independently re-executed prefixes. Actual matrix CPU steps: **6,282,910**, not counting the exploratory 8 boot runs or build. 86,122 actual destination writes in the restore routines. No exceptions in the final matrix; separate verifier checks every row against the ROM tables, request ordering, status bits, marker, endpoint, stack and totals.

Each run begins with synthetic routine entry at actual ROM Reset vector ([2:4]); all RAM zero except word offset 6 = 0 (warm valid checksum) or 1 (cold invalid checksum). No RAM or register injections after entry. ROM memory is unchanged. Native marker 0x4AB5/0x4AB6 verified. Native RTS at restore entry + 0x22 and SLOCK-branch to Main are decoded and checked; final stack F:8FFE. At Main we stop **before executing its first instruction**. No IRQ scheduler. Cold runs execute two LDED EXT each (D 0xD53C/0xD546; E/F 0xD49C/0xD4A6; G 0xD4B0/0xD4BA); byte-level ED values, instruction advance and unchanged CCR checked. No LDED EXT during tested warm prefixes.

## Confirmed sibling behavior
For each timeout at restore row i, the actual firmware writes zero at row i, continues every subsequent row and reaches Main. All-row timeout writes all zeros and reaches Main. HwErrorFlags bit 1 persists to Main; busy/status bit 5 is set if final row failed, otherwise cleared by subsequent successful read. This differs from Family C's early termination of the restore loop (prior evidence), and does not imply that the engine should be started with degraded EEPROM data. No runtime attempt to fix stock firmware.

## Explicit synthetic peripheral interface
- SYNCR_L at 0xFFA05: OR 0x08 (SLOCK); TCNT_L at 0xFF90B: 1.
- ADCSTAT 0xFF70E: 0xFF; right-justified low results at odd 0xFF711…0xFF71F: 128.
- QSPI sample transfer parameters on native SPCR1 SPE writes (0xFFC1A); SPCR2 selector and TR1 read from existing memory. SPSR (0xFFC1F) reports immediate SPIF 0x80, except selected restore timeout cases return 0 for firmware's own bounded wait.
- EEPROM read selector 0x0201, command low bits 3: RR2 high synthetic byte (address*37+0x29)&255, RR2 low 0x5A. Cold startup selector 0x0301 uses four successive pattern bytes in RR2/RR3. Other MMIO reads use default memory (initially zero, native writes retained). No external device write/program model, serial timing, watchdog, real ADC, real GPT, or hardware ignition/actuator behavior.
- Scope excludes early boot QSPI timeout injection, busy injection inside reset restore, hardware reset vector dispatch, arbitrary RAM/EEPROM contents, IRQ scheduling and first Main iteration. The previous direct busy-slice evidence remains distinct. This is a candidate interoperation result, not Group05 core promotion or HW/SIL closure.

## Handoff
Next: sweep native early QSPI transactions (including cold EepromReadStartup multi-byte reads) for ready/timeout outcomes and then attempt first full Main pass with explicit scheduler/model, not forced counters. Keep D/E/F/G semantics separated from Family C. Send pinned candidate LDED observations to Group05 and aggregate to Groups 00/01 without modifying their branches.

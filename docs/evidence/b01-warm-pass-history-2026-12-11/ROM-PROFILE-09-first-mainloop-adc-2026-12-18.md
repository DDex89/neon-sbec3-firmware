# Group 03 — ROM-PROFILE-09 bounded MainLoop + ADC destination

2026-12-18. Prior HEAD `17cb9038109900cf933338ca3535861a3a308e49`.
Prerequisite: ROM-PROFILE-08 reset-entry PASS on all five user-saved exact SHA-256 inputs.

## Natural first iteration

No counter seeding, no sensor override beyond the unchanged fixture defaults, no crank/cam pulse edges. Start at the exact post-reset MainLoop entry, execute through the first return to the same PC, stop before the next instruction. Observe actual CPU16 model ADC read bytes, PORTC selection, RAM write bytes (including actual stored values), ReportFault entry row offsets, and read-before-overwrite sites. An instance-local tracer delegates the existing methods and is removed after execution; untraced end states match on all five. Three legacy source-backed constructors also match raw instruction and bus digests, architecture and fault-call offsets.

| ROM | First-loop instructions | Model clocks | Natural checks | Controlled checks | Total incl. coverage gate |
|---|---:|---:|---:|---:|---:|
| 04887050 | 20,475 | 161,478 | 20/20 | 120/120 | 141/141 |
| 04887051 | 20,489 | 161,454 | 17/17 | 120/120 | 138/138 |
| 05293013AC | 19,500 | 153,560 | 20/20 | 120/120 | 141/141 |
| 05293014AC | 19,482 | 153,552 | 17/17 | 120/120 | 138/138 |
| 05269854 | 20,431 | 160,894 | 20/20 | 120/120 | 141/141 |

Each natural pass executes the direct scan (8 ADC result reads, 10 destination writes including two duplicate stores), then the single mux selection 4 (2 reads and 2 stores). Following the first ADC write and before any later observed write to that byte, ADC6 and ADC7 data show two read sites each on every ROM. This is address-level access evidence, not semantic taint proof. ReportFault entry offsets are aligned to each image's own 208-row table. Four images call P1495 and P0412; 05269854 calls P0412 only, corresponding to the old host's raw row $3703. These are **calls under model inputs**, not confirmed latched faults or a vehicle diagnosis.

## Controlled selector matrix — separate evidence

After a fresh reset, explicitly seed only the low three bits of the own decoded counter word ($010B or $013B), override the host ADC inputs with distinct byte markers, and run the first real MainLoop JSR until its return, not the remaining loop. Eight index cases per ROM:
- indices 0..4 select 4, 6, 3, 5, 7 respectively; all ten (channel, selector, RAM destination) pairs per ROM observed;
- indices 5..7 skip mux conversion;
- all direct stores match trace and own instruction decode; all selected mux stores match exact table and observed marker; actual stored bytes match;
- no producer label was guessed for unresolved raw mux offsets.

**699/699 checks PASS**, 53 formal execution instances: 5 natural cases with 13 executions (traced, untraced, 3 legacy), 40 separately controlled ADC-call cases with 40 executions; 50 mux channel/selector/destination combinations across 5 ROMs. An earlier exploratory trace and less stringent draft run were not counted. Archive contains compact result and ordered watched ADC/RAM/MMIO events, plus complete instruction and bus trace SHA-256 digests (not full raw bus log). Source-backed model/ROM pins and manifest verified.

- [GROUP03_PROFILE_MAINLOOP_20261218_112153_546415Z.zip](originals/GROUP03_PROFILE_MAINLOOP_20261218_112153_546415Z.zip)
- [ROM-PROFILE-09-first-mainloop-adc-2026-12-18.json](ROM-PROFILE-09-first-mainloop-adc-2026-12-18.json)
- Replay: `python tools/qualification/run_group03_profile_mainloop.py --rom-dir PATH --out PATH` or `--owner-search`.

No physical/timing, whole-runtime, or independent ADC peripheral qualification. Keep historical reconciled coverage 417 unchanged; runtime profiles qualified 0. Next: naturally traverse the eight selector indices across multiple actual loop passes and retain cross-pass byte producer/read lifetime, without seeded counter or marker input changes.

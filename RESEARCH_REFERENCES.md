# Cross-project SBEC3 evidence — CPU16

Central [ECU research register](https://github.com/DDex89/ECU-Test-Bench/blob/main/RESEARCH_REGISTER.md). Stock firmware facts belong here; ReCore is the research patch project. HC11 FCC is separate; only analytical methods are common.

## ReCore-origin findings applicable to stock CPU16

- CPU16 CCR/K layouts, indexed JMP/JSR rules, byte pushes/pulls and the opt-in real stacked-frame simulator are documented in [fuel-pulse](docs/en/fuel-pulse.md). No interrupt recognition or timing in that frame model.
- Three stock angle-to-timer arithmetic paths for 04887050 and 05293013AC were tested in ReCore: [TIMER_ARITHMETIC](https://github.com/DDex89/recore-sbec3/blob/fed879906bbecdd62c918b40afc49288bf35e9f5/patches/spark/TIMER_ARITHMETIC.md). Exact selected instruction paths, quantization and wrap semantics; no physical angle or full reachability proof.
- [Stock SCI read fixture and bench validation](https://github.com/DDex89/recore-sbec3/blob/fed879906bbecdd62c918b40afc49288bf35e9f5/docs/en/sbec3-bench-validation.md) reports 56 selected read requests per image (04887050, 05293013AC, 05293148AA) with echo and expected byte, independent of unlock state. Synthetic SCI block; not measured serial timing. Read-only stock procedure only; experimental stack watermark and patch RAM ownership stay in ReCore.
- Original DinoFuel [05293190AC](https://github.com/DDex89/dinofuel/blob/e4df2dec47579356737b45474deb9f4c0a6b39cd/README.md) corrected interpolation review is specific to that CPU16 target. 128KB V2 belongs to ReCore and must not be presented as stock.

## Bench and cross-family sources

Local [bench I/O](docs/en/bench-io-128k.md), [race inventory](docs/en/isr_races.md), [architecture](docs/en/architecture.md), [05269854 exact-ROM catalogue](docs/catalogue/05269854.md). The [ECU-Test-Bench relay sequence](https://github.com/DDex89/ECU-Test-Bench/blob/9490ae94de47ae931658c9092871f97381a487ab/profiles/NEON_SBEC3_RELAY_SEQUENCE.md) and [candidate CKP/CMP profile](https://github.com/DDex89/ECU-Test-Bench/blob/9490ae94de47ae931658c9092871f97381a487ab/profiles/NEON_420A_CANDIDATE_01.md) are modeled references; input polarity, absolute phase, actuator timing and hardware validation are open. A/B sync does not establish correct cylinder identity.

Existing shared docs comparison at stock da94cf22f2fb78226043a81d7d4c8bb8033e1044 and ReCore fed879906bbecdd62c918b40afc49288bf35e9f5: 62 common, 45 byte-identical, 17 differing; selective EN/RU synchronization and further review tracked in central register and ReCore [reconciliation ledger](https://github.com/DDex89/recore-sbec3/blob/dinofuel-128k/DOC_RECONCILIATION.md). No changes to stock source, ROMs, calibration, XDF, CI or hardware. No new simulator results claimed.

- [Stock spark race gate review](docs/en/spark-race-gates.md) (SBEC3-stock/SPARK-RACE-GATES-01): qualifies the existing static race inventory by immutable mode and stock calibration; source-only, remaining paths open.


## 05269854 stock evidence index

- [Canonical catalogue](docs/catalogue/05269854.md): EEPROM-REUSE-02, OPTIONS-DELTA-01, OPTIONS-XREF-02, OPTIONS-EXEC-03, OPTIONS-READERS-04, OPTIONS-DESCRIPTORS-05 and independent GPT evidence.
- [Direct option branches](docs/en/05269854-option-xrefs.md), [additional reads](docs/en/05269854-option-readers.md), [descriptors and CCD](docs/en/05269854-option-descriptors.md).
- [Port RAM](annotations/ports/05269854/ram.json), [port bits](annotations/ports/05269854/bits.json), [limited XDF](xdf/05269854.xdf). Source and isolated native checks do not imply complete integration or HIL qualification.

- [ADC and CCD $1C producer](docs/en/05269854-adc-ccd.md): table-driven ADC destination F8328, source-level trace; physical pin and units remain open.

- [Mass 854 RAM delta](docs/en/05269854-ram-delta.json) (RAM-DELTA-08): 877 reference names classified; 165 inherited context-matched aliases, 205 explicit names total. Source-only, not full RAM ownership qualification.

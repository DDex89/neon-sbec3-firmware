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

## Current Stock S01 closure gates (2026-12-04)

[Live cross-project S01 worklist](https://github.com/DDex89/ECU-Test-Bench/blob/main/STOCK_S01_WORKLIST.md#sbec3--cpu16), tasks B01–B04 and C01. All 12 stock variants across A–G remain in scope. [A/B EEPROM](docs/en/eeprom-128k-audit.md) and [reset](docs/en/reset-128k-context.md) exact selected evidence reused. [Family C](docs/en/s01-family-c-reset-shutdown.md): 05293148AA source recovery and verified build complete; C-05 native reset/restore/admission, C-06 native write/producer witnesses, C-07 source scheduling/timeout readback and P1696 boundaries; C-08 native failure confirmation, slot/aging, repeated producer and two early-rekey trajectories through first Main. Next natural Main ordering, interrupted writes, prolonged shutdown/heater and full cold boot; do not rerun completed matrices. [256 KiB D/E/F/G](docs/en/shutdown-256k-audit.md) source comparison and [OBD shadow](docs/en/fault-obd-qualification.md) remain separate from full native shutdown and G additional persistence. 05269854 source reuse and isolated exact-ROM checks are not full S01 integration. Preserve parallel 854 owner and Family C owner; no global stage advance, firmware/XDF/CI/hardware changes. 

- [854 static SRAM byte-lane inventory](docs/en/05269854-ram-lanes.json) (RAM-LANES-09): all 2048 offsets, 1277 with direct lane references, 223 named offsets, separate peripheral entries and remaining candidates. Not native ownership proof.

- [854 XDF](xdf/05269854.xdf), OPTIONS-XDF-10: 37 entries, including 27 reviewed flags; source and metadata checks only for expansion, full exact-ROM validation pending. Remaining RAM aliases handled per subsystem.

- Stock S01 C-G: [RING-OWNERS-12 / SCHEDULE-13](https://github.com/DDex89/neon-sbec3-firmware/blob/cda5da12d3285c2b1d6491cc22c6f21ed4f65ef8/docs/en/s01-family-c-reset-shutdown.md#foreground-scheduling-delta--s01-ring-schedule-13-2026-12-04) — direct scratch owner and foreground order, C misfire implementation distinction, factory E/F/G initialization reference. Native last-writer/IRQ and prolonged shutdown open.

- [S01-RING-IRQ-16](https://github.com/DDex89/neon-sbec3-firmware/blob/dc6ce3237fc8ad25b84a9a32a12936b98a99c4d5/docs/en/s01-family-c-reset-shutdown.md#irq-dependent-ring-counter-ownership--s01-ring-irq-16-2026-12-04): shared Scratch0 traversal count and existing diagnostic ownership evidence; both C and D-G producer bounds, 24 reviewed direct ring calls. Conditional source candidate only; E/F/G validity initialization is not IRQ protection. See live worklist for native/Shutdown gaps.

- [S01-RING-TAILS-17](https://github.com/DDex89/neon-sbec3-firmware/blob/fd6da4cca2ba0f15ed8cdfe5a4f186738affa9af/docs/en/s01-family-c-reset-shutdown.md#shared-interpolation-tail-write-domain-delta--s01-ring-tails-17-2026-12-05): six bank0 sources; selected Lookup3D/Lookup3DNorm -> Interpolate8 write-domain edge excludes direct Scratch0/7/8/9 aliases under normal stack/stock Z. C and D-G LookupResult destinations independently resolved; remaining aliases and actual IRQ admission open. No new native execution.

- [S01-RING-LAST-WRITER-18](https://github.com/DDex89/neon-sbec3-firmware/blob/49f8bd8c0121b4b949b8824921b90377ce226f8f/docs/en/s01-family-c-reset-shutdown.md#obd-descriptor-value-provenance--s01-ring-last-writer-18-2026-12-05): resolves the OBD descriptor value domain at the conditional STY Scratch8 across six C–G sources; both Scratch8.0 states possible, natural last-writer and IRQ reachability open. No new native execution.

- [CAL-DISCOVERY-18](https://github.com/DDex89/neon-sbec3-firmware/blob/9b23f91b1a41d4cde7f121f1620cb296dc468da1/docs/en/05269854-calibration-discovery.md): 05269854 X/XK preservation across EepromReadByte, two 403E lookup witnesses among 340 symbolic calls (bounded source scan); 16 raw MAP/BARO threshold domains, 123 other residual reviews, physical unit disposition remains open for all 139; known 320 table addresses vs 45 curated. No native generator/checker, no ROM/XDF/generator changes.

- [S01-RING-LAST-WRITER-19](https://github.com/DDex89/neon-sbec3-firmware/blob/6a487e7c0c0a2d7dd0665f591f3f4456afdb333c/docs/en/s01-family-c-reset-shutdown.md#post-report-obd-tail-write-domains--s01-ring-last-writer-19-2026-12-05): six-ROM late OBD record/status and freeze-frame write domains; no Scratch0/7/8/9 intersection in selected paths under stock Z/index/stack. AH-only selection fragment and MisfireFaultRecord successors remain open; no native execution.

- [S01-RING-LAST-WRITER-20](https://github.com/DDex89/neon-sbec3-firmware/blob/f8722f898dc2cfc2368ab56e4db88aff4c4286f6/docs/en/s01-family-c-reset-shutdown.md#misfire-clear-successors-and-ah-dead-fragment--s01-ring-last-writer-20-2026-12-05): named MisfireFaultRecord clear successors and computed destinations qualified across six sources; conditional P0700 validity transfer on D-G; AH six-byte fragment decoded as ordinary single-descriptor instructions with no normal entry edge. Native last-writer and IRQ open.

- [CAL-DISCOVERY-19](https://github.com/DDex89/neon-sbec3-firmware/blob/ba408a68a05dd9ddd4867fb10ce0705b5f001fe2/docs/en/05269854-calibration-discovery-19.md): 22 additional exact-ROM 2D tables (142 bytes), known union 342, seven unresolved immediate-pointer sites traced conditionally; 36 multi-pointer lexical calls, all 42 pressure domains classified, six RPM word thresholds qualified. Research-only generator candidate and manifest; native validation pending, S01 OPEN.

- [S01-RING-MAIN-21](https://github.com/DDex89/neon-sbec3-firmware/blob/cb754de1aa28a856c119eefcd5ce33215a1e8826/docs/en/s01-family-c-reset-shutdown.md#main-phase-and-g-extra-helper-delta--s01-ring-main-21-2026-12-05): six-ROM phase80 mask admission (90 OBD rows), counter writer inventory and IPL0 return, selected G extra helper write domains, G phase-gated Scratch0 writer, AH four ordinary aging-row read-path delta. No native execution; actual IRQ and natural last-writer remain open.

- [CAL-DISCOVERY-20](https://github.com/DDex89/neon-sbec3-firmware/blob/b77373755aab157674b6e113822029eaa30a00ac/docs/en/05269854-calibration-discovery-20.md): 71 further scalar source qualifications incl 2170 corrected rpm8; 132/194 qualified, 62 final-unit pending. Five word-step tables (59 bytes, 1280 source-model checks) extend known union to347. Isolated matching checker and reviewed-only inverse axes; native full generation pending.

- [S01-RING-MAIN-22](https://github.com/DDex89/neon-sbec3-firmware/blob/4cbe64d02798609f6c3a78f9ee9ff42f6a44806f/docs/en/s01-family-c-reset-shutdown.md#byte-identical-ahai-freeze-frame-read-path-and-phase-mask-alias-delta--s01-ring-main-22-2026-12-05): byte-identical AH/AI reconstruction, SHA-256 matched; exact-byte freeze-frame selection model across 1024 supplied row/ID pairs (290 extra AH matches, not native or naturally reachable defect counts); all 20 banks fixed phase-mask alias scan, C O2 indexed candidates qualified. Native CPU16/IRQ and natural Main admission remain open.

- [S01-RING-MAIN-23](https://github.com/DDex89/neon-sbec3-firmware/blob/092967dac5dae7877369d3f6056fe7cd91f2b210/docs/en/s01-family-c-reset-shutdown.md#pit-admission-and-traversal-count-interference--s01-ring-main-23-2026-12-05): six-ROM PIT parity/configuration gates, G stock PCI negative control for SCI clear chain, selected post-monitor IPL transitions, 18 conditional counter-replacement arithmetic cases (13–16/16–19 current-word reads, terminal-DEC control); actual IRQ/native admission remains open.

- [S01-RING-MAIN-24](https://github.com/DDex89/neon-sbec3-firmware/blob/b53281969cda52c4a136d0830ffcb1c29d15a88f/docs/en/s01-family-c-reset-shutdown.md#pci-pit-dispatch-and-conditional-post-irq-scratch-ownership--s01-ring-main-24-2026-12-05): G stock PCI PIT 128 schedule words, 17 distinct destinations within 18 searched entries, 46 selected fixed store/RMW sites without scratch overlap; conditional post-clear tail retention of Scratch0, CCD dispatch still open, abstract overscan flag/selection sensitivity (3584 synthetic cases, not native).

- [CAL-DISCOVERY-21](https://github.com/DDex89/neon-sbec3-firmware/blob/1971154c452f31120aa6f72938ccdcc33e914eab/docs/en/05269854-calibration-discovery-21.md): five raw word-step grids (54 payload bytes) added to isolated layout; 39 condition lists separately inventoried, not admitted; 133/194 scalar addresses consolidated, 216C distinct threshold paths. Native XDF validation pending, S01 OPEN.

- [CAL-DISCOVERY-22](https://github.com/DDex89/neon-sbec3-firmware/blob/15e36302ae156e8f063606f3da7613d4e8146f6c/docs/en/05269854-calibration-discovery-22.md): indirect 05B1 event counter resolved (512 source-model cases); 0269 diagnostic ADC producer distinguished from live MAP; eight nominal battery temperature and three signed angle qualifications, 144/194 scalar addresses, 50 pressure/voltage pending. Native validation pending; S01 OPEN.

- [CAL-DISCOVERY-23](https://github.com/DDex89/neon-sbec3-firmware/blob/23640136115c70c945959322a08c4b3ee237fc35/docs/en/05269854-calibration-discovery-23.md): complete 194-address digital disposition (50 RAW physical-open), fresh ROM SHA-256 match, 228 scalar bytes; conditional event cadence; strict word-step checker and 24 isolated Python checks. Full native XDF pending; S01 OPEN.

- [S01-RING-MAIN-25](https://github.com/DDex89/neon-sbec3-firmware/blob/2819ad99f421093b20fb7ea934898d47ad1b8f8d/docs/en/shutdown-256k-audit.md#normal-shutdown-call-inventory--s01-ring-main-25-2026-12-05): six-image normal shutdown call inventory (106 lexical sites); four 256 KiB bank0 blobs match prior baseline. B03/B04 open; native and physical qualification pending.

- [S01-RING-MAIN-26](https://github.com/DDex89/neon-sbec3-firmware/blob/52bb6ed739b50e33af5d9c38a89be58998c77710/docs/en/shutdown-256k-audit.md#normal-key-offrekey-sampling-contract--s01-ring-main-26-2026-12-05): six-ROM ordinary shutdown/rekey source comparison, 98 abstract sample checks (33 key-off, 65 rekey), zero mismatches. Native lifecycle, AJ and physical qualification pending; S01 OPEN.

- [S01-RING-MAIN-27](https://github.com/DDex89/neon-sbec3-firmware/blob/7f1e83846389ea4fca7036e9167050986181541d/docs/en/shutdown-256k-audit.md#normal-peripheral-completion-and-retained-state-helper-comparison--s01-ring-main-27-2026-12-05): six-ROM normal peripheral/retained-state helper comparison, 18 lexical slices (362 lines), distinct C and D-G domains; native lifecycle and AJ pending, S01 OPEN.

- [CAL-DISCOVERY-24](https://github.com/DDex89/neon-sbec3-firmware/blob/71299cb44180a180129bbd774a19cd4fca5f46f3/docs/en/05269854-calibration-discovery-24.md): 347-table geometry union, 7189 bytes, no scalar/table overlaps; existing curated 121 elements match geometry/annotations after normalizing equivalent strides. 139 additional scalars review-only, bench physical qualification plan. Full native generation pending; S01 OPEN.

- [S01-RING-MAIN-28](https://github.com/DDex89/neon-sbec3-firmware/blob/0503a7da1de238f483ee23e621531f46e0f8fdf8/docs/en/shutdown-256k-audit.md#ai-aj-calibration-reconciliation--s01-ring-main-28-2026-12-05): AI/AJ existing caldiff independently reconciled against AI catalogue, 70 tables/687 bytes and 122 constant rows; separate AJ image and native qualification pending; S01 OPEN.

- [S01-RING-MAIN-29](https://github.com/DDex89/neon-sbec3-firmware/blob/933bca6e7f42eb835be90615d66a765963d2da8b/docs/en/shutdown-256k-audit.md#ai-aj-provenance-and-annotation-parity--s01-ring-main-29-2026-12-05): AI/AJ recorded hash provenance, four identical annotation files, 400/402 matching table definitions, 1404 scalar and 10 special definitions match; 80/212 residual offsets visible in existing report. Exact binary and native AJ qualification remain open.

- [CAL-DISCOVERY-25](https://github.com/DDex89/neon-sbec3-firmware/blob/8e64d36f59e6139fe01014cfab98769c95e29e0f/docs/en/05269854-calibration-discovery-25.md): two separate direct-indexed candidates (19 bytes, no overlaps), standalone read-only geometry comparator with 19/19 isolated native tests. Known table union347 unchanged. Full native XDF pending; S01 OPEN.

- [CAL-DISCOVERY-26](https://github.com/DDex89/neon-sbec3-firmware/blob/5a490674cbb48e6b07d2ef1742e5ab73c4c39018/docs/en/05269854-calibration-discovery-26.md): read-only adaptation seed consumer provenance and adjacent selector candidate; independent 45/45 published curated XDF geometry readback; full native XDF pending; S01 OPEN.

- [S01-RING-MAIN-30](https://github.com/DDex89/neon-sbec3-firmware/blob/d8c374ac333cfe5a62bbbe8d90189d165accccf4/docs/en/shutdown-256k-audit.md#family-g-normal-main-loop-entry-reconciliation--s01-ring-main-30-2026-12-05): normal Family G main entry resolved; E/F initial 33-call sequence compared with G 35-call sequence, BARO helper equivalence not established. Native lifecycle remains open.

- [CAL-DISCOVERY-27](https://github.com/DDex89/neon-sbec3-firmware/blob/b312cc0d442f93bedf7485e6956cf6ee4923a6c5/docs/en/05269854-calibration-discovery-27.md): exact published native geometry regression 19/19 PASS; candidate adjacency checked against all 582 existing spans with zero intersections; actual full XDF and ROM-byte qualification pending; S01 OPEN.

- [CAL-DISCOVERY-28](https://github.com/DDex89/neon-sbec3-firmware/blob/ba47d8e03d46f5db6b4c609f130188fc59fb71eb/docs/en/05269854-calibration-discovery-28.md): historical stock ROM base64 retrieval restored, fresh SHA-256 verified; adjacent selector read-only structural qualification, 65536 isolated source-model cases, no out-of-domain indexes; three structures/27 bytes separate from 347 tables. Full native XDF and persistence pending; S01 OPEN.

- [S01-RING-MAIN-31](https://github.com/DDex89/neon-sbec3-firmware/blob/88be5dc880439435ee281e54785c98dfb5dd8c80/docs/en/shutdown-256k-audit.md#family-g-baro-acquisition-and-additional-main-loop-helpers--s01-ring-main-31-2026-12-05): G runtime BARO publication in ReadAnalogInputs, separate Sub_2CBA6 scheduling, pressure-control-related late main helpers; D/E/F comparison and emulator ordering. Static source only; native lifecycle and physical mapping open.

- [CAL-DISCOVERY-29](https://github.com/DDex89/neon-sbec3-firmware/blob/dae88e9b982028cca12ad7bbb93843dc9f66fdbb/docs/en/05269854-calibration-discovery-29.md): consolidated 583 spans/8175 bytes, 169653 pair comparisons with zero intersections, all 194 scalar and three direct-index stock byte rows match, 39 condition headers match; full native XDF pending; S01 OPEN.

- [S01-RING-MAIN-32](https://github.com/DDex89/neon-sbec3-firmware/blob/fcdf898a09b00dc8d907bc674dd288d8a2fadf35/docs/en/shutdown-256k-audit.md#baro-ownership-and-acquisition-consumers-across-stock-families--s01-ring-main-32-2026-12-05): nine available stock variants screened across MAIN-31/32, four G acquisition consumers, two indexed O2 candidates distinguished from direct BARO stores, peripheral-output association. Static only; native timing and full indirect ownership open.

- [S01-RING-MAIN-33](https://github.com/DDex89/neon-sbec3-firmware/blob/b89c1a67e82eeba02d7109a7dced98d86c5ab5c7/docs/en/shutdown-256k-audit.md#family-g-shared-adc-ownership-and-multiplexed-destinations--s01-ring-main-33-2026-12-05): G shared ADC ownership (40 direct named writes, nine contexts), eight multiplex selector descriptors and four non-BARO destinations, MAP/BARO publication states and native qualification requirements. Static only; no emulator or firmware change.

- [CAL-DISCOVERY-30](https://github.com/DDex89/neon-sbec3-firmware/blob/ec5e67b9fa4482e24d6fd27f7b52d8e8ebd47243/docs/en/05269854-calibration-discovery-30.md): curated XDF 94/94 numerical nodes and 139 embedded components match prior metadata; 121 category references valid under generator convention; persistence and full native XDF pending; S01 OPEN.

- [CAL-DISCOVERY-31](https://github.com/DDex89/neon-sbec3-firmware/blob/712ab3faf552ab894c9dad61417f979fe190fb3d/docs/en/05269854-calibration-discovery-31.md): pinned stock conditional adaptation seed-copy inactive; initialization/runtime evidence separated from unproven reset/retention/restore; inventory unchanged; S01 OPEN.

- [S01-RING-MAIN-34](https://github.com/DDex89/neon-sbec3-firmware/blob/8a986b275a02e7746bb1b144a910315290016697/docs/en/shutdown-256k-audit.md#family-g-adc-readiness-and-scheduler-timebase--s01-ring-main-34-2026-12-05): Family G nominal PIT/GPT timebase and main-loop wait, heater gate, distinct ADC readiness ordering; abstract 512 pressure and 512 PIT input classes, not native tests. Actual timing/ownership remain open.

- [CAL-DISCOVERY-32/33](https://github.com/DDex89/neon-sbec3-firmware/blob/94ae0e58710b6ad34f999410404e66522a7677a8/docs/en/05269854-calibration-discovery-32-33.md): canonical 37 item IDs preserved in curated; 6/347 and 45/347 tables respectively. Exact native geometry regression 19/19 and complementary envelope regression 13/13 PASS; both actual published XDFs pass equivalent independent lexical envelope check. Full native generation and adaptation persistence pending; S01 OPEN.

- [S01-RING-MAIN-35](https://github.com/DDex89/neon-sbec3-firmware/blob/5e6dddb64d9729a9bcee3d67ac77ce2924c8cd82/docs/en/shutdown-256k-audit.md#cross-family-maptps-filtering-and-pressure-sample-coherence--s01-ring-main-35-2026-12-05): nine MapTpsFilters and ReadMap bodies and nine IC1 call sites compared; G-only pre-poll pressure acquisition gates, retained-sample processing, separate raw/processed/derived sample provenance; three filter destinations resolved. Static only.

- [CAL-DISCOVERY-34](https://github.com/DDex89/neon-sbec3-firmware/blob/3f667de09a946013dbd4733da70b1e26ae90f73d/docs/en/05269854-calibration-discovery-34.md): exact published canonical XDF restored locally (Git blob verified), native envelope PASS 37 items, native six-table subset geometry 966 cells no errors, exact regression reruns 32/32; DNS still blocks checkout and full generation; S01 OPEN.

- [S01-RING-MAIN-36](https://github.com/DDex89/neon-sbec3-firmware/blob/5e03151fc51a2674b199da50fbdfd009b81274e0/docs/en/shutdown-256k-audit.md#family-g-pressure-consumers-and-filterword-arithmetic--s01-ring-main-36-2026-12-05): scoped G 05032017AA four-bank named pressure operand inventory (220 matches), distinct MAP/BARO/vacuum/fuel-adder provenance, FilterWord abstract integer bounds (33,554,432 endpoint-model cases, zero violations), existing simtest coverage gap review. No new CPU16 runs; cross-variant consumers, natural ordering, residual aliases and physical qualification remain OPEN.

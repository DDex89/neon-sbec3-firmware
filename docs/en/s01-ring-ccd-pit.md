# Stock SBEC3 S01 — archived CCD PIT and bus IRQ successor review

Research ID: SBEC3-stock/S01-RING-CCD-PIT. S01/B03/B04 remain **OPEN**.

## Provenance and scope

Imported from Codex's 2026-12-05 transfer, `S01-RING-IRQ-handoff.md`, and local documentary commits 252dbf5b5ea5ea743c6c74e676afa624a4ced8d6 and 091bb8569bce8537f8674075df4e9b1866e08b24. The archive contains the patches but not the original ROM binaries. The following is the archived static/abstract evidence, not a new independently executed verification. Reuse [MAIN-24](s01-family-c-reset-shutdown.md) for G PCI dispatch, [HIGH-RPM-TIMER-04](high-rpm-timer-gates.md) for the AH receive bound, and [MAIN-25 through MAIN-30](shutdown-256k-audit.md) for normal shutdown and AJ provenance. Do not duplicate their test counts.

## Archived CCD PIT review

| Stock ROM | Schedule words | Searched JMP entries | Selected fixed write sites | Indexed sites |
|---|---:|---:|---:|---:|
| 05269833AH | 128 | 18 | 44 | 11 |
| 05269833AI | 128 | 18 | 45 | 11 |
| 05293190AC | 128 | 18 | 45 | 11 |

The archived review reports manifest-matched ROMs, 196,608 index arithmetic checks across the three images with zero mismatches, and resolution of every schedule word. These were arithmetic and static checks, not CPU16 instruction execution. Under ordinary stock pointer and stack assumptions, the selected CCD transmit branch, buffer/queue and local-variable destinations were reported outside RING scratch. This narrows the scoped post-diagnostic PIT successor question left by MAIN-24, without establishing actual post-RTI state.

## Archived CCD bus interrupt review

| ROM | Selected fixed write sites IRQ4 / CCD IRQ2 |
|---|---:|
| 05269833AH | 23 / 10 |
| 05269833AI | 25 / 10 |
| 05293190AC | 25 / 10 |

The bounded receive/clear destinations and selected fixed writes were reported outside RING scratch, subject to stock pointers and normal stack assumptions. The prior AH receive-bound result is reused, not counted again; the extension concerns AI/F and selected additional write domains. The archive also reports an additional F IRQ2 admission condition. Other dispatcher branches and foreground receive are not qualified.

## AJ scope and remaining gates

The archived comparison reports a manifest-verified AJ image with SHA-256 936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3, matching AI in the selected PIT, CCD schedule/handlers and bus IRQ wrapper/dispatcher spans and selecting the same CCD branch. This is limited to the archived comparison, not independent verification of AJ or general equivalence of its calibrations/options.

Actual IRQ request admission/order after PIT RTI, natural last-writer ownership, uninterrupted Main, remaining computed IC1/QSPI and IRQ2/foreground receive paths, full Shutdown and physical hold-up/EEPROM durability remain open. No additional native execution or HIL was run for this import. No firmware, ASM, FLASH, calibration, XDF or CI changes.


## Transfer completeness audit — 2026-12-05

Source pin [26c37c734](https://github.com/DDex89/neon-sbec3-firmware/tree/26c37c73432aed2f3ecf3194ef3a9ac0aaed3f15) resolves in GitHub. Codex reported nine matching published source blobs (bank0, bank3, equates for each D/E/F ROM), three manifest matches and local ROM decoding. The transfer audit verified the manifest document and source revision, not the original ROM bytes or the decoder execution. Original patch fingerprints (SHA-256): CCD PIT 51b69200f2840925d8ed6a9511f84a4274d8b0118f50752fd7408e82990ac48c; CCD IRQ 1eeb86e499999d66623031ce5dca4b7e5821b8c682248183e9d735df94a7e024.

### Reported coverage retained from both source patches

- The 196,608 arithmetic checks comprise 65,536 incoming D values per ROM, not 196,608 instruction executions. The bounded schedule comprises 128 words per ROM (384 total); all 18 entries are represented in each schedule. Builder frequencies match across AH/AI/F: 32, 28, 16, five groups of eight, two groups of two and eight singleton builders. The count sums to 128. The reviewed suffix admits the CCD call only on the timer-expiry path with the stock option selecting CCD; the other path skips it. Prior MAIN-23/24 diagnostic admission remains separate.
- The lexical write scan includes shared helper bodies and explicitly excludes separately entered BusRxAck, BusTxSecurity, BusTxTimer, BusTxSparkEvent and BusTxEvent. The 11 indexed sites consist of 3 transmit buffer stores, 4 local-stack stores, 2 queue word stores and 2 shared transmit word sites. The six-slot queue does not write on the all-occupied exit. The reported zero intersection is restricted to these sites, normal pointer extensions and valid stack.
- The IRQ4/IRQ2 follow-up reuses the preceding BusTxByte / BusTxStart review. Both wrappers raise IPL7; the CCD IRQ2 dispatch requires the bus event and F has an additional IoIrqEnable condition. The IRQ4 receive bound was evaluated over 256 index values, producing 12 possible byte destinations; the CCD IRQ2 branch clears three words of the selected buffer. AI/F additionally write SecurityTimer and BusMsgFlags. The scoped receive/clear span is F89A2–F89AD. The fixed-site counts above include word lanes. No actual IRQ admission/order was measured.
- The AJ manifest SHA-256 is recorded above; the reported matching AI/AJ spans are PIT 08344–08439, schedule/dispatch/scoped CCD bodies 30000–30C21, wrappers/dispatcher 0899A–08A13, and selected IRQ4/CCD IRQ2 bodies 30C22–30DFD. AI Options032E is 40 hex and AJ is 20 hex; both select CCD (bit 2 clear). Neither all AJ calibration nor other diagnostic admission, frame values or physical operation is qualified.

The two archived patches are complementary, not independent evidence for the shared helper domains. Their remaining gates are retained: abnormal stack/address states, actual post-RTI state and interrupt ordering, other IRQ2 branches, foreground CcdReceive, natural Main and prolonged Shutdown/HIL. S01/B03/B04 remain OPEN. No new native or physical test count.


### Transfer traceability — remaining source-detail omissions

The original CCD PIT and CCD IRQ patches contain the following finer-grained source inventory; retain it as reported static evidence, with the same normal-address/stack premises and no new test count.

- The selected source spans are CcdTransmit at 3060E, the schedule at 30000–300FF and bounded JMP table at 30100–30147. The archived index relation is 2 × ((old index + 1) mod 128), with the published index high bit preserved. The builder counts are E4Map 32, None 28, B4Speed 16, FuelUsed/EepromMsg/24Speed/A4SparkStatus/42SpeedCtl eight each, D4Charge/8CTemps two each, and eight other singleton builders. The PIT suffix uses PciTimer97B; the reported expiry reload is 18 hex. The selected stock option is 40 hex in AH/AI/F.
- The archived indexed-site inventory identifies transmit-buffer spans F8990–F8993, F8996–F8999, F899C–F899F; local stack writes within the first three bytes of the four-byte locals; six queue slots starting at F897E with stride six and last base F899C; shared copy/clear bases F897E, F8984, F8990, F8996 and F89A2, with the maximum byte F89AD. These are conditional source-domain observations, not observed memory traces.
- The archived handler span inventory is AH IRQ4 30BBA–30CD5 and CCD IRQ2 30CD6–30D81; AI IRQ4 30C22–30D51 and CCD IRQ2 30D52–30DFD; F IRQ4 30C28–30D57 and CCD IRQ2 30D58–30E03. Fixed-site counts and the scoped receive span are given above. No claim for other IRQ2 branches.

No independent verification of original ROM bytes or additional native/physical runs in this transfer. The reported conditional retention result does not establish natural Main or post-RTI state. S01 remains OPEN.

## Independent execution of archived static checks — 2026-12-05

The original seven FLASH images and the seven original/portable Codex script pairs were supplied separately in `SBEC3-S01-RING-IRQ-evidence.zip` (SHA-256 `3377e7a52cd9e51bcbefa98cac34df98d3c1317bccebc0cd1574cef6ce2b4f54`). All 63 payload hashes in its manifest matched; all seven original ROM hashes matched the two previously reviewed GitHub ROM manifests. The original and portable script variants differ only in file paths. The handoff is byte-identical to the previously transferred handoff.

All seven portable scripts were executed again in a separate Linux environment under Python 3.13.5, twice, with exit code 0 and empty stderr. Their 146 substantive stdout lines matched the archived rerun logs exactly after excluding the five-line log header. The ROM check reproduced six byte-identical in-memory source builds and all its supplied comparison assertions. This supersedes the earlier lack-of-original-ROM/replay limitation for these archived static checks only; historical transfer notes are retained. Evidence level: independently executed reproduction of the supplied static methodology, not independent implementation of the analysis tools, native CPU16 execution, real interrupt admission, full lifecycle validation or HIL. No additional unique case count is claimed. EEPROM images were not supplied. No firmware, ASM, FLASH, calibration, XDF, CI or hardware changes. S01/B03/B04 remain OPEN. Private ROMs and evidence archive are not published.

## Nominal CCD dispatch and telemetry model qualification — 2026-12-05

Reproduction runner: [tools/stock_s01_ccd_nominal_audit.py](https://github.com/DDex89/neon-sbec3-firmware/blob/7851ac719591f27443cb99cf7aca0c020bad9c46/tools/stock_s01_ccd_nominal_audit.py), Git blob cf79fc7e2282551d2e0eb25dc8932dc5df7a8dc8, SHA-256 f1652ce16a82aa05107196f3289d9f74fdbe7d3ddb8bb7c7f48de930291afb22. The published blob matches the locally executed runner. Private evidence ZIP CRC and four original ROM SHA-256 values passed. Interpreter, frame model, decoder and ISA table normalized LF blob IDs match the reviewed stock revision bccf0a2319270a598cfa11b1a76b5f3c9bb6e77b. No original ROM binaries published.

| Original ROM | Nominal dispatch inputs / executions | Selected full routine inputs / executions | Result |
|---|---:|---:|---|
| 05269833AH | 128 / 256 | 124 / 248 | PASS |
| 05269833AI | 128 / 256 | 124 / 248 | PASS |
| 05269834AJ | 128 / 256 | 124 / 248 | PASS |
| 05293190AC | 128 / 256 | 124 / 248 | PASS |
| Total | 512 / 1024 | 496 / 992 | PASS |

For each original ROM, all 128 ordinary schedule positions were executed through dispatch up to the selected builder's entry. Expected cyclic index and target came directly from the original schedule words and independently enumerated jump-table entries. All 18 distinct builders were reached per ROM. Both frame modes agreed on selection and instruction count; observed maximum was 119 instructions, not a hardware-cycle or deadline estimate. FLASH unchanged and modeled writes restricted to RAM. This is not execution of all 18 builder bodies.

For the selected ordinary MAP telemetry and empty schedule branches, the routine was executed to return with an empty modeled queue and supplied busy-transmitter status, without physical bus transmission. Three nominal telemetry input pairs at each of 32 schedule positions and one empty-frame check at each of 28 positions per ROM give 96+28=124 cases per image. Expected frame bytes/checksum, queue state or no-frame behavior, return stack, index and unchanged FLASH checked; both modes agree. This supplements, rather than recounts, the previous static 196608 arithmetic checks. Dispatch and full-routine inputs overlap; no combined independent-case or global count claimed. The interpreter and raw-frame mode share the same instruction semantics. All tests completed with exit 0; no mismatches.

**Nominal CCD schedule dispatch: PASS (instruction model). Selected MAP/no-frame construction: PASS (supplied normal state). Dynamic qualification of the complete IRQ/peripheral lifecycle: OPEN.** No autonomous IRQ recognition, arbitration, bus timing or physical traffic modeled by these tests. Remaining builder bodies, transmission completion, receive-side and foreground integration, PIT/IRQ composition, natural Main, continuous Shutdown and physical validation remain separate. ReCore 05269854 timing fixtures are variant-specific evidence, not qualification for these four images. No firmware, ASM, FLASH, calibration, XDF, CI or hardware change. S01/B03/B04 remain OPEN.

## Nominal sensor telemetry and buffer preservation — 2026-12-05

Runner: [stock_s01_ccd_sensor_audit.py](https://github.com/DDex89/neon-sbec3-firmware/blob/a7ee0a8032b9ef13a4af7b3f02773d831b0a9e16/tools/stock_s01_ccd_sensor_audit.py), Git blob 3aa7f6946b8b149875d61afd62f4528fefcfd59b, SHA-256 98964601df549da09d0d8c691e5fce7ed79550df7c9b93e75a22aa10e0ee6a09. Published blob matches the executed file. Python 3.13.5; evidence ZIP CRC and all four original ROM hashes checked. Local interpreter, frame model, decoder, ISA table and earlier nominal runner normalized LF Git blob IDs matched those at a7ee0a8.

| Ordinary sensor telemetry | Inputs across AH/AI/AJ/F | Executions in both frame modes | Result |
|---|---:|---:|---|
| Coolant and battery temperature | 128 | 256 | PASS |
| Battery and target charge voltage | 128 | 256 | PASS |
| BARO and intake-air temperature | 64 | 128 | PASS |
| Total | 320 | 640 | PASS |

All five scheduled occurrences per image, four raw sensor input pairs, four supplied normal buffer-occupancy states and two shared-interpreter frame modes were exercised through return. Verified selected frame data/checksum, index progression, restored stack, preservation of input data and already occupied buffers, and unchanged FLASH. In 80 inputs / 160 executions with no free buffer, existing buffer data remained intact. This proves only the selected modeled behavior under a supplied busy-transmitter status; it does not prove transmission, delivery, availability, timing or absence of loss of a newly generated frame. Observed maximum 118 instructions, not hardware cycles. No mismatch. The three additional ordinary builder bodies are distinct from earlier MAP/no-frame tests; do not add overlapping executions to global unique-case totals.

The reviewed ReCore timing documentation is for a separate 05269854 image and cannot establish peripheral timing for AH/AI/AJ/F. Complete timing, other builder bodies, real bus lifecycle, interrupt admission and continuous lifecycle remain OPEN. S01/B03/B04 OPEN; no firmware, calibration, XDF, hardware, CI or private binary publication.

## Sequential nominal CCD state continuity — 2026-12-05

Runner: [stock_s01_ccd_continuity_audit.py](https://github.com/DDex89/neon-sbec3-firmware/blob/45d22834b854e59d94fb71d3ca47a84eb4ba30c5/tools/stock_s01_ccd_continuity_audit.py), executed and published Git blob 8a107e840be72d5d8485331c21787c14fa10814b, SHA-256 98dcfc10c9ec91d0f0d24aeffdc4476b40bdd7ef7b3ddf1b55f5f708fd7b2a7f. Python 3.13.5; private original evidence ZIP CRC and all four pinned ROM hashes passed. Local interpreter/frames/decoder/ISA and the two earlier nominal runners matched published normalized LF blobs. Initial publication differed only by one extra blank line; corrected and verified exact blob.

| Original ROM | Maximal contiguous eligible schedule segments | Histories | Routine executions, both frame modes | Result |
|---|---:|---:|---:|---|
| 05269833AH | 28 | 448 | 2080 | PASS |
| 05269833AI | 28 | 448 | 2080 | PASS |
| 05269834AJ | 28 | 448 | 2080 | PASS |
| 05293190AC | 28 | 448 | 2080 | PASS |
| Total | 112 | 1792 | 8320 | PASS |

Only the five previously qualified ordinary sensor/empty-frame categories were included. Every eligible contiguous circular schedule segment was derived from the original image; 65 of 128 positions per ROM, maximum length five calls. Each segment was tested with four initial buffer occupancy states and four nominal input histories. A single CPU instance was retained throughout each segment, varying ordinary sensor inputs but not reinitializing the queue, register state or schedule index between calls. A simple expected-state model checked data and occupancy after each return, preserved input bytes and older queued data, restored stack and RAM-only writes; FLASH unchanged at the end of each history. Both shared-interpreter frame modes produced identical traces; 4160 routine calls per mode, maximum 118 instructions per call (not hardware cycles). Exit zero, no mismatch. Prior isolated inputs overlap; no additive global independent-case count.

**Selected sequential state continuity PASS.** This is not a complete schedule, real bus delivery, a continuous natural Main execution or a timing model. Unqualified builder categories end the tested sequences; the busy status is supplied throughout, no autonomous completion or interrupt admission modeled. S01/B03/B04 remain OPEN. No firmware, calibration, ASM, XDF, hardware, CI or private ROM changes.

## Nominal climate telemetry qualification — 2026-12-05

[Executed runner](https://github.com/DDex89/neon-sbec3-firmware/blob/5db35032282c6d32064b4c796ff717c135c76ad3/tools/stock_s01_ccd_climate_audit.py), Git blob 8499707c644248253be3f6907463471dfb777bf3, SHA-256 5b03cfb334a057c56df749799ac15ab2e5d6914ede99fb098f8bcffa58f3a261; published blob matches executed file. Python 3.13.5. Four original ROM hashes and private evidence ZIP CRC verified. All four variants passed 20 inputs / 40 executions each: total 16 climate data inputs and 64 climate sensor inputs, 80 inputs / 160 executions in two frame modes. Original calibration values and options retained; expected data derived from original image and source-reviewed nominal sensor behavior. Checked payload/checksum, buffer preservation, stack, input preservation, index, RAM-only modeled writes and unchanged FLASH. No mismatch. Existing sensor regression separately reran 320 inputs / 640 executions PASS; not counted again as new evidence.

Seven of 18 builder categories now have selected nominal full-return evidence; this is category coverage, not exhaustive scenario coverage. No option modification, physical traffic, autonomous IRQ, peripheral timing or complete lifecycle verification. The two modes share an instruction interpreter. S01/B03/B04 remain OPEN. No firmware, calibration, XDF, CI, hardware or private ROM publication.

## Selected foreground CCD receive on AI, F and AJ — 2026-12-05

Evidence ID: `SBEC3-stock/S01-CCD-RECEIVE-MAIN`. Reuses the preceding CCD PIT, IRQ4/IRQ2 and telemetry evidence. This covers consumption of an already-ready receive buffer at `CcdReceive` entry. It adds 12 selected receiver routine executions. Earlier dispatch, transmit and archived static reruns are outside this count.

### ROM identity and ownership

Original `05269833AI`, `05293190AC` and `05269834AJ` each matched the published SHA-256 manifest. Tracked AI/F source baseline: `8b575001f66e7d0b440e528c0ce696c5a465eb2f`. The original AI/AJ bytes match throughout `$3017C–$3052D`; F differs at ten bytes in that span and was exercised separately. All three have Options032E.2 clear. The AI/F Main source calls `CcdReceive` on the CCD branch after `EepromWriteQueue` and before `BusEepromWrite`. This run made no AJ Main predecessor trace.

The CCD IRQ2 handler publishes CcdRxFlags bit 0 for the buffer at `$F89A8` and bit 1 for the buffer at `$F89A2` after accepting a message. Foreground checks bit 0 first. It reads the message ID, clears the selected ready bit, processes the message and clears that buffer's six bytes. The shared tail rechecks bit 1 and can consume `$F89A2` within the same invocation. The static source inventory found 108 fixed write/RMW sites and three indexed word-clear sites per AI/F body. The resolved fixed byte lanes and `$F89A2–$F89AD` buffer clear range do not intersect `$F80F0–$F80F9`. Transitive writes from the conditional `SkimKeyCheck` and `ReportFault` calls are excluded.

### Selected instruction-model executions

| Original ROM | Initial ready states | Result |
|---|---|---|
| 05269833AI | Empty, each buffer alone, both buffers | 4/4 PASS |
| 05293190AC | Empty, each buffer alone, both buffers | 4/4 PASS |
| 05269834AJ | Empty, each buffer alone, both buffers | 4/4 PASS |

The test starts the original routine at `$3017C` with supplied ready bits and ordinary A/C status messages (`$7E`). Assertions cover final ready bits, each buffer's six bytes and final A/C flag bits. With both buffers ready, the final flags distinguish consumption of `$F89A8` before `$F89A2`. Python 3.14.3 rerun with the existing instruction interpreter matched all lines of the saved output. Local runner SHA-256: `97d42a9d7b3171ccf11145530a850d211966ce23363dc29dd5b32ba05d4b9c7d`. Local log SHA-256: `3685e8a11c960258c883bcf62300f9ae20b6557149ecdf51383398d8c0b13472`.

Actual IRQ admission and interleaving, the continuous Main path, other receive message branches, transitive ownership, continuous Shutdown and HIL remain open. S01/B03/B04 OPEN. No firmware, ASM, FLASH, calibration, XDF, CI or private ROM changes.

## Selected IRQ2-to-foreground CCD receive composition — 2026-12-05

Evidence ID `SBEC3-stock/S01-CCD-RECEIVE-IRQ2`. Reuses the preceding foreground receive result and the archived CCD interrupt write-domain checks. The new step is publication of the ready bit by original CCD handler instructions, followed by foreground consumption on the same modeled CPU state. The prior 12 direct receive calls are excluded from the new count.

[Runner](../../tools/stock_s01_ccd_receive_irq2_audit.py). The original ROM images of `05269833AI`, `05293190AC` and `05269834AJ` match the stock SHA-256 manifest. The runner invokes `Irq2Dispatch` at `$08A02` on AI/AJ or `$08A2C` on F and enters `CcdReceive` at `$3017C`. It supplies the receive buffer bytes, completion indication and byte count as peripheral preconditions. It checks the stock CCD option and A/C receive descriptor directly from each original ROM. The nominal A/C message uses the original receive descriptor; the invalid-checksum cases check normal rejection.

| Selected history per original ROM | Result across AI, F and AJ |
|---|---|
| Staged bytes without receive completion | 3/3 PASS |
| One accepted primary frame | 3/3 PASS |
| One rejected primary frame | 3/3 PASS |
| Both accepted, two permutations of A/C status | 6/6 PASS |
| Rejected secondary preserves the registered primary | 3/3 PASS |
| Total | 18 histories, 27 dispatcher and 18 foreground calls, 18/18 PASS |

Each history uses one CPU instance. Assertions check ready-bit publication by the handler, reset of the receive byte count, buffer preservation or clearing, restoration of the stack, the final A/C bits and exclusion of RING workspace and FLASH writes. With both buffers ready, final A/C bits match the order `$F89A8` then `$F89A2`. A rejected secondary leaves the accepted primary ready for the foreground call. Python 3.14.3 rerun matched the saved log. Maximum 165 modeled instructions per complete history, with no conversion to hardware time.

Actual IRQ2 admission and arbitration, IRQ4 byte accumulation, natural scheduling of Main, concurrent arrival and Shutdown/HIL remain open. S01/B03/B04 OPEN. No firmware, ASM, FLASH, calibration, XDF, CI or private ROM changes.

## Selected CCD byte receive through foreground consumption — 2026-12-05

Evidence ID `SBEC3-stock/S01-CCD-RECEIVE-BYTES`. Reuses the preceding IRQ2-to-foreground composition and checks the missing receive-byte stage. The original `05269833AI`, `05293190AC` and `05269834AJ` match the stock ROM SHA-256 manifest. The [runner](../../tools/stock_s01_ccd_receive_byte_lifecycle.py) calls the IRQ4 handler body at `$30C22` on AI/AJ or `$30C28` on F, then the stock IRQ2 dispatch and `CcdReceive` on one interpreter state per history. For byte delivery, the fixture supplies nominal input register values and invokes the handler directly. It supplies initial idle bus state. It leaves receive-buffer contents, byte count and ready flags to the executed handlers throughout each history.

| Selected history | Result across AI, F and AJ |
|---|---|
| Idle receive state followed by foreground | 3/3 PASS |
| One ordinary A/C status frame | 3/3 PASS |
| Two accepted frames before foreground, two status orders | 6/6 PASS |
| Rejected secondary preserves accepted primary | 3/3 PASS |
| Two successive foreground cycles reuse the primary buffer | 3/3 PASS |
| Total | 18/18 histories, 81 IRQ4 handler, 27 IRQ2 dispatch and 21 foreground calls |

After each byte, assertions check the assembled prefix, byte count, absence of early ready publication and preservation of the other buffer. Completion checks the accepted buffer or normal checksum rejection and resets the byte count. Foreground checks cleanup and A/C state. Both-ready histories distinguish consumption of `$F89A8` before `$F89A2`. Every call checks stack pointer restoration and write exclusion for the RING workspace. Original ROM contents are checked after each history.

Python 3.14.3 rerun matched the saved log. Runner SHA-256 `2073699d7f56d1553f87aef035d574e1ed08ecd15d0a5724b69cfd0e31c71bb4`, Git blob `e6a7f4872439853e63d61bfad6cf268ce90aa9fa`. Local log SHA-256 `bf846847ffb6bcec7afb5f24c022ef87ab82f0be16b64bee166a171a6a3c71f7`. Earlier prepared-buffer runs are excluded from these counts.

IRQ wrappers and arbitration, real CCD signaling, continuous Main and Shutdown/HIL remain open. S01/B03/B04 OPEN. No firmware, ASM, FLASH, calibration, XDF, CI or private ROM changes.

## Selected CCD caller slice in stock Main — 2026-12-05

Evidence ID `SBEC3-stock/S01-CCD-RECEIVE-MAIN-SLICE`. The [runner](../../tools/stock_s01_ccd_receive_main_slice.py) reuses the preceding 18 ordinary input histories on AI/F/AJ. It replaces the fixture's direct foreground call with execution of the original Main selector through the return from `BusEepromWrite`. Each original ROM matched the published SHA-256 manifest. Stock Options032E.2 remains clear. The selector reads the original byte at `$032E`.

| Original ROM | Executed foreground slice | New slice executions |
|---|---|---|
| 05269833AI | $0DE46–$0DE5D | 7/7 PASS |
| 05293190AC | $0DE68–$0DE7F | 7/7 PASS |
| 05269834AJ | $0DE46–$0DE5D | 7/7 PASS |

AI and AJ match byte for byte over the full indicated caller span, including the skipped PCI side. Each selected execution follows `CcdReceive` then `BusEepromWrite` and reaches the next call site, before executing `HighRpmTimerUpdate`. The fixture starts the slice with IPL0, an idle EEPROM request state and the buffers accumulated by the earlier IRQ4/IRQ2 fixture. The test checks exact subroutine call order, restored IPL and stack, buffer/ready and A/C outcomes, and lack of writes to RING scratch, the EEPROM request block or scoped QSPI registers and queue RAM. Observed 12–67 modeled instructions per slice. The 21 foreground slices are new execution coverage on the existing 18 histories. The previous IRQ4 and IRQ2 calls are reused and excluded from the new count.

Three separate no-completion controls start at the two EEPROM calls before the selector. Even with EEPROM request flags clear, `EepromWriteQueue` can issue background QSPI work there. The instruction model observes an SPCR2 write and the polling path before reaching the selector after 1,660 instructions per ROM. An exploratory 1,000-instruction budget was too short for this control. These controls describe the no-completion software path in the model. Peripheral completion, post-write verification and persistence stay open.

Rerun output matched the saved local log. Runner SHA-256 `37655a2b8fb24cd66d3397f189e6a33b0b131bde4c8870018fd65943be8925f7`, Git blob `30b39351fde5f44e904087b151a12d2e0ca72e3b`; local log SHA-256 `db3ac37df24a0eb91ac67849f323a4d14ad73e02ab5234597ae6b4cb00f164d1`. Actual IRQ admission, asynchronous peripheral completion, continuous Main, Shutdown and HIL remain open. S01/B03/B04 OPEN. No firmware, ASM, FLASH, calibration, XDF, CI or private ROM changes.

## Selected background QSPI read before CCD Main — 2026-12-05

Evidence ID `SBEC3-stock/S01-CCD-MAIN-QSPI-READ`. The [runner](../../tools/stock_s01_ccd_main_qspi_audit.py) extends the preceding selected Main slice through its two EEPROM predecessor calls. It executes the original image of `05269833AI`, `05293190AC` and `05269834AJ` from the foreground `EepromWriteService` call to the instruction after `BusEepromWrite`, before `HighRpmTimerUpdate`. Each ROM matches the published SHA-256 manifest. Stock CCD selection is unmodified. The fixture supplies IPL0, no pending EEPROM write request and one previously ready ordinary CCD frame. Hardware responses are supplied by a read-only QSPI fixture at the modeled status-read boundary. No actual EEPROM is used.

| Supplied condition | Executions across three ROMs and two cursor starts |
|---|---:|
| Status and background read complete at the first poll | 6 PASS |
| Both complete at the third poll | 6 PASS |
| Status reports EEPROM busy | 6 PASS |
| Status completes and background read never gets SPIF | 6 PASS |
| Software already marks QSPI in use | 6 PASS |
| Total | 30/30 PASS |

The checked cursors traverse the first two stock scan rows, selecting EEPROM read offsets $0000/$0001 and destinations $F8AD0/$F8AD1. The twelve completed reads update the corresponding destination before the CCD selector. A busy EEPROM ends after its status reply and a claimed QSPI produces no new transfer in these cases. With SPIF withheld on the background read, the stock polling path observes 255 status polls, signals the timeout and preserves the previous destination. The cursor advances on completed reads, busy status and read timeout. It stays unchanged when QSPI is already marked in use. Each case checks CCD consumption, IPL/stack restoration and exclusion of writes to the RING workspace, the EEPROM request block and FLASH. The fixture checks only selected status/read selectors. No EEPROM programming transaction is included.

Python 3.14.3 repeat matched the saved local log. Runner SHA-256 `33edf9e57079f73b38e89bd4ebf3195f0b3f278e2723851264b5defde1664f24`, Git blob `b5b100a415e06a6dba543eea376afee951bafed1`. Local log SHA-256 `3dee97e974870bfbb96fa3c5f19799c4ca92043f98aa991d09fe03547e734095`. Observed 50–937 modeled instructions through the selected foreground slice. Poll counts and instructions describe the fixture and software path, with no hardware timing measurement. Earlier no-completion controls and CCD byte/IRQ composition are excluded from these 30 cases.

Actual asynchronous QSPI completion, autonomous IRQ admission, continuous Main and Shutdown/HIL remain open. S01/B03/B04 OPEN. No firmware, ASM, FLASH, calibration, XDF, CI or private ROM publication.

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

# EEPROM service and readback audit (128 KB A/B)

Russian version: [../ru/eeprom-128k-audit.md](../ru/eeprom-128k-audit.md).

The source review started from 9487c2b6824d02828ec1d43fd88ece8300a50ef1 on
2026-11-26. The service-mileage section adds stock CPU16 execution with
supplied QSPI replies.

## Address and state contracts

| Routine / RAM | 04887050 | 05293013AC |
|---|---|---|
| EepromWriteService | $14188 | $1741E |
| EepromWriteQueue | $14050 | $172E6 |
| EepromReadInit | $140EA | $17380 |
| EepromPowerDownWrite | $13ED4 | $170F6 |
| EepromReadByte | $13F4C | $1716E |
| EepromStatusRead | $14144 | $173DA |
| EepromAddr word | $F8486 | $F84A2 |
| EepromData word | $F8488 | $F84A4 |
| EepromFlags byte | $F848A | $F84A6 |
| table cursor (EepromReadbackTableOffset) | $F848B | $F84A7 |

EepromWrite947 aliases the low byte of EepromAddr (address alignment test), EepromWrite949 aliases the low byte of EepromData (second data byte), and EepromWrite94B is a byte offset into the readback table, not a demonstrated retry counter. Flag bit 1 schedules rereading the matching table entry; both successful and error write completions can enter that path. The three identifiers have since been migrated in the reviewed A/B sources; see the migration note below. Flag bit 0 not established by this service.

Write service accepts byte addresses 0..511. The CPU16 BRSET instruction branches only if every selected bit is set (CPU16RM, p. 6-67, https://www.nxp.com/docs/en/reference-manual/CPU16RM.pdf). Thus BRSET EepromAddrLow,#03 selects split transaction only at address mod 4 = 3, not every nonzero low pair. Host enumeration of 512 valid addresses gives 128 split and 384 combined word-request branches; SRI slots 0,2,4,6 all take the combined branch. The split path sets bit 4 and clears bit 6. On a successful first-byte check, bit 4 skips the first explicit request clear but reaches common cleanup BCLR EepromFlags,#A0, which clears both bit 7 and bit 5, then invalidates EepromAddr to FFFF. Bit 4 remains set, and bit 1 schedules readback-table work. The next EepromWriteService call returns immediately unless another caller reasserts bit 7; there is no automatic next-byte continuation proved. Investigate queue/caller interleaving and hardware write boundaries for split addresses. This corrects earlier descriptions of misalignment and retained bit 7; no field defect is demonstrated. Error path reinitializes QSPI and reports fault when not already set, then clears request and in-progress flags; no bounded retry count proved. Invalid-address branch also clears bits 7/5 and sets address FFFF. Check residual bit 4/6 on errors.

Readback table: paired source words and destination offsets, A at $13F84/$13FEA (51 entries), B at $171A6/$17246 (80 entries). Host parsed all 131 pairs, checked unique EEPROM addresses and bounds. Cursor initialized to FE; increments by two, terminates at 66/A0. No blanket claim that all EEPROM writes are represented by this table; SRI ring 0..7 is separate. Queue reads EEPROM and copies returned byte into RAM only on carry clear; it is not a direct rewrite of failed payload. EepromStatusRead returns carry on failed read, but service compares A (and for word B) without an explicit carry check: test false-match failure cases.

## Power-down path

CheckPowerDown calls EepromPowerDownWrite separately, after stopping QSPI. This routine clears all EEPROM flags, submits a single byte, performs watchdog service and DelayLoop($1388), reads back and compares; success/failure both invalidate address. It is not a generic pending-word flush. In both variants one caller conditionally stores FlexEthanol to EEPROM $00C if absolute difference from RAM PowerDownCount is >= $18, option enabled and EEPROM fault clear; the RAM byte is now named StoredFlexEthanol. Direct zero-test consumers are traced below. Sudden power loss is not equivalent to this controlled path. No atomicity or data-retention guarantee established.

### CheckPowerDown gates and stored ethanol

The low bit of Options0324 is clear on all four archived family A/B
images. On 04887050 and 05293013AC the stock key-off tests entered from
the actual MainLoop call site, checked the key and reference-period
guards, and reached Reset with the checksum for marker $4AB5 on the
completed paths. The stock option kept the StoredFlexEthanol write path
inactive.

Ten stock entry checks included four completed key-off traces. With
the key held off, the supplied A and B cases executed 81,366 and 179,299
PowerInputHold iterations including the terminal heater-monitor hold.
The early key-on controls completed after one hold iteration. Those
are instruction-loop counts. The model supplies key and ADC states.
In these stock traces the already queued EEPROM address, data and flags
were preserved at the reset boundary.

Forty conditional checks entered the existing instruction stream after
the option gate with unchanged ROMs. Differences $17, $18 and $19 were
tested in both directions. With the EEPROM fault gate clear, an absolute
difference of at least $18 requested a single-byte write to $00C. A
matching readback updated StoredFlexEthanol. Enable, program and verify
timeouts and a readback mismatch preserved the previous RAM value. The
conditional paths continued through the stock NvChecksum publication
and Reset check. Real power hold, device timing and persistence on loss
of power remain open.
[Exact-ROM power-down audit](../../research/audits/stock/stock_power_down_audit.py)

Run `python research/audits/stock/stock_power_down_audit.py` with
both primary 128 KiB ROMs in `roms/`.

## Follow-up regression gates

- Extend non-ring checks to additional callers and request lifecycles.
- Check the device behavior of interrupted SRI writes, stale QSPI words and other PIT states.
- Check controlled shutdown caller sequencing, actual EEPROM device/page program semantics, power hold-up and brownout; no modifications to stock before exact-ROM verification.
- Sync symbol semantics and RAM dependencies to engineering docs, original SBEC3 and TurboNeon wiki when evidence complete. CI held.

## Exact-ROM service-mileage transactions

On 04887050 and 05293013AC the stock startup refreshed the four receive
words, SriMileageStore queued one word and EepromWriteService programmed
both bytes together at $00, $02, $04 or $06. A new mileage event stayed
latched while a request was active. With matching device status and
readback, the service cleared the request, activity and word flags and
invalidated the address. The readback table missed the SRI slot. The
subsequent ring refresh used the updated contents from the modeled device.

At $FFFF to $0000, the refreshed ring still contained a valid pair with
$FFFF as its numerically greatest word. The next event queued $0000 to
the same slot again. This was reproduced with both images, from each of
the four slot positions. Normal progression and the $FFFE boundary also
ran through complete write and readback.

Each image passed 12 two-write sequences, six isolated failures, three
successes at the 255th QSPI poll and a sequence of ten failed requests.
The failed paths included a busy status, sequence timeouts and mismatches
in both verified bytes. They cleared the request and activity flags
without rolling back the already published SriMileage. EepromFlags.6
remained set on the checked failures except the low-byte mismatch.
The ninth consecutive failed request recorded P1696 and the tenth
skipped another ReportFault call. A new request was required to attempt
another write. Neighboring RAM, the candidate RAM range and modeled device
bytes outside $00–$07 were preserved in the checked cases.

Run `python research/audits/stock/stock_vss_eeprom_audit.py` with
the four archived A/B ROMs in `roms/`. The device model supplies QSPI
replies and a byte store. [Exact-ROM mileage audit](../../research/audits/stock/stock_vss_eeprom_audit.py)

### SRI restart at a write boundary

The [P05269854 VSS-to-restart audit](../catalogue/05269854.md#vss-triggered-sri-write-readback-and-restart) extends the selected nominal and rollover cases to a VSS edge, native foreground dispatch, a modeled write and readback, and the next request after cold and warm Reset on the SOHC ROM.

04887050, 04887051, 05293013AC and 05293014AC passed 256 paired cold/warm
checks. Per ROM the fixture crossed the four write positions, starting
values $02FF and $FFFF, and eight supplied persistence states from request
through refresh. The two mixed-byte states retain either the old high
or the old low byte. The reported stage describes where the software ran
before the snapshot. The byte outcomes are inputs to the device model.

The cold reset sequence at $0CA90/$0CB90 calls QspiStartupConfig, then
copies the first QSPI word at $FFD18 into SriMileage at $F801E/$F8020.
This path reads offset $00 of the refreshed EEPROM ring directly. In
192 of 256 cases this value differed from the newest eligible ring word.
The matching-marker branch for $4AB5 skips this copy. The fixture seeds
retained RAM to check that branch.

At the next service-mileage event, SriMileageStore selects the greatest
unsigned word with a predecessor exactly one less modulo 65536. In these
fixtures, unchanged and mixed words repeated the intended write to the same
slot. A completed $0300 advanced the next request to $0301 in the next slot.
A completed $0000 after $FFFF still caused another write of $0000 to the
same slot. Physical persistence remains a bench check.
[Reset context](reset-128k-context.md)

### PIT during SRI ring selection

The real MainLoop calls at $0D16C/$0D2AC were interrupted at four
live-index boundaries from the first scan to the final read of Scratch0.
All four A/B ROMs passed 768 supplied PIT interleavings. Six ordinary
PIT states covered the heater shortcut, the countdown and all four
tick phases with CCD scheduling due. PIT preserved Scratch0/1 at
$F81F0/$F81F1, the receive words, the live return frame and the selected
EEPROM request. The deepest supplied case reached SP $87DE from $87FE.
Other PIT states and physical interrupt recognition remain open.

### P1697 and unusable ring records

The [05269854 fault and contention audit](../catalogue/05269854.md#eeprom-fault-aging-and-competing-writers) adds the stock SOHC pending-slot thresholds, repaired-ring gate, native phase-$80 aging and ordering against OutputTestEeprom for selected inputs.

The four ROMs recorded P1697 on the first mileage request in 28
unusable-ring cases. No programming request was queued. The tested
rings included erased, zeroed, gapped and zero-only successor records.
The fault flag prevented another report on the next event. All 16
controls with one valid nonzero successor queued the expected write
and left P1697 clear, even with unrelated values in the other slots.
The separate write-service failure counter is P1696.

## Exact-ROM address limits and controlled power-down write

The [P05269854 split and restart audit](../catalogue/05269854.md#eeprom-split-failed-verification-and-restart-boundaries) executes the split marker through MainLoop and checks both OutputTestEeprom and FuelTrimAdjustStore consumers, timeout comparison, and cold restart from supplied byte outcomes.

On the two 128 KiB ROMs, word requests at $1FC, $1FD and $1FE programmed
both bytes. At $1FF the split branch programmed and checked the high byte.
The low byte was outside that verification. Cleanup set EepromAddr to
$FFFF and left flags $12. The next EepromWriteService made no further
program request. EepromWriteQueue still refreshed the ring on a readback
table miss, leaving flags $10. At $200 the service sent write enable,
skipped programming and readback and left flags $40 with address $FFFF.

For the tested word request at $1E0, the service pointed the readback
cursor one word before the match. Successive EepromWriteQueue calls
published $1E0 and $1E1 into Z+$0339/$033A on 04887050 and
Z+$0353/$0354 on 05293013AC. Supplied busy and verification-timeout
controls left those RAM bytes unchanged.

EepromPowerDownWrite submitted the high byte at $00C and $1FF through
the actual watchdog/delay path, cleared the pending flags and invalidated
the address. A successful readback returned carry clear. A timeout,
high-byte mismatch or invalid address returned carry set. The new
regression covered 34 cases across both ROMs. The cases supply QSPI
responses and do not model power hold-up or actual write durability.
[Exact-ROM boundary audit](../../research/audits/stock/stock_vss_eeprom_audit.py)

## Initialization/readback map

All 51 family A and 80 family B table rows were exercised via the
ordinary EepromWriteQueue cursor on both variants of each family.
Across 786 supplied device outcomes, successful reads updated the
one selected destination. Busy status and verification timeout left it
intact. The EEPROM contents were held throughout these readback tests.
Family B successfully wrote 19 stock mirror bytes in $F870F–$F8720
and at $F8723. These destinations lie below the active stack in the
checked queue calls and reinforce the upper-page allocation exclusion.
No destination intersects $F85F2–$F85FF.
[Exact-ROM readback audit](../../research/audits/stock/stock_vss_eeprom_audit.py)

### 04887050: 51 entries

EEPROM byte address → RAM offset from Z ($F8000); table order preserved. Not a complete EEPROM allocation map.

| EEPROM | RAM offset |
|---|---|
| $00A | $062 |
| $00B | $063 |
| $008 | $48C |
| $009 | $48D |
| $097 | $38D |
| $098 | $38E |
| $00C | $344 |
| $00D | $48E |
| $00F | $490 |
| $062 | $491 |
| $063 | $492 |
| $064 | $493 |
| $065 | $494 |
| $066 | $495 |
| $067 | $496 |
| $068 | $497 |
| $069 | $498 |
| $06A | $499 |
| $06B | $49A |
| $06C | $49B |
| $06D | $49C |
| $06E | $49D |
| $06F | $49E |
| $070 | $49F |
| $071 | $4A0 |
| $072 | $4A1 |
| $050 | $4A2 |
| $051 | $4A3 |
| $052 | $4A4 |
| $053 | $4A5 |
| $054 | $4A6 |
| $055 | $4A7 |
| $056 | $4A8 |
| $057 | $4A9 |
| $058 | $4AA |
| $059 | $4AB |
| $05A | $4AC |
| $05B | $4AD |
| $05C | $4AE |
| $05D | $4AF |
| $05E | $4B0 |
| $05F | $4B1 |
| $060 | $4B2 |
| $061 | $4B3 |
| $090 | $4B5 |
| $091 | $4B6 |
| $092 | $4B7 |
| $093 | $4B8 |
| $1E0 | $339 |
| $1E1 | $33A |
| $1EF | $4B4 |

### 05293013AC: 80 entries

EEPROM byte address → RAM offset from Z ($F8000); table order preserved. Not a complete EEPROM allocation map.

| EEPROM | RAM offset |
|---|---|
| $008 | $4A8 |
| $009 | $4A9 |
| $097 | $3A7 |
| $098 | $3A8 |
| $00C | $35E |
| $00D | $4AA |
| $00F | $4AC |
| $062 | $4AD |
| $063 | $4AE |
| $064 | $4AF |
| $065 | $4B0 |
| $066 | $4B1 |
| $067 | $4B2 |
| $068 | $4B3 |
| $069 | $4B4 |
| $06A | $4B5 |
| $06B | $4B6 |
| $06C | $4B7 |
| $06D | $4B8 |
| $06E | $4B9 |
| $06F | $4BA |
| $070 | $4BB |
| $071 | $4BC |
| $072 | $4BD |
| $050 | $4BE |
| $051 | $4BF |
| $052 | $4C0 |
| $053 | $4C1 |
| $054 | $4C2 |
| $055 | $4C3 |
| $056 | $4C4 |
| $057 | $4C5 |
| $058 | $4C6 |
| $059 | $4C7 |
| $05A | $4C8 |
| $05B | $4C9 |
| $05C | $4CA |
| $05D | $4CB |
| $05E | $4CC |
| $05F | $4CD |
| $060 | $4CE |
| $061 | $4CF |
| $090 | $4D1 |
| $091 | $4D2 |
| $092 | $4D3 |
| $093 | $4D4 |
| $1E0 | $353 |
| $1E1 | $354 |
| $1EF | $4D0 |
| $0CC | $50A |
| $0CD | $50B |
| $0CE | $50C |
| $0CF | $50D |
| $0D0 | $50E |
| $0D1 | $70F |
| $0D2 | $710 |
| $0D3 | $711 |
| $0D4 | $712 |
| $0D5 | $713 |
| $0D6 | $714 |
| $0D7 | $715 |
| $0D8 | $716 |
| $0D9 | $717 |
| $0DA | $718 |
| $0DB | $719 |
| $0DC | $71A |
| $0DD | $71B |
| $080 | $4E1 |
| $081 | $4E7 |
| $082 | $4E6 |
| $083 | $4E8 |
| $084 | $4E9 |
| $085 | $4EA |
| $08A | $4E0 |
| $08B | $720 |
| $08C | $71C |
| $08F | $723 |
| $0DE | $71D |
| $0DF | $71E |
| $0E0 | $71F |

### 05269854 and 05007038/05293148AA (2026-12-22)

05269854 has the same 51-entry list at the same address as 04887050: the EEPROM indexes at $13F84 and the RAM copies at $13FEA. The 204 bytes are identical, and so are the RAM names of all 51 copies in the two images' annotations. `EepromWriteQueue` also walks the list the same way in both (`LDX #$3F84`, `CMPB #$66`). The restore and write-back mapping of 05269854 is therefore the 04887050 table above. Its exact-ROM behaviour (SRI, faults, split, restart) stays with the 854 catalogue audits linked above.

Family C keeps one list of pairs instead of two parallel lists: EEPROM index and RAM copy, 88 entries at $1EA80. `EepromReadInit` reads them up to $1EBE0. The order differs from families A and B: it starts with $08 -> SecurityStatus and $09 -> OutputTest94D.

The lists are now declared in every 128 KiB image, so each source shows every entry as `EEPROM $xxx -> RAM name`:

- `EepromReadbackList` and `EepromReadbackRam` in 04887050/51, 05293013AC/14AC and 05269854;
- `EepromReadbackPairs` in 05007038/05293148AA.

## Canonical A/B symbol migration

Stock [4e9cfff](https://github.com/DDex89/neon-sbec3-firmware/commit/4e9cfff96a3018d99b125c0ed9bff58f129408b8) and ReCore [9359bc6](https://github.com/DDex89/recore-sbec3/commit/9359bc64a21efbc3de45fe4bc227277b33c38f82) (private ReCore repository) migrate EepromWrite947 -> EepromAddrLow, EepromWrite949 -> EepromDataLow, EepromWrite94B -> EepromReadbackTableOffset in the A/B hand overlays, four port RAM/bit maps, and both checked-in bank1/equates sources. Addresses remain fixed; all 16 changed file blobs match between repositories. Nine instruction references and three stale inline bit comments per ROM updated. Inverse-name normalized source comparison and JSON parsing passed; no ROM/XDF changes. Full generator/build and exact-ROM regression remain pending. Other families retain legacy identifiers until independently audited.

PowerDownCount follow-up: all direct named zero-test consumers reviewed. AsdRelayControl (then named RunModeSwitch) $15200/$124E0 and B-only MonTaskB $1894E test nonzero RAM, defer while EepromFlags.7 is set, otherwise queue zero to EEPROM $00C. Together with EepromReadInit mapping $00C -> $F8344/$F835E and CheckPowerDown storing FlexEthanol there, this supports StoredFlexEthanol as the descriptive name. Indirect accesses and actual value scaling not exhaustively verified; the descriptive identifier is now canonical in A/B.

## Deferred integration checklist — B01/B02 per-ROM qualification and automatic profile selection (2026-12-11)

**Owner requirement; OPEN.** Maintain one explicit qualification chain for every exact ROM, not just a representative for each code family. This is a group 03 documentation addendum and a proposed integration gate for the common register owner (group 01), CPU16 owner (group 05), and other stock variant owners. It does not close B01/B02 or S01 and does not authorize physical ECU operation.

### Identity and known variant differences

The [stock ROM inventory](../../roms/README.md) is the size/SHA-256 identity source for 12 images. The ReCore `tools/variants.json` currently has eight identities; the four additional images 04887051, 05293014AC, 05293148AA and 05269834AJ have separate `annotations/ports/<PN>/stats.json` identities. Reconcile these existing sources rather than creating competing authoritative registries.

| Exact ROM | Family | Options0323 | Options0324 | Qualification lane |
|---|---|---|---|---|
| 04887050 | A | 81 | 72 | B01 primary |
| 04887051 | A | 05 | 32 | B01 sibling, independent calibration |
| 05269854 | A | 0D | 64 | B02 SOHC/ATX, independent profile |
| 05293013AC | B | 05 | 32 | B01 primary |
| 05293014AC | B | 81 | 72 | B01 sibling, independent calibration |

Hex values are from [A diff](../diffs/04887050_04887051.md), [B diff](../diffs/05293013AC_05293014AC.md), and [854 catalogue](../catalogue/05269854.md). All five have Options0324 bit 0 clear; the entire byte must not be inferred from family. On the four B01 images the flex-gated ResetF09 copy is skipped and its RAM word is within the warm-clear region. SriMileage is a separate retained word. See [reset context](reset-128k-context.md). Do not generalize these RAM offsets or reset expectations to 854 without its own evidence.

For B01 each of the four exact ROMs must resolve the following ordered chain independently: identity and immutable options; reset/clear boundaries; SRI nominal progression/wrap, split and readback; timeout/fault/retry; controlled shutdown and early/full rekey; warm Reset admission; first full MainLoop and retained/non-retained state; ordinary competing producer/lifecycle intersections; separately gated physical persistence. Reuse shared routines only with an explicit dependency and equivalence record. For B02 use the same structure but the 854-specific lifecycle, SRI/trim/output-test, ASD and cam-learning evidence in the catalogue; do not import A-primary expectations.

Existing group 03 local evidence IDs to reconcile with the common register, not new counts: B01-COMBINED-06, B01-AB-SIBLING-SRI-07, B01-AB-WARM-MAIN-08A, B01-AB-WARM-PASS-09/09A/09B and B02 lifecycle packages. The group conversation reports 09 stopped on an erroneous ResetF09 expectation, 09A stopped on a family-level full-byte option assertion, and 09B is pending execution results. Preserve the unsuccessful histories and corrections; do not count them as firmware defects or completed new native cases. Primary artifacts must be linked by the registry owner before treating these local results as published reproducible evidence.

### Future integration acceptance checklist

- [ ] ROM-PROFILE-01: reconcile all 12 SBEC3 identities (A: 04887050/04887051/05269854; B: 05293013AC/05293014AC; C: 05007038/05293148AA; D: 05269833AH; E: 05269833AI/05269834AJ; F: 05293190AC; G: 05032017AA). Give each an individual versioned profile keyed by exact size and SHA-256, with part/revision, family, MCU, memory layout, verified option/calibration values, applicable peripheral/fixture model and evidence references. Missing or conflicting values remain explicit.
- [ ] ROM-PROFILE-02: maintain a per-image ordered regression manifest with shared test IDs, individual parameters/expected results, prerequisites, code and model revisions, seed provenance, primary log/JSON/archive hashes and status (native, reused, conditional, blocked, not applicable with reason, or HIL pending). Never transfer PASS solely by family. Keep distinct test histories and individual attempts separate.
- [ ] ROM-PROFILE-03: at offline emulator load, identify the exact known image from size/hash, select the matching architecture/profile, validated memory and peripheral configuration and applicable regression chain. Filename and family are informative, not authoritative. Unknown, ambiguous, or inconsistent images must stop qualification with an explicit diagnostic; no silent nearest-family fallback. Manual diagnostic selection must be explicit and logged, and must not claim stock qualification.
- [ ] ROM-PROFILE-04: keep image/profile selection distinct from runtime state transitions (cold/warm reset, ordinary MainLoop, shutdown/rekey and applicable operating states). Derive offline runtime state from modeled inputs and observed firmware execution, not a forced test mode presented as natural reachability. Keep directed/synthetic tests and nominal native histories distinct.
- [ ] ROM-PROFILE-05: when switching images, create an isolated emulator session, reset transient state and bind retained state to the exact image/profile; do not carry incompatible RAM/EEPROM snapshots across profiles. Require explicit documented compatibility before any reuse. Log selected image, profile and model versions and mode transitions.
- [ ] ROM-PROFILE-06: qualify profile selection for every known identity and negative controls (wrong size/hash, renamed file, unknown image, conflicting metadata, stale snapshot); confirm correct per-image test dispatch, independent results, and missing-only regression after revisions change. Do not require live ECU access.
- [ ] ROM-PROFILE-07: group 01 reconciles and integrates this checklist into the common register/worklist; group 05 and other stock owners define their own architecture and ROM-specific obligations. Generalize the same contract to FCC/HC11 through its owner, without copying CPU16 addresses or assumptions.

Completion requires the individual manifests, offline selection/transition tests and registered primary evidence, not merely this checklist. Hardware/HIL acceptance stays separate.

### ROM-PROFILE-02 — group 03 qualification-chain inventory (2026-12-11)

Documentary inventory, not a new execution. Source baselines: Stock `d78d2aadd86b8d3042e30282425c75b705dda7ea`, ReCore `b15be82d554c99a2c83444aa83eebfb6aad1347e`, Test Bench `3b99f5f425b9411e88bb3e600c5d5d3f66eb78ff`. ReCore [SRI audit](https://github.com/DDex89/recore-sbec3/blob/b15be82d554c99a2c83444aa83eebfb6aad1347e/patches/spark/v2/stock_vss_eeprom_audit.py) (private ReCore repository) blob `ae373c92f19b8847088bc536e84304818f7b747c`: its first loop executes nominal transactions, failures, last-poll completion, consecutive failures, address bounds, selected readback and power-down writes only on the primary images; its second loop executes restart, PIT interleavings, all readback rows and invalid-ring controls on all four. An image in the second loop is not thereby qualified for the first loop.

Legend: **P** = documented exact-ROM execution within stated fixture scope; **L** = local owner-run result reported in group 03 conversation, primary evidence registration pending; **D** = directed conditional fixture, not natural stock admission (suffix to P/L); **O** = open, or no qualifying evidence established in this review; **H** = hardware gate deferred. These are evidence dispositions, not universal PASS labels.

| Ordered checkpoint | 04887050 | 04887051 | 05293013AC | 05293014AC |
|---|---|---|---|---|
| 01 Exact identity and option inventory | P, source identity | P, source identity | P, source identity | P, source identity |
| 02 Reset clear and SRI cold/warm pairs | P | P | P | P |
| 03 Nominal SRI progression, wrap | P | L: SRI-07 | P | L: SRI-07 |
| 04 Failure, final poll, consecutive faults | P | L: SRI-07 | P | L: SRI-07 |
| 05 Ordinary PIT during SRI and unusable-ring controls | P | P | P | P |
| 06 All readback rows | P, 51 | P, 51 | P, 80 | P, 80 |
| 07 Address limits, selected readback, power-down write | P | L: COMBINED-06 | P | L: COMBINED-06 |
| 08 Shutdown guards, early/full rekey to Reset boundary | P | L: COMBINED-06 | P | L: COMBINED-06 |
| 09 Conditional flex save | P-D | L-D: COMBINED-06 | P-D | L-D: COMBINED-06 |
| 10 Cold boot through shutdown/rekey to warm MainLoop entry | L: PRIMARY-WARM-PASS-10 | L: WARM-MAIN-08A | O: full chain not established here | L: WARM-MAIN-08A |
| 11 First complete warm MainLoop, nonzero retained SRI | L: PRIMARY-WARM-PASS-10 | L: WARM-PASS-09B | O: 10A pending | L: WARM-PASS-09B |
| 12 Remaining ordinary producer and interruption intersections | O | O | O | O |
| 13 Physical persistence / device timing | H | H | H | H |

Checkpoint 01 is identity and selected static option evidence, not native execution. Checkpoints 02/05/06 reuse 256 paired cold/warm fixtures, 768 supplied PIT interleavings, 44 invalid/valid-ring controls and 786 readback outcomes across the four images, once only. For 03/04, SRI-07 reports 22 independent stories per sibling (31 reported units including consecutive attempts). For 07–09, COMBINED-06 reports 42 units per sibling, including 20 directed flex-save controls. WARM-MAIN-08A reports two trajectories per sibling. These local result counts remain provisional for the central register until primary files are linked; no new counts in this addendum. WARM-PASS-09 and 09A retain their historical unsuccessful test assertions, not firmware defect classifications; no 09B result received at writing.

**Independent B02 chain — 05269854.** Use the [854 catalogue](../catalogue/05269854.md) and its own exact-ROM fixture; the A-family relationship is not a substitute for individual results. Ordered evidence checkpoints:

| Checkpoint | Published evidence pointer | Remaining gate |
|---|---|---|
| Identity/options and reset/restore | Catalogue: EEPROM startup restore, OBD state through reset, Stock Family A option delta | Individual full profile schema |
| Shutdown, quiet/running entry, early/full rekey | SHUTDOWN-REKEY-04, SHUTDOWN-BRANCHES-05, SRI-VSS-06 | Additional independent lifecycle intersections |
| SRI progression and retained state | SRI-VSS-06 | Residual persistence outcomes, not previously qualified |
| Ordinary EEPROM failure and producer ordering | EEPROM-FAULT-07, EEPROM-BOUNDARY-09, EEPROM-PRODUCERS-10 | Remaining ordinary caller combinations |
| ASD lifecycle | ASD-KEYOFF-08 | Local lifecycle follow-up registration |
| Cam learning, retained tally and trim repair | CAM-LEARN-11, CAM-ACCUM-12; catalogue sections through CAM-CLEAR-19 | Local boundary/warm-rekey evidence reconciliation |
| Watchdog and shutdown/restart | Catalogue: modeled watchdog deadline, continuous cam learning, held key-off restart | Autonomous model acceptance by CPU16 owner |
| Physical EEPROM/power timing | No HIL qualification claimed | Deferred hardware gate |

The local B02 series reports 269 independent native cases; not added to any published totals here. CAM-CLEAR-19 already occurs in both common registers and must be reused. Exact strings B01-COMBINED-06, B01-AB-SIBLING-SRI-07, B01-AB-WARM-MAIN-08A, B01-AB-WARM-PASS-09 and B02_REGISTRATION_HANDOFF_11 were absent in both common register texts at the reviewed Test Bench revision; this is an identifier search, not proof that equivalent evidence is absent.

**Next:** accept the 09B primary archive before changing checkpoint 11; reconcile the prior local artifacts with group 01; advance one missing checkpoint only. Profile data and automated execution remain future implementation (ROM-PROFILE-01/03–07).

### ROM-PROFILE-01 — candidate identity and configuration contract (2026-12-11)

Metadata reconciliation at Stock `d78d2aadd86b8d3042e30282425c75b705dda7ea` and ReCore `b15be82d554c99a2c83444aa83eebfb6aad1347e`. Stock [ROM inventory](../../roms/README.md), blob `15e1b33b1b4506e1db919eae96b637aac0ca9807`, contains 12 distinct part numbers and 12 distinct SHA-256 values. All 12 recorded hashes agree with the union of ReCore [variants.json](https://github.com/DDex89/recore-sbec3/blob/b15be82d554c99a2c83444aa83eebfb6aad1347e/tools/variants.json) (private ReCore repository) (8 entries, blob `61fbf1a664606e9b0cce40c163e6aa23ed1b1ea6`) and four port stats entries (04887051, 05293014AC, 05293148AA, 05269834AJ). All eight explicit ReCore sizes agree. The four port stats do not supply size; use the Stock inventory, not an inferred size from family. These are metadata checks, not fresh binary hashes or native execution.

Group 03 candidate profile records (all CPU16, 131072 FLASH bytes, 2048 SRAM bytes, per [image catalogue](images.md), blob `17ea4aa6d69527735631888d7da01d93036ba8af`):

| Part number | Family | SHA-256 | ReCore identity source | Stock option bytes 0323 / 0324 | Qualification lane |
|---|---|---|---|---|---|
| 04887050 | A | `4d564f3b3a49b4e3eba838562c7001fe5fa10b82756cf4e57aae0019ed3138ef` | variants.json | 81 / 72 | B01 primary A |
| 04887051 | A | `5bcb410b08030ba24973e72e352bfb7e1b456b28546cecba8d1de40c32aba8ec` | port stats | 05 / 32 | B01 sibling A |
| 05269854 | A | `aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38` | variants.json | 0D / 64 | B02 independent SOHC/ATX |
| 05293013AC | B | `e2cd98527a32d0618d0c3f0bc0b637440d3a10e3447f93a51ae2fff49e539f23` | variants.json | 05 / 32 | B01 primary B |
| 05293014AC | B | `504d2b0cd16be82dc8590188b55885e74e5107e45736d8d2d40fead4c373b487` | port stats | 81 / 72 | B01 sibling B |

The option values above are separately sourced from the two calibration-diff reports and the 854 catalogue. The A sibling comparison reports 939 changed bytes (620 table, 118 directly read constants, 201 other, 0 classified as code); the B sibling comparison reports 955 (633 table, 121 directly read constants, 201 other, 0 classified as code). Code classification alone does not establish runtime equivalence; preserve the remaining other-byte disposition and per-image expectations. The independent 854 profile must retain its own source, input model and regression obligations.

Proposed versioned profile fields, for the future offline integration owner; not an implemented loader schema:

| Field group | Required content / acceptance |
|---|---|
| Identity | exact part/revision string, architecture, FLASH length and SHA-256, catalogue source revision; no inferred identity from filename |
| Configuration | family and individually sourced memory layout, stock calibration values and model/fixture references; absent data is explicitly unknown |
| Evidence | independent ordered checkpoint IDs from ROM-PROFILE-02, primary artifact references, source/model revision, fixture provenance and per-checkpoint disposition |
| Compatibility | explicitly approved reuse dependencies with evidence; no cross-ROM automatic inheritance of PASS or retained state |
| Lifecycle | independently qualified cold/warm start and ordinary offline mode transitions; no live-vehicle operation claimed |
| Versioning | profile schema revision and profile data revision, change history, consistent identity across Stock/ReCore/Test Bench; old evidence remains tied to the original revision |

Reconcile through group 01 before establishing the authoritative machine-readable catalogue; do not create a second competing identity source. Other seven SBEC3 ROMs and FCC/HC11 profiles are the responsibility of their owners. This addendum defines candidate records for five group 03 ROMs and metadata consistency of the twelve-image inventory only. Full per-image configuration, automated selection, complete regression manifests, and independent binary verification remain OPEN. No new native tests; 09B still awaiting its primary result.

### WARM-PASS-09B — owner-run evidence intake (2026-12-11)

**8/8 PASS**, four independent histories each on 04887051 and 05293014AC (early/held key-off, two directed nonzero SRI seeds 032F/0390). Stock snapshot `804af3afbc053940aba680dd3c234df2c558ce55`; 122 Git blobs reported verified on owner WSL Python 3.14.4. Four core/fixture blob identities independently match that commit. Archive `B01_WARM_PASS_09B_NATIVE_20261211_104102_818815.zip` SHA-256 `31633f4f56064b355b1223041f5e1685f0953b1d67c508850cf2a431b7465357`; runner `8c1c844d91050b9c6e54ccb018d6336ca3402a89f5c7d8309a6ff3a397b0953a`; log `263e5d2d1e0b4f68de653edb3565c4c3bddf9ad24317e82f8ef9ea6e6a655fae`; JSON `9b4699b0e09feeb467fd373d8a04eef4a01e85d17204f00ff0d2bf563fbfe427`. Intake verifies all three archive member CRCs, both declared hashes, exact match to delivered runner and all eight JSON/log records. Primary archive retained locally, not uploaded here; group 01 registration pending.

Both images retain the supplied SRI through Reset, MainLoop entry, foreground tail and second MainLoop entry, with counter 0 -> 1, VSS/inverse 00FF, queue flags 00 -> 00 and ResetF09 zero. Both individual calibration assertions and flex-disabled branch observations pass. P1495 and P0412 recorded on all eight histories; cause not qualified. These are synthetic RAM seeds with ideal QSPI and model clocks, not a fault-free or physical persistence qualification. The two primary ROMs remain open at checkpoint 11. No repeat execution during intake.

09 and 09A remain historical unsuccessful test assertions; 09B supersedes them only for the stated matrix. Local cumulative group count 409 histories (140 B01, 269 B02), not a central register total. Additional owner files labelled CPU16-G05-FIRST-MAIN-EXECUTION-01-20261211 are separate synthetic CPU-only evidence at `afa7bdb4043e2b3341a329a5c1bcca48dba3304e` (32 cases, 128 loops, 512 Main steps, 192 startup steps, three supplied file hashes verified). They use different CPU16 core/frames/ISA blobs; no stock ROM or peripherals and no group 03 count or model-equivalence claim.

Next: remaining primary-ROM checkpoint 11 evidence and ordinary lifecycle intersections; avoid duplicating qualified sibling histories. B01/B02 remain OPEN.

### PRIMARY-WARM-PASS-10 — partial owner-run intake (2026-12-11)

Four independent 04887050 histories PASS; four 05293013AC histories BLOCKED before execution because the exact ROM could not be found. The received archive `B01_PRIMARY_WARM_PASS_10_NATIVE_20261211_110033_667885.zip` has SHA-256 `b009b0029b8c0da97a3b820ea5411cc088b546d8475e15b11b4dc92d348a6472`; runner `107be0f02c4918fa6df1698bbee83540fd2241b60ffb2e47d4c57e6217fd7bd2`, log `d31a346796e6cadf522d0817aa3dbbf1692cc50bf43d780118b25de31935851f`, JSON `7d8095eed630eaed30545c15c621eb1657b25ff91e56b425476b2c3f26c9f68b`. CRC 3/3, two declared member hashes and delivered runner equality verified; all four executed JSON rows match the log. Stock pin `804af3afbc053940aba680dd3c234df2c558ce55`, 122 Git objects reported verified in owner run. Primary raw ROM not included; archive held locally for group 01 registration.

04887050: early/held rekey, SRI 032F/0390 retained at all four boundaries; Options0324=72, ResetF09=0000, MainLoop counter 0->1, VSS/inverse 00FF, queue flags unchanged zero, 64 rekey polls, two passing checksum assertions per history. P1495/P0412 recorded; causes not qualified. First foreground pass 160632–160634 model clocks, not physical time. Scope is selected offline histories with synthetic RAM seeds and idealized QSPI.

Recovery 10A: only the missing 05293013AC cases, no repetition of A. Pinned Stock tools/build.py supports byte-identical reconstruction without a supplied ROM. Use the local exact image if available, otherwise reconstruct inside the disposable source snapshot and require independent size and SHA-256 equality with the existing catalogue identity. Prepared runner SHA-256 `cfe2eb88eae9bbd5efdefcf6504c74ea8b115e0c734077338c514daa8a56d743`. Seven selected function AST comparisons, compilation and four synthetic recovery checks PASS; actual rebuild and execution pending. No firmware modifications or new native runs during intake.

Local cumulative 413 independent histories (B01 144, B02 269), not a central registry total. B01/B02 OPEN.

### B01-WARM-DTC-PROVENANCE-11 — diagnostic observation correction (2026-12-11)

Static review and archive reconciliation only, no new native run. Reopened original 09B and 10 archives (SHA-256 recorded above); both ZIP CRC checks pass. All 12 unique successful histories have P1495 followed by P0412 in the `faults` dictionary. The interval between first calls in model clocks is 23580/23556 (04887050 early/held), 23264/23264 (04887051), 22696/22672 (05293014AC), identical for the two SRI seeds of each scenario. No 05293013AC execution available yet.

Pinned Stock `804af3afbc053940aba680dd3c234df2c558ce55`, tools/crank_cam_fixture.py blob `d7a0543a9dc427ccf768d5a93d2e177f3edce901`, lines 342–344 and 692–696: Bench.run records the first entry at ReportFault, keyed by IY descriptor, BEFORE the handler executes. Thus the earlier wording "DTC recorded" means a report call observation, not verified pending-slot admission, stored fault, MIL or freeze-frame publication. Keep original JSON unchanged.

| ROM | FaultTable base | P0412 row 33 pointer / attr | P1495 row B7 pointer / attr | Confirmation count byte |
|---|---|---|---|---|
| 04887050 | 3505 | 3703 / 03 | 3C2B / 83 | 1B both |
| 04887051 | 3505 | 3703 / 03 | 3C2B / 83 | 1B both |
| 05293013AC | 3530 | 372E / 03 | 3C56 / C3 | 1B both |
| 05293014AC | 3530 | 372E / 03 | 3C56 / C3 | 1B both |

Primary descriptors: A bank0 lines 5966/6098, B bank0 lines 5977/6109; sibling values derived from the published full FaultTable delta sections in the two sibling comparison reports (only rows 96,114,137,139,152 change, none 51 or 183). This is documented byte-delta reuse, not independent binary reinspection.

ReportFault A 1BD48, B 1E68C first tests descriptor attribute bit 7 (bank1 lines 17444 onward / 21543 onward). P0412 attribute 03 rejects admission at this gate. P1495 attributes 83/C3 permit admission, with count byte 1B (27); actual pending slot occupancy, counter evolution and eventual stored state not observed. B additionally has bit 6 set. Do not infer MIL state from this flag or a single call. The QspiOutputStatus table maps its low-byte mask 40 to P0412 (A bank1 5662 and 5760 onward; B 10446 and 10527 onward); LdpCircuitCheck A 1A2B2 / B Sub_1EE9A compares status with output state and can request P1495 (A bank1 15013–15034; B 22314–22335). The logged call-site provenance is not yet independently traced. Additional raw data in A bank1 also contains 3703, so the static mapping is not exclusive caller proof.

Reuse existing [bench I/O documentation](bench-io-128k.md#outputs): the generic crank/cam fixture explicitly lacks output-driver feedback. Its QSM completion is idealized; this makes the observed output diagnostic requests consistent with the documented model limitation, not proof of a physical electrical fault. Do not suppress diagnostic gates or alter stock calibrations to make the test pass.

Next diagnostic acceptance gate: in a separate offline observation trace, record first and subsequent report calls, caller, descriptor attributes, pending/confirmed state and actual output-status feedback provenance; distinguish raw requests from accepted/stored DTC. Keep 10A's remaining native histories as the immediate B01 priority. HIL and full output-driver fidelity remain open; no new native counts, local cumulative 413 (B01 144 / B02 269).

## Documentation audit checklist (TODO 118-120)

Cross-project pass, 2026-12-19, on ReCore dinofuel-128k, neon-sbec3-firmware 2aba2a7 and
turbonator-wiki 9b60711. Scripts were run locally and not committed.

| Check | Scope | Result | Status |
|---|---|---|---|
| `Eeprom*` / `Nv*` name followed by a $ address in prose | Markdown of all three repositories, DokuWiki pages | 66 pairs flagged; all are RAM ranges next to NvChecksum, call sites, EEPROM byte addresses ($00C, $1E0) or values. No wrong address. | done |
| Address and state contract table above | 04887050, 05293013AC annotations | All six routines and four RAM cells match; the table cursor is EepromReadbackTableOffset (now named in the table) | done |
| Readback table | exact-ROM code of EepromReadInit | 04887050 LDX #$3F84, LDE $0066,X, CPX #$3FEA: 51 pairs at $13F84/$13FEA; 05293013AC 80 pairs at $171A6/$17246, as stated | done |
| EepromFlags bit texts | `tools/flag_xref.py --flag EepromFlags` (neon) on both ROMs | ok; bit 0 has no single-bit access, consistent with its "unresolved" text | done |
| EEPROM names in prose missing from the annotations | all three repositories | none (`EepromMsg` in the S01 CCD note is a builder count label) | done |
| Wiki rows | sbec3_overview (EepromAddrLow, EepromDataLow, EepromReadbackTableOffset, StoredFlexEthanol) | addresses match both ROMs | done |
| Call relationships | 04887050, 05293013AC | EepromWriteService, EepromWriteQueue and SriMileageStore from MainLoop; EepromReadInit from Reset; EepromPowerDownWrite from CheckPowerDown; EepromStatusRead from EepromWriteService; NvChecksum from Reset and CheckPowerDown. EepromReadByte direct readers: Reset ($00C, $097, $099), BatteryTempInputs ($099), the diagnostic RAM-code path, EepromPowerDownWrite and EepromReadInit. Fixed: on 05293013AC/05293014AC the routine at $11EFC was unnamed (Sub_11EFC); it is the same code as 04887050 BatteryTempInputs (only addresses differ, plus one extra SUBA $0666 / BCS near the end), so the family B hand label now names it (neon 2aba2a7; byte-identical rebuild; ram_o2_indirect_audit.py and ram_candidate_audit.py updated and passed locally). | done |
| Copies of this document | ReCore docs/en/eeprom-128k-audit.md | This section came from the ReCore copy (moved 2026-12-21, owner decision); ReCore now links here | moved | done |

# Stock 256 KiB shutdown source comparison

Research ID SBEC3-stock/S01-SHUTDOWN-256K-01 — 2026-12-04. Source revision 972ac881c226d5677683b6084078b873e3afa0ff. Independent S01 slice, complementary to Common/S01-STOCK-RECONCILIATION-01..03; family C remains separate. This is source comparison only, not native execution or physical qualification.

## Scope and normalized comparison

Complete CheckPowerDown span up to HardwareCheck, strip comments, blank lines, normalize whitespace and replace defined local labels with ordinal identifiers (retaining branch topology). Counts include labels and any data lines; instruction count excludes them.

| ROM | Source | Normalized nonempty lines | Instructions |
|---|---|---:|---:|
| 05269833AH | [bank0](https://github.com/DDex89/neon-sbec3-firmware/blob/972ac881c226d5677683b6084078b873e3afa0ff/src/05269833AH/bank0.asm#L16375-L16524) | 150 | 129 |
| 05269833AI | [bank0](https://github.com/DDex89/neon-sbec3-firmware/blob/972ac881c226d5677683b6084078b873e3afa0ff/src/05269833AI/bank0.asm#L16562-L16720) | 159 | 137 |
| 05293190AC | [bank0](https://github.com/DDex89/neon-sbec3-firmware/blob/972ac881c226d5677683b6084078b873e3afa0ff/src/05293190AC/bank0.asm#L17619-L17777) | 159 | 137 |
| 05032017AA | [bank0](https://github.com/DDex89/neon-sbec3-firmware/blob/972ac881c226d5677683b6084078b873e3afa0ff/src/05032017AA/bank0.asm#L17078-L17247) | 170 | 147 |

AI/F normalized arrays equal at all 159 positions. AJ has no standalone ASM directory in this revision; [existing sibling diff](https://github.com/DDex89/neon-sbec3-firmware/blob/972ac881c226d5677683b6084078b873e3afa0ff/docs/diffs/05269833AI_05269834AJ.md) reports zero changed code bytes and 1021 changed total bytes. Treat AJ as related but retain independent calibration and runtime checks, especially transmission configuration. Not an independently verified AJ binary comparison.

## Common and different shutdown paths

All four source bodies select initial debounce count 20 when RefPeriod high byte is below 4, otherwise 8; the counter decrements on each call while key-off sampled. All contain 32 subsequent key-off polls, six injector word clears, FFFF TR0 and control flags, QspiWaitIdle, two PowerInputHold calls with BF40 and up to 25 with 0510. Each hold helper body is textually identical (including labels) across the four source files. Full no-rekey/no-flag wait is 130320 nominal helper iterations, not measured cycles or elapsed time. Early exits on key-on or TFLG1 mask05 bypass the explicit SystemFlags00A.5 clear at the end of that loop. All have conditional EquipmentProbe/O2HeaterMonitor/IacResetLoop, NvChecksum publication, PORTC.4 set, watchdog key-off wait and 64 rekey polls before checksum republish and software JMP Reset.

AH performs ChecksumCheck before the 32 key-off polls; AI/F/G perform it after. AI/F/G also test SPCR2 sign and SystemFlags945.7 before entering the qualified path, a gate absent in AH. AH sets TCTL1/CFORC with byte stores (stock Options032B.5 clear -> 2A/70), conditionally configures IoDriver68, clears IoDriver6E bit 13 and purge duty bytes and calls PurgePwmOutput. AI/F/G use a word store to CFORC (stock Options0335.2 clear -> 7200) and clear all seven IoDriver62..6E words; explicit IPL7 raise precedes the final checksum, unlike AH at that site. These are source differences, not proof of electrical equivalence or that every predecessor arrives with the same IPL. All four Options032C=00, so the conditional flex ethanol EEPROM write at 000C is bypassed in the reviewed stock configuration.

G adds a separate, non-flex EEPROM write path (bank0 17198–17207): compares a RAM byte against its saved mirror; conditionally calls the power-down writer and updates the mirror only on the carry-clear return. Exact data semantics, corresponding restore producer, writer failure and persistence remain open. No such extra block in AH/AI/F. Do not treat G as a calibration-only variant.

## Next evidence required

1. Full qualified and rejected key-off/rekey trajectories in native CPU16 simulator for AH and AI/F source groups, with separate G persistence cases; AJ exact ROM and configuration separately. Reuse existing shutdown-tail/OBD retention evidence without duplicating it.
2. Check QSPI wait admission, nested helper mask changes and reset cause/retained checksum across entry to main. Test actual stock peripheral states, distinguish supplied ready flags and hardware timing.
3. Map G additional EEPROM field's readers/writers, restore and failure lifecycle; then remaining non-shadow EEPROM ownership and ordinary relay sequencing. Do not count existing Enhanced/ReCore tests as stock execution.

No firmware, calibration, CI or hardware changes; S01 stays open.

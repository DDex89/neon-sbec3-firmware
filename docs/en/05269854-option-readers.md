# 05269854 additional direct option readers

Russian version: [../ru/05269854-option-readers.md](../ru/05269854-option-readers.md).

Evidence ID: SBEC3-stock/05269854/OPTIONS-READERS-04. Pinned source a3cf7c2777178af2e51da68c27750cbce9d3fd64; source scan only. Complements OPTIONS-XREF-02 and the already published exact-ROM OPTIONS-EXEC-03, not a new native test. Scan the same 13 absolute ROM bytes; exclude indexed operands and BRSET/BRCLR. There are 42 other sites: 21 LDAA, 20 LDAB, one ANDB. 35 have a first immediate BITA/B test within three source lines, allowing intervening index-register setup only. Eleven first-test zero/nonzero outcomes change against 04887050. BIT uses any masked bit, not the all-selected-bit predicate of BRSET. Counts describe source sites, not runtime frequency. The remaining seven include descriptor-indexed masks and a dynamic accumulator AND. Nearest labels are navigation hints.

| Source | Label hint | Operand | First immediate mask | 050 AND | 854 AND |
|---|---|---|---|---|---|
| [bank0:5656](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank0.asm#L5656) | Isr_GPT_IC3 | LDAB $031D | $0A | $02 | $00 |
| [bank0:6333](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank0.asm#L6333) | Isr_GPT_OC3 | LDAA $031D | $87 | $02 | $01 |
| [bank0:10726](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank0.asm#L10726) | ClosedLoopManager | ANDB $031E | — | — | — |
| [bank1:36](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L36) | SpeedCtlControl | LDAA $0325 | $20 | $00 | $00 |
| [bank1:1407](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L1407) | FuelLevelProcess | LDAA $031D | $0B | $02 | $01 |
| [bank1:2795](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L2795) | CalcEngineRpm | LDAB $031D | $60 | $00 | $00 |
| [bank1:3407](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L3407) | EquipmentDetect | LDAA $031D | $0B | $02 | $01 |
| [bank1:3428](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L3428) | EquipmentDetect | LDAA $031D | $0A | $02 | $00 |
| [bank1:4748](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L4748) | SciSendByte | LDAA $031D | $83 | $02 | $01 |
| [bank1:4955](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L4955) | ActuatorTestMain | LDAB $0326 | $08 | $00 | $00 |
| [bank1:4968](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L4968) | ActuatorTestMain | LDAA $031D | $01 | $00 | $01 |
| [bank1:4986](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L4986) | ActuatorTestMain | LDAB $0326 | $08 | $00 | $00 |
| [bank1:4999](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L4999) | ActuatorTestMain | LDAA $031D | $01 | $00 | $01 |
| [bank1:5013](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L5013) | ActuatorTestMain | LDAB $0326 | $08 | $00 | $00 |
| [bank1:5026](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L5026) | ActuatorTestMain | LDAA $031D | $01 | $00 | $01 |
| [bank1:5042](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L5042) | ActuatorTestMain | LDAB $0326 | $08 | $00 | $00 |
| [bank1:5055](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L5055) | ActuatorTestMain | LDAA $031D | $01 | $00 | $01 |
| [bank1:5074](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L5074) | ActuatorTestMain | LDAB $0326 | $08 | $00 | $00 |
| [bank1:5087](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L5087) | ActuatorTestMain | LDAA $031D | $01 | $00 | $01 |
| [bank1:5136](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L5136) | OutputTestIacToggle | LDAB $0326 | $08 | $00 | $00 |
| [bank1:5157](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L5157) | OutputTestIacToggle | LDAB $0326 | $08 | $00 | $00 |
| [bank1:5205](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L5205) | OutputTestOcFire | LDAB $031D | $87 | $02 | $01 |
| [bank1:5216](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L5216) | OutputTestOcFire | LDAB $031D | $18 | $00 | $00 |
| [bank1:5224](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L5224) | OutputTestOcFire | LDAB $031D | $9F | $02 | $01 |
| [bank1:5243](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L5243) | OutputTestOcFire | LDAB $031D | $18 | $00 | $00 |
| [bank1:5716](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L5716) | QspiOutputStatus | LDAA $031D | $01 | $00 | $01 |
| [bank1:5730](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L5730) | QspiOutputStatus | LDAA $031D | $0A | $02 | $00 |
| [bank1:5766](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L5766) | QspiOutputStatus | LDAA $031D | $01 | $00 | $01 |
| [bank1:6612](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L6612) | CcdReceive | LDAB $031D | $0B | $02 | $01 |
| [bank1:6988](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L6988) | CcdTransmit | LDAB $031D | $01 | $00 | $01 |
| [bank1:9342](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L9342) | FanRelayControl | LDAA $0326 | $08 | $00 | $00 |
| [bank1:11044](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L11044) | O2HeaterTest | LDAA $031E | — | — | — |
| [bank1:11647](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L11647) | O2IdleMonitor | LDAA $0329 | — | — | — |
| [bank1:11650](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L11650) | O2IdleMonitor | LDAA $031E | — | — | — |
| [bank1:12778](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L12778) | FuelSenderMonitor | LDAA $031D | $0B | $02 | $01 |
| [bank1:12919](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L12919) | CamCrankMeasure | LDAB $031D | $87 | $02 | $01 |
| [bank1:12946](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L12946) | CamCrankMeasure | LDAB $031D | $87 | $02 | $01 |
| [bank1:15872](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L15872) | O2ActivityWarm | LDAB $031E | — | — | — |
| [bank1:16681](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L16681) | O2NoActivityCold | LDAB $031E | — | — | — |
| [bank1:16714](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L16714) | O2NoActivityCold | LDAB $031E | — | — | — |
| [bank1:19342](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L19342) | KnockLearn | LDAA $031F | $C0 | $80 | $80 |
| [bank1:21444](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/src/05269854/bank1.asm#L21444) | ObdMonitorMain | LDAA $0325 | $40 | $00 | $00 |

## Selected complete decision sequences

- FanRelayControl, bank1 9342–9353: if the selector path at L16596 is entered, masks 08,04,02 are tested in order. 050 B4 selects X=62DA, 051 B2 selects X=62EA, 854 31 selects X=62FA. This establishes conditional descriptor selection, not relay wiring or reachability of L16596. Five ActuatorTestMain and two OutputTestIacToggle load sites use the same ordered masks; 854 falls through all three tests if reached. Do not infer all output tests unavailable.
- CcdTransmit, bank1 6988–7000: in the selected handler at L14B7A, 050/051 031D=02 clears RAM 0425 and D; 854=01 writes 1C to 0425, loads A from RAM 0328 and clears B. Identify dispatch ID and actual bus framing separately.
- Isr_GPT_IC3 and EquipmentDetect: first BIT mask0A on 031D changes nonzero to zero. QspiOutputStatus has mask01 and mask0A checks with changed outcomes; retain complete predecessor conditions.
- Seven non-immediate sites: ClosedLoopManager ANDB 031E; O2HeaterTest, O2IdleMonitor (two option loads), O2ActivityWarm, O2NoActivityCold (two loads). Their masks depend on register or table state; not covered by the immediate-test summary.

Next: extract descriptor rows with index ownership, resolve dynamic mask values, and qualify selected full paths. No firmware, calibration, XDF or CI changes.

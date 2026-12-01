# Interrupt-level races: candidates in the stock images

`tools/isr_races.py` looks for pairs of accesses that a higher-level interrupt handler can break:
a read and a later write back by separate instructions (lost update), separate byte reads of a
16-bit value a handler writes (torn read), separate byte writes of a 16-bit value a handler reads
(torn write). Single instructions are atomic on the CPU16 and are not reported. This is stock
reverse engineering; ReCore takes the results into account for its patches.

## Method

- Code and jump tables from `tools/analyse.py`; indexed jumps follow the jump table the analysis
  attached next to them.
- Interrupt levels from the init code of each image: PICR, ICR (with the IPA source on the adjusted
  GPT vector), QILR/QIVR; the autovectors $11-$17 are IRQ1-7 at levels 1-7. Vectors whose code
  reaches the reset code restart the program and are left out; a vector of unknown level would
  count as level 7.
- IPL by data flow: RESET starts at 7, each handler at its level; ORP and ANDP change the mask bits,
  PULM CCR and RTI make it unknown; a callee without such instructions leaves it unchanged.
- RAM: Z-relative offsets below $7000 (Z = $F8000). Accesses through X, Y or E are not resolved.
- A pair counts when a handler of a level above the lowest IPL possible at the first access writes
  (or, for torn writes, reads as 16 bits) the location. Every row is a candidate: whether the handler
  path can run at that moment is not decided.

All images set PICR $0338 (PIT level 3), ICR $B340 (GPT level 3, PAI on the adjusted vector) and SCI
level 3, so the PIT, GPT and SCI handlers do not preempt each other; the main loop runs at IPL 0.

| Family | Image | Candidates | Handler writes through X, Y or E (not resolved) |
|---|---|---|---|
| A | 04887050 | 47 | 30 |
| B | 05293013AC | 47 | 31 |
| C | 05293148AA | 44 | 51 |
| D | 05269833AH | 37 | 46 |
| E | 05269833AI | 43 | 66 |
| F | 05293190AC | 43 | 66 |
| G | 05032017AA | 43 | 65 |

## Candidates across the families

Rows are grouped by variable (or routine and offset for unnamed RAM) and the routine of the first
access; "Example" gives one image, the two access addresses and the class.

| Class | Variable | Routine | Families | Handlers | Example | Review |
|---|---|---|---|---|---|---|
| lost update | IacTarget | IdleTargetControl | ABCDEFG | PIT | 04887050 $066C $0B478→$0B480 | — |
| lost update | IdleMap32F | IdleMapLoop | ABCDEFG | PIT | 04887050 $0683 $0B6FC→$0B726 | — |
| lost update | IacTarget | IdleMapLoop | ABCDEFG | PIT | 04887050 $066C $0B8AC→$0B8CC | — |
| lost update | DiagCommand | IdleRpmTarget | ABC | GPT PAI (adjusted, IPA $B) | 04887050 $0472 $0C21A→$0C228 | — |
| lost update | SystemFlags00A | Reset | ABCD | GPT IC1, GPT PAI (adjusted, IPA $B) | 04887050 $0008 $0CD08→$0CD0C | — |
| lost update | MainLoop $039B | MainLoop | A | PIT | 04887050 $039B $0D316→$0D31E | — |
| lost update | HardwareCheck $086C | HardwareCheck | ABC | IRQ2 | 04887050 $086C $0DA62→$0DA74 | — |
| lost update | HardwareCheck $086D | HardwareCheck | ABC | IRQ2 | 04887050 $086D $0DA62→$0DA74 | — |
| lost update | MainLoopCounters $06C7 | MainLoopCounters | A | PIT | 04887050 $06C7 $0E672→$0E67C | — |
| lost update | MainLoopCounters $06C8 | MainLoopCounters | A | PIT | 04887050 $06C8 $0E672→$0E67C | — |
| lost update | Count3s | MainLoopCounters | AB | GPT PAI (adjusted, IPA $B) | 04887050 $010B $0E6A4→$0E6AC | Lost update reviewed on A: the main loop increments Count3s (LDAA, INCA, STAA $010B) while the PAI handler on the adjusted vector clears it with CLRW $010B ($05130); a clear between the read and the store is lost. The torn reads of the pair $010B/$010C are two byte variables (Count3s, MainLoopCounter) cleared together, not one 16-bit value. |
| lost update | VehicleSpeedRaw | SpeedCtlControl | AB | GPT IC3 | 04887050 $030A $105D2→$105D6 | — |
| lost update | SpeedCtlControl $030B | SpeedCtlControl | A | GPT IC3 | 04887050 $030B $105D2→$105D6 | — |
| lost update | HighRpmTimer | HighRpmTimerUpdate | ABCDEFG | GPT IC3, PIT | 04887050 $0350 $1238E→$1239A | Reviewed on A: HighRpmTimerUpdate reads the 16-bit timer twice (LDD, LSRD, LSRD, ADDD) and stores it (STD $0350) while IC3 and the PIT handler also write it: a handler write in between is lost. |
| lost update | HighRpmTimerUpdate $0351 | HighRpmTimerUpdate | A | GPT IC3, PIT | 04887050 $0351 $1238E→$1239A | — |
| lost update | HighRpmTimer2 | HighRpmTimerUpdate | ABCDEFG | GPT IC3 | 04887050 $0352 $123B4→$123C0 | — |
| lost update | HighRpmTimerUpdate $0353 | HighRpmTimerUpdate | A | GPT IC3 | 04887050 $0353 $123B4→$123C0 | — |
| lost update | SciErrors | SciRequestReceive | ABCDEFG | PIT | 04887050 $04BC $12A30→$12A3A | — |
| lost update | DiagFlags | SciRequestReceive | ABCDEFG | GPT PAI (adjusted, IPA $B), PIT | 04887050 $0476 $12AAE→$12AC2 | — |
| lost update | DiagCommand | SciRequestReceive | ABC | GPT PAI (adjusted, IPA $B) | 04887050 $0472 $12BA8→$12BBC | — |
| lost update | DiagCommand | ActuatorTestMain | ABC | GPT PAI (adjusted, IPA $B) | 04887050 $0472 $134C2→$134CA | — |
| lost update | DiagCommand | DiagRamSession1 | ABC | GPT PAI (adjusted, IPA $B) | 04887050 $0472 $13950→$13958 | — |
| lost update | DiagCommand | DiagRamSession2 | ABC | GPT PAI (adjusted, IPA $B) | 04887050 $0472 $139D6→$13A3E | — |
| lost update | ControlFlags943 | FanRelayControl | AB | GPT PAI (adjusted, IPA $B), PIT | 04887050 $047E $165C4→$165C8 | — |
| lost update | ControlFlags944 | FanRelayControl | AB | GPT PAI (adjusted, IPA $B) | 04887050 $047F $165C4→$165C8 | — |
| lost update | FieldCircuitCheck $086E | FieldCircuitCheck | A | PIT | 04887050 $086E $1AA46→$1AA4E | — |
| lost update | FieldCircuitCheck $086F | FieldCircuitCheck | A | PIT | 04887050 $086F $1AA46→$1AA4E | — |
| lost update | CamCrankSyncCount | CamCrankSyncMonitor | ABCDEFG | GPT IC1 | 04887050 $0010 $1B78A→$1B796 | Reviewed on A: the main loop increments it with saturation (LDAA, CMPA #$32, INCA, STAA $10) while the IC1 handler clears it (CLR $10 at $048E6): a clear in between is lost. |
| torn read | Count3s | IacFuelControl | ABCDEFG | GPT PAI (adjusted, IPA $B) | 04887050 $010B $06E8A→$06E90 | Lost update reviewed on A: the main loop increments Count3s (LDAA, INCA, STAA $010B) while the PAI handler on the adjusted vector clears it with CLRW $010B ($05130); a clear between the read and the store is lost. The torn reads of the pair $010B/$010C are two byte variables (Count3s, MainLoopCounter) cleared together, not one 16-bit value. |
| torn read | Count3s | MainLoopCounters | AB | GPT PAI (adjusted, IPA $B) | 04887050 $010B $0E696→$0E6A4 | Lost update reviewed on A: the main loop increments Count3s (LDAA, INCA, STAA $010B) while the PAI handler on the adjusted vector clears it with CLRW $010B ($05130); a clear between the read and the store is lost. The torn reads of the pair $010B/$010C are two byte variables (Count3s, MainLoopCounter) cleared together, not one 16-bit value. |
| torn read | Count3s | RunModeSwitch | ABCDEFG | GPT PAI (adjusted, IPA $B) | 04887050 $010B $152C0→$15342 | Lost update reviewed on A: the main loop increments Count3s (LDAA, INCA, STAA $010B) while the PAI handler on the adjusted vector clears it with CLRW $010B ($05130); a clear between the read and the store is lost. The torn reads of the pair $010B/$010C are two byte variables (Count3s, MainLoopCounter) cleared together, not one 16-bit value. |
| torn read | IoInputs0 | JumpTable_19D1C | A | PIT | 04887050 $0800 $1A2DC→$1A2F8 | — |
| torn read | Count3s | O2HighVoltMonitor | AC | GPT PAI (adjusted, IPA $B) | 04887050 $010B $1AF46→$1AF70 | Lost update reviewed on A: the main loop increments Count3s (LDAA, INCA, STAA $010B) while the PAI handler on the adjusted vector clears it with CLRW $010B ($05130); a clear between the read and the store is lost. The torn reads of the pair $010B/$010C are two byte variables (Count3s, MainLoopCounter) cleared together, not one 16-bit value. |
| torn write | ControlFlags943 | Reset | AB | GPT PAI (adjusted, IPA $B) | 04887050 $047E $0CCAE→$0CCB4 | — |
| torn write | VssBusValue2 | Reset | AB | GPT IC3 | 04887050 $036A $0CD5C→$0CD7A | — |
| torn write | SparkOcTime2 | SparkOcTimeRamp | ABC | GPT OC2 | 04887050 $0064 $1C976→$1C980 | Reviewed on A: SparkOcTimeRamp lowers the two bytes $64 and $65 by separate SUBA/STAA, while the OC2 handler reads them as one 16-bit value (LDD $64 at $05D7E, SUBD $64 at $05D92) to schedule the output compare: an OC2 interrupt between the stores sees a new high byte with the old low byte. |
| lost update | MainLoop $03B5 | MainLoop | B | PIT | 05293013AC $03B5 $0D45A→$0D462 | — |
| lost update | MainLoopCounters $06D5 | MainLoopCounters | B | PIT | 05293013AC $06D5 $0E772→$0E77C | — |
| lost update | MainLoopCounters $06D6 | MainLoopCounters | B | PIT | 05293013AC $06D6 $0E772→$0E77C | — |
| lost update | SpeedCtlControl $0322 | SpeedCtlControl | B | GPT IC3 | 05293013AC $0322 $1059E→$105A2 | — |
| lost update | HighRpmTimerUpdate $036B | HighRpmTimerUpdate | B | GPT IC3, PIT | 05293013AC $036B $122B2→$122BE | — |
| lost update | HighRpmTimerUpdate $036D | HighRpmTimerUpdate | B | GPT IC3 | 05293013AC $036D $122D8→$122E4 | — |
| lost update | Sub_1D2B4 $086E | Sub_1D2B4 | B | PIT | 05293013AC $086E $1D2FE→$1D306 | — |
| lost update | Sub_1D2B4 $086F | Sub_1D2B4 | B | PIT | 05293013AC $086F $1D2FE→$1D306 | — |
| torn read | Count3s | Sub_1D806 | B | GPT PAI (adjusted, IPA $B) | 05293013AC $013B $1D80C→$1D836 | Lost update reviewed on A: the main loop increments Count3s (LDAA, INCA, STAA $010B) while the PAI handler on the adjusted vector clears it with CLRW $010B ($05130); a clear between the read and the store is lost. The torn reads of the pair $010B/$010C are two byte variables (Count3s, MainLoopCounter) cleared together, not one 16-bit value. |
| torn read | IoInputs0 | Sub_1EE9A | B | PIT | 05293013AC $0800 $1EEC4→$1EEE0 | — |
| lost update | MainLoop $0604 | MainLoop | C | PIT | 05293148AA $0604 $075EC→$075F4 | — |
| lost update | EventHistory878 | EventHistoryShift | C | GPT IC4/OC5 | 05293148AA $076E $09F80→$09F8C | — |
| lost update | EventHistory877 | EventHistoryShift | C | GPT IC4/OC5 | 05293148AA $076D $09F88→$09F94 | — |
| lost update | EventHistory876 | EventHistoryShift | C | GPT IC4/OC5 | 05293148AA $076C $09F90→$09F9C | — |
| lost update | EventHistory875 | EventHistoryShift | C | GPT IC4/OC5 | 05293148AA $076B $09F98→$09FA4 | — |
| lost update | EventHistory874 | EventHistoryShift | C | GPT IC4/OC5 | 05293148AA $076A $09FA0→$09FA8 | — |
| lost update | Temp4F0 | O2SwitchState | C | GPT IC3, GPT OC2, GPT OC3, GPT OC4, PIT | 05293148AA $01F0 $0C09E→$0C0B0 | — |
| lost update | Temp4FE | O2SwitchState | C | GPT IC4/OC5 | 05293148AA $01FE $0C11A→$0C122 | — |
| lost update | Temp4F0 | O2UpTrim | C | GPT IC3, GPT OC2, GPT OC3, GPT OC4, PIT | 05293148AA $01F0 $0C3E0→$0C470 | — |
| lost update | FanFlags | FanAcStage | CDEFG | PIT | 05293148AA $04B8 $10E8E→$10EE6 | — |
| lost update | VehicleSpeedRaw | CalcVehicleSpeed | CDEFG | GPT IC3 | 05293148AA $0566 $13E1A→$13E26 | — |
| lost update | CalcVehicleSpeed $0567 | CalcVehicleSpeed | C | GPT IC3 | 05293148AA $0567 $13E1A→$13E26 | — |
| lost update | VssFlags | VssStore | CDEFG | GPT IC3 | 05293148AA $0618 $13EB2→$13EBA | — |
| lost update | HighRpmTimerUpdate $0595 | HighRpmTimerUpdate | C | GPT IC3, PIT | 05293148AA $0595 $1429C→$142A8 | — |
| lost update | HighRpmTimerUpdate $0597 | HighRpmTimerUpdate | C | GPT IC3 | 05293148AA $0597 $142C2→$142CE | — |
| lost update | IoIrqStatus | OutputDriverCheck | CDEFG | IRQ2, PIT | 05293148AA $080E $14930→$1493C | — |
| lost update | IoIrqStatusL | OutputDriverCheck | CEFG | IRQ2, PIT | 05293148AA $080F $14930→$1493C | — |
| lost update | ControlFlags943 | OutputTestRelay | CDEFG | GPT IC1, GPT PAI (adjusted, IPA $B), QSPI | 05293148AA $0527 $1B6B4→$1B702 | — |
| lost update | ControlFlags943 | OutputTestDispatch | CDEFG | GPT IC1, GPT PAI (adjusted, IPA $B), QSPI | 05293148AA $0527 $1B808→$1B82E | — |
| torn read | IoInputs0 | JumpTable_16836 | C | PIT | 05293148AA $0800 $16F52→$16F6A | — |
| lost update | Sub_0ADCA $100C | Sub_0ADCA | D | IRQ2, PIT, QSPI | 05269833AH $100C $0AEF4→$0AF0C | — |
| lost update | Sub_0ADCA $100D | Sub_0ADCA | D | IRQ2, PIT, QSPI | 05269833AH $100D $0AEF4→$0AF0C | — |
| lost update | LoopTickCounter | MainLoop | DEF | PIT | 05269833AH $0C42 $0DF2A→$0DF36 | — |
| lost update | IoCfg1E | HardwareCheck | DEFG | PIT | 05269833AH $101E $0E716→$0E75C | — |
| lost update | IoCfg1FL | HardwareCheck | DEFG | PIT | 05269833AH $101F $0E716→$0E75C | — |
| lost update | OutputDriverCheck $100F | OutputDriverCheck | D | IRQ2 | 05269833AH $100F $21C4C→$21C58 | — |
| lost update | CalcVehicleSpeed $0A99 | CalcVehicleSpeed | DEF | GPT IC3 | 05269833AH $0A99 $2D534→$2D540 | — |
| lost update | HighRpmTimerUpdate $0ACF | HighRpmTimerUpdate | DEF | GPT IC3, PIT | 05269833AH $0ACF $2DA4E→$2DA5A | — |
| lost update | HighRpmTimerUpdate $0AA8 | HighRpmTimerUpdate | DEF | GPT IC3 | 05269833AH $0AA8 $2DA74→$2DA80 | — |
| lost update | SciObdByte | ObdPciRequest | DEFG | SCI | 05269833AH $0A41 $321A4→$321B6 | — |
| lost update | ObdRequestId | JumpTable_32576 | D | SCI | 05269833AH $0A23 $327F4→$32B42 | — |
| torn read | IoInputs0 | JumpTable_257EA | D | PIT | 05269833AH $1000 $25F2E→$25F48 | — |
| lost update | IoIrqEnable | HardwareCheck | EFG | IRQ2, PIT | 05269833AI $100C $0E788→$0E7AC | — |
| lost update | HardwareCheck $100D | HardwareCheck | EG | IRQ2, PIT | 05269833AI $100D $0E788→$0E7AC | — |
| lost update | FieldDutyRaw | IdleMapLoop | EFG | PIT | 05269833AI $0330 $1A6DE→$1A6EC | — |
| lost update | IacTarget | IacCrankControl | EFG | PIT | 05269833AI $0366 $1ADAE→$1ADCE | — |
| lost update | CcdRxFlags | BusRxAck | EFG | GPT IC4/OC5, IRQ2, IRQ4, PIT | 05269833AI $097D $309F2→$309F6 | — |
| lost update | CcdBusFlags | BusTxStart | EFG | IRQ4 | 05269833AI $0979 $30BD8→$30BFE | — |
| lost update | ObdRequestId | JumpTable_325DC | E | SCI | 05269833AI $0A23 $3285A→$32BAC | — |
| torn read | IoInputs0 | JumpTable_257FE | EG | PIT | 05269833AI $1000 $25F3A→$25F54 | — |
| lost update | IoIrqEnableL | HardwareCheck | F | IRQ2, PIT | 05293190AC $100D $0E7AA→$0E7CE | — |
| lost update | ObdRequestId | JumpTable_32600 | F | SCI | 05293190AC $0A23 $3287E→$32BD0 | — |
| torn read | IoInputs0 | JumpTable_25808 | F | PIT | 05293190AC $1000 $25F8A→$25FA4 | — |
| lost update | LoopTickCounter | EquipmentInit | G | PIT | 05032017AA $0C42 $0DEE2→$0DEEE | — |
| lost update | CalcVehicleSpeed $0A9D | CalcVehicleSpeed | G | GPT IC3 | 05032017AA $0A9D $2D64C→$2D658 | — |
| lost update | HighRpmTimerUpdate $0AD3 | HighRpmTimerUpdate | G | GPT IC3, PIT | 05032017AA $0AD3 $2DB3A→$2DB46 | — |
| lost update | HighRpmTimerUpdate $0AAC | HighRpmTimerUpdate | G | GPT IC3 | 05032017AA $0AAC $2DB60→$2DB6C | — |
| lost update | ObdRequestId | JumpTable_32694 | G | SCI | 05032017AA $0A28 $32912→$32C64 | — |

```sh
python3 tools/isr_races.py roms/<image>.bin [--json out.json]
```

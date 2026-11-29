# Проверка переноса ATX (создано make_review.py)

[English](atx_review.md)

| Надёжность | Тип | Адрес B | Адрес C | Имя / подпрограмма | B механика → автомат | C до → после | Правило |
|---|---|---|---|---|---|---|---|
| high | const | $0421 | $0517 | AcCutLogic | $74 → $90 | $90 → $90 | C already equals B automatic |
| high | const | $0423 | $0519 | AcCutLogic | $FF → $5E | $FF → $5E | C equals B manual: take B automatic |
| high | const | $110D/$110E | $1620/$1621 | RevLimitAlt (park/neutral) |  |  → 6048 / 6464 rpm | 05293014AC values |
| high | const | $1110 | $1589 | FuelCutControl | $24 → $14 | $14 → $14 | C already equals B automatic |
| high | const | $11FD | $13B5 | ClosedLoopTiming | $5 → $1E | $5 → $1E | C equals B manual: take B automatic |
| high | const | $13A4 | $174F | Sub_0757A | $C → $D | $C → $D | C equals B manual: take B automatic |
| high | const | $208E | $236B | IdleTargetControl | $6E → $A6 | $A6 → $A6 | C already equals B automatic |
| high | const | $20E7 | $2472 | IdleMapTargetCalc | $20 → $1 | $20 → $1 | C equals B manual: take B automatic |
| high | const | $20E9 | $2474 | IdleMapTargetCalc | $7F → $0 | $7F → $0 | C equals B manual: take B automatic |
| high | const | $218E | $2533 | IacRollingControl | $1F40 → $960 | $1F40 → $960 | C equals B manual: take B automatic |
| high | const | $22EE | $265F | SpeedCtlControl | $0 → $4 | $0 → $4 | C equals B manual: take B automatic |
| high | const | $2313 | $266C | SpeedCtlShift | $0 → $10 | $0 → $10 | C equals B manual: take B automatic |
| high | const | $2314 | $266D | SpeedCtlShift | $0 → $40 | $0 → $40 | C equals B manual: take B automatic |
| high | const | $2315 | $266E | SpeedCtlShift | $0 → $40 | $0 → $40 | C equals B manual: take B automatic |
| high | const | $2316 | $266F | SpeedCtlShift | $0 → $10 | $0 → $10 | C equals B manual: take B automatic |
| high | const | $2317 | $2670 | SpeedCtlShift | $0 → $40 | $0 → $40 | C equals B manual: take B automatic |
| high | const | $2318 | $2671 | SpeedCtlShift | $0 → $40 | $0 → $40 | C equals B manual: take B automatic |
| high | const | $247B | $2CCE | CamCrankSyncMonitor | $C8 → $64 | $C8 → $64 | C equals B manual: take B automatic |
| high | const | $257B | $2B60 | O2IdleMonitor | $95 → $89 | $95 → $89 | C equals B manual: take B automatic |
| high | const | $26F7 | $294D | MisfireTransient | $74 → $7D | $7D → $7D | C already equals B automatic |
| high | option | B Options0325.5 | $0324.3 | manual transmission flag off |  | $1 → $0 | option |
| high | option | B Options0325.5 / factory ATX | $0324.1 | automatic transmission (EquipmentFlags bit 5 at reset) |  | $0 → $1 | option |
| medium | const | $0418 | $051E | AcCutLogic | $FF → $86 | $76 → $86 | B manual or automatic value is a disable/limit value: take B automatic |
| medium | const | $1176 | $1596 | FuelCutControl | $24 → $FF | $32 → $FF | B manual or automatic value is a disable/limit value: take B automatic |
| medium | const | $1178 | $1598 | FuelCutControl | $22 → $FF | $10 → $FF | B manual or automatic value is a disable/limit value: take B automatic |
| medium | const | $1A1B | $1A7C | AfterStartSpark | $6 → $FF | $32 → $FF | B manual or automatic value is a disable/limit value: take B automatic |
| medium | const | $1A1C | $1A7D | AfterStartSpark | $FF → $C2 | $E3 → $C2 | B manual or automatic value is a disable/limit value: take B automatic |
| medium | const | $2319 | $2672 | SpeedCtlShift | $40 → $FF | $37 → $FF | B manual or automatic value is a disable/limit value: take B automatic |
| medium | option | B Options0323.2 (SurgeControl) | $032E.4 | surge spark control off |  | $1 → $0 | option |
| medium | option | B Options0323.7 | $032E.7 | per-event spark on (EventSparkControl) |  | $0 → $1 | option |
| medium | option | B Options0324.6 | $032F.6 | GearStateUpdate branch |  | $0 → $1 | option |
| medium | table | $0501 | $072F | MisfireCoolantLoadScale |  | 1 байт | add the B automatic-minus-manual curve at the C points |
| medium | table | $05AD | $081F | CrankEthanolCoolant |  | 10 байт | add the B automatic-minus-manual map at the C cells |
| medium | table | $0EAB | $1125 | AccelTpsRateLimit |  | 2 байт | add the B automatic-minus-manual curve at the C points |
| medium | table | $0ED1 | $10F4 | AccelMapBaro |  | 2 байт | add the B automatic-minus-manual curve at the C points |
| medium | table | $0EDD | $1100 | AccelMapCoolant2 |  | 1 байт | add the B automatic-minus-manual curve at the C points |
| medium | table | $0EE9 | $110C | Tab2D_110C |  | 1 байт | add the B automatic-minus-manual curve at the C points |
| medium | table | $0F01 | $137E | IacFuelCoolant |  | 4 байт | add the B automatic-minus-manual map at the C cells |
| medium | table | $0F2C | $1374 | EventFuelCoolantSub |  | 0 байт | add the B automatic-minus-manual curve at the C points |
| medium | table | $1117 | $15C0 | Tab2D_15C0 |  | 1 байт | add the B automatic-minus-manual curve at the C points |
| medium | table | $112F | $15D8 | Tab2D_15D8 |  | 1 байт | add the B automatic-minus-manual curve at the C points |
| medium | table | $141B | $16D4 | PurgeLearnDownClosed |  | 0 байт | add the B automatic-minus-manual curve at the C points |
| medium | table | $155C | $1772 | PartThrottleSpark |  | 29 байт | add the B automatic-minus-manual map at the C cells |
| medium | table | $1958 | $1AA4 | AfterStartSparkMapRpm |  | 81 байт | add the B automatic-minus-manual map at the C cells |
| medium | table | $1A21 | $1A82 | AfterStartSparkCoolant |  | 3 байт | add the B automatic-minus-manual curve at the C points |
| medium | table | $1A37 | $1A98 | AfterStartSparkCoolantWeight |  | 1 байт | add the B automatic-minus-manual curve at the C points |
| medium | table | $1DD9 | $2558 | IacCoastMapGain |  | 5 байт | add the B automatic-minus-manual curve at the C points |
| medium | table | $1E83 | $21E2 | IdleDeadbandCoolant |  | 1 байт | add the B automatic-minus-manual curve at the C points |
| medium | table | $1E8D | $21EC | IdleDeadbandMap |  | 0 байт | add the B automatic-minus-manual curve at the C points |
| medium | table | $1E97 | $21F6 | IdleStepOpenScale |  | 2 байт | add the B automatic-minus-manual curve at the C points |
| medium | table | $1EA1 | $2200 | IdleStepOpenFactor |  | 3 байт | add the B automatic-minus-manual curve at the C points |
| medium | table | $1EAB | $220A | IdleStepCloseScale |  | 1 байт | add the B automatic-minus-manual curve at the C points |
| medium | table | $1EB5 | $2214 | IdleStepCloseFactor |  | 1 байт | add the B automatic-minus-manual curve at the C points |
| medium | table | $1EBF | $221E | Tab2D_221E |  | 1 байт | add the B automatic-minus-manual curve at the C points |
| medium | table | $1EE8 | $2148 | IdleBattTempTarget |  | 17 байт | add the B automatic-minus-manual map at the C cells |
| medium | table | $1FCA | $22E1 | IacAcKickMap |  | 2 байт | add the B automatic-minus-manual curve at the C points |
| medium | table | $1FD2 | $22E9 | IacAcKickMapLatched |  | 2 байт | add the B automatic-minus-manual curve at the C points |
| medium | table | $208F | $236D | IacRollSpeedBase |  | 0 байт | add the B automatic-minus-manual curve at the C points |
| medium | table | $20ED | $2933 | MisfireEnableBaro |  | 4 байт | add the B automatic-minus-manual curve at the C points |
| medium | table | $212F | $24E8 | IacFieldDutyRpm2 |  | 19 байт | add the B automatic-minus-manual map at the C cells |
| medium | table | $2150 | $24B6 | IacMapHighStepClosed |  | 0 байт | add the B automatic-minus-manual curve at the C points |
| medium | table | $2164 | $24CA | IacMapLowStep |  | 3 байт | add the B automatic-minus-manual curve at the C points |
| medium | table | $216E | $24D4 | IdleMapAdderIac |  | 2 байт | add the B automatic-minus-manual curve at the C points |
| medium | table | $219A | $2349 | IacRunTimeAdder |  | 1 байт | add the B automatic-minus-manual curve at the C points |
| medium | table | $21D3 | $254C | IacStartBaro |  | 3 байт | add the B automatic-minus-manual curve at the C points |
| medium | table | $21DC | $2509 | IdleMapBase |  | 25 байт | add the B automatic-minus-manual map at the C cells |
| medium | table | $2299 | $2599 | SpeedCtlEngagePosAC |  | 5 байт | add the B automatic-minus-manual curve at the C points |
| medium | table | $22A5 | $25A5 | SpeedCtlEngageBaro |  | 2 байт | add the B automatic-minus-manual curve at the C points |
| medium | table | $22DD | $2660 | SpeedCtlSpeedMin |  | 1 байт | add the B automatic-minus-manual curve at the C points |
| medium | table | $3DB9 | $415B | VssCheckVacuumRpm |  | 1 байт | add the B automatic-minus-manual curve at the C points |
| low | const | $0422 | $0518 | AcCutLogic | $7 → $10 | $33 → $75 | scale by the B automatic/manual ratio |
| low | const | $0424 | $051A | AcCutLogic | $4 → $5 | $7 → $9 | scale by the B automatic/manual ratio |
| low | const | $0425 | $051B | AcCutLogic | $4 → $8 | $14 → $28 | scale by the B automatic/manual ratio |
| low | const | $0427 | $051C | AcCutLogic | $8 → $18 | $1E → $5A | scale by the B automatic/manual ratio |
| low | const | $0E6B | $0B4C | DecelFuelRampControl | $75 → $7D | $77 → $7F | scale by the B automatic/manual ratio |
| low | const | $110F | $1588 | FuelCutControl | $3F → $25 | $29 → $18 | scale by the B automatic/manual ratio |
| low | const | $1111 | $158A | FuelCutControl | $95 → $82 | $90 → $7E | scale by the B automatic/manual ratio |
| low | const | $116F | $1593 | FuelCutControl | $22 → $10 | $0 → $0 | scale by the B automatic/manual ratio |
| low | const | $1170 | $1594 | FuelCutControl | $92 → $7F | $82 → $71 | scale by the B automatic/manual ratio |
| low | const | $11C7 | $1552 | O2CellSelect | $3D → $3E | $40 → $41 | scale by the B automatic/manual ratio |
| low | const | $11FC | $13B6 | ClosedLoopTiming | $3D → $3C | $12 → $12 | scale by the B automatic/manual ratio |
| low | const | $120A | $152F | O2UpdateUpstream | $87 → $84 | $3 → $3 | scale by the B automatic/manual ratio |
| low | const | $12AB | $1538 | ClosedLoopManager | $CC → $DC | $80 → $8A | scale by the B automatic/manual ratio |
| low | const | $12EF | $1448 | O2CellSelect3x3 | $3B00 → $2B00 | $0 → $0 | scale by the B automatic/manual ratio |
| low | const | $12F1 | $144A | O2CellSelect3x3 | $4B00 → $3E00 | $0 → $0 | scale by the B automatic/manual ratio |
| low | const | $12F5 | $144E | O2CellSelect3x3 | $49 → $76 | $0 → $0 | scale by the B automatic/manual ratio |
| low | const | $12F6 | $144F | O2CellSelect3x3 | $61 → $98 | $0 → $0 | scale by the B automatic/manual ratio |
| low | const | $13A5 | $1750 | O2CellSelect | $3 → $4 | $2 → $3 | scale by the B automatic/manual ratio |
| low | const | $1CC7 | $1F9E | KnockRetardMaxCalc | $1C → $23 | $29 → $33 | scale by the B automatic/manual ratio |
| low | const | $1CC9 | $1FA0 | KnockRetardMaxCalc | $1C → $23 | $20 → $28 | scale by the B automatic/manual ratio |
| low | const | $1DBF | $20EC | IacCrankControl | $76 → $6B | $96 → $88 | scale by the B automatic/manual ratio |
| low | const | $1DF9 | $2118 | IdleRpmTarget | $190 → $320 | $0 → $0 | scale by the B automatic/manual ratio |
| low | const | $1F17 | $2301 | IacShiftStepApply | $4 → $6 | $B → $10 | scale by the B automatic/manual ratio |
| low | const | $20E6 | $2471 | IdleMapTargetCalc | $E → $1C | $8 → $10 | scale by the B automatic/manual ratio |
| low | const | $20E8 | $2473 | IdleMapTargetCalc | $E → $1C | $8 → $10 | scale by the B automatic/manual ratio |
| low | const | $20EC | $2470 | IdleMapTargetCalc | $20 → $27 | $1A → $20 | scale by the B automatic/manual ratio |
| low | const | $2182 | $2538 | IdleFlareCheck | $5 → $8 | $6 → $A | scale by the B automatic/manual ratio |
| low | const | $2188 | $252F | IacRollingControl | $2260 → $1C20 | $1DB0 → $184A | scale by the B automatic/manual ratio |
| low | const | $218A | $2531 | IacRollingControl | $FA0 → $15E0 | $800 → $B33 | scale by the B automatic/manual ratio |
| low | const | $22F4 | $265E | ThrottleInputs | $3C → $A | $64 → $11 | scale by the B automatic/manual ratio |
| low | const | $26AF | $26B2 | MisfireEnableMain | $8A31 → $927B | $8AAC → $92FD | scale by the B automatic/manual ratio |
| low | const | $26B2 | $26B5 | MisfireEnableMain | $80 → $7C | $70 → $6C | scale by the B automatic/manual ratio |
| low | const | $26B3 | $26B6 | MisfireEnableMain | $32 → $46 | $23 → $31 | scale by the B automatic/manual ratio |
| low | const | $3DB7 | $4159 | VssMonitor | $32 → $12 | $4B → $1B | scale by the B automatic/manual ratio |
| - | const | $0323 |  | header, option byte or checksum |  |  | not transferred |
| - | const | $0324 |  | header, option byte or checksum |  |  | not transferred |
| - | const | $0325 |  | header, option byte or checksum |  |  | not transferred |
| - | const | $0326 |  | header, option byte or checksum |  |  | not transferred |
| - | const | $032D |  | header, option byte or checksum |  |  | not transferred |
| - | const | $032E |  | header, option byte or checksum |  |  | not transferred |
| - | const | $0ECF |  | ThrottleInputs |  |  | not mapped |
| - | const | $110D | $1620 |  | $DB → $BD | $E0 → $E0 | kept: set by the Mopar recipe |
| - | const | $110E | $1621 |  | $E1 → $CA | $E1 → $E1 | kept: set by the Mopar recipe |
| - | const | $19C5 | $1C73 |  | $FF → $CD | $6E → $6E | kept: set by the Mopar recipe |
| - | const | $19C9 | $1C77 |  | $FF00 → $BB80 | $9C40 → $9C40 | kept: set by the Mopar recipe |
| - | const | $19CD | $1C7B |  | $5F → $FF | $0 → $0 | kept: set by the Mopar recipe |
| - | const | $19CE | $1C7C |  | $2 → $4 | $0 → $0 | kept: set by the Mopar recipe |
| - | const | $1BCD | $1CC1 | SurgeFilters |  |  | not transferred: surge control is off in the automatic |
| - | const | $1BCE | $1CC2 | SurgeFilters |  |  | not transferred: surge control is off in the automatic |
| - | const | $1BCF | $1CC3 | SurgeFilters |  |  | not transferred: surge control is off in the automatic |
| - | const | $1BD2 | $1CC6 | SurgeFilters |  |  | not transferred: surge control is off in the automatic |
| - | const | $1BD3 | $1CBF | SurgeControl |  |  | not transferred: surge control is off in the automatic |
| - | const | $1BD6 | $1CCB | SurgeControl |  |  | not transferred: surge control is off in the automatic |
| - | const | $1BD7 | $1CC8 | SurgeControl |  |  | not transferred: surge control is off in the automatic |
| - | const | $1BDA | $1CCC | SurgeControl |  |  | not transferred: surge control is off in the automatic |
| - | const | $1DD6 |  | IdleMapLoop |  |  | not mapped |
| - | const | $2491 |  | PurgeFlowTest |  |  | not mapped |
| - | const | $25A1 |  | Sub_1DCD2 |  |  | not mapped |
| - | const | $25A5 |  | Sub_1DCD2 |  |  | not mapped |
| - | const | $25A7 |  | Sub_1DCD2 |  |  | not mapped |
| - | const | $25A9 |  | Sub_1DCD2 |  |  | not mapped |
| - | const | $25AA |  | Sub_1DCD2 |  |  | not mapped |
| - | const | $25AB |  | Sub_1DCD2 |  |  | not mapped |
| - | const | $2600 |  | Sub_1B664 |  |  | not mapped |
| - | const | $2601 |  | Sub_1B664 |  |  | not mapped |
| - | const | $2602 |  | Sub_1B664 |  |  | not mapped |
| - | const | $2603 |  | Sub_1B664 |  |  | not mapped |
| - | const | $2604 |  | Sub_1B664 |  |  | not mapped |
| - | const | $2605 |  | Sub_1B664 |  |  | not mapped |
| - | const | $2606 |  | Sub_1B664 |  |  | not mapped |
| - | const | $2607 |  | Sub_1B664 |  |  | not mapped |
| - | const | $262B |  | Sub_1B772 |  |  | not mapped |
| - | const | $262C |  | Sub_1B772 |  |  | not mapped |
| - | const | $262E |  | Sub_1B772 |  |  | not mapped |
| - | const | $2638 |  | Sub_12FBA |  |  | not mapped |
| - | const | $2639 |  | Sub_12FBA |  |  | not mapped |
| - | const | $263A |  | Sub_12FBA |  |  | not mapped |
| - | const | $263B |  | Sub_12FBA |  |  | not mapped |
| - | const | $2647 |  | Sub_12FBA |  |  | not mapped |
| - | const | $2648 |  | Sub_12FBA |  |  | not mapped |
| - | const | $2649 |  | Sub_12FBA |  |  | not mapped |
| - | const | $264A |  | Sub_12FBA |  |  | not mapped |
| - | const | $26D2 |  | MisfireTransient |  |  | not mapped |
| - | const | $3E0B |  | header, option byte or checksum |  |  | not transferred |
| - | fault | $38F0 | $3C1F | P1698 | $3 → $C3 | $3 → $3 | not changed: enabled in B automatic (attributes 03->C3); B has a different transmission, decide separately |
| - | fault | $39A4 | $3CD3 | P1899 | $3 → $C3 | $3 → $3 | not changed: enabled in B automatic (attributes 03->C3); B has a different transmission, decide separately |
| - | fault | $3A8A | $3DB9 | P0700 | $3 → $C3 | $3 → $3 | not changed: enabled in B automatic (attributes 03->C3); B has a different transmission, decide separately |
| - | fault | $3A9E | $3DCD | P1487 | $3 → $C3 | $3 → $3 | not changed: enabled in B automatic (attributes 03->C3); B has a different transmission, decide separately |
| - | fault | $3B20 | $3E4F | P0703 | $3 → $C3 | $3 → $3 | not changed: enabled in B automatic (attributes 03->C3); B has a different transmission, decide separately |
| - | table | $0461 |  | Tab2D_0461 |  |  | not mapped |
| - | table | $04AD | $06B7 | SurgeDecayGearScale |  |  | not transferred: surge control is off in the automatic |
| - | table | $04B9 |  | Tab2D_04B9 |  |  | not mapped |
| - | table | $090A |  | Tab3D_090A |  |  | not mapped |
| - | table | $0967 |  | Tab3D_0967 |  |  | not mapped |
| - | table | $1823 |  | Tab3D_1823 |  |  | not mapped |
| - | table | $1B13 | $1CCE | SurgeJerkLimit |  |  | not transferred: surge control is off in the automatic |
| - | table | $1B34 | $1D6A | SurgeJerkGain |  |  | not transferred: surge control is off in the automatic |
| - | table | $1B55 | $1D02 | SurgeRetardBase |  |  | not transferred: surge control is off in the automatic |
| - | table | $1B76 | $1D23 | SurgeDecay |  |  | not transferred: surge control is off in the automatic |
| - | table | $1BDB | $1CF6 | SurgeRetardRateFactor |  |  | not transferred: surge control is off in the automatic |
| - | table | $1BE7 | $1CF6 | SurgeRetardMapRiseFactor |  |  | not transferred: surge control is off in the automatic |
| - | table | $1BF3 | $1CDC | SurgeRateThreshold |  |  | not transferred: surge control is off in the automatic |
| - | table | $1C01 | $1D6A | SurgeRetardGearFactor |  |  | not transferred: surge control is off in the automatic |
| - | table | $1C0F | $1D5C | SurgeJerkThreshold |  |  | not transferred: surge control is off in the automatic |
| - | table | $200D | $06E7 | IacCoastSpeedRpm |  |  | different table kinds, skipped |
| - | table | $206A | $06F3 | IacFieldDutyRpm |  |  | different table kinds, skipped |
| - | table | $21B2 | $06FF | IacBaseBaroTarget |  |  | different table kinds, skipped |
| - | table | $3530 | $385F | FaultTable |  |  | fault descriptors: handled separately |

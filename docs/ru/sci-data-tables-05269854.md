# Таблицы данных SCI 05269854

Создано `python3 tools/sci_tables.py 05269854 --md ... --lang ru`; руками не править. Как ими пользоваться — в [fuel-logging.md](fuel-logging.md).

- `$14 nn` на 7812,5 бод: таблица по `$128C0`, номера $01-$5B; $40-$4B запускают особые подпрограммы; `$14 10` читает EngineRpm, но ещё ставит или снимает ThrottleState бит 1 (диагностическое удержание, вероятно тест минимального расхода воздуха с удержанием ХХ и угла), поэтому его не логировать; любой другой запрос `$14` этот бит снимает.
- Высокоскоростной режим (`$12`, 62500 бод): запись `F4` для индекса i — слово по `$05850` + 2i, запись `F5` — по `$05A4C` + 2i, индекс 01-FD; индекс без записи отвечает `$F0` или `$0F`; `$F2`, `$F4`, `$F5`, `$F6` — команды режима (возвращаются эхом), `$FE` выходит из режима.

Проверено в модели CPU16: 557 запросов через стоковый код приёма, каждый ответ такой, как ожидалось: заложенный в RAM байт, `$F0`/`$0F` для индекса без записи, эхо для команды режима.

| Запрос | RAM | Метка |
|---|---|---|
| `$14 01` | `$0316` | BatteryTempAdcRaw |
| `$14 02` | `$0501` | O2UpBank1Raw |
| `$14 05` | `$0333` | CoolantTemp |
| `$14 06` | `$0314` | CoolantRaw |
| `$14 07` | `$031A` | ThrottleRaw |
| `$14 08` | `$0009` | ThrottleClosed |
| `$14 09` | `$0320` | KnockChannel1Raw |
| `$14 0A` | `$0317` | BatteryVolts2 |
| `$14 0B` | `$032B` | Map |
| `$14 0C` | `$000B` | IacPosition |
| `$14 0E` | `$0561` | O2AdaptValue1 |
| `$14 0F` | `$000D` | Baro |
| `$14 10` | `$0306` | EngineRpm |
| `$14 11` | `$0306` | EngineRpm |
| `$14 12` | `$03A2` | CrankSyncFlags2 |
| `$14 13` | `$009B` | FaultListInfo1 |
| `$14 15` | `$0612` | SparkAdvanceD11 |
| `$14 16` | `$0376` | KnockRetardSlot0 |
| `$14 17` | `$0377` | KnockRetardSlot1 |
| `$14 18` | `$0378` | KnockRetardSlot2 |
| `$14 19` | `$0379` | KnockRetardSlot3 |
| `$14 1B` | `$0311` | AirTemp |
| `$14 1C` | `$0312` | AirTempRaw |
| `$14 1D` | `$011F` | SpeedCtlSetSpeed |
| `$14 1E` | `$009A` | FaultListInfo2 |
| `$14 1F` | `$0099` | FaultListInfo3 |
| `$14 20` | `$011B` | SpeedCtlNibble |
| `$14 21` | `$0376` | KnockRetardSlot0 |
| `$14 22` | `$0062` | SparkTrimChecked |
| `$14 23` | `$0338` | ChargeA54 |
| `$14 24` | `$0415` | ChargeTargetVolts |
| `$14 27` | `$0459` | SecurityFlags |
| `$14 29` | `$0347` | FuelTrimAdjustValue |
| `$14 2A` | `$03A4` | CylinderIndex |
| `$14 2C` | `$0327` | ReadAnalogA4B |
| `$14 2D` | `$0315` | BatteryTemp |
| `$14 2F` | `$0522` | O2UpBank2Raw |
| `$14 30` | `$0321` | KnockChannel2Raw |
| `$14 31` | `$0562` | O2AdaptValue2 |
| `$14 32` | `$0319` | AcSensorRaw |
| `$14 33` | `$0318` | AcSensor |
| `$14 34` | `$031E` | FlexSensorAdcRaw |
| `$14 35` | `$000E` | FlexEthanol |
| `$14 3B` | `$03E7` | FuelSystemStatusPid |
| `$14 3E` | `$05DD` | FlexStartFuel |
| `$14 3F` | `$050B` | O2DownBank1Raw |
| `$14 40` | — | особая подпрограмма |
| `$14 41` | — | особая подпрограмма |
| `$14 42` | — | особая подпрограмма |
| `$14 43` | — | особая подпрограмма |
| `$14 44` | — | особая подпрограмма |
| `$14 45` | — | особая подпрограмма |
| `$14 46` | — | особая подпрограмма |
| `$14 47` | — | особая подпрограмма |
| `$14 48` | — | особая подпрограмма |
| `$14 49` | — | особая подпрограмма |
| `$14 4A` | — | особая подпрограмма |
| `$14 4B` | — | особая подпрограмма |
| `$14 4E` | `$024B` | FuelSenderFiltered |
| `$14 4F` | `$046B` | FuelLevelScaled |
| `$14 57` | `$03E8` | FuelSystem529 |
| `$14 58` | `$011C` | SpeedCtlFlags |
| `$14 59` | `$011D` | SpeedCtlTrace |
| `F4 01` | `$0098` | FaultListLast |
| `F4 02` | `$0091` | ? |
| `F4 03` | `$009B` | FaultListInfo1 |
| `F4 04` | `$009A` | FaultListInfo2 |
| `F4 05` | `$0099` | FaultListInfo3 |
| `F4 06` | `$014D` | FaultPending1 |
| `F4 07` | `$014F` | FaultPendingCount1 |
| `F4 08` | `$014E` | FaultPending2 |
| `F4 09` | `$0150` | FaultPendingCount2 |
| `F4 0A` | `$0306` | EngineRpm |
| `F4 0B` | `$0307` | EngineRpm (low byte) |
| `F4 0C` | `$030A` | VehicleSpeedRaw |
| `F4 0D` | `$030B` | VehicleSpeedRaw (low byte) |
| `F4 0E` | `$0304` | SwitchInputs2 |
| `F4 0F` | `$0317` | BatteryVolts2 |
| `F4 10` | `$0316` | BatteryTempAdcRaw |
| `F4 11` | `$0315` | BatteryTemp |
| `F4 12` | `$031A` | ThrottleRaw |
| `F4 13` | `$0009` | ThrottleClosed |
| `F4 14` | `$032F` | Throttle |
| `F4 15` | `$0314` | CoolantRaw |
| `F4 16` | `$0333` | CoolantTemp |
| `F4 17` | `$033E` | MapRawStart |
| `F4 18` | `$032B` | Map |
| `F4 19` | `$000D` | Baro |
| `F4 1A` | `$0324` | ManifoldVacuum |
| `F4 1B` | `$0501` | O2UpBank1Raw |
| `F4 1C` | `$0522` | O2UpBank2Raw |
| `F4 1D` | `$0312` | AirTempRaw |
| `F4 1E` | `$0311` | AirTemp |
| `F4 1F` | `$0320` | KnockChannel1Raw |
| `F4 20` | `$0321` | KnockChannel2Raw |
| `F4 21` | `$0327` | ReadAnalogA4B |
| `F4 23` | `$031E` | FlexSensorAdcRaw |
| `F4 24` | `$000E` | FlexEthanol |
| `F4 25` | `$0319` | AcSensorRaw |
| `F4 26` | `$0318` | AcSensor |
| `F4 27` | `$057A` | FuelPulseBank1 |
| `F4 28` | `$057B` | FuelPulseBank1 (low byte) |
| `F4 29` | `$057C` | FuelPulseBank2 |
| `F4 2A` | `$057D` | FuelPulseBank2 (low byte) |
| `F4 2B` | `$0561` | O2AdaptValue1 |
| `F4 2C` | `$0562` | O2AdaptValue2 |
| `F4 2F` | `$0612` | SparkAdvanceD11 |
| `F4 31` | `$0376` | KnockRetardSlot0 |
| `F4 32` | `$0377` | KnockRetardSlot1 |
| `F4 33` | `$0378` | KnockRetardSlot2 |
| `F4 34` | `$0379` | KnockRetardSlot3 |
| `F4 35` | `$0652` | IdleTarget |
| `F4 36` | `$0653` | IdleTarget (low byte) |
| `F4 37` | `$066C` | IacTarget |
| `F4 3A` | `$0415` | ChargeTargetVolts |
| `F4 3B` | `$011F` | SpeedCtlSetSpeed |
| `F4 3C` | `$047E` | ControlFlags943 |
| `F4 3D` | `$047F` | ControlFlags944 |
| `F4 3E` | `$000B` | IacPosition |
| `F4 3F` | `$011B` | SpeedCtlNibble |
| `F4 40` | `$0459` | SecurityFlags |
| `F4 41` | `$03A2` | CrankSyncFlags2 |
| `F4 42` | `$03E7` | FuelSystemStatusPid |
| `F4 43` | `$0568` | O2MemCell |
| `F4 44` | `$0500` | ShortTermTrim1 |
| `F4 45` | `$0521` | ShortTermTrim2 |
| `F4 48` | `$050B` | O2DownBank1Raw |
| `F4 49` | `$052C` | O2DownBank2Raw |
| `F4 4A` | `$059A` | O2ColdTrim1 |
| `F4 4B` | `$010B` | Count3s |
| `F4 4C` | `$010C` | MainLoopCounter |
| `F4 4D` | `$00E8` | RunTimeAtSpeed |
| `F4 4E` | `$055E` | RevLimitFlags |
| `F4 4F` | `$0108` | LimitCauseFlags |
| `F4 50` | `$00DF` | DiagStatusFlags |
| `F4 51` | `$00AB` | MonStatusCatBank1 |
| `F4 52` | `$00AD` | MonStatusO2Resp1 |
| `F4 53` | `$00B2` | MonStatusMisfire |
| `F4 55` | `$00B0` | MonStatusPurge |
| `F4 56` | `$00B3` | MonStatusFuelSysTooLean1 |
| `F4 57` | `$00B5` | MonStatusFuelSysTooRich1 |
| `F4 58` | `$0469` | BusFlags9CE |
| `F4 60` | `$0387` | AcFlags |
| `F4 62` | `$003F` | EquipmentFlags (low byte) |
| `F4 63` | `$0040` | ? |
| `F4 64` | `$0041` | ? |
| `F4 65` | `$0042` | ? |
| `F4 66` | `$0043` | ? |
| `F4 67` | `$0044` | ? |
| `F4 68` | `$0045` | ? |
| `F4 69` | `$0046` | ? |
| `F4 6A` | `$0047` | ? |
| `F4 6B` | `$0048` | ? |
| `F4 6C` | `$0049` | ? |
| `F4 6D` | `$004A` | ? |
| `F4 6E` | `$004B` | ? |
| `F4 6F` | `$004C` | ? |
| `F4 70` | `$004D` | PurgeCellTrim1 |
| `F4 71` | `$004E` | PurgeCellTrim2 |
| `F4 72` | `$004F` | PurgeCellTrim3 |
| `F4 73` | `$017C` | SensorFaultFlags |
| `F4 74` | `$0097` | FaultList6 |
| `F4 75` | `$0096` | FaultList5 |
| `F4 76` | `$0095` | ? |
| `F4 77` | `$0094` | ? |
| `F4 78` | `$0093` | ? |
| `F4 79` | `$0092` | ? |
| `F4 7A` | `$0480` | OutputStatusWord |
| `F4 7B` | `$0481` | OutputStatusWord (low byte) |
| `F4 7C` | `$0050` | PurgeCellTrim3 (low byte) |
| `F4 7D` | `$0051` | ? |
| `F4 7E` | `$0052` | ? |
| `F4 7F` | `$0053` | ? |
| `F4 80` | `$0054` | ? |
| `F4 81` | `$0055` | ? |
| `F4 82` | `$0056` | ? |
| `F4 83` | `$0057` | ? |
| `F4 84` | `$0058` | ? |
| `F4 85` | `$0059` | ? |
| `F4 86` | `$005A` | ? |
| `F4 87` | `$005B` | ? |
| `F4 88` | `$005C` | ? |
| `F4 89` | `$005D` | ? |
| `F4 8A` | `$005E` | PurgeCellTrim1B2 |
| `F4 8B` | `$005F` | PurgeCellTrim2B2 |
| `F4 8C` | `$0060` | PurgeCellTrim3B2 |
| `F4 8E` | `$0303` | SwitchInputs |
| `F4 9B` | `$046D` | BusTemp |
| `F4 A3` | `$0175` | CamCrankOffset |
| `F4 A6` | `$017E` | FuelSysLeanCount1 |
| `F4 A7` | `$017F` | FuelSysRichCount1 |
| `F4 B7` | `$03B8` | PurgeDuty |
| `F4 B8` | `$00A3` | O2HeaterFlags2 |
| `F4 B9` | `$00A4` | O2HeaterFlags |
| `F4 BA` | `$00B1` | MonStatusEgrFlow |
| `F4 C0` | `$01B2` | CatMonUpSwitches1 |
| `F4 C1` | `$01B3` | CatMonUpSwitches1 (low byte) |
| `F4 C2` | `$01B6` | CatMonDownSwitches1 |
| `F4 C3` | `$01B7` | CatMonDownSwitches1 (low byte) |
| `F4 C8` | `$0229` | MisfireTotalA |
| `F4 C9` | `$0234` | MisfireTotalB |
| `F4 CA` | `$0228` | MisfireEvents |
| `F4 CB` | `$0235` | MisfireWindowsB |
| `F4 CC` | `$0016` | SegmentTimePair2 |
| `F4 CD` | `$0017` | SegmentTimePair2 (low byte) |
| `F4 CE` | `$0018` | MisfirePeriod11 |
| `F4 CF` | `$0019` | MisfirePeriod11 (low byte) |
| `F4 D2` | `$00D0` | FreezeFrame01 |
| `F4 D3` | `$00D1` | FreezeFrame02 |
| `F4 D4` | `$00D3` | FreezeFrame04 |
| `F4 D5` | `$00D4` | FreezeFrame05 |
| `F4 D6` | `$00D5` | FreezeFrame06 |
| `F4 D7` | `$00D6` | FreezeFrame07 |
| `F4 D8` | `$00D7` | FreezeFrame08 |
| `F4 D9` | `$00D8` | FreezeFrame09 |
| `F4 DA` | `$00D9` | FreezeFrame0B |
| `F4 DB` | `$00DB` | FreezeFrame0A |
| `F4 DC` | `$00DC` | FreezeFrame0D |
| `F4 DD` | `$003E` | EquipmentFlags |
| `F4 DE` | `$046C` | FuelSenderScaled |
| `F4 DF` | `$046B` | FuelLevelScaled |
| `F4 E1` | `$066D` | IacStepper31C |
| `F4 E3` | `$03EF` | LoadValue |
| `F4 EC` | `$03E8` | FuelSystem529 |
| `F4 ED` | `$011C` | SpeedCtlFlags |
| `F4 EE` | `$011D` | SpeedCtlTrace |
| `F4 EF` | `$031B` | ThrottleAboveClosed |
| `F5 01` | `$00AB` | MonStatusCatBank1 |
| `F5 02` | `$00AD` | MonStatusO2Resp1 |
| `F5 03` | `$00B2` | MonStatusMisfire |
| `F5 05` | `$00B0` | MonStatusPurge |
| `F5 06` | `$00B3` | MonStatusFuelSysTooLean1 |
| `F5 07` | `$00B5` | MonStatusFuelSysTooRich1 |
| `F5 08` | `$00B4` | MonStatusFuelSysTooLean2 |
| `F5 09` | `$00B6` | MonStatusFuelSysTooRich2 |
| `F5 0A` | `$03E9` | MonStatusBits1 |
| `F5 0B` | `$00B1` | MonStatusEgrFlow |
| `F5 0C` | `$00AF` | MonStatusO2Heaters |
| `F5 0D` | `$00DF` | DiagStatusFlags |
| `F5 0E` | `$0302` | DiagStatusByte |
| `F5 0F` | `$023D` | MisfireRecentB |
| `F5 10` | `$001A` | SegmentTimePair3 |
| `F5 11` | `$001B` | SegmentTimePair3 (low byte) |
| `F5 12` | `$001C` | MisfirePeriod15 |
| `F5 13` | `$001D` | MisfirePeriod15 (low byte) |
| `F5 14` | `$0156` | IdleDropRpmRef |
| `F5 15` | `$0157` | IdleDropRpmRef (low byte) |
| `F5 16` | `$02AA` | LdpVacLowTotal |
| `F5 17` | `$00E5` | MisfireEventCount |
| `F5 18` | `$00E6` | MisfireEventCount (low byte) |
| `F5 19` | `$02A8` | LdpPumpUpTimer |
| `F5 1A` | `$00E1` | MisfireRpmDev |
| `F5 1B` | `$00E2` | MisfireRpmDev (low byte) |
| `F5 1C` | `$00E3` | MisfireDeviation0E2 |
| `F5 1D` | `$00E4` | MisfireDeviation0E2 (low byte) |
| `F5 1E` | `$02A4` | LdpStrokeTimeAvg |
| `F5 1F` | `$029F` | LdpStateTime |
| `F5 20` | `$0561` | O2AdaptValue1 |
| `F5 21` | `$0652` | IdleTarget |
| `F5 22` | `$0653` | IdleTarget (low byte) |
| `F5 23` | `$047F` | ControlFlags944 |
| `F5 24` | `$047E` | ControlFlags943 |
| `F5 25` | `$0304` | SwitchInputs2 |
| `F5 26` | `$0303` | SwitchInputs |
| `F5 27` | `$02AF` | IdleMonTimer |
| `F5 2C` | `$01B4` | CatMonUpSwitches2 |
| `F5 2D` | `$01B5` | CatMonUpSwitches2 (low byte) |
| `F5 2E` | `$01B8` | CatMonDownSwitches2 |
| `F5 2F` | `$01B9` | CatMonDownSwitches2 (low byte) |
| `F5 33` | `$02AE` | CalcEngine53C |
| `F5 34` | `$02CA` | CalcEngine534 |
| `F5 35` | `$02CB` | CalcEngine534 (low byte) |
| `F5 36` | `$02CE` | CalcEngine536 |
| `F5 37` | `$02CF` | CalcEngine536 (low byte) |
| `F5 38` | `$02B4` | O2DownRichFails |
| `F5 39` | `$02B6` | O2DownLeanFails |
| `F5 3A` | `$00AE` | MonStatusO2Resp2 |
| `F5 3B` | `$02B0` | O2MonIdleTimer |
| `F5 3C` | `$0037` | BrakeSwStopCounter |
| `F5 3D` | `$0038` | BrakeSwDriveCounter |
| `F5 3E` | `$0300` | BrakeSwitchMonCount |
| `F5 40` | `$00A3` | O2HeaterFlags2 |
| `F5 41` | `$00A4` | O2HeaterFlags |
| `F5 42` | `$00AA` | O2HeaterCount |
| `F5 43` | `$02D5` | O2HtrFallCount1 |
| `F5 44` | `$02D7` | O2HtrFallCount3 |
| `F5 45` | `$02E5` | O2HtrSampleRef4 (low byte) |
| `F5 46` | `$02E7` | ? |
| `F5 47` | `$02D4` | O2HeaterSample |
| `F5 48` | `$00A8` | O2Heater10C |
| `F5 49` | `$00A9` | O2Heater10C (low byte) |
| `F5 4A` | `$00A6` | O2HeaterTimer |
| `F5 4B` | `$00A7` | O2HeaterTimer (low byte) |
| `F5 4C` | `$02E1` | O2HtrSampleRef1 |
| `F5 4D` | `$02DD` | O2HtrSample1 |
| `F5 4E` | `$02E3` | O2HtrSampleRef3 |
| `F5 4F` | `$02DF` | O2HtrSample3 |
| `F5 50` | `$02D9` | O2HtrDelta1 |
| `F5 51` | `$02DB` | O2HtrDelta3 |
| `F5 52` | `$02EB` | O2HtrCruiseExcess |
| `F5 53` | `$0102` | TransBusFaultCode |
| `F5 54` | `$0103` | TransBusFaultCode (low byte) |
| `F5 55` | `$046D` | BusTemp |
| `F5 56` | `$026A` | TransMilState |
| `F5 57` | `$046E` | BusMsg52Value |
| `F5 58` | `$019A` | PurgeTestIacStart |
| `F5 59` | `$01A0` | PurgeTestTrim1Start |
| `F5 5A` | `$019E` | PurgeTrimFilt1 |
| `F5 5B` | `$01A2` | PurgeTestRamp |
| `F5 5C` | `$019C` | PurgeTestState |
| `F5 5D` | `$03B8` | PurgeDuty |
| `F5 5E` | `$029B` | LdpFlags2 |
| `F5 5F` | `$02A3` | LdpStrokeTime |
| `F5 60` | `$01AC` | CatCruiseExcess |
| `F5 64` | `$01B2` | CatMonUpSwitches1 |
| `F5 65` | `$01B3` | CatMonUpSwitches1 (low byte) |
| `F5 66` | `$01B6` | CatMonDownSwitches1 |
| `F5 67` | `$01B7` | CatMonDownSwitches1 (low byte) |
| `F5 68` | `$01BA` | CatMonRatio1 |
| `F5 69` | `$01BB` | CatMonRatio2 |
| `F5 6A` | `$009D` | CatMonResult1 |
| `F5 6B` | `$009E` | CatMonResult2 |
| `F5 6C` | `$033B` | RpmSpeedRatio |
| `F5 6D` | `$00AC` | MonStatusCatBank2 |
| `F5 6E` | `$02A7` | LdpPumpTimeLimit |
| `F5 6F` | `$02A2` | LdpStrokeCount |
| `F5 73` | `$019F` | PurgeTrimFilt2 |
| `F5 74` | `$027C` | EgrMonTrimOn1 |
| `F5 75` | `$0284` | EgrMonTrimOn2 |
| `F5 76` | `$027D` | EgrMonTrimOff1 |
| `F5 77` | `$0285` | EgrMonTrimOff2 |
| `F5 7A` | `$0271` | EgrMonTrimOnAvg |
| `F5 7C` | `$0279` | EgrMonTrimDelta |
| `F5 7D` | `$0274` | CalcEngine533 |
| `F5 7E` | `$0278` | EgrMonTrimOffAvg |
| `F5 7F` | `$023E` | MisfireTransient61F |
| `F5 80` | `$0229` | MisfireTotalA |
| `F5 81` | `$0234` | MisfireTotalB |
| `F5 82` | `$0228` | MisfireEvents |
| `F5 83` | `$0235` | MisfireWindowsB |
| `F5 84` | `$0016` | SegmentTimePair2 |
| `F5 85` | `$0017` | SegmentTimePair2 (low byte) |
| `F5 86` | `$0018` | MisfirePeriod11 |
| `F5 87` | `$0019` | MisfirePeriod11 (low byte) |
| `F5 88` | `$030C` | VehicleSpeed |
| `F5 89` | `$0246` | MisfireWork628 |
| `F5 8A` | `$023B` | MisfireRpmDropCount |
| `F5 8B` | `$023A` | Unread023A |
| `F5 8C` | `$023C` | MisfireRecentA |
| `F5 8D` | `$022D` | MisfireCylFailA |
| `F5 8E` | `$0239` | MisfireCylFailB |
| `F5 8F` | `$0240` | MisfireEnable |
| `F5 90` | `$0243` | MisfireFlags2 |
| `F5 91` | `$0244` | MisfireFlags5 |
| `F5 92` | `$0245` | MisfireFlags4 |
| `F5 93` | `$00E7` | MisfireFlags |
| `F5 94` | `$0241` | MisfireTransientHold |
| `F5 95` | `$0200` | SegmentRpm |
| `F5 96` | `$0201` | SegmentRpm (low byte) |
| `F5 97` | `$02CC` | CalcEngine535 |
| `F5 98` | `$02CD` | CalcEngine535 (low byte) |
| `F5 99` | `$02D0` | CalcEngine53B |
| `F5 9A` | `$02D1` | CalcEngine53B (low byte) |
| `F5 9B` | `$01A1` | PurgeTestTrim2Start |
| `F5 9C` | `$019B` | PurgeTestRpmStart |
| `F5 9F` | `$0145` | FaultSet12 |
| `F5 A1` | `$0144` | FaultSet11 |
| `F5 A2` | `$0154` | IdleRpmErrorCount |
| `F5 A3` | `$0158` | CoolantWarmupFailCount |
| `F5 A4` | `$0313` | StartCoolantTemp2 |
| `F5 A5` | `$017B` | CamCrankFlags |
| `F5 A6` | `$03A2` | CrankSyncFlags2 |
| `F5 A7` | `$046C` | FuelSenderScaled |
| `F5 A8` | `$024B` | FuelSenderFiltered |
| `F5 A9` | `$003C` | FuelSenderShutdown |
| `F5 AA` | `$055F` | DecelLeanFlags |
| `F5 AB` | `$013F` | FaultSet0C |
| `F5 AC` | `$02AC` | O2TestFlags |
| `F5 AD` | `$0146` | FaultSet13 |
| `F5 AE` | `$015A` | PspSwitch668 |
| `F5 AF` | `$010B` | Count3s |
| `F5 B0` | `$003A` | FuelSender11E |
| `F5 B1` | `$0167` | CamCrankCount689 |
| `F5 B2` | `$0142` | FaultSet0F |
| `F5 B3` | `$0143` | FaultSet10 |
| `F5 B6` | `$02D6` | O2HtrFallCount2 |
| `F5 B7` | `$02D8` | O2HtrFallCount4 |
| `F5 B8` | `$02E2` | O2HtrSampleRef2 |
| `F5 B9` | `$02DE` | O2HtrSample2 |
| `F5 BA` | `$02E4` | O2HtrSampleRef4 |
| `F5 BB` | `$02E0` | O2HtrSample4 |
| `F5 BC` | `$02DA` | O2HtrDelta2 |
| `F5 BD` | `$02DC` | O2HtrDelta4 |
| `F5 BE` | `$02E6` | ? |
| `F5 BF` | `$02E8` | ? |
| `F5 C0` | `$00D0` | FreezeFrame01 |
| `F5 C1` | `$00D1` | FreezeFrame02 |
| `F5 C2` | `$00D3` | FreezeFrame04 |
| `F5 C3` | `$00D4` | FreezeFrame05 |
| `F5 C4` | `$00D5` | FreezeFrame06 |
| `F5 C5` | `$00D6` | FreezeFrame07 |
| `F5 C6` | `$00D7` | FreezeFrame08 |
| `F5 C7` | `$00D8` | FreezeFrame09 |
| `F5 C8` | `$00D9` | FreezeFrame0B |
| `F5 C9` | `$00DB` | FreezeFrame0A |
| `F5 CA` | `$00DC` | FreezeFrame0D |
| `F5 CB` | `$00DA` | FreezeFrameVacuum |
| `F5 CC` | `$00D2` | FreezeFrame03 |
| `F5 CD` | `$0514` | O2UpBank1 |
| `F5 CE` | `$0535` | O2UpBank2 |
| `F5 D4` | `$016E` | FuelLevelFlags2 |
| `F5 D5` | `$003B` | FuelSenderFuelUsed |
| `F5 D6` | `$024A` | FuelSenderMonDelta |
| `F5 D7` | `$029D` | LdpState |
| `F5 D8` | `$029E` | LdpResumeState |
| `F5 D9` | `$02A5` | LdpStrokes |
| `F5 DA` | `$022A` | MisfireEvents2 |
| `F5 DB` | `$0236` | MisfireWindowsD |
| `F5 DC` | `$05A0` | ClosedLoop7B4 |
| `F5 DD` | `$00B9` | FreezeFrameCount |
| `F5 DE` | `$00E0` | MisfireRecordD9 |
| `F5 DF` | `$00CF` | FreezeFrame00 |
| `F5 E0` | `$0583` | DecelLeanFuel |
| `F5 E1` | `$0592` | TipInFuel |
| `F5 E2` | `$0593` | TipInFuel (low byte) |
| `F5 E3` | `$0684` | FieldDutyRaw |
| `F5 E4` | `$001E` | SriMileage |
| `F5 E5` | `$001F` | SriMileage (low byte) |
| `F5 E6` | `$03B9` | PurgeRamp |
| `F5 E7` | `$05BC` | AccelFuel |
| `F5 E8` | `$05BD` | AccelFuel (low byte) |
| `F5 E9` | `$0210` | MisfireChangeFiltered |
| `F5 EA` | `$0211` | MisfireChangeFiltered (low byte) |
| `F5 EB` | `$0214` | MisfireNoisePeak |
| `F5 EC` | `$0215` | MisfireNoisePeak (low byte) |
| `F5 ED` | `$026F` | EgrMonFlags |
| `F5 EE` | `$0270` | EgrCtlFlags |
| `F5 EF` | `$00B7` | MonStatusLdp |

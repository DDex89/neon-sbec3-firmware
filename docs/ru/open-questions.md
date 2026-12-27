# Открытые вопросы и проверки

English version: [../en/open-questions.md](../en/open-questions.md).

Что код пока не объясняет, и проверки аннотаций. Списки ниже собраны из `annotations/` и
эталонного образа 05293190AC; тексты пунктов взяты из самих аннотаций, поэтому они на английском.

## Проверки

- `tools/xdfcheck.py`: все 11 XDF, 0 ошибок. Предупреждения: неупорядоченные оси x в `Tab2D_04FB`
  (04887050/04887051, 05293013AC/05293014AC) и в `Tab2D_050D` и `Tab2D_2C31` (05293148AA). Это таблицы
  этих образов, которые читаются по немонотонному входу; оставлены как есть.
- `tools/edittest.py` (в CI): правка в исходнике ячейки топливной таблицы, константы и бита
  настроек меняет ровно эти три байта, XDF указывает именно на них, а `tools/fixsum.py`
  восстанавливает сумму одним байтом коррекции.
- Перенесённые таблицы и константы (10 образов): каждый элемент найден через читающую его
  инструкцию, так что его место следует из кода, а не из значения. Значения всё равно сравнены
  с эталоном: другое число точек, заглушки из одной точки (функция выключена) и другие числа — это
  различия калибровок, а не сдвинутые элементы. Пары, где значения выглядят переставленными
  (например `LdpStrokeFilter`/`LdpStrokeTimeValid` в семействах A и B, `BattLowSetCount`/`BattLowClearCount`
  в семействах D, E и G), проверены по коду: читающие инструкции совпадают, калибровки действительно разные.

## Что выяснено по коду в этом проходе

- `MonFlags09D`-`09F` — биты ожидания второй поездки (two-trip), а не «тест ещё не пройден»:
  `ObdFaultReport` ставит бит при первом отказе, при втором отказе с поставленным битом заносит
  неисправность, а при прохождении теста снимает его вместе с битом результата. `SwitchMonFlags`,
  `O2MonFlags` и `MonFlags65A` — результат, который передаёт монитор (1 = отказ). `MonTaskE` снимает
  запрос MIL только при нулевых байтах ожидания.
- В `FaultStatusMap` 44 строки (последняя, P0300, читалась как заполнитель); счётчики строк после
  неё названы `FaultStatusMapRows` (44, их просматривает `SciDiagCommand`) и `FaultTwoTripRows` (22
  строки с $75FA, их ищет `ObdFaultReport`).
- `ObdMonitorOptionBits` ($20CBE): бит настроек для каждой из 16 строк мониторов OBD; он ставит бит 7
  байта статуса монитора, а `ObdMonitorMain` выполняет только строки с этим битом. Отсюда смысл
  битов 7, 6, 4, 3 `Options033E` (мониторы отклика O2 и катализатора) и бита 3 `Options033F`
  (мониторы топливной системы).
- Бит 6 `SwitchInputs2` — датчик давления гидроусилителя руля (тест P0551 и добавки холостого
  хода); константа `IacAcRequestAdder` переименована в `IacPsSwitchAdder`. Бит 7 — запрос
  кондиционера, бит 4 — выключатель круиз-контроля.
- Подпрограммы, которые назывались `AcControl`, `AcRequestUpdate` и `AcCutControl`, управляют
  блокировкой гидротрансформатора 3-ступенчатого автомата (31TH) от ЭБУ, а не кондиционером; теперь
  это `TccControl`, `TccEnableUpdate` и `TccLockupControl`. `TccEnableUpdate` сбрасывает бит 4
  `EquipmentFlags` при механике или при блоке коробки на шине (бит 5) и ставит его по биту настроек
  (`Options0333` бит 5; в семействе C — `Options032C` бит 5) или при отсутствии сообщения блока на
  шине. `TccLockupControl` требует включённой передачи, прогретой ОЖ, отпущенного тормоза, исправных
  датчиков и ровного MAP и держит дроссель в окне, зависящем от скорости (`TccHoldThrottle*`,
  `TccApplyThrottle*`, с задержкой включения). Его флаг (`ControlFlags943` бит 7; в семействе C —
  `FanBusFlags` бит 7, а биты 7 и 6 `ControlFlags943` там управляют сервоприводом круиз-контроля)
  идёт на драйвер выходов, при сбросе ставится в «выкл» и читается `TccMonitor` (P0740). В
  05293148AA калибровка $0426-$045F совпадает со значениями PTU 3-ступенчатого автомата FCC SOHC
  4874156 (`ControlPTU_MM`). Константы `AcCut*` и таблицы `AcThrottle*` стали `Tcc*`; `Ac058` —
  `TransmissionType` (1 автомат, 2 механика, 3 блокировка от ЭБУ, 4 блок коробки; семейство C).
  `AcClutchSpark` — действительно подпрограмма кондиционера; она работает только при жёсткой связи
  двигателя с колёсами (механика или включённая блокировка).
- Таблицы и константы с именами «…AC» и описанием «with A/C requested», которые код выбирает по
  биту 5 `EquipmentFlags` (автомат; в семействе C — автомат с блоком коробки на шине), теперь
  «…Atx»: `SpeedRpmRef*Atx`, `IacGear*Atx`, `IacDroopStepCoolantAtx`, `ShiftIdleRate*Atx`,
  `SpeedCtlEngagePosAtx`, `O2Cell*Atx`, `SpeedDamp*Atx`, `IdleAtxTargetMin`. В семействах A и B
  перенесённые таблицы `IacGear*PNAtx` выбираются битом 5 `DriveFlags`, а `SpeedCtlEngagePosAtx` —
  единственная таблица включения, общая для любой коробки; их описания говорят об этом. `IdleMapAcAdder` и
  `VacLeakAcReqAdder` выбираются датчиком давления гидроусилителя: `IdleMapPsAdder`,
  `VacLeakPsAdder`. `IdleTargetRpmPN` — цель холостого хода в передаче у автомата (бит 5
  `DriveFlags` установлен): `IdleTargetRpmDrive`. `BusFlags9CE` — данные сообщения блока коробки
  $DC, а не запрос A/C. `BrakeOnTime` — время с включённым выключателем тормоза (шаги около 1,6 с).
  Настоящие элементы кондиционера (`AcSpark*`, `AcClutch*`, `FanPwmAc*`, `AcCutCoolant*` и другие)
  сохраняют имена.
- Элементы холостого хода с именами «…PN», которые код выбирает при включённой передаче (бит 5
  `DriveFlags` или бит 5 `SwitchInputs2` установлен; оба означают «в передаче», см.
  `GearStateUpdate`), теперь «…Drive»: `IdleSparkRpmErrorDrive`, `IdleBattTempTargetDrive`,
  `IdleErrorTermCoarseDrive`, `IdleErrorTermFineDrive`, `IacDipKickDrive`, `IacDipKickDrive2`,
  `IdleDipDropMinDrive`, `IdleDipRpmMaxDrive`, `IdleDipDropExtraDrive` (семейства 256 КБ; в образах
  128 КБ их нет). Имена «…PN» остаются там, где код выбирает их вне передачи (`O2SparkTrimPos/NegPN`,
  `DecelLeanGainPN`), и у таблиц переключения (`IacGear*PN`, `ShiftIdleRateCoolantPN*`): во время
  переключения бит 5 `DriveFlags` хранит старое состояние, пока `GearStateUpdate` не завершит
  переключение, поэтому эти таблицы относятся к переключению из передачи в P/N. `IacAcBusDelay`
  сохраняет имя: это часть логики подъёма ХХ для кондиционера, её запускают биты 6-7 сообщения
  блока коробки $DC (`BusFlags9CE`); что эти биты означают запрос A/C, не доказано.
- Кривая `FlexSensorCurve` оказалась кривой датчика температуры катализатора (`CatTempSensorCurve`):
  `CatTempMonitor` выдаёт по ней P1482/P1483 (замыкание датчика на массу/питание) и P1484
  (перегрев). Вход $0A8E общий с датчиком состава топлива.
- `CcdTransmitList` содержит адреса формирователей сообщений в банке 3, а не адреса RAM; 18
  формирователей и их таблица переходов `CcdTxJumpTable` ($30100) названы по ID и содержимому
  сообщения CCD (`CcdTxE4Map`, `CcdTx75AcSensor`, ...).
- Константы подогрева O2 относятся к `O2HeaterMonitor`, который работает после выключения
  зажигания из `CheckPowerDown`.
- `KnockRpmSteps` — точки оборотов, сравниваемые с `EngineRpm`; PCI — это SAE J1850 VPW.
- Ещё четыре недостижимые процедуры ($0C482, $0C9F8, $0CA5C и пропускаемый блок $1E418 внутри
  `SparkEventCalc`) и таблицы слов-масок битов по $0C9D8 и $367F4. Обходимый блок и
  `UnusedCylSparkOverride` ($1E65C) — отключённая поцилиндровая подмена угла по команде с шины (см.
  architecture.md, недостижимый код).
- 31 байт по $048A — это три вещи: `StartPulseOffset` (6 слов со знаком) и `StartPulseFactor` (6
  слов-множителей) работающего поцилиндрового стартового импульса в `StartInjectorPulse`, затем
  неиспользуемые `CylSparkOverrideBase` и `CylSparkOverrideValues`.
- Массив детонации в RAM $0092 — десять обученных значений по ячейкам обороты/давление
  (`KnockLearnCells`, индекс `KnockLearnCellIndex`), а не поцилиндровые откаты; константы и процедура
  затухания, которые с ним работают, переименованы в `KnockLearnCell*`.
- `GetSparkAdvance` стоит на месте `UnusedCylSparkOverride`: интерфейс тот же, а вызывающий код
  по-прежнему передаёт номер цилиндра в A.
- Тексты битов регистров GPT, SCI, QSPI, SIM и ADC, которые использует код, и бит 7 (а где его
  использует карта неисправностей — и бит 4) всех 16 байтов статуса мониторов.
- Биты 4 и 3 `ControlFlags943` — реле ASD и топливного насоса, выключены при установленном бите:
  биты выходного драйвера QSPI, которые отправляет `SwitchBitsCollect`, активны низким уровнем
  (`CheckPowerDown` пишет $FFFF в TR0 и $FF в `ControlFlags943`/`944`, `Reset` пишет $E7, так что
  включены только эти два реле — предварительная подкачка при включении зажигания, `O2HeaterTest`
  включает только реле ASD). Подпрограмма, которая их ставит, переименована в `AsdRelayControl`
  (была `RunModeSwitch`), её константы — в `AsdOffTimeWarm`/`Cold` (проходы главного цикла,
  `Count3s:MainLoopCounter` как слово, с reset, первой синхронизации или пуска: 0,73 с / 1,48 с в стоке при 16,000 МГц)
  и `AsdOffRefCount*` (`RefHalfWraps`, время без опорного импульса шагами 32,77 мс: 0,52 / 0,79 /
  2,26 с; при 16,777 МГц, принятых до 24.12.2026, времена были на 4,6 % короче). Бит 5 `ControlFlagsC33` ставится после 1024 проходов вращения двигателя, а не через три
  секунды после включения зажигания. Та же полярность у всех битов двух байтов драйвера (в семействе C
  биты 7/6 уже описаны как «set = off»). Проверено по коду и переписано: бит 0 `ControlFlags943` —
  реле муфты кондиционера выключено (AcCutLogic ставит его при неисправности, удержании от кода
  холостого хода и на высоких оборотах), биты 7/6 `AcFlags` — кондиционер выключен (после задержки и
  сырой запрос), бит 5 — удержание от кода холостого хода; биты 4/3 `ControlFlags944` — реле
  вентиляторов выключены (FanControl сбрасывает оба при отказе датчика температуры, ставит оба при
  остановленном двигателе), бит 0 — реле стартера выключено, а установленный бит 2 означает EGR
  включён при обесточенном клапане (клапан пропускает разрежение без питания, вероятно).

## Что всё ещё помечено «probably»

Имена и описания:

| Элемент | Где | Текст |
|---|---|---|
| `FlexLearnLevelFactor` | table $08B4 | Flex-fuel learning: value FlexLearnLevelValue against FuelLevelScaled (probably fuel level) |
| `IacFieldDutyScale` | table $0A50 | Filtered duty of the CS2 input $106E.5 (probably the generator field) to row position of IacFieldDutyRpm |
| `AcSensorCurve` | table $7095 | A/C sensor (probably refrigerant pressure): ADC AcSensorRaw to AcSensor |
| `StarterCutHold` | constant $0606 | Starter control (StarterCut, Options0333 bit 2, probably the starter relay): hold count (StarterCutTimer) after rpm drops |
| `DiagDataList1` | data block $379FE | Lists of RAM addresses ($FFFF ends a group): data the SCI diagnostic service can send, probably |
| `DiagDataList2` | data block $37BFC | Lists of RAM addresses: monitor status and closed-loop data for the diagnostic service, probably |
| `DiagDataList3` | data block $37C5A | Lists of RAM addresses: leak detection pump and fuel system monitor data, probably |
| `DiagDataList4` | data block $37800 | Lists of RAM addresses: O2 heater status and EGR data, probably |
| `DiagDataList5` | data block $378AE | Lists of RAM addresses: fault bits and flex learning data, probably |
| `DiagDataList6` | data block $3795E | Lists of RAM addresses: misfire counters, probably |
| `DiagDataList7` | data block $37CAE | Lists of RAM addresses: segment times and misfire data, probably |
| `DiagDataList8` | data block $37D74 | Lists of RAM addresses: O2 monitor and other monitor data, probably |
| `KnockWindowSetup` | data block $254E | Knock chip set-up values sent by KnockChipConfig (KnockWindowInit, KnockWindowUpdate); 9 per row, probably one per window position |

Биты флагов:

| Байт | Бит | Текст |
|---|---|---|
| `AcFlags` | 4 | A/C idle bump pending, probably (IdleTargetControl); set at reset |
| `ControlFlags943` | 3 | fuel pump relay off when set, probably (active low like bit 4, set and cleared with it; own actuator test step) |
| `ControlFlags944` | 4 | radiator fan relay off when set (QSPI driver bit, active low), probably the first (low speed) stage: FanControl clears it for the first stage, clears bits 4 and 3 together (both fans on) when the coolant sensor has failed (FaultSet0A bits 4-5), and sets both with the engine stopped; BusTempFlag, output test |
| `ControlFlags944` | 3 | second fan relay off when set (QSPI driver bit, active low), probably the second (high speed) stage; driven only with A/C fitted |
| `DiagStatusFlags` | 7 | fault with a MIL request being processed, probably (ObdFaultProcess, cleared by MilRequest) |
| `DiagStatusFlags` | 6 | a fault aged out this pass, probably (ObdFaultAging) |
| `DriveFlags` | 7 | drive engagement handling in progress (GearStateUpdate), probably |
| `FuelPulseFlags` | 7 | injector timers loaded for the current event (FuelEventCalc), probably |
| `IacStepFlags` | 3 | stepper direction: opening, probably (IacStepperDrive) |
| `IacStepFlags` | 0 | rolling idle control active, probably (IacRollingControl); IdleStateUpdate treats it as off-idle |
| `IdleFlags` | 4 | idle air target set from the coolant branch of IdleTargetControl, probably; read by IacLearn |
| `IoCfg1FL` | 3 | tested by Isr_GPT_OC4 (ignition driver status, probably) |
| `IoCfg1FL` | 2 | tested by Isr_GPT_OC3 (ignition driver status, probably) |
| `IoCfg1FL` | 1 | tested by Isr_GPT_OC2 (ignition driver status, probably) |
| `IoInputs0` | 3 | key off, probably: the monitors skip while it is set and CheckPowerDown starts the power-down path |
| `IoInputs0` | 2 | ASD relay output present, probably (AsdRelayCheck, the reference-event code) |
| `IoStatus0B` | 5 | SCI line status, probably (SciPitService) |
| `LdpFlags` | 5 | leak test step result: small leak or not settled, probably |
| `LdpFlags3` | 3 | MonTaskC phase 2: ASD relay held on (ControlFlags943 bit 4 cleared, AsdRelayControl skips meanwhile) and switched off again at the end; an engine-off check of ASD-powered outputs, probably |
| `Options032A` | 6 | engine variant used by the event, fuel accounting and misfire code (cylinder layout, probably) |
| `Options0331` | 4 | fuel level from the bus instead of the sender, probably |
| `SecurityFlags` | 5 | SKIM state count past $14: engine start blocked, probably (StarterCut, CrankFuel, EventCorrections read it) |
| `SkimFlags` | 2 | SKIM present on the bus, probably |
| `SkimFlags` | 0 | SKIM: key not valid / security request pending, probably (set by SkimState and CcdReceive, cleared on a good key) |
| `SparkFlags` | 7 | set at a reference event while IoInputs0 bit 2 (ASD output present, probably) is high (Isr_GPT_IC1) |
| `SpeedCtlState` | 4 | coast hold, probably (after SpeedCtlCoastHoldTime) |
| `SpeedCtlState` | 0 | set or resume engaged, probably |
| `SystemFlags945` | 6 | QSPI command RAM reloaded for an output driver status read, probably (QspiOutputStatus) |
| `SystemFlags945` | 0 | PCI frame timer running, probably (PciTimeoutRestart) |
| `ThrottleState` | 4 | closed position stepped to a new minimum, probably (ThrottleClosedLearn only) |
| `ThrottleState` | 3 | closed position taken from the calibration default, probably (ThrottleClosedLearn only) |
| `ThrottleState` | 1 | set by a diagnostic bus request (BusDataRequest), cleared by IdleRpmTarget or another request; probably a test hold of idle and spark |

## Ещё не разобранные данные

Блоки от 24 байт в эталонном образе, которые не являются ни кодом, ни таблицей, ни константой, ни
разобранным блоком данных, с процедурами, которые их читают (по адресу в X или Y):

| Адрес | Байт | Читает |
|---|---|---|
| $3688E | 338 | не найдено |
| $14048 | 280 | не найдено |
| $310D2 | 268 | `PciPitTick`, `PciReceive`, `PciTimeoutRestart` |
| $3896C | 242 | `CcdTransmit`, `PciPitTick` |
| $328A0 | 202 | `ObdRequest` |
| $24816 | 144 | `EventOptionStep` |
| $017E4 | 143 | не найдено |
| $3A2B6 | 128 | `FanRelayControl` |
| $358E8 | 124 | не найдено |
| $38000 | 104 | `Q`, `QspiOutputStatus` |
| $31000 | 90 | `PciRxProcess`, `QspiStop` |
| $22056 | 88 | `O2ActivityWarm` |
| $074E9 | 74 | `MisfireSegmentTime` |
| $352E8 | 72 | `DiagRunRamCode`, `SciRequestReceive` |
| $07000 | 71 | `IacStepperDrive`, `ObdRequest`, `PciBuildMessage`, `Reset`, `SegmentTimeCapture` |
| $30148 | 52 | `CcdTxEepromMsg`, `Irq2BusHandler`, `Irq4BusHandler` |
| $21BAE | 48 | `OutputDriverCheck` |
| $33776 | 48 | `MonTaskC` |
| $24000 | 44 | `OutputFaultReport` |
| $28000 | 42 | `O2ActivityCount` |
| $2C000 | 40 | не найдено |
| $0753F | 36 | `InjectorSequence` |
| $08A48 | 36 | `Irq2Dispatch` |
| $21F5E | 36 | `O2NoActivityCold` |
| $24040 | 36 | не найдено |
| $3A5F0 | 36 | `FanAcStage` |
| $3FFDC | 35 | не найдено |
| $02BA5 | 32 | не найдено |
| $08094 | 32 | не найдено |
| $0A000 | 30 | `InjectorFuelAccount`, `SegmentTimeCapture`, `StartInjectorPulse` |
| $10000 | 28 | `ChecksumCheck`, `FinishFuelPulse` |
| $32BA6 | 28 | не найдено |
| $02069 | 26 | `Irq2Dispatch` |
| $01799 | 25 | не найдено |
| $03257 | 25 | `CatMonConditions` |
| $160DE | 24 | `TrimPeakTrack` |
| $39E3C | 24 | `FanControl` |

## Биты без текста

Около 750 позиций битов примерно в 190 байтах затрагиваются битовыми инструкциями, но не имеют
текста в `annotations/bits.json`. Многие из этих байтов — счётчики, таймеры, временные байты или
словные регистры, которые проверяются по битам (`MainLoopCounter`, `Scratch*`, `EepromAddr`,
`IoDriver6x`), им текст по битам не нужен; остальные — байты флагов, биты которых пока описаны
только окружающим кодом. Неиспользуемый блок калибровки по $017E4 (143 байта, в основном $06) не
читается ни в одном образе.

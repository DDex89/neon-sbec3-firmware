# Сверка инженерных обозначений SBEC3 / ReCore (26.11.2026)

Штатные 04887050 и 05293013AC: исходные bank0/bank1/00_equates и 11 штатных XDF совпадают по blob SHA. [Таблица адресов, зависимостей и источников](../en/stock-128k-symbol-review.md).

- EepromWrite947 → EepromAddrLow, младший байт адреса.
- EepromWrite949 → EepromDataLow, младший байт данных.
- EepromWrite94B → EepromReadbackTableOffset, индекс таблицы перечитывания, не счётчик повторов.
- PowerDownCount → StoredFlexEthanol (прямые проверки на ноль ставят запрос на очистку EEPROM $00C).
- F8032/F8034 → VssQualifiedEventCounter.
- UnexpectedIrqStack4/6 — контекстные поля; нельзя глобально назвать PC/CCR.
- ResetCheckWord — рабочий ключ байт/дополнение или маркер режима сброса, не текущая контрольная сумма.

NvChecksum — сумма 258/306 байтов, не CRC. SriMileage обновляется при запросе записи; DistancePulses — приращение CCD, не одометр. QSPI RX $FFD18 — MMIO (регистр RRC; перенесённые имена RpmForBus на $FFD18 и CrankPeriodSum на TIC1 $FF90E убраны 2026-12-02, биты 4 и 5 TFLG2/TMSK2 исправлены: бит 5 — PAOVF/PAOVI, бит 4 — PAIF/PAII). Последние ROM-фикстуры не исполнены. Имена EEPROM, StoredFlexEthanol и оба обозначения VSS внедрены в ASM и аннотации A/B; прочие кандидаты остаются алиасами. Адреса, инструкции, параметры и XDF сохранены. [EEPROM](eeprom-128k-audit.md), [архитектура](architecture.md), [SCI/PIT](sci-obd-128k.md), [топливо/CCD](fuel-pulse.md).

Миграция: [SBEC3 4e9cfff](https://github.com/DDex89/neon-sbec3-firmware/commit/4e9cfff96a3018d99b125c0ed9bff58f129408b8), [ReCore 9359bc6](https://github.com/DDex89/recore-sbec3/commit/9359bc64a21efbc3de45fe4bc227277b33c38f82) (приватный репозиторий ReCore). Проверка обратной подстановкой имён и разбор JSON пройдены; полная регенерация и сборка ROM не запускались. Для PowerDownCount подтверждены прямые потребители AsdRelayControl (тогда RunModeSwitch) и (только B) MonTaskB: при ненулевом сохранённом байте и свободном EEPROM сервисе ставится запрос на обнуление $00C. Масштаб значения и косвенные обращения требуют дальнейшей проверки.

Миграция: [SBEC3 2d52496](https://github.com/DDex89/neon-sbec3-firmware/commit/2d5249633efdaaa3e843d75ab7d9ae53595d49a6), [ReCore ae9007d](https://github.com/DDex89/recore-sbec3/commit/ae9007d377e5468faa0415a003d5d7e8b92f3078) (приватный репозиторий ReCore). VssQualifiedEventCounterLow — младший байт $F8033/$F8035. Семь обращений к сохранённому этанолу и десять обращений к счётчику VSS заменены без изменения адресов и ширины операндов. Обратная подстановка восстанавливает исходный текст банков. Проверки ReCore адаптированы, но не исполнены. Уточнение EEPROM: BRSET #03 требует оба бита, поэтому слоты SRI 0/2/4/6 не используют раздельную ветку записи; BCLR #A0 очищает оба флага 7 и 5. См. [аудит](eeprom-128k-audit.md).

Официальные имена контекстных слов и стадии Reset: [аудит Reset](reset-128k-context.md).

## KnockNoiseCalc: семантика таблиц A/B (2026-11-26)

Вход 1D42A/1558C. Все пять Lookup2D используют EngineRpm, последовательность инструкций совпадает. [Адреса RAM, исходные значения и ссылки на ASM](../en/stock-128k-symbol-review.md#knocknoisecalc-ab-lookup-semantics-2026-11-26).

| Старое имя | Предлагаемое имя | A ROM | B ROM |
|---|---|---|---|
| KnockNoiseMax | KnockNoiseMax | 1C97 | 1CAF |
| KnockNoiseLearnWeight | KnockNoiseMin | 1C8B | 1CA3 |
| KnockSensorCheckRpm | KnockMapThresholdRpm | 1C63 | 1C7B |
| KnockWindowRpm | KnockNoiseFilterWeightRpm | 1C7F | 1C97 |
| KnockRetardMaxRpm | KnockSensorSignalMinRpm | 3DAD | 3DD8 |

KnockCylinderRetard взвешивает старый фоновый шум и KnockSignal дополнительным коэффициентом, насыщает результат и ограничивает верхней/нижней границами (сначала проверяет верхнюю). Точная арифметика CPU16 требует теста. KnockSample квалифицирует ошибку при фильтрованном сигнале >= KnockSignalMax или ниже KnockSensorCheck с учетом существующего флага неисправности; второй канал зависит от 031F.6. Штатный нижний порог равен нулю, поэтому нижнее беззнаковое сравнение не вызывает ошибку. MAP: для KnockLearn/KnockLearnUpdate и коррекции KnockSample проходит равенство порогу; для обучения фонового шума KnockCylinderRetard равенство запрещает обучение.

Единицы mult256 у нижней границы и spark у диагностического порога не подтверждаются потребителями. Требуется согласованное исправление hand/port JSON, ASM-комментариев, каталогов и XDF; соседние ROM отдельно не проверены. Данный проход изменяет только документацию. Контекстная адресация Z, остальные мониторы, регенерация и точные ROM-тесты остаются открытыми.

## Канонические имена таблиц и RAM детонации (2026-11-26)

Предложенные выше имена стали каноническими для семейств A/B: KnockNoiseLearnWeight -> KnockNoiseMin, KnockSensorCheckRpm -> KnockMapThresholdRpm, KnockRetardMaxRpm -> KnockSensorSignalMinRpm, KnockWindowRpm -> KnockNoiseFilterWeightRpm. RAM: KnockNoiseDA6 -> KnockNoiseUpperBound, KnockNoiseDA7 -> KnockNoiseLowerBound, KnockWindowFactor -> KnockNoiseFilterWeight, KnockSensorCheck -> KnockSensorSignalMin. Адреса неизменны; KnockNoiseMax и KnockMapThreshold сохранены.

Синхронизированы hand/port JSON, equates и оба банка исходников двух семейств, четыре штатных XDF и два семейных каталога. Родственные ROM наследуют семейные аннотации; отдельных каталогов для них нет. Старые имена выше сохранены для истории; другие семейства не переименованы. Обратная подстановка восьми идентификаторов полностью восстанавливает шесть исходных ASM-файлов. Декларации адресов, размеров и формул XDF неизменны при переименовании. Проверки JSON, адресов и конфликтов имён пройдены. Полная регенерация, сборка ROM и CI не выполнялись.

## Машинная проверка записей IC1 при обработке детонации

На каждом ROM `04887050` и `05293013AC` выполнено 15 сценариев KnockSample,
26 сценариев KnockCylinderRetard и четыре продолжения IC1. Штатный порядок
выбора ячеек 1,0,2,3. При срабатывании код пишет в выбранную ячейку и затем
обновляет четыре байта $F8376–$F8379 или $F8390–$F8393. При заданном отказе
очищаются все шесть ячеек. Нижние границы оборотов исключаются, верхние
включаются. Из-за повторяющегося порога $3700 обучение пишет только в первые
две ячейки, $F8011/$F8012 или $F8013/$F8014. При опорном периоде ниже $3C00
проверены запись слова в $F80F0, байта в $F80F2 и слов в $F884A/$F884C.
Проверенные записи, включая стек, лежали за пределами $F85F2–$F85FF.

В четырёх парах сценариев вызовы IC1 проходили с уже принятым IRQ5 на
выбранной границе записи и без него. Штатный IRQ5/RTI восстановил
регистры, банки, CCR, PC и SP. Результаты подпрограмм совпали с контролем.
Остальные пути IC1, фактическое распознавание и время прерываний и полное
владение RAM остаются открытыми.
[Проверка IC1 на точных ROM](../../research/audits/stock/stock_ic1_knock_audit.py)

Ещё 74 прогона прошли от штатного вектора GPT $41 до RTI. На обоих ROM
проверены обе фазы распредвала, четыре исходных индекса цилиндра и все
четыре фазы диспетчера. Первая фаза вызвала KnockSample и опубликовала $4A.
Третья вызвала KnockCylinderRetard и изменила первую ячейку шума с $20
до $35. Четвёртая продвинула индекс цилиндра по модулю четырёх и
переключила фазу распредвала. При неподходящем уровне сигнала или без
синхронизации диспетчер пропускался. Интервал $000F также пропускал
вызов. При $0010 первая фаза выполнялась.

Все проверенные RTI восстановили контекст. Записи, включая стек, остались
вне $F85F2–$F85FF. Минимальный SP составил $87D0 при старте с $87FE,
глубина 46 байт в этих сценариях. Физический тайминг и общий предел
стека остаются открытыми.

После добавления знакового EDIVS проверка прошла восемь последовательных
четырёхсобытийных циклов для каждой исходной пары «фаза распредвала и
индекс цилиндра». Добавилось 448 входов IC1. На каждом ROM восемь раз
проверен переход захвата с $F800 на $0000 при заданном интервале IC2–IC1
$20. В повторной фазе 4 O2UpTrim исполнял по три знаковых деления.
Все 336 частных, остатков и флагов переноса совпали с ожидаемыми.
RTI восстанавливал контекст, минимальный SP остался $87D0. Проверенные
записи лежали вне $F85F2–$F85FF.
[Семантика CPU16](tools.md#таблица-команд)

## Восстановление выученной коррекции детонации

На 04887050, 05293013AC и 05293014AC проверены 126 вызовов.
При нулевом сигнале и выполненных порогах 34-й вызов очищал счётчик
и сдвигал отрицательные значения на единицу к нулю. Нулевые ячейки
сохранялись. Проверенные записи затрагивали только счётчик, ячейки и
стек. В семействе B подтверждённое имя подпрограммы по $153E0 теперь
`KnockLearnUpdate`. Фактическая длительность интервала и наложение
на IC1 остаются открытыми.
[Машинная проверка](knock-128k-audit.md#продолжение-восстановление-изученного-отката-сброс-и-сохраняемые-псевдонимы)

## Порог детонации при прерывании IC1

На 04887050 и 05293013AC проверены 96 обычных вызовов
`KnockThresholdCalc`. Ниже $2000 читается ячейка 0. От $2000 до $36FF
используются ячейки 0 и 1. С $3700 выбирается ячейка 4 из-за совпадающих
последних порогов. Полученное значение складывается с результатом
штатного Lookup2D с насыщением до $FF.

В 28 контрольных сценариях было 24 принятых IC1 третьей фазы. Штатный
обработчик менял один байт выученного шума и сохранял Scratch6/7.
При заданных оборотах $2300 порог был $33 до обновления и $46 после
него. Если IC1 выполнялся между двумя чтениями ячейки 0, вычисление
использовало прежнюю разность и новое начальное значение. Результат
составил $48. Фактический тайминг такого наложения остаётся открытым.
[Машинная проверка порога](../../research/audits/stock/stock_knock_threshold_audit.py)

## Вложенный IRQ4 в четвёртой фазе IC1

На 04887050 и 05293013AC прошли 96 сценариев вложенного IRQ4 и 16
контрольных прогонов. Принятый IRQ4 выполнялся в шести точках штатной
четвёртой фазы IC1. Проверены оба буфера для обычного сообщения CCD.
Обработчик восстановил регистры, банки, CCR, PC и SP, а используемые
байты внешнего стека сохранились. Результаты IC1 совпали с контролем.

Вне стека дополнительно записывались принятый байт, индекс и флаги начала
приёма. Минимальный SP $87BE даёт глубину 64 байта от $87FE в этих
сценариях. Записи не затронули $F85F2–$F85FF. Момент фактического приёма
IRQ и завершение полного кадра остаются открытыми.
[Машинная проверка IC1/IRQ4](../../research/audits/stock/stock_ic1_knock_audit.py)

## Выбор ячейки и расчёт коррекции в основном цикле

В 20 480 проверках `KnockRpmBand` выбирал индексы 0–9 и писал
только в Scratch6, байт индекса и стек. Scratch7 сохранялся.
Ещё 1 292 сценария прошли через CalcSpark и KnockLearn. При выполнении
условий обучения код читал выбранную ячейку. Условия включали сумму
слотов от 8, число событий от 6, охлаждающую жидкость от $9B и MAP
на пороге или выше. При заданном флаге отказа штатная ветка очищала
все десять ячеек.

В шести сценариях с принятым IC1 и четырёх контрольных прогонах
сохранились Scratch6/7, индекс и ячейки. Приём IC1 до суммирования
менял сумму с 8 до 16. Приём после суммирования обновлял слоты,
а вычисленная сумма оставалась равной 8. Остаются открытыми момент
приёма прерывания и наложение внутри обновления отдельного слота.
[Проверка основного цикла](../../research/audits/stock/stock_knock_foreground_audit.py)

## Имена, перенесённые по совпадающему коду (21.12.2026)

Проба сопоставила совпадающие подпрограммы разных образов и сравнила их операнды. Изменения по
ней (neon 3d8d8c2, 66102e9 и следующий коммит для семейства C):
- 05293013AC: 24 безымянные подпрограммы названы по совпадающим подпрограммам 04887050.
- 04887050: отправка байта по SCI $12F36 снова SciSendByte (вручную она называлась SciPutByte,
  а перенесённое имя SciSendByte стояло на $12FA2, теперь DiagOptionCode).
- 04887050 / 05293013AC: счётчики пропусков зажигания названы по коду (MisfireCylA0-A5 и B0-B5
  по цилиндрам, MisfireTotalA-D, MisfireRecentA-D, MisfireCylFailA/B, MisfireWindowsB/D,
  MisfireRpmDropCount); $00A4 / $00AC — O2HeaterFlags, а не MonStatusO2Sensor4.
- 05007038 / 05293148AA: имена детонации и EEPROM из этого обзора теперь и на семействе C
  (KnockChannel1/2Filtered, KnockSensorCheckCounter, KnockChannel1/2Raw, KnockNoiseLevel,
  EepromDataLow, EepromReadbackTableOffset); MisfireRecordD9 переходит на $0111 (запись пропусков,
  как в обзоре гонок), $00DB — MonRecordC7; названы FreezeFrame00/01/0A/0C, IdleDeadband и
  FuelCorrections7E0.
- Эталон 05293190AC и образы 256 КиБ: KnockSample6CE/6CF/6D0 и KnockSampleA89/A8A стали
  KnockChannel1/2Filtered, KnockSensorCheckCounter и KnockChannel1/2Raw, как на A/B/C.
- 05269854: src пересобран из текущих аннотаций (байт в байт); детонация $0163/$0320/$0321 и область
  счётчиков пропусков $0222-$023D получили имена 04887050 (та же раскладка, тот же код).
- Открыто, разобрать позже: семейство C $05AC (KnockCylRetardMax) против эталонного
  KnockSensorCheck / KnockSensorSignalMin 04887050; эталон против имён семейства C
  MonStatusO2Resp1/2 / MonStatusO2Sensor1/2, IoDriver6E / IoOcChan0, IdleMonTimer / PspSwitch667,
  SwitchMonFlags / MonFlags09D (мало или смешанные совпадения кода); 04887050 против 05269854: применено
  21.12.2026, 564 имени RAM перенесены с A на те же адреса 05269854 (тот же код, у каждого не
  меньше двух согласных инструкций, без конфликтов); проба теперь видит 738 байтов с одинаковыми
  именами и ни одного без имени. В тот же день так же перенесены 50 имён подпрограмм (EgrOutputControl и
  SciSendByte/DiagOptionCode, как на 04887050) и 236 записей таблиц и скаляров (те же адреса, тот же
  код чтения); ограниченный XDF 05269854 не менялся. Открыто: 05269854 называет восемь таблиц, которые
  на 04887050 без имён (например SparkLowSpeedCoolantDefault, IdleRateStepPositiveDrive), а
  ResetCoolantInit2 04887050 читает как BatteryTempAlternateCurve; в тот же день перенесено обратно: 04887050/04887051 получили девять
  имён 05269854, 05293013AC/05293014AC — по своим адресам (тот же код чтения), вместе с EgrSpark
  ($1823) и четырьмя именами подпрограмм (PurgeCellCheck, DiagStatusBits, FuelSysTooLean1/2Monitor).
  $4054 на A/B — BatteryTempAlternateCurve (было ResetCoolantInit2).
- Семейство C (05007038/05293148AA), тот же день: счётчики пропусков названы по его собственному
  коду (MisfireCylA0-A5 $02AA-$02AF, MisfireTotalA $02B1, MisfireTotalC $02B3, MisfireCylFailA $02B4,
  MisfireCylB0-B5 $02B5-$02BA, MisfireTotalB/WindowsB/WindowsD/TotalD $02BB-$02BE, MisfireCylFailB
  $02BF, только у C — MisfireCylFailAlt $0309 для ветки ClosedLoopMonFlags бит 6; «недавних» счётчиков
  у C нет); шесть таблиц названы как на 04887050 (SparkLowSpeedCoolantDefault/Drive $203A/$2044,
  IdleRateStep* $2090-$20B4). Не применено: у C остаются EmptyHook08872 и EmptyHook0AE60 (это пустые
  заглушки там, где 04887050 вызывает FlexFactorApply и MtvTiming); общие имена CalcSparkD* у B и C
  расходились; исправлено в проходе по зажиганию ниже.
- Образы 256 КиБ (решение владельца 21.12.2026, новые ручные файлы `annotations/hand/05269833AH/` и
  `annotations/hand/05032017AA/`, добавлены в `HAND` в `tools/port.py`): 05269833AH RAM $0A1B
  BusTempRaw3, $0A22 PciRxFlags, $0DA0 IdleSparkSteps, $100C IoIrqEnable и таблица $21FE
  AcEngageSparkHoldSensor; 05032017AA RAM $0A8F KnockSignal, $0D03 (теперь SparkTermBase, см. ниже), подпрограммы
  $0C4A4 DelayLoop и $12AE6 StartPulseCurrent, таблица $09E2 ColdSoakMapScale. Не применено: имя,
  которое эталон даёт одной таблице, а эти образы читают из нескольких (PartThrottleMapScale),
  константа в ObdRequestIdSet, совпадающая с адресом таблицы, и пары, где имена есть с обеих сторон
  (05269833AH $065C EgrMonFlags2 против эталонного Tcc65C, LdpFlags3 против LdpPurgeTestFlags).
- Слагаемые угла (решение владельца 21.12.2026): каждый байт, который CalcSpark складывает в угол
  опережения, назван по подпрограмме, которая его пишет, одинаково во всех образах: SparkTermBase
  (CalcBaseSpark; было FlexSparkValue), SparkTermFlex, SparkTermBaro, SparkTermEgr, SparkTermCoolant
  (CoolantSparkCalc), SparkTermCoolantCorr (SparkCoolantCorr), SparkTermAfterStart, SparkTermHook,
  SparkTermSurge, SparkTermDecel, SparkTermTipIn, SparkTermHighSpeed, на A ещё SparkTermTrim, на A/B/C
  SparkTermSpeed; ограниченная сумма — SparkAdvanceSum (было CalcSpark6D3). Старые адресные имена
  (CalcSparkD05-D10) на A/B/C/05269854 были перепутаны: там CalcSparkD0E хранил поправку замедления, а
  CalcSparkD0B — тип‑ин (на C CalcSparkD05 был базовым углом, а CalcSparkD0E — тип‑ином). Изменены
  эталон, порты, ручные файлы семейств, 05032017AA и 05269854; проверено по STAA после каждого вызова
  в CalcSpark; проверки Spark V2 в ReCore используют новые имена.
- Таблицы отсечки топлива при замедлении и зарядки (21.12.2026): шесть таблиц FuelCutControl на
  A/B/C (и 05269854) были без имён; названы по роли в коде (DecelCutMapThreshold, DecelCutDelay,
  DecelCutMinRpmCoolant/FieldDuty при сброшенном бите 0 ControlFlags943, ...Coolant2/FieldDuty2 при
  установленном) вместе с DecelTimer и DecelResumeTimer (A $05B2/$05CE, B $05C2/$05DE, C
  $044E/$044F); в описаниях эталона условие по биту 0 было перевёрнуто, исправлено. $4064 на A/B —
  ChargeVoltsBattTemp (целевое напряжение зарядки от температуры аккумулятора, не ниже $D8; было
  ResetCoolantInit).
- Подпрограммы с другой структурой (21.12.2026): оставшиеся без имён таблицы в подпрограммах, где
  чтения таблиц отличаются от эталона, названы по роли в коде. A/B (и 05269854): FlexEthanolCurve,
  FuelSenderCurve/FuelSenderCurve2, MisfireDevCurve, MisfireEnableTime/Rpm, SpeedCtlSpeedMin,
  TccHold/ApplyThrottleMax/Min (набор apply выбирается битом 5 ControlFlags943 — битом блокировки,
  который у эталона лежит в бите 7) и две таблицы без аналога в эталоне: IdleTargetRunTimeAdder и
  IacDriveBaroFactor. Семейство C: IdleTargetRunTimeAdder, MisfireEnableTime/Rpm, SpeedCtlSpeedMin2,
  ResetCoolantFuelInit, ResetCoolantInit2 (RAM $000D ResetCoolant2) и FuelSysLimitPurge. Скважность
  продувки: в эталоне PurgeDutyPart и PurgeDutyClosed были перепутаны (PurgeDutySelect читает
  «закрытую» таблицу при установленном бите 7 ThrottleState, дроссель открыт); в эталоне имена
  возвращены на место и так же даны на A/B/C/05269854.
  O2SparkTrimCalc на семействах A/B (22.12.2026): $1C16C (A, 05269854) / $142CE (B) — это
  O2SparkTrimTablePtrs, четыре слова-указателя на таблицы банка 0 O2SparkTrimPos, Neg, PosPN и NegPN
  ($1A50/$1A5E/$1A6C/$1A7A на A, $1A68–$1A92 на B; +2 при отрицательной поправке, +4 при бите 5
  DriveFlags). Поиск по таблице идёт, только пока поправка строго между O2SparkTrimWindowLow/High
  ($1A4F/$1A4E на A, $1A67/$1A66 на B), по разу на банк, в O2SparkTrim1/2 ($06B8/$06B9 на A,
  $06C6/$06C7 на B). `tools/caltables.py` теперь проходит через такие таблицы указателей, поэтому
  четыре таблицы появились в XDF и каталогах A/B (остальные семейства не изменились).
  Последние три безымянные подпрограммы семейства B (22.12.2026): $0DCB0 — GptRegisterCheck3
  (HardwareCheck, HwCheckCode $28-$2C; та же проверка, что GptRegisterCheck3 на A, только PACTL
  проверяется через LDAA/ANDA, а не BRSET); $1E638 — MilLampRefresh (LDAB ControlFlagsC39 и переход
  в MilLampOutput; вызывается из Reset и ObdMonitorRecords); $1F6A6 — ObdMonitorAllEntry (Scratch2 =
  $FF, затем тело ObdReadiness, как на A $1F63E). MilLampRefresh заменяет вводящее в заблуждение
  EmptyHook1BCFA на A ($1BCFA, также 05269854) и называет L19E9A на семействе C.
  Открытые биты семейств A/B (22.12.2026): O2TestFlags bit 2 — фаза подтверждения теста отсутствия
  активности прогретого датчика O2 (P0134/P0154/P0140/P0160): O2ActivityWarm ставит его, когда датчик
  $15 отсчётов простоял в средней полосе, включает IoCtl12 bit 14 и регистрирует ошибку, если датчик затем
  $2A отсчётов держится на калибруемом напряжении или выше; O2HighVoltMonitor только пропускает проверку,
  пока бит стоит (прежний текст ошибочно приписывал ему сброс бита), а на B MonTaskC не выключает
  IoCtl12 bit 14, пока бит стоит. EgrMonFlags bit 1 запоминает неудачный результат монитора EGR на ездовой
  цикл (ни одна команда его не сбрасывает) и после завершения монитора оставляет $0270 bit 7. ControlFlags943
  bit 5 на B — тот же бит блокировки гидротрансформатора, что на A (тот же код TccLockupControl,
  FanOutputControl и AcClutchSpark). O2ResetFlags bit 7/6 — сбросы коррекции, которые O2ResponseMonitorBank1 и
  O2ResponseMonitorBank2 запрашивают масками своих дескрипторов; биты 3-0 на A/B не используются. Из текстов
  ControlFlags943 bit 2 / ControlFlags944 bit 5 убрана повторённая фраза «QSPI driver bit».
  05269833AH (22.12.2026): $065B/$065C — ObdRec65B/Tcc65C, как в эталоне (TccMonitor проверяет и ставит
  $065C bit 7, а MonitorFlagsClear очищает оба байта тем же кодом; перенесённые имена
  EgrPosMonFlags2/EgrMonFlags2 были ошибочны). LdpFlags3 остаётся: в процедуре LDP эталона есть лишняя
  проверка LdpPurgeTestFlags bit 4, которой нет в 05269833AH, и проба по совпадающему коду сопоставила её
  с соседней проверкой LdpFlags3. Биты, о которых сообщал `tools/flag_xref.py --all` для этого образа,
  получили собственные тексты в annotations/hand/05269833AH/bits.json: EventSparkFlags bit 3/2 хранят
  состояния A/B искры по событиям (в эталоне bit 7/6); EgrFlags2 bit 6/5 — флаги «шаг сделан» упрощённого
  EgrPositionMonitor (P0404); SystemFlags945 bit 0 — опрос PCI, ожидающий конца передачи QSPI;
  O2CheckEnable проверяет ObdPriorFailO2 bit 4/5 вместо O2MonFlags bit 4/5; биты, которых здесь не касается
  ни одна команда (BusMsgFlags 1/2, EgrFlags2 2/4/7, EgrZeroFlags 2, EventSparkFlags 0/6/7, IoDriver6E 7,
  PciRxFlags 1-4, PurgeFlags2 5, PurgeFlowTestFlags2 6, SystemFlags945 2), помечены как неиспользуемые.
  Перекрёстная проверка больше не сообщает ни об одном из этих пунктов.
  Спорные имена решены (22.12.2026, по коду каждого образа):
  - $05AC семейства C — KnockSensorSignalMin, как на A/B: KnockSample сравнивает с ним отфильтрованный
    сигнал детонации каждого канала (ниже него или на/выше KnockSignalMax — ошибка датчика в
    HwErrorFlags); больше никто его не читает (прежнее замечание, что его читает KnockCylinderRetard,
    неверно). Блок выборок детонации C (KnockNoiseCalc) получил имена A/B от 26.11.2026: таблицы $1F6B
    KnockMapThresholdRpm, $1F79 KnockNoiseFilterWeightRpm, $417E KnockSensorSignalMinRpm (были сдвинуты
    на одну таблицу: KnockNoiseLearnWeight, KnockSensorCheckRpm, KnockRetardMaxRpm) и RAM $059E
    KnockNoiseFilterWeight (было KnockNoiseLevel), $059F/$05A0 KnockNoiseUpperBound/LowerBound.
  - MonStatusO2Resp1/2 на C ($00BA/$00BB), исправлено в тот же день: собственная таблица мониторов OBD
    семейства C ($1EE60, 13 строк) ставит их в строки 2/3 со строками неисправностей P0133/P0153, как
    MonStatusO2Resp1/2 эталона, а AcClutchControl и ObdMonitorBits проверяют их так же, как эталон.
    Первое решение оставило MonStatusO2Sensor1/2 из-за текстов битов, но эти тексты были перенесены из
    эталона по имени, а не прочитаны из C. По той же таблице: $00B8/$00B9 — MonStatusCatBank1/2 (строки
    0/1, P0420/P0432), а байт строки 7 (A/05269854 $00AF, B $00B7, C $00BC, на C было MonStatusO2Sensor4)
    — MonStatusO2Heaters: у семейств на 128 КиБ одна строка монитора подогрева, у образов на 256 КиБ —
    четыре (MonStatusO2Sensor1-4). $00B2 на 05269854 — MonStatusMisfire (строка 12), как на A.
  - IoDriver6E / IoOcChan0: на C $086E называлось IoOcChan0, а это IoDriver6E эталона (Reset пишет $2000,
    ChargeControl, Isr_PIT, HardwareCheck); $0824, который Reset очищает вместе с IoOcChan1-3, —
    IoOcChan0. Сверка той же последовательности сброса показала, что на A, B, C и 05269854 имя IoDriver6C
    стояло на $084E: $084E/$0850 — IoPurgePwmA/B (только PurgeDutyOutput, как в эталоне), а $086C —
    IoDriver6C (Reset, HardwareCheck, PurgeDutyOutput). $086E — IoDriver6E на всех четырёх.
  - $02D1 на C — IdleMonTimer (было PspSwitch667): IdleRpmMonitor и CalcEngineRpm используют его так же,
    как эталон использует IdleMonTimer, за ним идут IdleDropCount/IdleDropRpmRef, а PspSwitchMonitor на C
    нет.
  - $00B5/$00B6 на C — ObdPriorFailSwitch/ObdPriorFailO2 (были MonFlags09D/09E): защёлки второй поездки
    в паре с SwitchMonFlags и O2MonFlags, канонические имена из
    [diagnostic-symbol-canonicalization.md](diagnostic-symbol-canonicalization.md). SwitchMonFlags остаётся.
Все образы собираются байт в байт. Меняются только комментарии и имена операндов.

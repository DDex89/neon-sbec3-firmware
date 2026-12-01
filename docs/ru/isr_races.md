# Гонки уровней прерываний: кандидаты в стоковых образах

`tools/isr_races.py` ищет пары обращений, которые может разорвать обработчик прерывания более
высокого уровня, и обработчики, которые сами понижают свою маску прерываний. Это исследование стока;
ReCore учитывает результаты в своих патчах. Документ генерирует `tools/isr_races_report.py`;
примечания разбора — в `annotations/isr_races_review.json`.

## Метод

- Код и таблицы переходов — из `tools/analyse.py`. Косвенные переходы прослеживаются в таблицу
  инструкций перехода по базе перехода (`JMP base,X`), в таблицу `LDX #first ... CPX #limit` или в
  таблицу слов, адрес которой код загружает прямо перед переходом (для `JMP base,X` слова —
  смещения). Остальные косвенные переходы не разрешены.
- Уровни прерываний — из кода инициализации каждого образа: PICR, ICR (с источником IPA на
  смещённом векторе GPT), QILR/QIVR; автовекторы $11-$17 — IRQ1-7. Векторы, код которых доходит до
  кода сброса, перезапускают программу и не учитываются.
- IPL — обходом с учётом контекста от RESET (IPL 7) и от каждого обработчика (его уровень), со стеком
  вызовов и аккумулятором A как константой после LDAA #/CLRA: TSTA и BEQ/BNE при известном A идут
  только по выбранной ветке (IC1 вызывает MapTpsFilters с A=$55 и не доходит до её пути A=0, который
  меняет IPL). ORP поднимает биты маски, которые устанавливает, ANDP сбрасывает те, которые очищает.
- Память: смещения от Z (Z = $F8000); RAM ниже $0800 (128 КБ) или $1000 (256 КБ), выше — внешний
  блок ввода-вывода (помечен io). Обращения через X, Y или E не разрешаются.
- Классы: потерянное обновление (чтение и последующая обратная запись другой инструкцией),
  разорванное чтение и разорванная запись (байты 16-битного значения, которое обработчик пишет или
  читает целиком, затрагиваются раздельно), затёртое временное (значение записано и позже снова
  прочитано как временное, а обработчик тоже пишет это место). Одиночные инструкции на CPU16
  атомарны и не учитываются. Каждая строка — кандидат: может ли путь обработчика выполниться в этот
  момент, не решается.

Все образы задают PICR $0338 (PIT уровня 3), ICR $B340 (GPT уровня 3, PAI на смещённом векторе) и SCI уровня 3; основной цикл работает на IPL 0.

## Обработчики, которые понижают свою маску

| Обработчик | ANDP | Цепочка вызовов (снаружи внутрь) | Семейства | Разбор |
|---|---|---|---|---|
| PIT | IacSetTarget | Isr_PIT -> ChargeControl -> IacChargeStepCalc -> IacSetTarget | ABCD | Подтверждено чтением кода на 04887050, есть во всех семействах: Isr_PIT (ORP #$0060, уровень 3) вызывает ChargeControl, тот вызывает IacChargeStepCalc (IacChargeStep2 в образах 256 КБ); когда при недозаряде нужен дополнительный воздух, она вызывает IacSetTarget, которая обрамляет обновление ORP #$00E0 / ANDP #$FF1F. ANDP очищает маску, а не восстанавливает её, поэтому остаток этого вызова PIT до RTI выполняется на IPL 0: в него могут вложиться GPT, SCI и новый запрос PIT. На 04887050 этот хвост — 113 инструкций (ChargeControl и Isr_PIT), с обработчиками GPT общего у него только чтение Count3s. В образах 256 КБ в хвосте выполняется ещё FanPwmOutputCheck, см. Temp4F0@FanPwmOutputCheck. |
| PIT | IacSetTarget | Isr_PIT -> ChargeControl2 -> IacChargeStep2 -> IacSetTarget | EFG | Подтверждено чтением кода на 04887050, есть во всех семействах: Isr_PIT (ORP #$0060, уровень 3) вызывает ChargeControl, тот вызывает IacChargeStepCalc (IacChargeStep2 в образах 256 КБ); когда при недозаряде нужен дополнительный воздух, она вызывает IacSetTarget, которая обрамляет обновление ORP #$00E0 / ANDP #$FF1F. ANDP очищает маску, а не восстанавливает её, поэтому остаток этого вызова PIT до RTI выполняется на IPL 0: в него могут вложиться GPT, SCI и новый запрос PIT. На 04887050 этот хвост — 113 инструкций (ChargeControl и Isr_PIT), с обработчиками GPT общего у него только чтение Count3s. В образах 256 КБ в хвосте выполняется ещё FanPwmOutputCheck, см. Temp4F0@FanPwmOutputCheck. |

## Кандидатов по семействам

| Семейство | Образ | Кандидатов | из них io | Записей обработчиков через X, Y или E (не разрешены) |
|---|---|---|---|---|
| A | 04887050 | 131 | 4 | 178 |
| B | 05293013AC | 135 | 4 | 179 |
| C | 05293148AA | 129 | 10 | 243 |
| D | 05269833AH | 177 | 17 | 307 |
| E | 05269833AI | 208 | 19 | 327 |
| F | 05293190AC | 213 | 19 | 339 |
| G | 05032017AA | 225 | 19 | 330 |

## Кандидаты по семействам

Сгруппированы по классу, переменной (процедура и смещение для безымянной RAM) и процедуре первого обращения; в «Пример» — один образ и два адреса обращений.

| Класс | Переменная | Процедура | Семейства | Обработчики | Пример | Разбор |
|---|---|---|---|---|---|---|
| затёртое временное | Scratch0 | FuelCutControl | ABCDEFG | GPT IC1, PIT | 04887050 $064FA→$0652A | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch2 | FuelCutControl | AB | PIT | 04887050 $06510→$06520 | См. Scratch0. |
| затёртое временное | Scratch0 | KnockEnrichment | ABCDEFG | GPT IC1, PIT | 04887050 $06AE2→$06B22 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch0 | TipInFuelControl | ABCDEFG | GPT IC1, PIT | 04887050 $06CAE→$06CC8 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch0 | IacFuelControl | ABCDEFG | GPT IC1, PIT | 04887050 $06EA4→$06EB4 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch0 | FuelCorrections | ACDEFG | GPT IC1, PIT | 04887050 $071C2→$071D6 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch0 | IdleEnrichment | ABCDEFG | GPT IC1, PIT | 04887050 $0745C→$07492 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch0 | DecelLeanControl | ABCDEFG | GPT IC1, PIT | 04887050 $07FD0→$07FE0 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch2 | DecelLeanControl | AB | PIT | 04887050 $07FEC→$0800E | См. Scratch0. |
| затёртое временное | Scratch0 | CrankFuel | ABCDEFG | GPT IC1, PIT | 04887050 $08328→$083BE | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch2 | CrankFuel | AB | PIT | 04887050 $0835A→$083C2 | См. Scratch0. |
| затёртое временное | O2SwitchFlags | O2CellSelect3x3 | ABCDEFG | GPT IC1 | 04887050 $089C4→$089C8 | — |
| затёртое временное | Scratch0 | MaxStore | ABCDEFG | GPT IC1, PIT | 04887050 $0EDC2→$0EDCE | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch0 | PurgeVaporLearn | ABCDEFG | GPT IC1, PIT | 04887050 $0F300→$0F318 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch0 | PurgeRampControl | ABCDEFG | GPT IC1, PIT | 04887050 $0F4F4→$0F54E | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch0 | PurgeFuelCalc | ABCDEFG | GPT IC1, PIT | 04887050 $0F854→$0F864 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch2 | SpeedCtlControl | AB | PIT | 04887050 $1054A→$10562 | См. Scratch0. |
| затёртое временное | VehicleSpeedRaw | SpeedCtlControl | AB | GPT IC3 | 04887050 $105D6→$106BA | — |
| затёртое временное | SpeedCtlControl $030B | SpeedCtlControl | A | GPT IC3 | 04887050 $105D6→$106BA | — |
| затёртое временное | Scratch0 | SpeedCtlControl | AB | PIT | 04887050 $108B8→$108C8 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch0 | SpeedCtlServoCalc | ABC | PIT | 04887050 $10B06→$10B0E | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch0 | SpeedCtlRpmJumpCheck | ABCDEFG | GPT IC1, PIT | 04887050 $10B5A→$10B68 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch0 | GearStateUpdate | ABCDEFG | GPT IC1, PIT | 04887050 $11884→$1188E | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch2 | CalcEngineRpm | AB | PIT | 04887050 $11E16→$11E1A | См. Scratch0. |
| затёртое временное | EepromData | SriMileageStore | A | GPT IC1 | 04887050 $12202→$121FC | — |
| затёртое временное | Scratch0 | SwitchInputsRead | ABCDEFG | GPT IC1, PIT | 04887050 $122E0→$12302 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | DiagFlags | SciRequestReceive | ABCDEFG | GPT IC1, GPT PAI (adjusted, IPA $B), PIT | 04887050 $12A6A→$12AAE | — |
| затёртое временное | Scratch0 | OutputTest3 | A | PIT | 04887050 $12F1A→$12F20 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch0 | AcCutLogic | ABCDEFG | GPT IC1, PIT | 04887050 $157F4→$15804 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch0 | FanControl | ABCDEFG | GPT IC1, PIT | 04887050 $16108→$16182 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch2 | FanControl | AB | PIT | 04887050 $1613E→$1617C | См. Scratch0. |
| затёртое временное | Scratch2 | FanRelayControl | AB | PIT | 04887050 $1640C→$164CE | См. Scratch0. |
| затёртое временное | ControlFlags943 | FanRelayControl | AB | GPT PAI (adjusted, IPA $B), PIT | 04887050 $165C8→$165D8 | — |
| затёртое временное | ControlFlags944 | FanRelayControl | AB | GPT PAI (adjusted, IPA $B), PIT | 04887050 $165C8→$165D8 | — |
| затёртое временное | Scratch0 | FanAcStage | ABCDEFG | GPT IC1, PIT | 04887050 $16606→$16688 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch0 | TccLockupControl | A | PIT | 04887050 $16766→$167B0 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch0 | MisfireEnableMain | ABCDEFG | GPT IC1, PIT | 04887050 $19878→$19910 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch2 | MisfireEnableMain | AB | PIT | 04887050 $1987C→$19914 | См. Scratch0. |
| затёртое временное | Scratch2 | VacuumLeakMonitor | AB | PIT | 04887050 $1A5D4→$1A5E4 | См. Scratch0. |
| затёртое временное | Scratch0 | AfterStartSpark | ABCDEFG | GPT IC1, PIT | 04887050 $1C32C→$1C334 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch0 | AfterStartSparkLookup | ABCDEFG | GPT IC1, PIT | 04887050 $1C3F6→$1C406 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch2 | AcClutchSpark | AB | PIT | 04887050 $1C7D8→$1C7E8 | См. Scratch0. |
| затёртое временное | Scratch2 | SurgeControl | AB | PIT | 04887050 $1CD22→$1CD32 | См. Scratch0. |
| затёртое временное | DiagStatusFlags | ObdMonitorMain | A | GPT IC1, PIT | 04887050 $1F1E8→$1F1B0 | — |
| затёртое временное | Scratch2 | ObdMonitorAllEntry | A | PIT | 04887050 $1F640→$1F6AE | См. Scratch0. |
| затёртое временное | Scratch0 | ObdFaultProcess | ABCEFG | GPT IC1, PIT | 04887050 $1FA32→$1FA52 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch0 | ObdResetInit | ABCDEFG | GPT IC1, PIT | 04887050 $1FB58→$1FB86 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch2 | ObdResetInit | AB | PIT | 04887050 $1FB5C→$1FB98 | См. Scratch0. |
| потерянное обновление | FuelModeFlags2 | FuelCutControl | ABDEFG | GPT IC1 | 04887050 $06484→$066F4 | — |
| потерянное обновление | Scratch0 | KnockEnrichment | ABCDEFG | GPT IC1, PIT | 04887050 $06AD2→$06AE2 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| потерянное обновление | IdleFuelUpCount | IdleEnrichment | ABCDEFG | GPT IC1 | 04887050 $07400→$0740A | — |
| потерянное обновление | IdleFuelDownCount | IdleEnrichment | ABCDEFG | GPT IC1 | 04887050 $07432→$0743C | — |
| потерянное обновление | O2SwitchFlags | O2CellSelect3x3 | ABCDEFG | GPT IC1 | 04887050 $08984→$089C4 | — |
| потерянное обновление | IacTarget | IdleTargetControl | ABCDEFG | PIT | 04887050 $0B478→$0B480 | Разобрано на 04887050: IdleTargetControl уменьшает IacTarget (LDAA, DECA, STAA), а путь PIT пишет его через IacSetTarget (шаг по заряду): обновление PIT между ними теряется. |
| потерянное обновление | IdleMap32F | IdleMapLoop | ABCDEFG | PIT | 04887050 $0B6FC→$0B726 | Разобрано на 04887050: обработчик PIT считает IdleMap32F (INC с ограничением); IdleMapLoop читает его и позже обнуляет (LDAB ... CLR): инкременты PIT между чтением и обнулением теряются. |
| потерянное обновление | IacTarget | IdleMapLoop | ABCDEFG | PIT | 04887050 $0B8AC→$0B8CC | Разобрано на 04887050: IdleTargetControl уменьшает IacTarget (LDAA, DECA, STAA), а путь PIT пишет его через IacSetTarget (шаг по заряду): обновление PIT между ними теряется. |
| потерянное обновление | DiagCommand | IdleRpmTarget | ABC | GPT IC1, GPT PAI (adjusted, IPA $B) | 04887050 $0C21A→$0C228 | — |
| потерянное обновление | ControlFlagsC39 | Reset | ABCDEFG | PIT | 04887050 $0D03C→$0D044 | — |
| потерянное обновление | MainLoop $039B | MainLoop | A | PIT | 04887050 $0D316→$0D31E | — |
| потерянное обновление | HardwareCheck $086C (io) | HardwareCheck | ABC | IRQ2 | 04887050 $0DA62→$0DA74 | — |
| потерянное обновление | HardwareCheck $086D (io) | HardwareCheck | ABC | IRQ2 | 04887050 $0DA62→$0DA74 | — |
| потерянное обновление | MainLoopCounters $06C7 | MainLoopCounters | A | PIT | 04887050 $0E672→$0E67C | — |
| потерянное обновление | MainLoopCounters $06C8 | MainLoopCounters | A | PIT | 04887050 $0E672→$0E67C | — |
| потерянное обновление | Count3s | MainLoopCounters | AB | GPT IC1, GPT PAI (adjusted, IPA $B) | 04887050 $0E6A4→$0E6AC | Потерянное обновление разобрано на 04887050: основной цикл увеличивает Count3s (LDAA, INCA, STAA $010B), а обработчик PAI обнуляет его CLRW $010B ($05130); обнуление между чтением и записью теряется. Разорванные чтения $010B/$010C — это две байтовые переменные (Count3s, MainLoopCounter), которые обнуляются вместе, а не одно 16-битное значение. |
| потерянное обновление | VehicleSpeedRaw | SpeedCtlControl | AB | GPT IC3 | 04887050 $105D2→$105D6 | — |
| потерянное обновление | SpeedCtlControl $030B | SpeedCtlControl | A | GPT IC3 | 04887050 $105D2→$105D6 | — |
| потерянное обновление | FlexEthanol | FlexSensorCheck | A | GPT IC1 | 04887050 $112B0→$112D6 | — |
| потерянное обновление | Scratch2 | CalcEngineRpm | AB | PIT | 04887050 $11E1A→$11E2C | См. Scratch0. |
| потерянное обновление | SciErrors | SciRequestReceive | ABCDEFG | PIT | 04887050 $12A30→$12A3A | — |
| потерянное обновление | DiagFlags | SciRequestReceive | ABCDEFG | GPT IC1, GPT PAI (adjusted, IPA $B), PIT | 04887050 $12AAE→$12AC2 | — |
| потерянное обновление | DiagCommand | SciRequestReceive | ABC | GPT IC1, GPT PAI (adjusted, IPA $B) | 04887050 $12BA8→$12BBC | — |
| потерянное обновление | DiagCommand | ActuatorTestMain | ABC | GPT IC1, GPT PAI (adjusted, IPA $B) | 04887050 $134C2→$134CA | — |
| потерянное обновление | ControlFlags943 | ActuatorTestMain | ABC | GPT IC1, GPT PAI (adjusted, IPA $B), PIT | 04887050 $13532→$1354A | — |
| потерянное обновление | ControlFlags944 | ActuatorTestMain | AB | GPT PAI (adjusted, IPA $B), PIT | 04887050 $13532→$1354A | — |
| потерянное обновление | OutputDriverFaults | OutputTestDispatch | A | GPT IC1 | 04887050 $13858→$1385C | — |
| потерянное обновление | DiagCommand | DiagRamSession1 | ABC | GPT IC1, GPT PAI (adjusted, IPA $B) | 04887050 $13950→$13958 | — |
| потерянное обновление | DiagCommand | DiagRamSession2 | ABC | GPT IC1, GPT PAI (adjusted, IPA $B) | 04887050 $139D6→$13A3E | — |
| потерянное обновление | MonStatusEgrFlow | EgrFlowReport | A | PIT | 04887050 $15AA4→$15AB0 | — |
| потерянное обновление | ControlFlags943 | FanRelayControl | AB | GPT PAI (adjusted, IPA $B), PIT | 04887050 $165C4→$165C8 | — |
| потерянное обновление | ControlFlags944 | FanRelayControl | AB | GPT PAI (adjusted, IPA $B), PIT | 04887050 $165C4→$165C8 | — |
| потерянное обновление | O2HeaterMonitor $00AF | O2HeaterMonitor | A | PIT | 04887050 $17766→$1777C | — |
| потерянное обновление | MisfireNoisePeak | MisfireEnableMain | ABCDEFG | GPT IC1 | 04887050 $1994A→$1995C | — |
| потерянное обновление | MisfireEnableMain $0215 | MisfireEnableMain | A | GPT IC1 | 04887050 $1994A→$1995C | — |
| потерянное обновление | Scratch2 | VacuumLeakMonitor | AB | PIT | 04887050 $1A5E4→$1A5EE | См. Scratch0. |
| потерянное обновление | TransMilRequest $026A | TransMilRequest | A | PIT | 04887050 $1B57C→$1B5D0 | — |
| потерянное обновление | CamCrankSyncCount | CamCrankSyncMonitor | ABCDEFG | GPT IC1 | 04887050 $1B78A→$1B796 | Разобрано на 04887050: основной цикл увеличивает его с ограничением (LDAA, CMPA #$32, INCA, STAA $10), а обработчик IC1 обнуляет (CLR $10 на $048E6): обнуление между ними теряется. |
| потерянное обновление | FaultPending1 | FaultPendingAge | ABCDEFG | GPT IC1 | 04887050 $1BA1A→$1BA28 | — |
| потерянное обновление | FaultPending2 | FaultPendingAge | ABCDEFG | GPT IC1 | 04887050 $1BA1A→$1BA36 | — |
| потерянное обновление | MilLampUpdate $009B | MilLampUpdate | A | GPT IC1 | 04887050 $1BAA6→$1BAAC | — |
| потерянное обновление | ControlFlagsC39 | MilRequestControl | AC | PIT | 04887050 $1BC52→$1BCF4 | — |
| потерянное обновление | AfterStartSparkPass | AfterStartSpark | ABCDEFG | GPT IC1 | 04887050 $1C30E→$1C318 | Разобрано на 04887050: IC1 увеличивает AfterStartSparkPass на каждом событии ($0EA72 INC); AfterStartSpark читает его и обнуляет, когда достигнуто калиброванное число (LDAA, CMPA, CLR): инкременты между чтением и обнулением теряются, и шаги угла после пуска приходят на несколько событий позже. |
| потерянное обновление | TipInSteps | TipInSparkControl | ABCDEFG | GPT IC1 | 04887050 $1C568→$1C5F4 | — |
| потерянное обновление | EventSpark | EventSparkControl | ABDEFG | GPT IC1 | 04887050 $1C9E6→$1C9FA | Разобрано на 04887050: путь IC1 при начале события ставит EventSpark в начальное значение из калибровки ($07BD8 STAA); EventSparkControl и SurgeSparkControl в основном цикле изменяют его по шагам (LDAA, ADDA/SUBA с ограничениями, STAA). Начало события в IC1 между чтением и записью перезаписывается шагнутым старым значением, и коррекция угла для этого события теряется. Редко (одно окно за проход основного цикла), но на пути зажигания. |
| потерянное обновление | EventSpark | SurgeSparkControl | A | GPT IC1 | 04887050 $1CB7A→$1CB8A | Разобрано на 04887050: путь IC1 при начале события ставит EventSpark в начальное значение из калибровки ($07BD8 STAA); EventSparkControl и SurgeSparkControl в основном цикле изменяют его по шагам (LDAA, ADDA/SUBA с ограничениями, STAA). Начало события в IC1 между чтением и записью перезаписывается шагнутым старым значением, и коррекция угла для этого события теряется. Редко (одно окно за проход основного цикла), но на пути зажигания. |
| потерянное обновление | Scratch2 | SurgeControl | AB | PIT | 04887050 $1CD32→$1CD3A | См. Scratch0. |
| потерянное обновление | KnockEventCount | KnockLearn | ABCDEFG | GPT IC1 | 04887050 $1D1FA→$1D20E | Разобрано на 04887050: IC1 обнуляет KnockEventCount ($1D57E CLR); KnockLearn и KnockEventDecayStep читают его и записывают обнулённое или уменьшенное значение (LDAB/LDAA ... CLR/STAA): обнуление в IC1 между ними заменяется уменьшенным старым значением. |
| потерянное обновление | KnockEventCount | KnockEventDecayStep | ABCDEFG | GPT IC1 | 04887050 $1D264→$1D270 | Разобрано на 04887050: IC1 обнуляет KnockEventCount ($1D57E CLR); KnockLearn и KnockEventDecayStep читают его и записывают обнулённое или уменьшенное значение (LDAB/LDAA ... CLR/STAA): обнуление в IC1 между ними заменяется уменьшенным старым значением. |
| потерянное обновление | DiagStatusFlags | ObdMonitorMain | ABCDEFG | GPT IC1, PIT | 04887050 $1F1D0→$1F1E8 | — |
| потерянное обновление | MisfireRecordD9 | MisfireFaultRecord | ABDEFG | PIT | 04887050 $1F3C2→$1F3F0 | — |
| потерянное обновление | Scratch0 | ObdResetInit | ABCDEFG | GPT IC1, PIT | 04887050 $1FB86→$1FB8C | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| разорванное чтение | Count3s | IacFuelControl | ABCDEFG | GPT IC1, GPT PAI (adjusted, IPA $B) | 04887050 $06E8A→$06E90 | Потерянное обновление разобрано на 04887050: основной цикл увеличивает Count3s (LDAA, INCA, STAA $010B), а обработчик PAI обнуляет его CLRW $010B ($05130); обнуление между чтением и записью теряется. Разорванные чтения $010B/$010C — это две байтовые переменные (Count3s, MainLoopCounter), которые обнуляются вместе, а не одно 16-битное значение. |
| разорванное чтение | Count3s | MainLoopCounters | AB | GPT IC1, GPT PAI (adjusted, IPA $B) | 04887050 $0E696→$0E6A4 | Потерянное обновление разобрано на 04887050: основной цикл увеличивает Count3s (LDAA, INCA, STAA $010B), а обработчик PAI обнуляет его CLRW $010B ($05130); обнуление между чтением и записью теряется. Разорванные чтения $010B/$010C — это две байтовые переменные (Count3s, MainLoopCounter), которые обнуляются вместе, а не одно 16-битное значение. |
| разорванное чтение | Count3s | RunModeSwitch | ABCDEFG | GPT IC1, GPT PAI (adjusted, IPA $B) | 04887050 $152C0→$15342 | Потерянное обновление разобрано на 04887050: основной цикл увеличивает Count3s (LDAA, INCA, STAA $010B), а обработчик PAI обнуляет его CLRW $010B ($05130); обнуление между чтением и записью теряется. Разорванные чтения $010B/$010C — это две байтовые переменные (Count3s, MainLoopCounter), которые обнуляются вместе, а не одно 16-битное значение. |
| разорванное чтение | IoInputs0 (io) | JumpTable_19D1C | A | PIT | 04887050 $1A2DC→$1A2F8 | — |
| разорванная запись | SparkOcTime2 | SparkOcTimeRamp | ABC | GPT OC2 | 04887050 $1C976→$1C980 | Разобрано на 04887050: SparkOcTimeRamp уменьшает байты $64 и $65 раздельными SUBA/STAA, а обработчик OC2 читает их как одно 16-битное значение (LDD $64 на $05D7E, SUBD $64 на $05D92) для планирования сравнения: прерывание OC2 между записями увидит новый старший байт со старым младшим. |
| затёртое временное | Scratch0 | Sub_06F14 | B | PIT | 05293013AC $071DA→$071EE | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | SpeedCtlControl $0322 | SpeedCtlControl | B | GPT IC3 | 05293013AC $105A2→$10686 | — |
| затёртое временное | Scratch0 | SpeedCtlSwitchCheck | BCDEFG | GPT IC1, PIT | 05293013AC $10D28→$10D30 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | EepromData | Sub_120DC | B | GPT IC1 | 05293013AC $12126→$12120 | — |
| затёртое временное | Scratch0 | Sub_13A5C | B | PIT | 05293013AC $13A66→$13AB0 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch0 | BusDataRequest | BCDEFG | GPT IC1, PIT | 05293013AC $160EE→$160F4 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch0 | MonDataStore | BCDEFG | GPT IC1, PIT | 05293013AC $1889C→$188A0 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch2 | Sub_1F6A6 | B | PIT | 05293013AC $1F6A8→$1F716 | См. Scratch0. |
| потерянное обновление | MainLoop $03B5 | MainLoop | B | PIT | 05293013AC $0D45A→$0D462 | — |
| потерянное обновление | MainLoopCounters $06D5 | MainLoopCounters | B | PIT | 05293013AC $0E772→$0E77C | — |
| потерянное обновление | MainLoopCounters $06D6 | MainLoopCounters | B | PIT | 05293013AC $0E772→$0E77C | — |
| потерянное обновление | SpeedCtlControl $0322 | SpeedCtlControl | B | GPT IC3 | 05293013AC $1059E→$105A2 | — |
| потерянное обновление | Scratch0 | SpeedCtlSwitchCheck | BCDEFG | GPT IC1, PIT | 05293013AC $10D30→$10D34 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| потерянное обновление | FlexEthanol | Sub_11112 | B | GPT IC1 | 05293013AC $111B0→$111D6 | — |
| потерянное обновление | MonStatusEgrFlow | Sub_12D0A | B | PIT | 05293013AC $12D7E→$12D8A | — |
| потерянное обновление | EventSpark | Sub_14BC6 | B | GPT IC1 | 05293013AC $14CDC→$14CEC | Разобрано на 04887050: путь IC1 при начале события ставит EventSpark в начальное значение из калибровки ($07BD8 STAA); EventSparkControl и SurgeSparkControl в основном цикле изменяют его по шагам (LDAA, ADDA/SUBA с ограничениями, STAA). Начало события в IC1 между чтением и записью перезаписывается шагнутым старым значением, и коррекция угла для этого события теряется. Редко (одно окно за проход основного цикла), но на пути зажигания. |
| потерянное обновление | OutputDriverFaults | OutputTestOcFire | BCDEFG | GPT IC1 | 05293013AC $16A78→$16A7C | — |
| потерянное обновление | O2HeaterMonitor $00B7 | O2HeaterMonitor | B | PIT | 05293013AC $1A43A→$1A450 | — |
| потерянное обновление | MisfireEnableMain $022D | MisfireEnableMain | B | GPT IC1 | 05293013AC $1CA38→$1CA4A | — |
| потерянное обновление | TransMilRequest $0284 | TransMilRequest | B | PIT | 05293013AC $1DE4A→$1DE9E | — |
| потерянное обновление | MilLampUpdate $00A2 | MilLampUpdate | B | GPT IC1 | 05293013AC $1E3C2→$1E3C8 | — |
| потерянное обновление | ControlFlagsC39 | Sub_1E570 | B | PIT | 05293013AC $1E570→$1E646 | — |
| потерянное обновление | ControlFlagsC39 | Sub_1E638 | B | PIT | 05293013AC $1E638→$1E646 | — |
| разорванное чтение | IoInputs0 (io) | Sub_1EE9A | B | PIT | 05293013AC $1EEC4→$1EEE0 | — |
| затёртое временное | Scratch0 | WarmupFuel | CDEFG | GPT IC1, PIT | 05293148AA $08B28→$08B3A | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch0 | AdaptiveFuelBank1 | CDEFG | GPT IC1, PIT | 05293148AA $08BD8→$08BE6 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch0 | AdaptiveFuelBank2 | CDEFG | GPT IC1, PIT | 05293148AA $08C3A→$08C48 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch0 | FanPwmMain | C | PIT | 05293148AA $1112E→$1118A | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | CcdReceive $0112 | CcdReceive | C | PIT | 05293148AA $11A70→$11A7E | — |
| затёртое временное | CcdReceive $0113 | CcdReceive | C | PIT | 05293148AA $11A70→$11A7E | — |
| затёртое временное | IoCtl12 (io) | ProcessCoolantTemp | C | GPT IC1 | 05293148AA $1320A→$132A6 | — |
| затёртое временное | Scratch0 | FuelLevelProcess | CDEFG | GPT IC1, PIT | 05293148AA $13424→$13432 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch0 | MapSensorMonitor | C | PIT | 05293148AA $14C26→$14CFE | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch0 | DiagCommandMain | CDEF | GPT IC1, PIT | 05293148AA $1BDA2→$1BDAE | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | SciCounter | SciDiagCommand | C | PIT | 05293148AA $1CEA8→$1CE98 | — |
| потерянное обновление | MainLoop $0604 | MainLoop | C | PIT | 05293148AA $075EC→$075F4 | — |
| потерянное обновление | Scratch0 | AdaptiveFuelBank1 | C | PIT | 05293148AA $08BE6→$08BEA | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| потерянное обновление | Scratch0 | AdaptiveFuelBank2 | C | PIT | 05293148AA $08C48→$08C4C | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| потерянное обновление | Scratch0 | PurgeRampControl | CDEFG | GPT IC1, PIT | 05293148AA $0D7AA→$0D7F6 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| потерянное обновление | FanFlags | FanAcStage | CDEFG | PIT | 05293148AA $10E8E→$10EE6 | — |
| потерянное обновление | IoCtl12 (io) | ProcessCoolantTemp | CDEFG | GPT IC1 | 05293148AA $13202→$1320A | — |
| потерянное обновление | IoCtl13 (io) | ProcessCoolantTemp | CDEFG | GPT IC1 | 05293148AA $13202→$1320A | — |
| потерянное обновление | VehicleSpeedRaw | CalcVehicleSpeed | CDEFG | GPT IC3 | 05293148AA $13E1A→$13E26 | — |
| потерянное обновление | CalcVehicleSpeed $0567 | CalcVehicleSpeed | C | GPT IC3 | 05293148AA $13E1A→$13E26 | — |
| потерянное обновление | VssFlags | VssStore | CDEFG | GPT IC3 | 05293148AA $13EB2→$13EBA | — |
| потерянное обновление | Scratch0 | SwitchInputsRead | CDEFG | GPT IC1, PIT | 05293148AA $141B2→$141E6 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| потерянное обновление | IoIrqStatus (io) | OutputDriverCheck | CDEFG | GPT IC1, IRQ2, PIT | 05293148AA $14930→$1493C | — |
| потерянное обновление | IoIrqStatusL (io) | OutputDriverCheck | CEFG | GPT IC1, IRQ2, PIT | 05293148AA $14930→$1493C | — |
| потерянное обновление | MonFlags09D | O2HighVoltMonitor | C | PIT | 05293148AA $1503A→$15066 | — |
| потерянное обновление | SwitchMonFlags | O2HighVoltMonitor | C | PIT | 05293148AA $1506C→$15070 | — |
| потерянное обновление | MonFlags09E | O2LowVoltMonitor | C | PIT | 05293148AA $15354→$15384 | — |
| потерянное обновление | O2MonFlags | O2LowVoltMonitor | C | PIT | 05293148AA $15376→$1537A | — |
| потерянное обновление | TransMilRequest $030F | TransMilRequest | C | PIT | 05293148AA $15B8C→$15BE8 | — |
| потерянное обновление | MonStatusO2Sensor4 | O2HeaterMonitor | C | PIT | 05293148AA $17F4C→$17F62 | — |
| потерянное обновление | MisfireEventCount | MisfireEventCountReset | CDEFG | GPT IC1 | 05293148AA $19522→$1952A | — |
| потерянное обновление | MisfireEventCountReset $00EA | MisfireEventCountReset | C | GPT IC1 | 05293148AA $19522→$1952A | — |
| потерянное обновление | MisfireEnableMain $029D | MisfireEnableMain | C | GPT IC1 | 05293148AA $195EC→$195FC | — |
| потерянное обновление | FaultListInfo1 | MilLampUpdate | CDEFG | GPT IC1 | 05293148AA $19BCA→$19BD2 | — |
| потерянное обновление | ControlFlags943 | OutputTestRelay | CDEFG | GPT IC1, GPT PAI (adjusted, IPA $B), QSPI | 05293148AA $1B6B4→$1B702 | — |
| потерянное обновление | ControlFlags943 | OutputTestDispatch | CDEFG | GPT IC1, GPT PAI (adjusted, IPA $B), QSPI | 05293148AA $1B808→$1B82E | — |
| потерянное обновление | SciCounter | SciDiagCommand | C | PIT | 05293148AA $1CE98→$1CEA8 | — |
| потерянное обновление | MisfireFaultRecord $0111 | MisfireFaultRecord | C | PIT | 05293148AA $1F2F8→$1F326 | — |
| потерянное обновление | ReadinessIncomplete | ObdReadiness | C | PIT | 05293148AA $1FCE4→$1FCE6 | — |
| разорванное чтение | Count3s | O2HighVoltMonitor | C | GPT IC1, GPT PAI (adjusted, IPA $B) | 05293148AA $15090→$150A6 | Потерянное обновление разобрано на 04887050: основной цикл увеличивает Count3s (LDAA, INCA, STAA $010B), а обработчик PAI обнуляет его CLRW $010B ($05130); обнуление между чтением и записью теряется. Разорванные чтения $010B/$010C — это две байтовые переменные (Count3s, MainLoopCounter), которые обнуляются вместе, а не одно 16-битное значение. |
| разорванное чтение | IoInputs0 (io) | JumpTable_16836 | C | PIT | 05293148AA $16F52→$16F6A | — |
| разорванная запись | Count3s | BusDataRequest | CDEFG | GPT IC1 | 05293148AA $1AE5C→$1AE60 | Потерянное обновление разобрано на 04887050: основной цикл увеличивает Count3s (LDAA, INCA, STAA $010B), а обработчик PAI обнуляет его CLRW $010B ($05130); обнуление между чтением и записью теряется. Разорванные чтения $010B/$010C — это две байтовые переменные (Count3s, MainLoopCounter), которые обнуляются вместе, а не одно 16-битное значение. |
| затёртое временное | Temp4F0 | Isr_GPT_OC4 | D | GPT IC1, GPT IC3, PIT | 05269833AH $08778→$087EE | — |
| затёртое временное | MisfireThreshold4F1 | Isr_GPT_OC4 | D | GPT IC1, GPT IC3, PIT | 05269833AH $08778→$087EE | — |
| затёртое временное | Temp4F0 | FanPwmOutputCheck | DEFG | GPT IC1, GPT IC3, GPT OC2, GPT OC3, GPT OC4 | 05269833AH $08C86→$08C94 | Подтверждено чтением кода на 05293190AC (семейства 256 КБ): FanPwmOutputCheck в хвосте PIT, который может выполняться на IPL 0 (IacSetTarget), копирует слова ШИМ вентилятора и драйвера в Temp4F0..Temp4F6, проверяет их и в конце записывает Temp4F0 обратно в слово драйвера выходов IoDriver68. GPT IC3 и OC2-OC4 используют Temp4F0 как свой рабочий байт; если один из них вложится между копированием и обратной записью, его значение попадёт в IoDriver68. |
| затёртое временное | MisfireThreshold4F1 | FanPwmOutputCheck | DEFG | GPT IC1, GPT IC3, GPT OC2, GPT OC3, GPT OC4 | 05269833AH $08C86→$08C94 | — |
| затёртое временное | IoCfg1E (io) | HardwareCheck | DEFG | PIT | 05269833AH $0E75C→$0E760 | — |
| затёртое временное | IoCfg1FL (io) | HardwareCheck | DEFG | PIT | 05269833AH $0E75C→$0E760 | — |
| затёртое временное | Scratch0 | FlexFuelFactorLimit | DEFG | GPT IC1, PIT | 05269833AH $10A24→$10A4C | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | FlexEthanolStart | FlexLearnMain | DEFG | GPT IC1 | 05269833AH $170F8→$171FE | — |
| затёртое временное | FlexLearnBase | FlexLearnMain | DEFG | GPT IC1 | 05269833AH $17114→$17154 | — |
| затёртое временное | FlexEthanolStart | FlexLearnInitRun | DEFG | GPT IC1 | 05269833AH $17FA0→$1805E | — |
| затёртое временное | FlexLearnState | FlexColdPurge | DEFG | GPT IC1 | 05269833AH $1892C→$189F2 | — |
| затёртое временное | SparkPeriod | IdleSparkControl | DEFG | GPT IC1 | 05269833AH $1E672→$1E708 | — |
| затёртое временное | IdleSparkControl $0D95 | IdleSparkControl | DEF | GPT IC1 | 05269833AH $1E672→$1E708 | — |
| затёртое временное | O2DownFlags | O2DownCircuitCheck | DEFG | PIT | 05269833AH $22438→$224AC | — |
| затёртое временное | MonFlags101 | O2DownCircuitCheck | DEFG | PIT | 05269833AH $22442→$224B6 | — |
| затёртое временное | O2MonFlags | O2DownCircuitCheck | DEFG | PIT | 05269833AH $2245C→$2248C | — |
| затёртое временное | MonFlags101 | O2DownResult | DEFG | PIT | 05269833AH $22616→$22642 | — |
| затёртое временное | O2MonFlags | O2DownResult | DEFG | PIT | 05269833AH $22622→$22656 | — |
| затёртое временное | Scratch0 | BatteryTempModel | DEFG | GPT IC1, PIT | 05269833AH $2C49A→$2C4A8 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | FlexEthanol | FlexSensorCheck | DEFG | GPT IC1 | 05269833AH $2CA72→$2CA76 | — |
| затёртое временное | ObdRequestIndex | ObdPciRequest | DEFG | PIT | 05269833AH $321B0→$321BA | — |
| затёртое временное | Scratch0 | FanPwmCoolantPid | DEFG | GPT IC1, PIT | 05269833AH $3A72A→$3A788 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch0 | FanPwmControl | DEFG | GPT IC1, PIT | 05269833AH $3A8B4→$3A900 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch0 | FanPwmBusPid | DEFG | GPT IC1, PIT | 05269833AH $3AA64→$3AAB2 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch0 | SpeedCtlServoTime | DEFG | GPT IC1, PIT | 05269833AH $3C66E→$3C682 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| потерянное обновление | Sub_0ADCA $100C (io) | Sub_0ADCA | D | IRQ2, PIT, QSPI | 05269833AH $0AEF4→$0AF0C | — |
| потерянное обновление | Sub_0ADCA $100D (io) | Sub_0ADCA | D | IRQ2, PIT, QSPI | 05269833AH $0AEF4→$0AF0C | — |
| потерянное обновление | LoopTickCounter | MainLoop | DEF | PIT | 05269833AH $0DF2A→$0DF36 | — |
| потерянное обновление | IoCfg1E (io) | HardwareCheck | DEFG | PIT | 05269833AH $0E716→$0E75C | — |
| потерянное обновление | IoCfg1FL (io) | HardwareCheck | DEFG | PIT | 05269833AH $0E716→$0E75C | — |
| потерянное обновление | FlexEthanolStart | FlexLearnMain | DEFG | GPT IC1 | 05269833AH $17032→$1703E | — |
| потерянное обновление | FlexLearnBase | FlexLearnMain | DEFG | GPT IC1 | 05269833AH $173A0→$173EE | — |
| потерянное обновление | FlexSensorRef | FlexLearnFuelCount2 | DEFG | GPT IC1 | 05269833AH $17924→$1792C | — |
| потерянное обновление | FlexLearnFuelCount2 $01A3 | FlexLearnFuelCount2 | DEFG | GPT IC1 | 05269833AH $17924→$1792C | — |
| потерянное обновление | OutputDriverCheck $100F (io) | OutputDriverCheck | D | GPT IC1, IRQ2 | 05269833AH $21C4C→$21C58 | — |
| потерянное обновление | O2MonFlags | O2ActivityWarm | DEFG | PIT | 05269833AH $22162→$22166 | — |
| потерянное обновление | O2DownFlags | O2DownCircuitCheck | DEFG | PIT | 05269833AH $22434→$22438 | — |
| потерянное обновление | MonFlags101 | O2DownCircuitCheck | DEFG | PIT | 05269833AH $2243E→$22442 | — |
| потерянное обновление | O2MonFlags | O2DownCircuitCheck | DEFG | PIT | 05269833AH $22456→$2245C | — |
| потерянное обновление | MonFlags101 | O2DownResult | DEFG | PIT | 05269833AH $22612→$22616 | — |
| потерянное обновление | O2MonFlags | O2DownResult | DEFG | PIT | 05269833AH $2261E→$22622 | — |
| потерянное обновление | MisfireEventCountReset $00DF | MisfireEventCountReset | DEF | GPT IC1 | 05269833AH $2B43E→$2B446 | — |
| потерянное обновление | MisfireEnableMain $05D9 | MisfireEnableMain | DEFG | GPT IC1 | 05269833AH $2B568→$2B578 | — |
| потерянное обновление | IoCtl12 (io) | ProcessAirTemp | DEFG | GPT IC1 | 05269833AH $2C314→$2C31C | — |
| потерянное обновление | IoCtl13 (io) | ProcessAirTemp | DEFG | GPT IC1 | 05269833AH $2C314→$2C31C | — |
| потерянное обновление | RefuelSensorTimer | FlexSensorCheck | DEFG | GPT IC1 | 05269833AH $2C8CA→$2C8DC | — |
| потерянное обновление | FlexSensorCheck $01A5 | FlexSensorCheck | DEFG | GPT IC1 | 05269833AH $2C8CA→$2C8DC | — |
| потерянное обновление | FlexLearnFuelSum | FlexSensorCheck | DEFG | GPT IC1 | 05269833AH $2C930→$2C992 | — |
| потерянное обновление | FlexSensorCheck $01A1 | FlexSensorCheck | DEFG | GPT IC1 | 05269833AH $2C930→$2C992 | — |
| потерянное обновление | CalcVehicleSpeed $0A99 | CalcVehicleSpeed | DEF | GPT IC3 | 05269833AH $2D534→$2D540 | — |
| потерянное обновление | HighRpmTimer | HighRpmTimerUpdate | DEFG | GPT IC3, PIT | 05269833AH $2DA4E→$2DA5A | Разобрано на 04887050: HighRpmTimerUpdate дважды читает 16-битный таймер (LDD, LSRD, LSRD, ADDD) и записывает его (STD $0350), а IC3 и обработчик PIT тоже пишут его: запись обработчика между ними теряется. |
| потерянное обновление | HighRpmTimerUpdate $0ACF | HighRpmTimerUpdate | DEF | GPT IC3, PIT | 05269833AH $2DA4E→$2DA5A | — |
| потерянное обновление | HighRpmTimer2 | HighRpmTimerUpdate | DEFG | GPT IC3 | 05269833AH $2DA74→$2DA80 | — |
| потерянное обновление | HighRpmTimerUpdate $0AA8 | HighRpmTimerUpdate | DEF | GPT IC3 | 05269833AH $2DA74→$2DA80 | — |
| потерянное обновление | SciObdByte | ObdPciRequest | DEFG | PIT, SCI | 05269833AH $321A4→$321B6 | — |
| потерянное обновление | SciObdCount | ObdPciRequest | DEFG | PIT | 05269833AH $321D6→$321E6 | — |
| потерянное обновление | SciTimerA25 | ObdPciRequest | DEFG | PIT | 05269833AH $321D6→$321E6 | — |
| потерянное обновление | MilFaultCount | JumpTable_322DC | D | GPT IC1 | 05269833AH $323A2→$323AA | — |
| потерянное обновление | ObdRequestId | JumpTable_32576 | D | SCI | 05269833AH $327F4→$32B42 | — |
| разорванное чтение | IoInputs0 (io) | JumpTable_257EA | D | PIT | 05269833AH $25F2E→$25F48 | — |
| затёртое временное | CrankPeriodWork | PeriodChangeTrack2 | EFG | GPT IC1 | 05269833AI $0C1FE→$0C202 | — |
| затёртое временное | Scratch0 | AccelEnrichFactors | EFG | GPT IC1, PIT | 05269833AI $10708→$10718 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | Scratch0 | MapTpsFilters | EFG | PIT | 05269833AI $11DC4→$11DD4 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| затёртое временное | FieldDutyRaw | IdleMapLoop | EFG | PIT | 05269833AI $1A6EC→$1A6F6 | — |
| затёртое временное | ChargeIacStep | ChargeDeficitCalc | EFG | PIT | 05269833AI $1B6FA→$1B70C | — |
| затёртое временное | Scratch0 | RpmIdleFilter | EFG | GPT IC1, PIT | 05269833AI $3ACAA→$3ACB6 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| потерянное обновление | CrankPeriodWork | PeriodChangeTrack2 | EFG | GPT IC1 | 05269833AI $0C1EC→$0C1FE | — |
| потерянное обновление | IoIrqEnable (io) | HardwareCheck | EFG | IRQ2, PIT | 05269833AI $0E788→$0E7AC | — |
| потерянное обновление | HardwareCheck $100D (io) | HardwareCheck | EG | IRQ2, PIT | 05269833AI $0E788→$0E7AC | — |
| потерянное обновление | FieldDutyRaw | IdleMapLoop | EFG | PIT | 05269833AI $1A6DE→$1A6EC | — |
| потерянное обновление | IacTarget | IacCrankControl | EFG | PIT | 05269833AI $1ADAE→$1ADCE | Разобрано на 04887050: IdleTargetControl уменьшает IacTarget (LDAA, DECA, STAA), а путь PIT пишет его через IacSetTarget (шаг по заряду): обновление PIT между ними теряется. |
| потерянное обновление | EgrResultFails | EgrPositionMonitor | EFG | PIT | 05269833AI $22926→$2293C | — |
| потерянное обновление | EgrResultPasses | EgrPositionMonitor | EFG | PIT | 05269833AI $2292A→$22940 | — |
| потерянное обновление | EgrTrackFails | EgrPositionMonitor | EFG | PIT | 05269833AI $22A2A→$22A42 | — |
| потерянное обновление | EgrTrackPasses | EgrPositionMonitor | EFG | PIT | 05269833AI $22A2E→$22A46 | — |
| потерянное обновление | BrakeSwStopCounter | BrakeSwitchMonitor | EFG | PIT | 05269833AI $232D2→$232E0 | — |
| потерянное обновление | BrakeSwDriveCounter | BrakeSwitchMonitor | EFG | PIT | 05269833AI $23332→$23340 | — |
| потерянное обновление | O2NoActivityFlags | O2HeaterTest | EFG | PIT | 05269833AI $292A4→$292AA | — |
| потерянное обновление | CcdRxFlags | BusRxAck | EFG | GPT IC1, GPT IC4/OC5, IRQ2, IRQ4, PIT | 05269833AI $309F2→$309F6 | — |
| потерянное обновление | CcdBusFlags | BusTxStart | EFG | IRQ4 | 05269833AI $30BD8→$30BFE | — |
| потерянное обновление | MilFaultCount | JumpTable_32342 | E | GPT IC1 | 05269833AI $32408→$32410 | — |
| потерянное обновление | ObdRequestId | JumpTable_325DC | E | SCI | 05269833AI $3285A→$32BAC | — |
| разорванное чтение | IoInputs0 (io) | JumpTable_257FE | EG | PIT | 05269833AI $25F3A→$25F54 | — |
| затёртое временное | MonData647 | MonDataReset | F | GPT IC1 | 05293190AC $335BA→$335DC | — |
| потерянное обновление | IoIrqEnableL (io) | HardwareCheck | F | IRQ2, PIT | 05293190AC $0E7AA→$0E7CE | — |
| потерянное обновление | MonStatusLdp | JumpTable_25808 | F | PIT | 05293190AC $261AE→$261B4 | — |
| потерянное обновление | MonStatusPurge | JumpTable_25808 | F | PIT | 05293190AC $261F6→$261FC | — |
| потерянное обновление | CcdRxFlags | BusTxQueue | F | IRQ2, IRQ4 | 05293190AC $30A94→$30A98 | — |
| потерянное обновление | MilFaultCount | JumpTable_32366 | F | GPT IC1 | 05293190AC $3242C→$32434 | — |
| потерянное обновление | ObdRequestId | JumpTable_32600 | F | SCI | 05293190AC $3287E→$32BD0 | — |
| потерянное обновление | MonData647 | MonDataReset | F | GPT IC1 | 05293190AC $335DC→$335E2 | — |
| разорванное чтение | IoInputs0 (io) | JumpTable_25808 | F | PIT | 05293190AC $25F8A→$25FA4 | — |
| затёртое временное | IdleSparkControl $0D8D | IdleSparkControl | G | GPT IC1 | 05032017AA $1E734→$1E7BC | — |
| затёртое временное | FuelSenderScaled | FuelLevelProcess | G | GPT IC1 | 05032017AA $2C7D8→$2C816 | — |
| затёртое временное | FuelLevelScaled | FuelLevelProcess | G | GPT IC1 | 05032017AA $2C7FA→$2C802 | — |
| затёртое временное | SkimCalcC | SkimSeedCalc | G | GPT IC1 | 05032017AA $321CE→$321E0 | — |
| затёртое временное | SkimCalcD | SkimSeedCalc | G | GPT IC1 | 05032017AA $321D2→$321E0 | — |
| затёртое временное | SkimCalcA | SkimSeedCalc | G | GPT IC1 | 05032017AA $321EA→$321FA | — |
| затёртое временное | Scratch0 | Sub_36A34 | G | GPT IC1, PIT | 05032017AA $36A76→$36A82 | Разобрано на 04887050: основной цикл использует Scratch0/Scratch2 как временные во многих процедурах; обработчик PIT пишет их только на пути SCI Isr_PIT -> диспетчер ObdRequest -> SciHandshakeSendKeyByte2 -> MonitorFlagsClear (циклы ObdRecordFlags, ObdReadiness), то есть пока обрабатывается запрос стирания кодов. Процедура основного цикла, прерванная в этот момент, может потерять временное значение. Редко, связано с диагностикой. |
| потерянное обновление | LoopTickCounter | EquipmentInit | G | PIT | 05032017AA $0DEE2→$0DEEE | — |
| потерянное обновление | BodyMsgTimeout2 | BodyTimeoutTick | G | GPT IC1 | 05032017AA $0EE62→$0EE76 | — |
| потерянное обновление | BusReqTimer | BusReqTimerTick | G | GPT IC1 | 05032017AA $0EE7C→$0EE8A | — |
| потерянное обновление | SkimTimeout | BusTimeoutCheck | G | GPT IC1 | 05032017AA $0EF1C→$0EF24 | — |
| потерянное обновление | BusTimeout1 | BusTimeoutCheck | G | GPT IC1 | 05032017AA $0EF5A→$0EF62 | — |
| потерянное обновление | BodyMsgTimeout | BusTimeoutCheck | G | GPT IC1 | 05032017AA $0EFA6→$0EFAE | — |
| потерянное обновление | EngineOffTime | IdleEnrichment | G | GPT IC1 | 05032017AA $11100→$11108 | — |
| потерянное обновление | Sub_16752 $00DC | Sub_16752 | G | GPT IC1, PIT | 05032017AA $167AA→$167C0 | — |
| потерянное обновление | MisfireEventCountReset $00E0 | MisfireEventCountReset | G | GPT IC1 | 05032017AA $2B448→$2B450 | — |
| потерянное обновление | ShiftIdleDelay | GearStateUpdate | G | GPT IC1 | 05032017AA $2D1FE→$2D21A | — |
| потерянное обновление | CalcVehicleSpeed $0A9D | CalcVehicleSpeed | G | GPT IC3 | 05032017AA $2D64C→$2D658 | — |
| потерянное обновление | HighRpmTimerUpdate $0AD3 | HighRpmTimerUpdate | G | GPT IC3, PIT | 05032017AA $2DB3A→$2DB46 | — |
| потерянное обновление | HighRpmTimerUpdate $0AAC | HighRpmTimerUpdate | G | GPT IC3 | 05032017AA $2DB60→$2DB6C | — |
| потерянное обновление | SkimCalcA | SkimSeedCalc | G | GPT IC1 | 05032017AA $321FA→$32200 | — |
| потерянное обновление | MilFaultCount | JumpTable_323FA | G | GPT IC1 | 05032017AA $324C0→$324C8 | — |
| потерянное обновление | ObdRequestId | JumpTable_32694 | G | SCI | 05032017AA $32912→$32C64 | — |
| разорванное чтение | BusEngineOffTime | BatteryTempModel | G | GPT IC1 | 05032017AA $2C5E0→$2C5F4 | — |
| разорванная запись | SkimCalcC | SkimSeedCalc | G | GPT IC1 | 05032017AA $321CE→$321D2 | — |

```sh
python3 tools/isr_races.py roms/<образ>.bin [--json out.json]
python3 tools/isr_races_report.py
```

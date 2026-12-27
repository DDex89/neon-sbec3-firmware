# 05269854: дополнительные прямые читатели опций

English version: [../en/05269854-option-readers.md](../en/05269854-option-readers.md).

Идентификатор доказательства: SBEC3-stock/05269854/OPTIONS-READERS-04. Закреплённые исходники a3cf7c2777178af2e51da68c27750cbce9d3fd64; только просмотр исходников. Дополняет OPTIONS-XREF-02 и уже опубликованный OPTIONS-EXEC-03 по точному ROM; это не новый нативный тест. Просмотрены те же 13 абсолютных байтов ROM; индексные операнды и BRSET/BRCLR исключены. Других мест 42: 21 LDAA, 20 LDAB, одна ANDB. У 35 в пределах трёх строк исходника идёт первая непосредственная проверка BITA/B, между ними допускается только подготовка индексного регистра. Одиннадцать исходов первой проверки (ноль/не ноль) меняются по сравнению с 04887050. BIT срабатывает на любом бите маски, а не на условии «все выбранные биты», как BRSET. Количества описывают места в исходниках, а не частоту выполнения. Оставшиеся семь включают маски из дескрипторов по индексу и динамический AND с аккумулятором. Ближайшие метки — подсказки для навигации.

| Исходник | Подсказка по метке | Операнд | Первая непосредственная маска | AND у 050 | AND у 854 |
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

## Выбранные полные последовательности решений

- FanRelayControl, bank1 9342–9353: если вход в путь выбора по L16596 происходит, маски 08,04,02 проверяются по порядку. У 050 B4 выбирает X=62DA, у 051 B2 — X=62EA, у 854 31 — X=62FA. Это доказывает условный выбор дескриптора, но не подключение реле и не достижимость L16596. Пять мест загрузки в ActuatorTestMain и два в OutputTestIacToggle используют те же маски в том же порядке; 854, если дойдёт до них, проходит все три проверки насквозь. Не делать вывод, что все тесты выходов недоступны.
- CcdTransmit, bank1 6988–7000: в выбранном обработчике по L14B7A у 050/051 с 031D=02 очищаются RAM 0425 и D; у 854 с 01 в 0425 пишется 1C, A загружается из RAM 0328, B очищается. ID отправки и реальную раскладку кадра на шине определять отдельно.
- Isr_GPT_IC3 и EquipmentDetect: первая проверка BIT маской 0A по 031D меняет «не ноль» на «ноль». В QspiOutputStatus проверки масками 01 и 0A с изменившимися исходами; полные условия предшественников сохранять.
- Семь мест без непосредственной маски: ClosedLoopManager ANDB 031E; O2HeaterTest, O2IdleMonitor (две загрузки опций), O2ActivityWarm, O2NoActivityCold (две загрузки). Их маски зависят от состояния регистров или таблиц; сводка по непосредственным проверкам их не покрывает.

Дальше: извлечь строки дескрипторов с владением индексом, разрешить значения динамических масок и квалифицировать выбранные полные пути. Изменений прошивки, калибровок, XDF и CI нет.

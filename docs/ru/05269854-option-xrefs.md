# 05269854: перечень прямых ветвлений по стоковым опциям

English version: [../en/05269854-option-xrefs.md](../en/05269854-option-xrefs.md).

Идентификатор доказательства: SBEC3-stock/05269854/OPTIONS-XREF-02. Закреплённые исходники bf99a7d59eed86b9a377d3c978234457a6d1174d. Только просмотр исходников; не выполнение на CPU16. Ближайшая предшествующая нелокальная метка — подсказка для навигации, а не доказанный владелец подпрограммы. Считаются только прямые абсолютные операнды ROM у BRSET/BRCLR, без относительных к Z ссылок на RAM, словных/многоинструкционных и вычисляемых ссылок. Многобитовые маски сохраняются целиком; значение после маски приводится без вывода о смысле ветвления. 305 мест, 87 групп адрес/маска по 13 выбранным байтам.

| Байт ROM | Сток | Маска | Сток AND маска | Мест |
|---|---|---|---|---:|
| $031D | $01 | $01 | $01 | 3 |
| $031D | $01 | $03 | $01 | 1 |
| $031D | $01 | $04 | $00 | 7 |
| $031D | $01 | $08 | $00 | 1 |
| $031D | $01 | $0A | $00 | 9 |
| $031D | $01 | $0B | $01 | 4 |
| $031D | $01 | $18 | $00 | 1 |
| $031D | $01 | $20 | $00 | 1 |
| $031D | $01 | $40 | $00 | 1 |
| $031D | $01 | $60 | $00 | 2 |
| $031D | $01 | $78 | $00 | 4 |
| $031D | $01 | $83 | $01 | 4 |
| $031D | $01 | $87 | $01 | 2 |
| $031D | $01 | $94 | $00 | 2 |
| $031E | $A2 | $02 | $02 | 2 |
| $031E | $A2 | $04 | $00 | 9 |
| $031E | $A2 | $08 | $00 | 1 |
| $031E | $A2 | $10 | $00 | 9 |
| $031E | $A2 | $20 | $20 | 8 |
| $031E | $A2 | $40 | $00 | 23 |
| $031E | $A2 | $80 | $80 | 7 |
| $031F | $B1 | $01 | $01 | 1 |
| $031F | $B1 | $02 | $00 | 1 |
| $031F | $B1 | $04 | $00 | 2 |
| $031F | $B1 | $20 | $20 | 2 |
| $031F | $B1 | $40 | $00 | 2 |
| $031F | $B1 | $C0 | $80 | 7 |
| $0321 | $28 | $02 | $00 | 3 |
| $0321 | $28 | $08 | $08 | 2 |
| $0321 | $28 | $10 | $00 | 2 |
| $0321 | $28 | $20 | $20 | 8 |
| $0321 | $28 | $80 | $00 | 1 |
| $0323 | $0D | $01 | $01 | 1 |
| $0323 | $0D | $02 | $00 | 1 |
| $0323 | $0D | $04 | $04 | 1 |
| $0323 | $0D | $08 | $08 | 2 |
| $0323 | $0D | $10 | $00 | 2 |
| $0323 | $0D | $20 | $00 | 11 |
| $0323 | $0D | $40 | $00 | 8 |
| $0323 | $0D | $80 | $00 | 7 |
| $0324 | $64 | $01 | $00 | 15 |
| $0324 | $64 | $02 | $00 | 2 |
| $0324 | $64 | $04 | $04 | 2 |
| $0324 | $64 | $08 | $00 | 1 |
| $0324 | $64 | $10 | $00 | 1 |
| $0324 | $64 | $20 | $20 | 2 |
| $0324 | $64 | $40 | $40 | 1 |
| $0324 | $64 | $80 | $00 | 4 |
| $0325 | $03 | $01 | $01 | 3 |
| $0325 | $03 | $02 | $02 | 1 |
| $0325 | $03 | $04 | $00 | 1 |
| $0325 | $03 | $08 | $00 | 1 |
| $0325 | $03 | $10 | $00 | 1 |
| $0325 | $03 | $20 | $00 | 44 |
| $0325 | $03 | $40 | $00 | 15 |
| $0325 | $03 | $80 | $00 | 2 |
| $0326 | $31 | $01 | $01 | 2 |
| $0326 | $31 | $10 | $10 | 1 |
| $0326 | $31 | $20 | $20 | 1 |
| $0326 | $31 | $40 | $00 | 2 |
| $0326 | $31 | $80 | $00 | 2 |
| $0327 | $70 | $01 | $00 | 2 |
| $0327 | $70 | $02 | $00 | 3 |
| $0327 | $70 | $04 | $00 | 1 |
| $0327 | $70 | $08 | $00 | 2 |
| $0327 | $70 | $10 | $10 | 1 |
| $0327 | $70 | $20 | $20 | 2 |
| $0327 | $70 | $40 | $40 | 1 |
| $0327 | $70 | $80 | $00 | 1 |
| $0329 | $97 | $01 | $01 | 1 |
| $0329 | $97 | $02 | $02 | 1 |
| $0329 | $97 | $04 | $04 | 1 |
| $0329 | $97 | $08 | $00 | 1 |
| $0329 | $97 | $10 | $10 | 1 |
| $0329 | $97 | $20 | $00 | 1 |
| $0329 | $97 | $28 | $00 | 1 |
| $032A | $00 | $20 | $00 | 1 |
| $032A | $00 | $80 | $00 | 4 |
| $032B | $FF | $01 | $01 | 1 |
| $032B | $FF | $02 | $02 | 1 |
| $032B | $FF | $04 | $04 | 1 |
| $032B | $FF | $08 | $08 | 1 |
| $032B | $FF | $10 | $10 | 1 |
| $032B | $FF | $40 | $40 | 2 |
| $032B | $FF | $80 | $80 | 1 |
| $032C | $02 | $01 | $00 | 1 |
| $032C | $02 | $02 | $02 | 2 |

## Прямые места в исходниках

### $031D / $01

- [bank1:3190](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L3190) — SwitchInputsRead: BRCLR -> L122C4
- [bank1:5761](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L5761) — QspiOutputStatus: BRSET -> L13E30
- [bank1:9333](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L9333) — FanRelayControl: BRCLR -> L16584

### $031D / $03

- [bank0:18054](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L18054) — Sub_0DF3C: BRCLR -> L0E10C

### $031D / $04

- [bank0:4860](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L4860) — Isr_GPT_IC1: BRCLR -> L04988
- [bank0:5071](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L5071) — Isr_GPT_IC1: BRCLR -> L04BE0
- [bank0:5243](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L5243) — Isr_GPT_IC1: BRCLR -> L04DE6
- [bank0:5359](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L5359) — Isr_GPT_IC1: BRCLR -> L04F28
- [bank0:5419](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L5419) — Isr_GPT_IC1: BRCLR -> L04FDA
- [bank0:8848](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L8848) — FinishFuelPulse: BRCLR -> L07A8C
- [bank1:14255](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L14255) — Sub_19B10: BRSET -> L19B36

### $031D / $08

- [bank0:17884](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L17884) — Sub_0DD32: BRCLR -> L0DF0E

### $031D / $0A

- [bank0:5707](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L5707) — Isr_GPT_IC3: BRCLR -> L05320
- [bank0:5720](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L5720) — Isr_GPT_IC3: BRCLR -> L05346
- [bank0:11902](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L11902) — O2CellSelect: BRCLR -> L09B26
- [bank1:516](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L516) — SpeedCtlControl: BRCLR -> L105B0
- [bank1:3173](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L3173) — SwitchInputsRead: BRCLR -> L12286
- [bank1:3185](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L3185) — SwitchInputsRead: BRCLR -> L122B4
- [bank1:3198](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L3198) — SwitchInputsRead: BRCLR -> L122D8
- [bank1:5724](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L5724) — QspiOutputStatus: BRCLR -> L13DC0
- [bank1:8853](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L8853) — CruiseLampOutput: BRCLR -> L16010

### $031D / $0B

- [bank1:8877](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L8877) — KeyOnOutputTimer: BRCLR -> L16036
- [bank1:17384](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L17384) — MilLampOutput: BRCLR -> L1BD2E
- [bank1:17392](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L17392) — MilLampOutput: BRCLR -> L1BD2E
- [bank1:17398](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L17398) — MilLampOutput: BRCLR -> L1BD46

### $031D / $18

- [bank0:17332](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L17332) — HardwareCheck: BRCLR -> L0D86C

### $031D / $20

- [bank0:13434](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L13434) — Sub_0A8BA: BRSET -> L0AC86

### $031D / $40

- [bank0:13433](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L13433) — Sub_0A8BA: BRSET -> L0AC86

### $031D / $60

- [bank0:16021](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L16021) — Exc_SoftwareInterrupt: BRCLR -> L0C8B2
- [bank0:17328](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L17328) — HardwareCheck: BRCLR -> L0D860

### $031D / $78

- [bank0:8844](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L8844) — FinishFuelPulse: BRCLR -> L07A7E
- [bank0:19118](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L19118) — RefPeriodUpdate: BRCLR -> L0EC04
- [bank1:19274](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L19274) — SparkEventCalc: BRCLR -> L1D07E
- [bank1:19824](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L19824) — KnockSample: BRCLR -> L1D5B0

### $031D / $83

- [bank0:7622](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L7622) — InjectorFuelAccount: BRCLR -> L06DEE
- [bank0:8653](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L8653) — StartInjectorPulse: BRCLR -> L0788E
- [bank1:19270](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L19270) — SparkEventCalc: BRCLR -> L1D072
- [bank1:19820](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L19820) — KnockSample: BRCLR -> L1D5A4

### $031D / $87

- [bank0:17336](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L17336) — HardwareCheck: BRCLR -> L0D876
- [bank0:18290](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L18290) — PeriodChangeTrack: BRCLR -> L0E52E

### $031D / $94

- [bank1:4940](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L4940) — ActuatorTestMain: BRCLR -> L13540
- [bank1:5777](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L5777) — QspiOutputStatus: BRCLR -> L13E20

### $031E / $02

- [bank1:7918](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L7918) — AcClutchControl: BRCLR -> L154FC
- [bank1:9178](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L9178) — FanRelayControl: BRCLR -> L163EE

### $031E / $04

- [bank0:13037](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L13037) — Sub_0A626: BRCLR -> L0A742
- [bank0:13071](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L13071) — Sub_0A626: BRCLR -> L0A7AA
- [bank0:13465](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L13465) — Sub_0A8BA: BRCLR -> L0AC2C
- [bank0:13958](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L13958) — Sub_0A8BA: BRCLR -> L0B27C
- [bank0:14282](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L14282) — Sub_0B5B2: BRCLR -> L0B616
- [bank1:3400](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L3400) — EquipmentDetect: BRCLR -> L1249A
- [bank1:8156](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L8156) — AcCutLogic: BRSET -> L157E8
- [bank1:9277](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L9277) — FanRelayControl: BRCLR -> L164E2
- [bank1:18425](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L18425) — AcClutchSpark: BRSET -> L1C7CC

### $031E / $08

- [bank1:6750](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L6750) — CcdReceive: BRCLR -> L14952

### $031E / $10

- [bank0:5188](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L5188) — Isr_GPT_IC1: BRCLR -> L04D3A
- [bank0:5198](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L5198) — Isr_GPT_IC1: BRCLR -> L04D60
- [bank0:10121](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L10121) — O2UpdateUpstream: BRSET -> L08936
- [bank0:10143](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L10143) — O2UpdateDownstream: BRCLR -> L08972
- [bank0:10665](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L10665) — ClosedLoopManager: BRCLR -> L08EA6
- [bank0:10700](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L10700) — ClosedLoopManager: BRCLR -> L08F24
- [bank0:10853](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L10853) — ClosedLoopManager: BRCLR -> L090A8
- [bank0:11139](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L11139) — ClosedLoopManager: BRCLR -> L09410
- [bank1:10732](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L10732) — O2HeaterMonitor: BRCLR -> L17654

### $031E / $20

- [bank0:10114](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L10114) — O2UpdateUpstream: BRSET -> L0891A
- [bank0:10137](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L10137) — O2UpdateDownstream: BRCLR -> L08960
- [bank0:10656](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L10656) — ClosedLoopManager: BRCLR -> L08E8C
- [bank0:10682](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L10682) — ClosedLoopManager: BRCLR -> L08EE6
- [bank0:10848](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L10848) — ClosedLoopManager: BRCLR -> L09098
- [bank0:11101](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L11101) — ClosedLoopManager: BRCLR -> L093AE
- [bank1:10724](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L10724) — O2HeaterMonitor: BRCLR -> L17636
- [bank1:12085](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L12085) — Sub_18434: BRCLR -> L18608

### $031E / $40

- [bank0:8340](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L8340) — PurgeCellTrimFilter: BRCLR -> L07592
- [bank0:10119](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L10119) — O2UpdateUpstream: BRCLR -> L0893A
- [bank0:10640](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L10640) — ClosedLoopManager: BRCLR -> L08E6A
- [bank0:10692](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L10692) — ClosedLoopManager: BRCLR -> L08F06
- [bank0:10830](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L10830) — ClosedLoopManager: BRCLR -> L0906C
- [bank0:16423](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L16423) — Exc_SoftwareInterrupt: BRCLR -> L0CDC2
- [bank0:17020](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L17020) — CheckPowerDown: BRCLR -> L0D4EA
- [bank0:19858](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L19858) — PurgeVaporLearn: BRCLR -> L0F3C2
- [bank1:8633](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L8633) — EgrMonTest: BRCLR -> L15D2C
- [bank1:8721](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L8721) — EgrMonTest: BRSET -> L15E80
- [bank1:8773](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L8773) — EgrMonTest: BRSET -> L15F38
- [bank1:10276](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L10276) — FuelSysTooRich2Monitor: BRCLR -> L17086
- [bank1:10495](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L10495) — FuelSysTooLean2Monitor: BRCLR -> L17424
- [bank1:10717](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L10717) — O2HeaterMonitor: BRCLR -> L17618
- [bank1:11450](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L11450) — PurgeFlowTest: BRCLR -> L17DD6
- [bank1:11553](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L11553) — O2ActivityCountUp: BRCLR -> L17EEE
- [bank1:12145](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L12145) — Sub_18434: BRCLR -> L18520
- [bank1:12184](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L12184) — Sub_18434: BRCLR -> L18596
- [bank1:16152](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L16152) — WotLeanMonitor: BRCLR -> L1B084
- [bank1:16834](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L16834) — FuelSystemStatus: BRCLR -> L1B7F4
- [bank1:16866](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L16866) — FuelSystemStatus: BRCLR -> L1B87A
- [bank1:16876](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L16876) — FuelSystemStatus: BRCLR -> L1B87A
- [bank1:17880](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L17880) — O2SparkTrimCalc: BRCLR -> L1C1FA

### $031E / $80

- [bank0:8333](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L8333) — PurgeCellTrimFilter: BRCLR -> L07592
- [bank0:10626](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L10626) — ClosedLoopManager: BRCLR -> L08E44
- [bank0:10674](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L10674) — ClosedLoopManager: BRCLR -> L08EC4
- [bank0:10812](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L10812) — ClosedLoopManager: BRCLR -> L09040
- [bank1:10150](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L10150) — FuelSysTooRich1Monitor: BRCLR -> L16F1E
- [bank1:10394](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L10394) — FuelSysTooLean1Monitor: BRCLR -> L17302
- [bank1:10710](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L10710) — O2HeaterMonitor: BRCLR -> L175F6

### $031F / $01

- [bank0:5742](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L5742) — Isr_GPT_IC3: BRSET -> L053C6

### $031F / $02

- [bank1:2943](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L2943) — BatteryTempInputs: BRCLR -> L12170

### $031F / $04

- [bank0:8237](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L8237) — IdleEnrichment: BRSET -> L07476
- [bank0:12405](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L12405) — O2FlexOffset: BRSET -> L0A0A6

### $031F / $20

- [bank1:18127](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L18127) — TipInSparkControl: BRCLR -> L1C486
- [bank1:18163](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L18163) — TipInSparkControl: BRCLR -> L1C4FA

### $031F / $40

- [bank1:19743](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L19743) — KnockSample: BRCLR -> L1D4B2
- [bank1:19772](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L19772) — KnockSample: BRCLR -> L1D520

### $031F / $C0

- [bank0:5377](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L5377) — Isr_GPT_IC1: BRCLR -> L04F5C
- [bank0:7280](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L7280) — KnockEnrichment: BRCLR -> L06AE6
- [bank0:16140](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L16140) — Exc_SoftwareInterrupt: BRCLR -> L0CA42
- [bank0:16814](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L16814) — Exc_SoftwareInterrupt: BRCLR -> L0D276
- [bank1:19267](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L19267) — SparkEventCalc: BRCLR -> L1D09A
- [bank1:19736](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L19736) — KnockSample: BRCLR -> L1D5FA
- [bank1:19867](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L19867) — KnockCylinderRetard: BRCLR -> L1D74C

### $0321 / $02

- [bank1:5035](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L5035) — ActuatorTestMain: BRSET -> L13616
- [bank1:5096](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L5096) — ActuatorTestMain: BRSET -> L1369E
- [bank1:9077](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L9077) — FanControl: BRSET -> L162B0

### $0321 / $08

- [bank1:8013](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L8013) — AcCutLogic: BRCLR -> L15622
- [bank1:8895](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L8895) — FanMain: BRCLR -> L1604E

### $0321 / $10

- [bank0:5844](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L5844) — Isr_PIT: BRCLR -> L05498
- [bank1:5710](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L5710) — QspiOutputStatus: BRCLR -> L13DC4

### $0321 / $20

- [bank0:15657](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L15657) — Sub_0C106: BRSET -> L0C4FC
- [bank1:1189](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L1189) — SpeedCtlShift: BRSET -> L10CB6
- [bank1:2248](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L2248) — GearStateUpdate: BRSET -> L1187A
- [bank1:6976](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L6976) — CcdTransmit: BRCLR -> L14B6A
- [bank1:7888](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L7888) — FanIdleState: BRSET -> L154B6
- [bank1:9523](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L9523) — TccLockupControl: BRCLR -> L168A6
- [bank1:9633](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L9633) — TccMonitor: BRCLR -> L16A3E
- [bank1:18382](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L18382) — AcClutchSpark: BRSET -> L1C73A

### $0321 / $80

- [bank1:9764](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L9764) — FanOutputControl: BRCLR -> L16BC2

### $0323 / $01

- [bank0:9120](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L9120) — CalcFuelPulse: BRCLR -> L07D9E

### $0323 / $02

- [bank1:3378](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L3378) — ReadMap: BRCLR -> L1246A

### $0323 / $04

- [bank1:18891](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L18891) — SurgeControl: BRCLR -> L1CEA0

### $0323 / $08

- [bank0:6817](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L6817) — FuelCutControl: BRCLR -> L0659A
- [bank0:6847](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L6847) — FuelCutControl: BRCLR -> L065F0

### $0323 / $10

- [bank0:16811](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L16811) — Exc_SoftwareInterrupt: BRCLR -> L0D25C
- [bank1:18724](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L18724) — SurgeSparkControl: BRCLR -> L1CB9E

### $0323 / $20

- [bank0:5199](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L5199) — Isr_GPT_IC1: BRSET -> L04D60
- [bank0:7967](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L7967) — FuelCorrections: BRCLR -> L071FA
- [bank0:8015](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L8015) — FuelCorrections: BRSET -> L072B0
- [bank0:8067](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L8067) — FuelCorrections: BRSET -> L0733C
- [bank0:10028](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L10028) — ClosedLoopMain: BRCLR -> L088A8
- [bank0:10098](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L10098) — O2UpdateUpstream: BRSET -> L0893A
- [bank0:10134](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L10134) — O2UpdateDownstream: BRSET -> L08982
- [bank0:12148](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L12148) — O2LearnEnable: BRSET -> L09EBE
- [bank0:16655](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L16655) — Exc_SoftwareInterrupt: BRCLR -> L0D08C
- [bank0:19916](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L19916) — PurgeVaporLearn: BRSET -> L0F462
- [bank0:20089](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L20089) — PurgeRampControl: BRSET -> L0F674

### $0323 / $40

- [bank0:6279](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L6279) — Isr_GPT_OC2: BRCLR -> L05C6E
- [bank0:16035](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L16035) — Exc_SoftwareInterrupt: BRCLR -> L0C8D0
- [bank0:16916](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L16916) — CheckPowerDown: BRSET -> L0D3A2
- [bank1:2881](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L2881) — CalcEngineRpm: BRSET -> L11FC8
- [bank1:5546](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L5546) — OcOutputsReset: BRSET -> L13B08
- [bank1:17549](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L17549) — CalcSpark: BRCLR -> L1BE90
- [bank1:18599](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L18599) — SparkOcTimeRamp: BRSET -> L1C98C
- [bank1:18636](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L18636) — DwellCalc: BRSET -> L1C998

### $0323 / $80

- [bank0:6510](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L6510) — Isr_GPT_IC4OC5: BRCLR -> L05FAC
- [bank0:8890](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L8890) — EventCorrections: BRCLR -> L07B74
- [bank0:16040](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L16040) — Exc_SoftwareInterrupt: BRCLR -> L0C8DE
- [bank0:16045](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L16045) — Exc_SoftwareInterrupt: BRCLR -> L0C8EC
- [bank0:16807](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L16807) — Exc_SoftwareInterrupt: BRCLR -> L0D252
- [bank0:17550](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L17550) — HardwareCheck: BRCLR -> L0DB30
- [bank1:18663](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L18663) — EventSparkControl: BRCLR -> L1CA5E

### $0324 / $01

- [bank0:7746](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L7746) — FuelCorrections: BRSET -> L06F28
- [bank0:8232](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L8232) — IdleEnrichment: BRSET -> L0746A
- [bank0:10521](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L10521) — O2ResetStart: BRCLR -> L08D0A
- [bank0:11989](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L11989) — O2CellSelect: BRCLR -> L09C1C
- [bank0:12277](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L12277) — O2CellUpdate: BRCLR -> L09F5E
- [bank0:12283](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L12283) — O2CellUpdate: BRCLR -> L09F78
- [bank0:12403](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L12403) — O2FlexOffset: BRCLR -> L0A13E
- [bank0:16579](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L16579) — Exc_SoftwareInterrupt: BRCLR -> L0CF7C
- [bank0:16606](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L16606) — Exc_SoftwareInterrupt: BRCLR -> L0CFB8
- [bank0:16967](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L16967) — CheckPowerDown: BRCLR -> L0D490
- [bank0:19475](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L19475) — PurgeVaporLearn: BRCLR -> L0EF44
- [bank1:1616](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L1616) — FlexSensorCheck: BRSET -> L1121E
- [bank1:2872](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L2872) — CalcEngineRpm: BRCLR -> L11FAE
- [bank1:16129](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L16129) — WotLeanMonitor: BRCLR -> L1B0C8
- [bank1:18539](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L18539) — FlexSparkCalc: BRCLR -> L1C8F0

### $0324 / $02

- [bank1:314](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L314) — SpeedCtlControl: BRCLR -> L10382
- [bank1:1842](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L1842) — SpeedCtlSwitchRead: BRCLR -> L1155E

### $0324 / $04

- [bank1:1942](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L1942) — JumpTable_114A6: BRCLR -> L1169A
- [bank1:3447](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L3447) — EquipmentDetect: BRCLR -> L12520

### $0324 / $08

- [bank1:3443](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L3443) — EquipmentDetect: BRCLR -> L12510

### $0324 / $10

- [bank1:174](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L174) — SpeedCtlControl: BRSET -> L10226

### $0324 / $20

- [bank0:7324](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L7324) — KnockEnrichment: BRCLR -> L06B0C
- [bank1:17682](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L17682) — SparkHook: BRCLR -> L1C012

### $0324 / $40

- [bank1:2249](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L2249) — GearStateUpdate: BRSET -> L1187A

### $0324 / $80

- [bank0:19480](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L19480) — PurgeVaporLearn: BRCLR -> L0F438
- [bank0:19494](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L19494) — PurgeVaporLearn: BRCLR -> L0F35A
- [bank0:19930](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L19930) — PurgeRampControl: BRCLR -> L0F480
- [bank0:20083](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L20083) — PurgeRampControl: BRCLR -> L0F648

### $0325 / $01

- [bank1:18212](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L18212) — TipInSparkControl: BRCLR -> L1C60E
- [bank1:18217](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L18217) — TipInSparkControl: BRCLR -> L1C59E
- [bank1:18256](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L18256) — TipInSparkControl: BRCLR -> L1C60E

### $0325 / $02

- [bank0:8762](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L8762) — FinishFuelPulse: BRSET -> L079AA

### $0325 / $04

- [bank0:20131](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L20131) — PurgeRampControl: BRCLR -> L0F6E0

### $0325 / $08

- [bank0:20134](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L20134) — PurgeRampControl: BRCLR -> L0F6E0

### $0325 / $10

- [bank1:19847](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L19847) — KnockSample: BRSET -> L1D5FA

### $0325 / $20

- [bank0:7048](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L7048) — IdleFlareCheck: BRSET -> L06820
- [bank0:9391](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L9391) — DecelLeanControl: BRSET -> L0807E
- [bank0:11891](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L11891) — O2CellSelect: BRSET -> L09B0C
- [bank0:12670](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L12670) — Sub_0A262: BRSET -> L0A366
- [bank0:12677](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L12677) — Sub_0A262: BRSET -> L0A366
- [bank0:12801](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L12801) — Sub_0A262: BRSET -> L0A4E4
- [bank0:12807](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L12807) — Sub_0A262: BRSET -> L0A4E4
- [bank0:12967](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L12967) — Sub_0A626: BRSET -> L0A68A
- [bank0:13000](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L13000) — Sub_0A626: BRSET -> L0A6DA
- [bank0:13018](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L13018) — Sub_0A626: BRSET -> L0A716
- [bank0:13040](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L13040) — Sub_0A626: BRSET -> L0A75E
- [bank0:13055](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L13055) — Sub_0A626: BRSET -> L0A788
- [bank0:13074](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L13074) — Sub_0A626: BRSET -> L0A7BC
- [bank0:13085](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L13085) — Sub_0A626: BRSET -> L0A7DE
- [bank0:13120](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L13120) — Sub_0A802: BRSET -> L0A82C
- [bank0:13711](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L13711) — Sub_0A8BA: BRSET -> L0B12C
- [bank0:14354](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L14354) — Sub_0B660: BRSET -> L0B69C
- [bank0:14807](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L14807) — Sub_0BA1C: BRSET -> L0BB46
- [bank0:15150](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L15150) — Sub_0BE04: BRSET -> L0BEB2
- [bank0:15278](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L15278) — Sub_0BF7A: BRSET -> L0C04A
- [bank0:15478](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L15478) — Sub_0C106: BRSET -> L0C2AE
- [bank0:15621](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L15621) — Sub_0C106: BRSET -> L0C476
- [bank0:15656](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L15656) — Sub_0C106: BRSET -> L0C4FC
- [bank0:15668](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L15668) — Sub_0C106: BRSET -> L0C51C
- [bank0:19260](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L19260) — PurgeCellRichCheck: BRSET -> L0ED72
- [bank1:981](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L981) — SpeedCtlCancelMonitor: BRCLR -> L10A48
- [bank1:1125](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L1125) — SpeedCtlRpmJumpCheck: BRCLR -> L10BE6
- [bank1:1190](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L1190) — SpeedCtlShift: BRCLR -> L10C0C
- [bank1:2244](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L2244) — GearStateUpdate: BRCLR -> L11866
- [bank1:4237](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L4237) — BusDataRequest: BRSET -> L12E7A
- [bank1:4519](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L4519) — SciSendByte: BRSET -> L1311A
- [bank1:4540](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L4540) — SciSendByte: BRSET -> L13152
- [bank1:6765](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L6765) — CcdReceive: BRSET -> L14986
- [bank1:7090](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L7090) — CcdTransmit: BRCLR -> L14C86
- [bank1:7222](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L7222) — CcdA4StatusBytes: BRCLR -> L14DB0
- [bank1:7887](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L7887) — FanIdleState: BRSET -> L154B6
- [bank1:8970](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L8970) — FanControl: BRSET -> L1613E
- [bank1:15482](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L15482) — VssMonitor: BRSET -> L1A90A
- [bank1:16299](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L16299) — IdleMonitorEnable: BRCLR -> L1B22C
- [bank1:16432](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L16432) — PnSwitchMonitor: BRSET -> L1B3FE
- [bank1:16468](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L16468) — PnSwitchMonitor2: BRSET -> L1B480
- [bank1:17800](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L17800) — SparkSpeedFlags: BRSET -> L1C122
- [bank1:18381](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L18381) — AcClutchSpark: BRSET -> L1C75C
- [bank1:18542](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L18542) — FlexSparkCalc: BRSET -> L1C8F4

### $0325 / $40

- [bank0:7890](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L7890) — FuelCorrections: BRCLR -> L070D2
- [bank0:10575](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L10575) — O2StartDelays: BRSET -> L08D92
- [bank1:8231](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L8231) — EgrFlowMonitor: BRCLR -> L158F8
- [bank1:8259](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L8259) — EgrFlowMonitor: BRSET -> L15946
- [bank1:8355](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L8355) — EgrFlowReport: BRSET -> L15A42
- [bank1:8368](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L8368) — EgrFlowReport: BRSET -> L15A6C
- [bank1:8388](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L8388) — EgrFlowReport: BRSET -> L15AB2
- [bank1:8594](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L8594) — EgrMonReset: BRSET -> L15CA4
- [bank1:8615](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L8615) — EgrMonTest: BRSET -> L15F84
- [bank1:8622](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L8622) — EgrMonTest: BRSET -> L15CF8
- [bank1:8707](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L8707) — EgrMonTest: BRSET -> L15E3A
- [bank1:8823](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L8823) — EgrMonTest: BRSET -> L15FBE
- [bank1:17351](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L17351) — MilRequestControl: BRSET -> L1BCE2
- [bank1:18492](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L18492) — EgrSparkCalc: BRCLR -> L1C878
- [bank1:20137](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L20137) — ObdRequest: BRSET -> L1D996

### $0325 / $80

- [bank0:10167](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L10167) — O2CellSelect3x3: BRCLR -> L089B2
- [bank0:11898](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L11898) — O2CellSelect: BRSET -> L09B36

### $0326 / $01

- [bank1:9304](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L9304) — FanRelayControl: BRSET -> L1653C
- [bank1:9332](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L9332) — FanRelayControl: BRSET -> L1653C

### $0326 / $10

- [bank1:16397](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L16397) — CamCrankRelation: BRCLR -> L1B33A

### $0326 / $20

- [bank0:10426](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L10426) — O2CrossCheck: BRCLR -> L08CD4

### $0326 / $40

- [bank0:15382](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L15382) — Sub_0C106: BRSET -> L0C188
- [bank0:15610](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L15610) — Sub_0C106: BRSET -> L0C450

### $0326 / $80

- [bank0:7085](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L7085) — IdleFlareCheck: BRSET -> L06896
- [bank0:7094](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L7094) — IdleFlareCheck: BRSET -> L068BC

### $0327 / $01

- [bank0:14425](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L14425) — Sub_0B660: BRSET -> L0B772
- [bank0:14438](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L14438) — Sub_0B660: BRSET -> L0B7E8

### $0327 / $02

- [bank0:12164](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L12164) — O2LearnEnable: BRCLR -> L09E2C
- [bank0:12199](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L12199) — O2LearnEnable: BRCLR -> L09EA6
- [bank0:19430](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L19430) — PurgeVaporLearn: BRCLR -> L0EEC4

### $0327 / $04

- [bank0:15701](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L15701) — Sub_0C564: BRSET -> L0C576

### $0327 / $08

- [bank1:1752](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L1752) — IdleStateUpdate: BRCLR -> L113AA
- [bank1:19316](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L19316) — SparkEventCalc: BRCLR -> L1D0DE

### $0327 / $10

- [bank1:18373](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L18373) — AcClutchSpark: BRCLR -> L1C740

### $0327 / $20

- [bank0:6930](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L6930) — FuelCutControl: BRCLR -> L066F4
- [bank0:9009](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L9009) — EventCorrections: BRCLR -> L07D34

### $0327 / $40

- [bank0:8702](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank0.asm#L8702) — FinishFuelPulse: BRSET -> L07968

### $0327 / $80

- [bank1:1272](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L1272) — SpeedCtlBusState: BRSET -> L10CF0

### $0329 / $01

- [bank1:8557](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L8557) — EgrMonitorTask: BRCLR -> L15C80

### $0329 / $02

- [bank1:10626](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L10626) — O2HeaterMonitor: BRCLR -> L1756A

### $0329 / $04

- [bank1:13263](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L13263) — MisfireEnableCheck: BRCLR -> L19100

### $0329 / $08

- [bank1:11285](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L11285) — PurgeFlowTest: BRCLR -> L17EC4

### $0329 / $10

- [bank1:12446](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L12446) — CatMonitorBank1: BRCLR -> L189EC

### $0329 / $20

- [bank1:11268](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L11268) — PurgeFlowTest: BRCLR -> L17B84

### $0329 / $28

- [bank1:11244](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L11244) — PurgeFlowTest: BRCLR -> L17EC4

### $032A / $20

- [bank1:12611](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L12611) — CatMonitorBank2: BRCLR -> L18BAE

### $032A / $80

- [bank1:5370](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L5370) — OutputTestLdp: BRCLR -> L13934
- [bank1:11258](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L11258) — PurgeFlowTest: BRCLR -> L17B46
- [bank1:14420](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L14420) — LdpMonitor: BRCLR -> L1A19C
- [bank1:14991](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L14991) — LdpCircuitCheck: BRCLR -> L1A41C

### $032B / $01

- [bank1:16663](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L16663) — O2NoActivityCold: BRCLR -> L1B6F6

### $032B / $02

- [bank1:12777](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L12777) — FuelSenderMonitor: BRCLR -> L18D1C

### $032B / $04

- [bank1:16809](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L16809) — CamCrankSyncMonitor: BRCLR -> L1B7C8

### $032B / $08

- [bank1:16578](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L16578) — PspSwitchMonitor: BRCLR -> L1B576

### $032B / $10

- [bank1:16510](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L16510) — CoolantWarmupMonitor: BRCLR -> L1B4D6

### $032B / $40

- [bank1:16431](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L16431) — PnSwitchMonitor: BRCLR -> L1B3F0
- [bank1:16467](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L16467) — PnSwitchMonitor2: BRCLR -> L1B480

### $032B / $80

- [bank1:16195](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L16195) — IdleRpmMonitor: BRCLR -> L1B122

### $032C / $01

- [bank1:16224](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L16224) — IdleRpmMonitor: BRCLR -> L1B1A2

### $032C / $02

- [bank1:15485](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L15485) — VssMonitor: BRCLR -> L1A916
- [bank1:16918](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/src/05269854/bank1.asm#L16918) — BrakeSwitchMonitor: BRCLR -> L1B992

## Оставшиеся условия

Разобрать загрузки с проверкой битов и косвенных потребителей, подтвердить смысл битов в точном контексте и прогнать нативные тесты стоковых ветвлений. Не выводить названия аппаратных вариантов только из наличия ветвления. Изменений ROM нет.

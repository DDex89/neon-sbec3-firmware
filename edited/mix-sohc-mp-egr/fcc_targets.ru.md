# Цели FCC для автомата: 05293148AA против FCC 4874154 / 4874156 (создано fcc_targets.py)

[English](fcc_targets.md)

Датчики в FCC и SBEC3 одинаковые, поэтому сырые значения ОЖ и MAP сравниваются напрямую; обороты в обоих в единицах rpm/32 (отсечка) или rpm/8 (цели ХХ). Правило, по параметру или по паре вкл/выкл: 148AA равно FCC механике → унаследовано от FCC, берётся значение FCC автомата; 148AA равно FCC автомату → уже автомат, оставить; иначе → перекалибровано для 1998–99, оставить 148AA. Пара, где MAP отличается от FCC механики на одну единицу, считается равной (округление шкалы).

| Параметр | Семейство C | FCC | 05293148AA | FCC механика | FCC автомат | Действие | Причина |
|---|---|---|---|---|---|---|---|
| Decel cut: entry rpm (at or above) | FuelCutControl $1588 | DFRPM2 | $29 | $24 | $2F | **оставить** | отличается от обоих: перекалибровано для 1998–99 |
| Decel cut: speed, entry (at or above) / stays cut (above) | FuelCutControl $1589 / $1598 | DFS20M / DFS20L | $14 / $10 | $0C / $0A | $32 / $10 | **оставить** | отличается от обоих: перекалибровано для 1998–99 |
| Decel cut: coolant, entry (at or above) / resume (below) | FuelCutControl $158A / $1594 | DFSTMH / DFSTML | $90 / $82 | $84 / $82 | $A5 / $8F | **оставить** | отличается от обоих: перекалибровано для 1998–99 |
| Decel cut: time since start | FuelCutControl $158C / $158D | DFSTMRH | $0A | $0C | $0C | **оставить** | отличается от обоих: перекалибровано для 1998–99 |
| Decel cut: MAP, entry (at or below) / resume (above) | FuelCutControl $158E / $1595 | DFSMPH / DFSMPL | $A1 / $A8 | $A2 / $A8 | $2D / $61 | **применить** | равно FCC механике: взять значение FCC автомата |
| Idle target in P/N (automatic) or always (manual), rpm at coolant $6E / $7F / $92 / $B1 / $CD | IdleTargetRpm | AISPN | 1176 / 1102 / 1034 / 933 / 840 | 1000 / 904 / 863 / 840 / 840 | 1000 / 904 / 880 / 840 / 840 | **оставить** | отличается от FCC механики: перекалибровано для 1998–99 (на полностью прогретом ХХ равен) |
| Idle target in gear (automatic), rpm at coolant $6E / $7F / $92 / $B1 / $CD | IdleTargetRpmDrive | AISCLD | 1048 / 952 / 840 / 840 / 840 | 1096 / 1000 / 905 / 749 / 608 | 904 / 840 / 840 / 840 / 840 | **оставить** | отличается от FCC механики: перекалибровано для 1998–99 (на полностью прогретом ХХ равен) |
| Decel cut: resume rpm against coolant | Tab2D_15CC/15C0, 15E4/15D8 | DFRPM1 | $1C / $1F (field-duty tables) | $1F..$1C | $1F..$1C | **оставить** | FCC механика и автомат равны |
| Idle spark against coolant | no counterpart found | IDLADV / IDLAD2 / IDLADR | - | IDLAD2 off | IDLAD2 on, breakpoint $7D | **оставить** | в семействе C нет такой таблицы; нужен разбор обоих алгоритмов |

Применено в MIX-SOHC-MP-EGR-ATX: $158E = $2D, $1595 = $61

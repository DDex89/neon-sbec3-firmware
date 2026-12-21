# Material moved from other repositories / Материалы, перенесённые из других репозиториев

## English

Since 2026-12-21 this repository holds the analysis of the original SBEC3 firmware and the CPU16
emulator work. Material on the original firmware that was kept in other repositories is copied here.
Improvements stay where they were made (ReCore: Spark V2, DinoFuel, targets).

### From ECU-Test-Bench (private) at `111bf8121038b48e3d70daafe0e1c80c2b580583`

[ETB_20261221.json](ETB_20261221.json) lists each of the 484 files: destination, source path,
source Git blob, SHA-256, size and owner group. Files were copied without the history of the private
repository. Every copied blob is identical to the source blob. `.gitattributes` in both folders keep
the bytes unchanged on any checkout.

| Folder | Files | Content | Group |
|---|---|---|---|
| [emulator/](../../emulator/) | 455 | CPU16 emulator runs and traces (`validation/`), regression scripts (`tools/`), qualification notes (`profiles/`), recovered group 05 archives | 05 |
| [research/](../../research/) | 29 | B04 ADC model and observations, group 04 recovered evidence, SBEC3 temperature and TPS notes, relay sequence | 04, others unassigned |

Inside each folder the ECU-Test-Bench layout (`validation/`, `tools/`, `profiles/`) is kept so the
97 relative links between the copied files still work. The split into `core/`, `peripherals/` and
`tests/` is left to group 05 after a dependency check. The CPU16 core stays in `tools/cpu16sim.py`,
where ECU-Test-Bench and ReCore pin it.

The copied regression scripts take the path of the CPU16 source as an argument and check its blob;
use the pins in each script, not this branch, to rerun historical results.

Not moved: material shared between FCC and SBEC3 (sensor and unit crosswalks, B04/F02 notes,
NEON_420A synchronisation) stays in ECU-Test-Bench. One copied link points there:
`research/profiles/NEON_SBEC3_RELAY_SEQUENCE.md` → `profiles/NEON_420A_CANDIDATE_01.md` in
ECU-Test-Bench. Coordination files, the research register and the bench hardware also stay there.

The owner accepted this transfer on 2026-12-22 and both branches were fast-forwarded (neon main f98329e, ReCore dinofuel-128k 4837b9e). The source files remain in ECU-Test-Bench as historical copies; new work goes here.

### From ReCore (private), branch `dinofuel-128k` at `a92087f769707e9f52d341dcc1f5b2706e021be2`

Stock analysis that was written only in ReCore was merged into the existing documents here; Spark V2,
DinoFuel and target material stays in ReCore.

| Destination | Moved |
|---|---|
| fault-bitmap-audit, fuel-pulse, sci-obd-128k, calibration, eeprom-128k-audit (EN/RU) | "Documentation audit checklist (TODO 118–120)" sections |
| docs/ru/eeprom-128k-audit.md | Russian translation of the group 03 deferred checklist, three 05269854 paragraphs; table cursor named EepromReadbackTableOffset (EN too) |
| docs/en/sci-obd-128k.md, docs/ru/sci-obd-128k.md | Stock SCI commands $26 (memory read), $2B/$2C (unlock), $1F (RAM write) |
| docs/en/ram-map-128k.md, docs/ru/ram-map-128k.md | Read/write counts after the CLR/CLRW correction (2026-12-19) |
| docs/ru/ram-audit-progress.md | MisfireSegmentStore nesting result (2026-12-19) |
| [TODO.md](../../TODO.md) | Stock tasks from the ReCore TODO |
| docs (17 files) | Links and run instructions point to research/audits/stock; links pinned to a ReCore commit stay |

28 stock audit scripts moved from ReCore `patches/spark/v2/` to [research/audits/stock/](../../research/audits/stock/)
(owner decision 2026-12-21), listed with source blobs in [RECORE_20261221.json](RECORE_20261221.json).
They are copied unchanged except the usage line of `stock_sci_memory_read_audit.py`; the three
`tools/stock_05269854_*_audit.py` were already here and identical. Run them from the root of this
repository with the ROMs in `roms/`; all 31 give the same output as in ReCore (2026-12-21, local).
ReCore loads the pinned copies from here for its Spark V2 checks (`tools/neon_stock.json` there).
Six stock audits stay in ReCore because they depend on Spark V2 analyses: cell stack provenance,
closed-loop gate, EGR RAM domain, O2 closed-loop alias, ROM table store, speed control Y frame.


## Русский

С 21.12.2026 в этом репозитории находятся разбор оригинальной прошивки SBEC3 и работа по эмулятору
CPU16. Материалы по оригиналу, которые лежали в других репозиториях, скопированы сюда. Улучшения
остаются там, где сделаны (ReCore: Spark V2, DinoFuel, targets).

### Из ECU-Test-Bench (приватный), коммит `111bf8121038b48e3d70daafe0e1c80c2b580583`

В [ETB_20261221.json](ETB_20261221.json) для каждого из 484 файлов указаны: куда скопирован, исходный
путь, Git blob источника, SHA-256, размер и группа-владелец. Файлы скопированы без истории приватного
репозитория. Каждый скопированный blob совпадает с исходным. `.gitattributes` в обеих папках не дают
менять байты при любом checkout.

| Папка | Файлов | Содержимое | Группа |
|---|---|---|---|
| [emulator/](../../emulator/) | 455 | Прогоны и следы эмулятора CPU16 (`validation/`), регрессионные скрипты (`tools/`), заметки по квалификации (`profiles/`), восстановленные архивы группы 05 | 05 |
| [research/](../../research/) | 29 | Модель АЦП B04 и наблюдения, восстановленные доказательства группы 04, заметки SBEC3 по температуре и TPS, последовательность реле | 04, остальные без группы |

Внутри каждой папки сохранена раскладка ECU-Test-Bench (`validation/`, `tools/`, `profiles/`), чтобы
97 относительных ссылок между скопированными файлами продолжали работать. Разделение на `core/`,
`peripherals/` и `tests/` остаётся группе 05 после проверки зависимостей. Ядро CPU16 остаётся в
`tools/cpu16sim.py`: на этот путь завязаны ECU-Test-Bench и ReCore.

Скопированные регрессионные скрипты принимают путь к исходнику CPU16 аргументом и проверяют его blob;
для повтора исторических результатов используйте закрепления в самом скрипте, а не эту ветку.

Не перенесено: общие материалы FCC и SBEC3 (сопоставления датчиков и единиц, заметки B04/F02,
синхронизация NEON_420A) остаются в ECU-Test-Bench. Одна скопированная ссылка ведёт туда:
`research/profiles/NEON_SBEC3_RELAY_SEQUENCE.md` → `profiles/NEON_420A_CANDIDATE_01.md` в
ECU-Test-Bench. Файлы координации, реестр исследований и аппаратная часть стенда тоже остаются там.

Владелец принял перенос 22.12.2026, обе ветки слиты перемоткой (neon main f98329e, ReCore dinofuel-128k 4837b9e). Исходные файлы остаются в ECU-Test-Bench как исторические копии; новая работа ведётся здесь.

### Из ReCore (приватный), ветка `dinofuel-128k`, коммит `a92087f769707e9f52d341dcc1f5b2706e021be2`

Разбор стока, записанный только в ReCore, влит в существующие документы здесь; материалы Spark V2,
DinoFuel и targets остаются в ReCore.

| Куда | Что перенесено |
|---|---|
| fault-bitmap-audit, fuel-pulse, sci-obd-128k, calibration, eeprom-128k-audit (EN/RU) | Разделы «Чек-лист ревизии документации (TODO 118–120)» |
| docs/ru/eeprom-128k-audit.md | Перевод отложенного чек-листа группы 03, три абзаца про 05269854; курсор таблицы назван EepromReadbackTableOffset (и в EN) |
| docs/en/sci-obd-128k.md, docs/ru/sci-obd-128k.md | Стоковые команды SCI $26 (чтение памяти), $2B/$2C (разблокировка), $1F (запись в RAM) |
| docs/en/ram-map-128k.md, docs/ru/ram-map-128k.md | Число чтений и записей после исправления CLR/CLRW (19.12.2026) |
| docs/ru/ram-audit-progress.md | Результат по вложенности MisfireSegmentStore (19.12.2026) |
| [TODO.md](../../TODO.md) | Задачи по стоку из TODO ReCore |
| документы (17 файлов) | Ссылки и команды запуска ведут в research/audits/stock; ссылки, закреплённые на коммите ReCore, оставлены |

28 стоковых проверок перенесены из ReCore `patches/spark/v2/` в [research/audits/stock/](../../research/audits/stock/)
(решение владельца 21.12.2026); список с исходными blob — в [RECORE_20261221.json](RECORE_20261221.json).
Скопированы без изменений, кроме строки запуска в `stock_sci_memory_read_audit.py`; три
`tools/stock_05269854_*_audit.py` здесь уже были и совпадают. Запускать из корня этого репозитория с
ROM в `roms/`; все 31 дают тот же вывод, что в ReCore (21.12.2026, локально). ReCore подключает
закреплённые копии отсюда для своих проверок Spark V2 (`tools/neon_stock.json` там). Шесть стоковых
проверок остаются в ReCore, потому что зависят от анализов Spark V2: происхождение кадра стека ячеек,
условие замкнутого контура, домен RAM EGR, псевдонимы O2 в замкнутом контуре, запись таблиц ROM,
кадр Y регулятора скорости.

# 05269854: generated XDF candidate (2026-12-22)

[Candidate](../research/05269854-generated-candidate.xdf) built with `tools/xdf.py` from the source
and annotations of 05269854, plus the 28 tables of the exact-ROM geometry manifest
([discovery 24](05269854-calibration-discovery-24-geometry.json)) that the generator does not find,
added as raw `Unidentified_<address>` tables with the manifest geometry. The published
[xdf/05269854.xdf](../../xdf/05269854.xdf) (37 entries) is unchanged; this candidate is not approved
for flashing.

| Check | Result |
|---|---|
| All 37 published entries | present at the same address with the same title and description |
| `tools/research_xdf_full_geometry_05269854.py` | 347 of 347 manifest tables match; fails only on three extra tables (below) |
| `tools/research_xdf_envelope_05269854.py` | no errors |
| `tools/xdfcheck.py build/05269854.bin` | 427 elements; 28 errors, all "no calibration item of this name" for the 28 manifest tables that `tools/caltables.py` does not discover |

Open before it can replace the published XDF:

1. **$119A.** The generator names a 10-byte `EventCorrSequenceA` at $119A; the manifest has a
   word-step table there (header $119A, three bytes at $119B). Both are in the candidate and overlap;
   read the code that uses $119A and keep one.
2. **Tables outside the manifest.** `KnockRpmSteps` ($1C75) and `FaultTable` ($3505) are not in the
   2D-table manifest, so the strict geometry check counts them as extra; extend the manifest or the
   check, or keep them out of the research comparison.
3. **Generator gap.** Teach `tools/caltables.py` the word-step and short 2D forms of the 28 manifest
   tables, so `xdfcheck` knows them (the groups' review describes the 14-instruction backward walk).
4. **TunerPro.** Open the candidate in TunerPro and compare a few edited cells with `tools/fixsum.py`.

# 05269854: сгенерированный кандидат XDF (22.12.2026)

[Кандидат](../research/05269854-generated-candidate.xdf) собран `tools/xdf.py` из исходника и аннотаций
05269854; добавлены 28 таблиц из манифеста геометрии на точном ROM
([discovery 24](05269854-calibration-discovery-24-geometry.json)), которые генератор не находит, —
как сырые таблицы `Unidentified_<адрес>` с геометрией из манифеста. Опубликованный
[xdf/05269854.xdf](../../xdf/05269854.xdf) (37 элементов) не изменён; кандидат не одобрен для прошивки.

| Проверка | Результат |
|---|---|
| Все 37 опубликованных элементов | на месте, по тем же адресам, с теми же названиями и описаниями |
| `tools/research_xdf_full_geometry_05269854.py` | совпадают 347 из 347 таблиц манифеста; не проходит только из-за трёх лишних таблиц (ниже) |
| `tools/research_xdf_envelope_05269854.py` | ошибок нет |
| `tools/xdfcheck.py build/05269854.bin` | 427 элементов; 28 ошибок, все «нет калибровки с таким именем» для 28 таблиц манифеста, которых не находит `tools/caltables.py` |

Что осталось до замены опубликованного XDF:

1. **$119A.** Генератор называет здесь 10-байтовую `EventCorrSequenceA`, в манифесте — таблица с
   пошаговым заголовком (заголовок $119A, три байта с $119B). В кандидате есть обе, и они
   перекрываются; прочитать код, который использует $119A, и оставить одну.
2. **Таблицы вне манифеста.** `KnockRpmSteps` ($1C75) и `FaultTable` ($3505) не входят в манифест
   2D-таблиц, поэтому строгая проверка считает их лишними; расширить манифест или проверку либо не
   включать их в исследовательское сравнение.
3. **Пробел генератора.** Научить `tools/caltables.py` пошаговым и коротким 2D-формам этих 28 таблиц,
   чтобы `xdfcheck` их знал (в обзоре групп описан обратный проход длиной 14 команд).
4. **TunerPro.** Открыть кандидат в TunerPro и сверить несколько изменённых ячеек с `tools/fixsum.py`.

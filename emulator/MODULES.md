# CPU16 emulator — module map / карта модулей эмулятора CPU16

## English

Core (stays in `tools/`): `cpu16.py` (decoder and assembler, imported by 107 scripts), `cpu16sim.py` (CPU simulator, 158), `cpu16frames.py` (exception frames, 61), `cpu16_isa.json` (opcode table). ECU-Test-Bench and ReCore pin `tools/cpu16sim.py` by path and blob, and ReCore loads the neon stock audits that import it from here, so the core is not moved into `emulator/core` (dependency check 2026-12-22, group 05 task done by the owner's assistant). `cpu16sim.py` models the CPU only; the on-chip modules (SIM, GPT, QSM, ADC) are modelled inside the individual audits and the copied bench tests. A shared `peripherals` module does not exist yet; building it is a code change that needs its own qualification and is left open.

## Русский

Ядро (остаётся в `tools/`): `cpu16.py` (декодер и ассемблер, его импортируют 107 скриптов), `cpu16sim.py` (симулятор процессора, 158), `cpu16frames.py` (кадры исключений, 61), `cpu16_isa.json` (таблица команд). ECU-Test-Bench и ReCore закрепляют `tools/cpu16sim.py` по пути и blob, а ReCore загружает отсюда стоковые проверки, которые его импортируют, поэтому ядро не переносится в `emulator/core` (проверка зависимостей 22.12.2026, задача группы 05, выполнена по поручению владельца). `cpu16sim.py` моделирует только процессор; модули кристалла (SIM, GPT, QSM, ADC) моделируются внутри отдельных проверок и скопированных тестов стенда. Общего модуля `peripherals` пока нет; его создание — изменение кода, которому нужна своя квалификация, оставлено открытым.

### Core / ядро

[`cpu16.py`](../tools/cpu16.py), [`cpu16_isa.json`](../tools/cpu16_isa.json), [`cpu16frames.py`](../tools/cpu16frames.py), [`cpu16sim.py`](../tools/cpu16sim.py)

### Regression tests in tools/ / регрессии в tools/ (11)

[`cpu16_alu8_exhaustive.py`](../tools/cpu16_alu8_exhaustive.py), [`cpu16_alu_regression.py`](../tools/cpu16_alu_regression.py), [`cpu16_memory_regression.py`](../tools/cpu16_memory_regression.py), [`cpu16_nominal_reference_accounting.mjs`](../tools/cpu16_nominal_reference_accounting.mjs), [`cpu16_nominal_reference_accounting_test.mjs`](../tools/cpu16_nominal_reference_accounting_test.mjs), [`cpu16_reference_document_parity.mjs`](../tools/cpu16_reference_document_parity.mjs), [`cpu16_reference_document_validator.mjs`](../tools/cpu16_reference_document_validator.mjs), [`cpu16_reference_document_validator.py`](../tools/cpu16_reference_document_validator.py), [`cpu16_rmw_halfcarry_regression.py`](../tools/cpu16_rmw_halfcarry_regression.py), [`cpu16_shift_mul_regression.py`](../tools/cpu16_shift_mul_regression.py), [`cpu16_transfer_exchange_regression.py`](../tools/cpu16_transfer_exchange_regression.py)

### Tests and probes copied from the bench / тесты и зонды со стенда (15)

[`cpu16_nominal_alu_regression.py`](tools/cpu16_nominal_alu_regression.py), [`cpu16_nominal_completion.py`](tools/cpu16_nominal_completion.py), [`cpu16_nominal_completion_smoke.py`](tools/cpu16_nominal_completion_smoke.py), [`cpu16_nominal_completion_test.py`](tools/cpu16_nominal_completion_test.py), [`cpu16_nominal_division_conversion_regression.py`](tools/cpu16_nominal_division_conversion_regression.py), [`cpu16_nominal_numeric_arithmetic_regression.py`](tools/cpu16_nominal_numeric_arithmetic_regression.py), [`cpu16_nominal_numeric_arithmetic_replay.py`](tools/cpu16_nominal_numeric_arithmetic_replay.py), [`cpu16_nominal_report_aggregate.mjs`](tools/cpu16_nominal_report_aggregate.mjs), [`cpu16_nop_ccr_regression.py`](tools/cpu16_nop_ccr_regression.py), [`cpu16_ordinary_call_ccr_regression.py`](tools/cpu16_ordinary_call_ccr_regression.py), [`cpu16_ordinary_nominal_immediate_regression.py`](tools/cpu16_ordinary_nominal_immediate_regression.py), [`cpu16_ordinary_nominal_register_regression.py`](tools/cpu16_ordinary_nominal_register_regression.py), [`cpu16_ordinary_nominal_trace_regression.py`](tools/cpu16_ordinary_nominal_trace_regression.py), [`cpu16_q02_nominal_index_regression.py`](tools/cpu16_q02_nominal_index_regression.py), [`cpu16_register_retirement_regression.py`](tools/cpu16_register_retirement_regression.py)

### Evidence / доказательства

[`validation/`](validation/) (runs and archives), [`profiles/`](profiles/) (qualification notes).

# Group 04 — B04 D/E/F/G early Reset QSPI and first complete Main
Date: 2026-12-19 (Asia/Jerusalem). Status: CANDIDATE_SCOPED_PASS; controls retain expected bounded waits. Firmware and Group05 core unchanged.

## Provenance
Stock constructor `DDex89/neon-sbec3-firmware@5727a09a52372e7e90ea4d02606fefc776e0c22f`; Group04 branch `ecu/04-sbec3-stock-b03-b04`, prior head `d7021fac1308232af6a1108d305d3bbd96bbaca4`. Prior reset/restore audit is in docs/evidence/b04-sibling-g05-reset-main-2026-12-18.
G05 candidate unchanged: DDex89/ECU-Test-Bench `bf6a804c0e9af3b5ea749ce8025ea31cb3d4ba02`, archive `validation/nominal_2026-12-18/cpu16_coordinator_auto_iack01/original_archive/05_CPU16_COORDINATOR_AUTO_IACK01_NATIVE_20261218.zip`, archive SHA256 `ae7c02999ccef7b735241aca2ebfb582e92fed769d60215e6c6c1f55c4bcc1d3`, blob `060141849eca2383247771cbb2935a2f1ae80876`. Candidate runner from prior stage included unchanged, verifies four core file hashes and exact ROM images; early and Main scripts pin/reuse it. Third-party CPU source is not copied into this evidence.
Build the four ROMs with stock `python tools/build.py 05269833AH 05269833AI 05293190AC 05032017AA`. All four binaries independently hash-gated again by the runners and verifier.

## Early QSPI
Actual full Reset runs, no snapshot reuse: four early transfers on warm, seven on nominal cold, per variant. SPCR1 SPE writes start transfers. For each nominal ordinal we delay 1 or 254 polls (successful), or withhold readiness for 255 polls (timeout). Also nominal and all-early-timeout controls per ROM and mode. A failing first multi-byte read suppresses the next transfer, so cold all-timeout has six actual transfers. Native QspiWaitIdle polling, accumulator return (0xff through 1 or 0), timeout branch, status flags, destination bytes, original ROM and first Main endpoint asserted.
| Family | ROM | Warm cases | Cold cases | Total | Main PC |
|---|---|---:|---:|---:|---|
| D | 05269833AH | 14 | 23 | 37 | 0x0DCA6 |
| E | 05269833AI | 14 | 23 | 37 | 0x0DC18 |
| F | 05293190AC | 14 | 23 | 37 | 0x0DC36 |
| G | 05032017AA | 14 | 23 | 37 | 0x0DC50 |
| Total | | 56 | 92 | **148/148** | |

148 cases = 8 nominal + 88 delayed ready + 44 single timeout + 8 all-early-timeout. 860 observed early transfers, 84 failed transfers, 7,417,376 actual CPU steps. EEPROM table restoration remains nominal in this experiment. Successful delayed transfers have bit-identical RAM at Main relative to corresponding nominal; 254 withheld polls still succeed on the 255th, 255 withheld polls reach native timeout. Native QspiWaitIdle asserts HwErrorFlags.1, but in **20/44** single early timeout cases the flag has been cleared by the subsequent Reset initialization before Main; the remaining **24/44** retain it. Warm ordinal 0 and cold ordinals 0–3 clear it; the later three per mode retain it. All eight all-early-timeout cases retain it. This is observed firmware behavior for zero/invalid-checksum fixtures, not a diagnosis of physical devices.

Cold EepromReadStartup return before the main restore table: nominal synthetic bytes `29 4E 73 98 BD E2 07 2C`; first 4-byte timeout leaves all eight zero and skips second read; second 4-byte timeout leaves first four and last four zero. Status-read timeout allows continuation under default retained RR1 status zero; behavior is NOT claimed for other RR1 status values. Early RX bytes latch only on successful modeled transfers; failed transfers retain old values. All later default MMIO semantics as in previous reset audit.

## First full Main pass — explicit PIT/ADC fixture
Use opt-in G05 RawFrameCPU, including raw JSR/RTS and accepted IRQ frame model, not base CPU call frame shortcuts. Start at ordinary Reset vector with the same zero RAM warm/cold seeds. No interrupts scheduled during Reset. No writes forcing loop/PIT counters, no direct calls to PIT ISR, no edits to registers, ROM or RAM after Reset entry. Native firmware configures PICR=0x0338, PITR=7; derive handler from actual ROM vector 0x38 (D 0x827A, E/F/G 0x8344). After first Main, inject already accepted PIT IRQ only when level 3 > current IPL and no handler active. Logical instruction-boundary periods 256, 1024, 4096; pending events coalesce, no nested injection. These periods are **not** simulated hardware time; no claim of real PIT interrupt recognition, IACK arbitration, latency, GPT advancement, QSPI async IRQ, CAN/CCD/PCI, ADC conversion timing or physical actuators. 
First fixture has previous immediate ADCSTAT high-byte ready but no CCF0 low-byte ready. It stops at firmware CamSensorMonitor ADCSTAT_L bit 0 poll (D 0x23916, E 0x23ACE, F 0x23AE0, G 0x23AE6) for all 32 cases, including those with PIT scheduling; no interpreter failure. Updated fixture supplies CCF0 only after a native ADCTL1_L write: synthetic immediate completion, not actual ADC timing model. With CCF0 but no IRQ, all eight controls reach native loop pacing wait where LoopTickCounter must become >=14. No forced counter increment.

| Fixture | Main cases | Outcomes |
|---|---:|---|
| CCF0 absent, with/without PIT | 32 | bounded ADC poll, expected |
| CCF0 present, PIT absent | 8 | bounded loop pacing wait, expected |
| CCF0 present, PIT scheduled | 24 | **24/24 return to Main**, native counter reset and SP F:8FFE |

All 24 successful first passes execute native PIT handlers and RTI; 668 completed IRQs, 495 completed IRQs in negative controls, **1163** total verified IRQ returns. At each RTI compare PC/CCR/D/E/X/Y/Z/S/K with pre-injection context and check native counter delta (0 or 1); verify final PIT count. 4,577,407 actual steps after first Main and 3,146,704 Reset-to-Main steps across these 64 independent runs. Together 148+64=212 scenarios, **15,141,487** CPU steps (excludes explorations). The earlier exploratory harness tried to access stack through reg20('S'); corrected to explicit SK:SP for all final run logs. All final stderr empty. Full Main return means next iteration entry, no second iteration or hardware claim.

## Reproduce
From evidence directory with Python 3 assertions enabled, extracted pinned G05 archive, and hash-matching constructed ROMs:
```sh
for rom in 05269833AH 05269833AI 05293190AC 05032017AA; do
  python stock_b04_early_qspi.py /path/to/stock /path/to/g05 "$rom" > "$rom.jsonl" 2> "$rom.stderr"
  python stock_b04_first_main_pit_control.py /path/to/stock /path/to/g05 "$rom" > "main_$rom.jsonl" 2> "main_$rom.stderr"
  python stock_b04_first_main_pit.py /path/to/stock /path/to/g05 "$rom" > "ccf_$rom.jsonl" 2> "ccf_$rom.stderr"
done
python verify_early_main.py . /path/to/stock/build > summary.json
sha256sum -c SHA256SUMS.txt
```
The independent verifier checks every early poll delay/timeout, destination digest from actual ROM table, error clearance and preservation, the ADC poll opcode, vector and returned interrupt context, native counter increments and endpoints; all results in JSONL.

## Handoff / remaining
Main first logical iteration closed for D/E/F/G under synthetic immediate ADC + accepted PIT only. Next: repeat several Main iterations and vary sensor profiles through actual conversion inputs, test bounded IRQ schedules with explicit QSPI asynchronous completion and failure, then integrate current Group05 scheduler capability without overstating coverage. Prior Family C rekey/restore evidence remains separate. No changes to other groups.

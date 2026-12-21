# Group 03 — Scheduled PIT and test SCI interrupt source

Base cfd6732483970e8e16dcab5b4904c7f9f2d1864f. The stock fixture schedules GPT and PIT only. A short control on each stock ROM runs two 200000-clock windows after boot with no input. A separate session uses the same scheduler and a local peripheral adapter. The adapter defers to existing pending interrupts, uses QILR and QIVR, checks the CPU mask and receive/transmit enables, and supplies register data for Mode 02 PID 02 frame zero. The normal scheduler enters the ROM vector and executes RTI. No direct ReportFault, ObdRequest or SciInterrupt calls. No emulator core changes.

The test supplies state-dependent line samples at ObdRequest entry and emulated status/data bytes. The 16000-clock minimum spacing between injected interrupts is a test choice. The first response byte is written by firmware before transmit interrupts. No independent serial clock, electrical bus, exact baud timing, arbitration under contention or real hardware validation. The default fixture has no crank edges.

Initial evidence in originals/G03_IRQ18_INITIAL.json preserves a failed empty-frame assumption on four ROMs with unpaced events. The repeat records capture entries, frame owner and priority at each interrupt, compares the transmitted bytes with the exact ROM table and verifies the additive checksum. The four initial failures are excluded from the final check count.

Run from repository root with python tools/qualification/run_group03_irq18.py --rom-dir ROM_DIR --out result.json. The archived initial script can be reproduced from the qualification directory with its original relative input directories. Historical native coverage stays 417. No incremental qualification.

Final 60/60 checks across five control and five adapted runs.

|ROM|PIT returns (adapted)|SCI returns|Owner|Reply hex|
|---|---:|---:|---:|---|
| 04887050 | 2595 | 16 | 18 | 486b4042020004437e |
| 04887051 | 2595 | 16 | 18 | 486b4042020004437e |
| 05269854 | 2595 | 16 | 0 | 486b40420200000037 |
| 05293013AC | 2595 | 16 | 183 | 486b404202001495e0 |
| 05293014AC | 2595 | 16 | 183 | 486b404202001495e0 |

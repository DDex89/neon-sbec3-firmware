# Group 03 — ROM-PROFILE-12 exact FaultTable consumer

2026-12-18. Inspected branch HEAD `4e08e732ffba2df8aac7c166a94ad2f4d698278d`. This independently qualifies the consumer of the prior ROM-PROFILE-06 fault-table delta; no dependency on the longer ADC run.

All five digest-matched owner ROMs, freshly naturally booted to their own MainLoop entry before each case. Controlled routine invocation sets only the argument Y/YK to the exact own ten-byte FaultTable row and uses the existing CPU16 synthetic call harness to execute ReportFault. No ROM patch, fault-bit RAM seed, forced option, or scheduler clock advance; subsequent calls in each case retain prior RAM state. The harness is not a naturally triggered fault monitor.

| Fault row / DTC | Threshold | 04887050 | 04887051 | 05293013AC | 05293014AC | 05269854 |
|---|---:|---|---|---|---|---|
| 96 / P1698 | 1 | C3 | 03 | 03 | C3 | 03 |
| 114 / P1899 | 1 | C3 | 03 | 03 | C3 | 03 |
| 137 / P0700 | 1 | C3 | 03 | 03 | C3 | 03 |
| 139 / P1487 | 27 | C3 | 03 | 03 | C3 | 03 |
| 152 / P0703 | 1 | C3 | 03 | 03 | C3 | 03 |
| 33 / no P-code (control) | 1 | 83 | 83 | 83 | 83 | 83 |
| 19 / P0203 (control) | 14 | C3 | C3 | C3 | C3 | C3 |
| 65 / P0154 (control) | 1 | 03 | 03 | 03 | 03 | 03 |

- Attribute bit 7 gates actual ReportFault entry execution (family A entry $1BD48, family B $1E68C). With 03, every tested call returns carry clear after seven instructions and makes no non-stack writes.
- With C3, the firmware accumulates pending counts if threshold >1. Before threshold, active/latched bits remain clear and carry is clear. At threshold it sets the own active/latched bits, sets carry, updates the fault list, increments MilFaultCount once, and reaches its own FreezeFrameCapture ($1F85A / $1F904); the freeze-frame fault ID and diagnostic update bit are verified.
- Attribute 83 control takes the enabled path but does not increment the MIL counter or request freeze frame. Duplicate enabled calls return carry set without non-stack writes or functional state change. P1487 exercises 26 pending calls, the 27th threshold call, and one duplicate.
- **615/615 PASS**, 40 fresh booted cases, 275 routine calls. Eight rows for each of five exact ROMs. Prior exploratory run 495/495 excluded; every raw call observation and starting state matched on repeat. No additive historical native coverage: 417 remains the historical reconciled count; full runtime profiles qualified = 0.
- These are real executed firmware instructions in the CPU16 model, not proof of naturally arising DTCs, physical MIL output, CAN/CCD behavior, or actual vehicle fault applicability. No changes to ROM, simulator, loader, or sibling interpretation.

| ROM | Checks | Calls |
|---|---:|---:|
| 04887050 | 126/126 | 55 |
| 04887051 | 121/121 | 55 |
| 05293013AC | 121/121 | 55 |
| 05293014AC | 126/126 | 55 |
| 05269854 | 121/121 | 55 |

- [GROUP03_PROFILE_FAULT_CONSUMER_20261218_165003_002747Z.zip](originals/GROUP03_PROFILE_FAULT_CONSUMER_20261218_165003_002747Z.zip) — SHA-256 `633d58c3166abfe688908324f76ad8cbb558f3fdc4fd7e7259b3056484884b58`; internal CRC/SHA-256 verified.
- [ROM-PROFILE-12-fault-table-consumer-2026-12-18.json](ROM-PROFILE-12-fault-table-consumer-2026-12-18.json)
- Replay: `python tools/qualification/run_group03_profile_fault_consumer.py --rom-dir PATH --out PATH` or `--owner-search`.

Next: follow natural monitor paths for these five changed rows and correlate actual call sites and gating. Do not infer MIL physical output or experimentally alter customer/owner ROMs.

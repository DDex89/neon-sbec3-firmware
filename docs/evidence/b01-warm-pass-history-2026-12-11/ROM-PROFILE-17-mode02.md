# Group 03 — Mode 02 SCI exchange

Two controlled CPU16 runs from stock boot on five ROMs produced byte-identical trace.json files. Each run has 264 cases per ROM (1320 total). The repeat adds no coverage. Both archives and the trace digest are listed in [the verification receipt](ROM-PROFILE-17-mode02.json).

The harness samples the slow address input via IoStatus0B bit 5, supplies SCI status/data and invokes ObdRequest and SciInterrupt using the raw call harness. The firmware moves SciTimer from its post-boot value 1 to 13 in 1266 service calls with address 33 hex and handshake 55 08 08 F7 CC. No host timer or battery override in these runs. The initial trial with forced timer and the shorter pilot are excluded. Faults are populated by direct ReportFault calls after an empty-frame query. PIT and SCI interrupts are not scheduled naturally. Physical timing, line levels, vehicle applicability and transport remain unqualified.

Each ROM responds to PID 00, 02–07, 0B–0D in the 00–FF sweep. Support mask 7E380000. The other 246 values generated no response. Invalid checksum, nonzero frame, source EF, wrong header, short request and a repeated high PID also elicited no transmission. The next valid request recovered. Twelve responses including empty and recovery produced 104 bytes per ROM. Receive buffers, dispatch entry for replies, transmit buffer versus SCI writes, additive checksums and return to state 13 were checked.

| ROM | Mode 02 PID 02 response after competing reports |
|---|---|
| 04887050, 04887051 | 48 6B 40 42 02 00 04 43 7E |
| 05293013AC, 05293014AC | 48 6B 40 42 02 00 14 95 E0 |
| 05269854 | 48 6B 40 42 02 00 00 00 37 |

From the repository root run twice with distinct output names, then compare.

```sh
python tools/qualification/run_group03_obd_mode02.py --rom-dir ROM_DIR --out first.zip
python tools/qualification/run_group03_obd_mode02.py --rom-dir ROM_DIR --out second.zip
python tools/qualification/verify_group03_obd_mode02.py first.zip second.zip receipt.json
```

Historical coverage 417, incremental qualification 0, runtime-qualified profiles 0.

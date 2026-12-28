# emulator/peripherals.py qualification, 2026-12-28

The GPT, SIM, ADC and QSM models of `tools/crank_cam_fixture.py` (Bench) moved into
`emulator/peripherals.py` (owner yes, 2026-12-28). The same commands ran in two worktrees: the
commit before the change (0a813c02) and the change. Each command's stdout, stderr, JSON result and every
file it rewrote were compared byte for byte.

| Run | Command (tree root, build/ from `tools/build.py`, roms/ linked) | Result |
|---|---|---|
| f1 | `crank_cam_fixture.py build/04887050.bin --rpm 150,800,3000,7000 --starts 0,500 --cycles 6 --json` | identical |
| f2 | `crank_cam_fixture.py build/05269854.bin --rpm 300,3000 --starts 0 --cycles 6 --timing rm --json` | identical |
| f3 | `crank_cam_fixture.py build/05293013AC.bin --scenarios --check --json` | identical |
| f4 | `crank_cam_fixture.py build/04887050.bin --relays --check --json` | identical |
| f5 | `crank_cam_fixture.py build/05269854.bin --main --scenarios --only cam --json` | identical |
| i1 | `irq_timing_survey.py --rpm 800,3500,7200 --starts 0 --cycles 12 --json` | identical, docs/en|ru/irq-timing.md too |
| s1 | `spark_event_check.py --images 05269854,04887050 --rpm 800,6000 --ramps 1500-6000 --cycles 6 --ramp-cycles 12 --no-docs --json` | identical |
| p1 | `pit_tail_probe.py --images 04887050 --rpm 3000 --stock-rpm 3000 --starts 0 --cycles 8 --no-doc --json` | identical |
| a1 | `stock_05269854_idle_rate_audit.py` | identical |
| a2 | `stock_05269854_shutdown_audit.py` | identical |
| a3 | `stock_05269854_sri_audit.py` | identical |
| m1 | `sync_monitor_predecessor.py build/05269854.bin --cycles 100` | identical |
| b1 | `bench_io_report.py` | identical docs/en|ru/bench-io-128k.md (stdout names the tree path) |
| t1 | `research/tools/test_b04_adc_periodic_observers.py tools` | identical |
| t2 | `research/tools/test_b04_adc_shared_clock.py tools` | identical |
| t3 | `research/tools/test_b04_temperature_source.py tools/crank_cam_fixture.py` | identical |
| c1 | `calcheck.py build/04887050.bin` | identical |
| u1 | `emulator/tools/test_peripherals.py` (new; in CI) | 67 checks pass |

i1 and b1 rewrite their pages from a partial selection or from the generator alone, so those
pages differ from the committed ones in both trees alike; they were compared between the trees
and not kept. Longest run: f4 (10 to 18 min); the two trees partly ran at the same time on two cores, so
their wall times are not a speed comparison.

Not covered: the dated qualification scripts under `tools/qualification/`, which run old
commits of the fixture from their own copies, and ReCore, which pins
`tools/crank_cam_fixture.py` at commit 0191be759bb4 and is unaffected.

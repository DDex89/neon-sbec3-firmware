# MAIN-59 — independent unit-step convergence reference

2026-12-05. Mathematical continuation of the bounded-step topic in CAL49/53, without using the disputed Lookup2D excerpt. The synthetic model assumes a unit move toward a constant byte target when enabled and a hold otherwise. It is not a new verification of the stock routine, its actual enable condition, caller cadence, or persistence.

Enumerated all 65536 initial/target byte pairs for each of five synthetic enable schedules. Compared direct iterative updates with the closed form start + sign(target-start)*min(abs(target-start), number_of_enabled_updates). At each observed state checked byte bounds, step size, nonincreasing distance and hold when disabled. The four enabled schedules stop at the first target equality (with one observation for initial equality); the disabled schedule observes 16 ticks for every pair.

| Schedule | Pairs | Observations | Pairs reaching target | Maximum ticks to target |
|---|---:|---:|---:|---:|
| Always | 65536 | 5592576 | 65536 | 255 |
| Alternate | 65536 | 11119616 | 65536 | 509 |
| One in three | 65536 | 16646656 | 65536 | 763 |
| Four of eight | 65536 | 11022336 | 65536 | 507 |
| Disabled | 65536 | 1048576 | 256 (initial equality only) | Not applicable for unequal pairs |
| Total | 327680 | 45429760 | | |

Zero assertion discrepancies. The number of enabled updates needed for unequal initial and target values equals the absolute initial difference. Synthetic schedule ticks are not CPU cycles or milliseconds. No variable-target or physical retention claim. The same standalone JavaScript function was executed twice in the tool runtime and serialized into tools/adaptation_unit_step_reference.mjs, commit 18361e637d11f6cf291061609375390baf655e0d. Remote file fetched after publication; no separate Node CLI execution or local digest claimed. Repeated calculations not double-counted. No new CPU16 executions. Previously reported MAIN aggregate remains 1057600, not independently rerun here.

Lookup2D remains deferred. Actual runtime admission, remaining auxiliary functions, RAM ownership, adaptation lifecycle and physical qualification remain open. No ASM, FLASH, calibration, XDF, core, CI or hardware changes. B03/B04/S01 OPEN.

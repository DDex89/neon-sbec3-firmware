# MAIN-60 — independent variable-target tracking reference

2026-12-05. Continued MAIN-59 while preserving the owner's deferral of Lookup2D. Actual Node CLI v22.16.0, standalone synthetic mathematical model, no ROM or CPU16 execution. Syntax check and two executions exited 0. Repeat stdout byte-identical (cmp exit 0).

Let x and t be unsigned byte state and target, g in {0,1} a synthetic update permission. The model uses y=x+g*sign(t-x). The exact post-update absolute error is max(0,abs(x-t)-g). For consecutive targets u,t the triangle inequality gives abs(y-t)<=max(0,abs(x-u)+abs(t-u)-g). Applying this recurrence inductively gives a conservative sequence bound; the bound can be loose when target movement reduces error. For a common target and permission the update map is nondecreasing and nonexpansive in x, as verified by adjacent differences 0 or 1. These properties are mathematical only.

| Metric | Result |
|---|---:|
| State/previous-target/new-target/permission tuples | 33554432 |
| Adjacent-state comparisons (repeated across previous targets) | 33423360 |
| Tuples attaining the one-step triangle bound | 11315712 |
| Histories (6 profiles x 5 permissions x 256 initial values) | 7680 |
| Observations (512 synthetic ticks/history) | 3932160 |
| Bound violations or assertion discrepancies | 0 |

Worst final absolute error over the 256 initial states:

| Profile | All | Half | Third | Four of eight | None |
|---|---:|---:|---:|---:|---:|
| Constant | 0 | 0 | 0 | 0 | 128 |
| Ramp with wrap | 0 | 86 | 127 | 88 | 255 |
| Triangle | 0 | 112 | 147 | 114 | 254 |
| Stairs | 0 | 0 | 80 | 0 | 240 |
| Alternating extremes | 254 | 255 | 255 | 254 | 255 |
| Plateaus | 64 | 128 | 148 | 128 | 224 |

Synthetic ticks include disabled updates. Final errors depend on the chosen horizon and profiles; they are not universal bounds or production calibration errors. A fixed target converges under sufficient permitted updates (MAIN-59); a rapidly changing target need not converge. No physical rate or actual ECU permission condition inferred. Exhaustive one-step domain and exact tracking bound complete; further repeats of the same mathematical contract are not useful.

Published exact executed tools/adaptation_tracking_reference.mjs at b65d273e6118e9fb441d11cb697aba2fcab64543. Local Git blob a111541b0e1c3265ebb17340d052207fef0b8d7c matches independently fetched published blob. Local SHA-256 527c09b3d4f822a8bb502f15da876416d80dcfce2d8a33a8d8761515ae74b3b6. Both stdout SHA-256 c2eb3026a3235b22d20e7853e1b4ba3b34cd92e90eab7257c5a69db065c0bd1b. No repeated counts added.

Concurrent CAL71 report ee89f7cb8da230dd71e06dfe5ffd9bc4e2ebaf98 records scoped XDF checkout portability fix and synthetic Linux tests; native Windows behavior and integrated generation remain unqualified. Current local getent hosts github.com exit 2; git 2.47.3 ls-remote on public octocat/Hello-World exit 128, unable to resolve github.com. Connector functional. No conclusions about owner's PC or platform-wide DNS.

No new CPU16 executions; reported historical MAIN count remains 1057600. Lookup2D deferred; actual runtime admission, auxiliary routines, adaptation lifecycle, physical retention and B03/B04/S01 OPEN. No changes to ASM, FLASH, calibration, XDF content, core, CI or hardware. No CI invoked.

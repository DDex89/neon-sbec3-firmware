# MAIN-58 — exhaustive mathematical filter settling bounds

2026-12-05. Continued MAIN-57 with a standalone Node CLI execution, no CPU16 interpreter, ROM, production calibration, actual scheduler or hardware. Disputed Lookup2D remains deferred at owner direction.

For a fixed byte target and a positive coefficient, let d be the positive distance to the target fixed-point byte interval. The next distance is max(0,d-ceil(d/256)c). For minimum coefficient m, the worst variable-coefficient settling count is T_m(0)=0, T_m(d)=1+max(T_m(max(0,d-ceil(d/256)c))) over m<=c<=255. All positive successor distances are strictly smaller than d, so ascending dynamic programming exhausts the choices. A separate constant-coefficient recurrence uses c=m. The constant path is included among variable choices; the script checks that its count never exceeds the variable maximum.

| Metric | Result |
|---|---:|
| Tested minima | 255 |
| Positive distance/minimum states | 16,646,400 |
| Successor comparisons | 2,130,739,200 |
| Minima with a pointwise extra update | 245 |
| States with a pointwise extra update | 7,421,012 |
| Largest pointwise extra | 1 update |
| Disagreements between global maxima | 0 |

For all 255 minima, the maximum over initial distances of the variable-coefficient settling count equals the maximum for the corresponding fixed minimum coefficient. The two counts need not match at an individual distance; this occurs for approximately 44.58% of the tested positive-distance/minimum states. The eight sampled minima of MAIN-57 reproduce its reported results, including 20,712 affected distances for minimum 192. The domain contains zero additional delay for minima 1,2,4,8,16,32,64,128,254,255. The first recorded witness at minimum 3 and initial distance 264 is a constant path starting 264 -> 258 -> 252, versus a variable path starting 264 -> 256 (c=4), then c=3. The script verifies that the full witness paths have the predicted lengths.

Published exact executed source tools/filter_all_minima_reference.mjs at e56dc8e76a5acc917cffb44d3bfb03be81d365d6. Local Git blob e8e194955ef9c97215a063f104705af739953793 matches independently re-fetched published blob. Local SHA-256 c0ed05c333e239d34715d110d3ce3b85cfdcf9a2e38c934ea5a91762ad350bce; Node stdout JSON SHA-256 d7a1e826077806f7789bd616e9db520580d2308a1e3c2f85438fa3dba7fa1881. The JSON includes all 255 summary rows. No separate physical or instruction-level claim. Previous MAIN-57 domains overlap this expanded calculation and are not additive unique coverage.

Disposition: mathematical constant-target positive-coefficient settling domain complete. Actual timing/cadence, auxiliary routines, adaptation lifecycle and physical persistence remain open; do not count further repetitions of this model as firmware qualification. Reported earlier CPU16 aggregate remains 1,057,600. No ASM, FLASH, calibration, XDF, emulator, CI or hardware changes. B03/B04/S01 OPEN.

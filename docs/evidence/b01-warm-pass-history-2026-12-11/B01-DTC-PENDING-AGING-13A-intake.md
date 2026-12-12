# B01-DTC-PENDING-AGING-13A — owner-run intake, 2026-12-12

**6548/6548 directed offline routine executions PASS**, all four exact A/B ROMs, 1617 distinct input tuples per ROM (6468 ROM/input pairs), 108800 executed CPU instructions. **13A CLOSED** for the selected synthetic routine matrix. Natural foreground scheduling and aging remain OPEN. Additive independent full-history count 0: local B01 148, B02 269, total 417.

## Artifact identity

Archive B01_DTC_PENDING_AGING_13A_NATIVE_20261212_000710_497233.zip, 148445 bytes, SHA-256 3627a2fa1024222beb9eb7b9f17f77b068c0df4eebeff8c76292c51238c7013c.
- result.json: 52a185786fc862f5b23c67ed3933c7a4b6cf68c72d3d28c566e1435cd2c220f3
- full.log: 8f3409c87c0e7aaf874349d10b0a70819b9f58bdbbecf9e3e4b97f788ac6a342
- runner.py: 76044103451a06a51c62de102f3b6a0decebfea071c94b66cb478e673e174cf7; Git blob d67670bf9a56ad9783936b55d35883cf40460d6b
- base_runner.py: cfe2eb88eae9bbd5efdefcf6504c74ea8b115e0c734077338c514daa8a56d743; Git blob d6bffd9430d3c6cbb4c5c68e8383b094477ec845

Actual supplied ZIP inspected directly. CRC 4/4; declared SHA-256 3/3; both Python sources compile; computed runner Git blobs match published group tree eab1098c7a9e6f596f25842d8e7c19b7d468991c. All 6548 structured log test records exactly equal the JSON list. Independently recomputed simple state-transition reference, compared expected and observed values on every row; all 6548 agree. All recorded stack-restored flags true and write-address sets confined to the six pending bytes and synthetic call-frame locations. Recomputed 122 path/blob canonical manifest SHA-256 b5efc25ecb7a5edd4ddcbc695c43578df5c1e3095236e20bf371476d33d40975 matches the previously verified Stock pin 804af3afbc053940aba680dd3c234df2c558ce55. Owner WSL2 Python 3.14.4. Exact ROM identity verified by owner runner; ROM binaries absent from result ZIP. No independent ROM execution in intake.

## Results and counting

| ROM | Routine entry | Executions PASS | Distinct inputs | CPU instructions |
|---|---|---:|---:|---:|
| 04887050 | 1BA1A | 1637 | 1617 | 27200 |
| 04887051 | 1BA1A | 1637 | 1617 | 27200 |
| 05293013AC | 1E336 | 1637 | 1617 | 27200 |
| 05293014AC | 1E336 | 1637 | 1617 | 27200 |
| Total | | 6548 | 6468 | 108800 |

Per ROM: 1024 single-slot matrix rows, 100 dual-slot boundary rows, 512 work-age rows, one all-empty row. Twenty overlapping initial tuples per ROM across matrix categories (80 total repeated executions) are not new distinct states. 535 rows per ROM marked synthetic_edge by runner; this flag is not an exhaustive reachable-state classifier. All directed RAM seeds are synthetic, including unflagged rows.

## Qualified behavior

Occupied slot: counter decrements modulo 256; count 1 goes to zero and clears identifier, while seeded occupied/count-zero goes to FF without clearing identifier. Empty slot: its own counter unchanged, even for inconsistent seeded nonzero count. Other slot processed independently. Work-pair uses an incremented age against the actual row threshold 1B for both selected rows B7 and 33. Age 26->27 retains work ID; 27->28 exceeds threshold and clears both; age zero bypasses processing; age FE increments to FF and clears for threshold 27; seeded age FF wraps in register and bypasses store, thus retains original FF and work ID for these descriptors. These edge observations are not claims of naturally reachable firmware states.

## Remaining scope

13A qualifies unchanged routine execution with synthetic CPU.call frame, not MainLoop scheduling, hardware timing, peripheral interaction or arbitrary fault-table thresholds. Next 13B: observe actual naturally entered FaultPendingAge during stock foreground execution and capture caller, phase, pre/post slot states and actual decrement/expiry; distinguish no eligible invocation from a confirmed decrement. Reuse prior full-history evidence and do not count directed rows as independent full histories. Freeze-frame payload, physical EEPROM persistence and remaining individual profiles still OPEN. No stock code, calibration or emulator changes. Original ZIP retained outside Git; only evidence report published.

# B04-AH-CRANK-PURGE-20261210

## Scope and provenance

Group 04, SBEC3 stock B04 Family D, CPU16, original 05269833AH, 262144 bytes; SHA-256 `91cb7e264c3cc657153ccab9c8137ef2ae12d96ce5dae670ed29a4a3ed6af9da`. Git main checked at `443f7d9afa8c28fd87615e26b569e6d2b9f24ce8`; group branch `ecu/04-sbec3-stock-b03-b04` absent. Source Git blobs checked through connector: AH bank0 `25ed3adeccca9779e85bd9e87e071c8d08dcf107`, bank1 `b61a4450f992ff164565ce20ec731d156f476075`, bank3 `b4f982746784047e337ced96f13128df5242bd04`. Python 3.13.5; normalized Git blobs of local CPU16 core verified at execution: cpu16sim.py `6d3b53e241085d4f686af59a06cb5a3c05315d37`, cpu16.py `9da4a5068bda97cd35f7b0f7556c166edeee2085`, cpu16_isa.json `7cc7427ae08bd042e4ec007aab8f3458257d5742`.

Prior PRE-MAIN report and runner (1048 independent cases) and FINAL-COMPOSITION report and runner (56 cases) reopened. Reused as coverage references, not counted anew. New run intentionally overlaps the earlier table and wait slices to establish actual preserved-state composition across previously untested DB24–DB42. No rerun of prior independent matrices.

## Execution

528/528 PASS, process exit 0; no failed trial. One synthetic nominal stationary-engine RAM setup per case, starting at DB02; no additional state setup or routine replacement between checkpoints. 512 cases = all 256 ECT codes x two paired VBAT/BatteryTemp/BARO/initial purge-state variants. 16 additional cases = eight ECT boundary codes x two late/absent input patterns. No active rich/fault records or alternative stock calibration variants. No protected-state modifications or hardware access. Native caller path to DB82, before next instruction.

| Segment | Instructions | Cases reaching endpoint |
|---|---:|---:|
| DB02–DB24: start flag and table preparation | 64622 | 528 |
| DB24–DB28: native CrankFuel | 385388 | 528 |
| DB28–DB42: native PurgeReset path | 46972 | 528 |
| DB42–DB82: initial copies and bounded wait | 247888 | 528 |
| Total | 744870 | 528 |

CrankFuel, PurgeReset, PurgeCellRefCheck and PurgeCellRichCheck called 528 times each. CrankFuel observed invariants: stationary nominal coolant publication equals supplied coolant, two RAM bank results consistent with the common RAM calculation, accelerator transient word cleared. Full fuel calculation is NOT independently oracled, and no actuator output behavior is qualified. No security-state routines exercised or protected-state writes allowed. Stock flex branch disabled, original ROM not patched.

PurgeReset full expected RAM compared (except upper 32 stack bytes) at return. For selected non-rich, no-fault, zero-trim fixtures: cold flag below ECT 0x90 (294 cases), delay code 0x3E below 0xCD, 0x1A at/above (104 cases); soak flag set below 0x84; reference path below 0xBC (386 cases), reference result words/flags verified; existing unrelated bits preserved. Rich-check called, active rich correction not covered. All thresholds read from exact ROM. Downstream option/cell copies and flags compared against expected full RAM except stack region. 80512 synthetic input polls: 512 first-poll completion, 8 last-poll completion, 8 expiration; all reach DB82. SP/IPL7 verified at each checkpoint, whole FLASH unchanged. All writes guarded inside RAM, no EEPROM or MMIO writes. Only outside-RAM/ROM read permitted is supplied IoInputs0 at DB78. No physical timing, IRQ, or ASD assertion inferred.

## Status and evidence

DB02–DB82 selected uninterrupted nominal model composition PASS; original gap DB24–DB42 now has nominal native execution with scoped assertions. Full CrankFuel arithmetic, active rich/fault states, actual EEPROM, full Reset/First Main and physical qualification remain open. DBAE–DC0E remains the principal uncovered final startup section; DB82–DBAE and DC0E–DCA6 are already covered separately. Next use independent remaining startup subroutines where feasible and record protected-state / EEPROM or model dependencies without bypass or simulated substitution of unsupported states. Group 05 owns shared peripheral and IRQ model; group 01 owns registration. Local separate copy, not a Git worktree. No remote writes, common registry, core, firmware, calibration, CI or hardware changes. B03/B04/S01 OPEN; physical DEFERRED.

Reproduce from `b04_ah_crank_purge/` with pinned core and authorized private ROM: `python ah_crank_purge.py ../b04_provenance/05269833AH.bin`. No private ROM distributed.

- `B04_AH_CRANK_PURGE_2026-12-10.log` SHA-256 `b5583a777b357abb5e8105fb374662af1652bb72adb4fff788f57aec02c31596`
- `b04_ah_crank_purge/ah_crank_purge.py` SHA-256 `de4329a2f690ac0463d01ea0542a1edec6790922f4c1fb7e7926c4a7320c9f75`

# 05269854 Family A calibration semantics — CAL-SEMANTICS-13

Russian version: [../ru/05269854-calibration-semantics.md](../ru/05269854-calibration-semantics.md).

Source pin: [35448f0c](https://github.com/DDex89/neon-sbec3-firmware/tree/35448f0c77eacac7bbf1c7751ef2565bd319a40f). Target exact-ROM identity remains aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38. Reuse [CAL-DELTA-12](05269854-calibration-delta.json), [exact relocation evidence](../diffs/family-a_05269854_relocation.md), and OPTIONS-XDF-CHECK-11 in the [catalogue](../catalogue/05269854.md). No repeated native test claimed. 04887051 existing byte comparison is supporting evidence only; no independent consumer-context scan of that sibling in this pass.

## Static consumer screen

[Machine-readable first-pass windows](05269854-calibration-semantics.json) cover 319 regular table headers and 696 reference scalar annotation rows. Standard header/payload extent recovered for all 319 paired rows; axes in that screen are monotone in either direction or implicit, not independent axis semantics proof. 289 table rows have matching multisets of normalized direct lookup windows; 225 carry reference unit metadata; 94 of the 289 have different payload extents, including 68 with reference metadata. 101 of the 289 have equal extracted bytes. No header flag differences across these paired rows. The 30 remaining rows are not missing tables: follow-up found an immediate LDX for each in both sources, but a branch/shared selector or longer instruction chain lies between the load and lookup. Keep these as selector-dependent candidates, not independent consumer matches. Examples: $1DF4 selects the alternative $1DE8 via Options0325.5 and DriveFlags.5; join $0C2BE->$0C2AE, Lookup2D, result RAM $01FE. $038D/$0375 select via RAM $047E.5 before a shared lookup; $1E20/$1E44 share the idle error consumer. Explicit path/CFG audit remains open.

The first-pass scalar screen matched 690 rows. Five apparent no-site rows are a scanner limitation: the broad B-prefix branch matcher excluded BITA/BITB. Direct source follow-up finds matching opcode sites for $2065 (BITB), $1C06 (BITA), $1CD1 (BITB), $1CD4 (BITB), $20C5 (BITB and BITA). Do not change the original 690 strict-window result or assert 695 full-context matches from this follow-up. $031D still has 67 vs 66 direct sites; previous option/relocation evidence owns the removed coolant path. 194 strict-window scalar candidates carry reference unit metadata. Neither lexical matching nor same raw bytes proves unit equivalence, execution reachability, complete indexed references, or physical calibration.

## Reviewed relocation subset

| Reference -> SOHC | Role | Target consumer | Qualified representation |
|---|---|---|---|
| 42C2 -> 42B6 | PurgeFuelRpm | $0F850, A high RPM, result $01F0, then $140F Lookup3DNorm | rpm32, row/column position 0–255 |
| 42CC -> 42C0 | PurgeFuelMapScale | $0F860, A raw MAP, then $140F Lookup3DNorm | raw MAP, position |
| 4333 -> 4327 | IacFieldDutyScale | $0BFFA/$0C07C, RAM $0682 -> $2044/$2109 Lookup3D | raw, position; physical duty inference inherited |
| 433F -> 4333 | IacBaroScale | $0BF80/$0C0D4, raw BARO -> $218C/$21B5 Lookup3D | raw BARO, position |

All four target headers use 80, lengths 10/6/12/12, matching full curve bytes. The prior relocation report owns the native IAC curve tests; they were not rerun. [Port table annotations](../../annotations/ports/05269854/tables.json) add only these four names and conservative units. For pressure inputs retain raw as in existing SOHC annotations; reference X/2.428 is a hypothesis pending target sensor-scale qualification. No stock values changed.

## XDF unit/format blockers

Published XDF still contains six tables, four constants, 27 flags. The prior exact-ROM pass found zero errors and one coverage warning (314 omitted); scratch 351-element output was reported by that pass, but its actual XML is not available in this repository view. No claim of a fresh scratch XDF comparison.

* Both fuel maps are signed 9x17 / 17x17, output formula X*100/256 is **percent change**, not absolute fuel factor. Both spark maps use X/2 deg BTDC; WOT has signed flag FF, part-throttle unsigned 00. RPM axes X*32. Retain the target headers, never borrow dimensions.
* The published WOT fuel/spark row labels use raw positions derived from Tab2D_0483 while part-throttle fuel/spark use kPa labels derived from Tab2D_048F. Both corresponding target port scale annotations explicitly use raw. This is a metadata consistency issue, not demonstrated incorrect FLASH addresses. Reconcile the source of pressure conversion before changing labels.
* 10 target 2D headers are 40 (documented zero-as-256 behavior); $0533, $10EE and $1A33 have reference mult256 metadata. A linear X/256 display can misrepresent zero under this sentinel behavior. Keep raw or explicitly document special behavior until verified per consumer. Four 10 headers denote step lookup; do not present as generic interpolation. 21 headers are 20 signed; verify data flags on generation.
* The scratch generator also infers units from variable names; that is not independent physical calibration. Before publishing wider XDF, compare exact generated address/size/stride/sign/formula against this inventory, review shared selector and special-format cases, rerun xdfcheck on the exact target and manually verify TunerPro presentation.

No new ROM execution or hardware test; no ASM, FLASH, stock calibration value, published XDF or CI change. S01 remains OPEN; this supporting audit does not supersede the parallel reset/EEPROM research.

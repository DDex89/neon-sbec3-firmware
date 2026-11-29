# A/B stock SBEC3 RAM map

The byte inventory covers the 2,048-byte working SRAM window on each
of four exact 128 KiB ROMs. It records mapped use and evidence for each
address. RAM ownership for Spark and the global stack bound remain open.
The other SBEC3 families have separate RAM maps.

| Per ROM | 04887050 / 04887051 | 05293013AC / 05293014AC |
|---|---:|---:|
| SRAM window | $F8000–$F87FF | $F8000–$F87FF |
| Initial SP, with SK=$F | $F87FE | $F87FE |
| CPU16 instructions checked at base Z | 9,874 | 10,562 |
| Distinct bytes with direct Z access | 1,277 | 1,387 |
| Named SRAM offsets in the port | 834 | 912 |
| Byte destinations in EEPROM restore table | 51 | 80 |
| Bytes with a symbol, direct reference, EEPROM restore or fault bitmap evidence | 1,344 | 1,452 |
| Other bytes in this inventory, before accounting for reset and computed paths | 704 | 596 |

Both siblings match the decoded stock instructions within their own
family. The four ROM hashes, EEPROM destinations and fixed Z references
were checked separately. The export includes names and flag descriptions
from the matching port annotations and DTC bits decoded from each ROM.

## Address ranges and shared use

| Use | 04887050 / 04887051 | 05293013AC / 05293014AC |
|---|---|---|
| `NvChecksum` input | $F8008–$F8109 | $F8008–$F8139 |
| Cold clear loop | $F8032–$F86FF | $F8034–$F8725 |
| Warm clear loop | $F810A–$F86FF | $F813A–$F8725 |
| Retained fault bitmap / current fault bitmap | $F8077–$F8092 / $F8133–$F814E | $F8078–$F8093 / $F8163–$F817E |
| Event scratch / shared foreground and diagnostic scratch | $F80F0–$F80FF / $F81F0–$F81FF | $F80F0–$F80FF / $F81F0–$F81FF |
| Spark candidate, cleared at both resets | $F85F2–$F85FF | $F85F2–$F85FF |
| Upper SRAM page used by the stack and diagnostics | $F8700–$F87FF | $F8700–$F87FF, overlaps reset-cleared data through $F8725 |

The B EEPROM restore table includes 19 byte destinations between
$F870F and $F8723. The upper page is excluded from persistent ReCore
allocation. $F8800 is the start of the configured external CS2 window.
Board wiring and physical standby RAM behavior require a matched ECU.
[Reset evidence](reset-128k-context.md) · [EEPROM evidence](eeprom-128k-audit.md)

On both main ROMs, the accepted PIT diagnostic path can overwrite
`Scratch0` while the foreground has a live value. Two modeled
`ObdRecordFlags` reentry cuts per ROM also carried that change past
the resumed loop guard. The run checked return to the original PC
and stack frame. Peripheral interrupt acceptance and the occurrence
of the seeded foreground/diagnostic overlap in service remain open.
[SCI/PIT evidence](sci-obd-128k.md)

## Byte inventory export

With the four archived ROMs available under `roms/`, run
`python tools/ram_map_128k.py ram-map-ab.csv`. The CSV has one row per
physical address and ROM. The direct-reference columns list ROM
instruction addresses for modeled reads and writes, including both
lanes of word accesses. The decoder skips the known interval where Z
selects bank-0 calibration. A separately labeled column records the
warm or cold clear loop. The EEPROM column lists the source address
in EEPROM. An unclassified row can still be reached through a pointer
or the stack and gives no allocation decision.

## Computed accesses

The ReCore address audit bounds low 16-bit addresses through the
decoded ROM graph. It accounts for both lanes of word accesses.
The candidate exclusion holds for any high address bank if the modeled
low-word bound holds. Read-modify-write sites appear in both counts.

| Primary ROM | Computed reads | Reads excluded from the candidate | Computed writes | Writes excluded from the candidate |
|---|---:|---:|---:|---:|
| 04887050 | 1,237 | 259 | 421 | 33 |
| 05293013AC | 1,336 | 264 | 442 | 32 |

Use `python patches/spark/v2/stock_spark_index_domain_audit.py --ram-csv computed.csv`
in ReCore to list every computed operand, its address range and the
candidate-overlap result. The possible-overlap group includes the known
reset clear and sites covered by individual controls. Review that group
against the ROM tables and caller state when narrowing the bounds.
[Computed address regression](https://github.com/DDex89/recore-sbec3/blob/dinofuel-128k/patches/spark/v2/stock_spark_index_domain_audit.py)

Remaining checks are computed X/Y/E,Z reads and writes, unresolved
descriptor consumers and bank assumptions, stack high-water under
interrupts and exceptions, and hardware timing. Code supplied in RAM
at run time falls outside the stock ROM inventory. The 14 candidate
bytes have no direct Z or EEPROM restore hit in these four images.
They remain unallocated.

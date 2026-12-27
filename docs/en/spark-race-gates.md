# Stock spark race candidates — mutually exclusive modes and calibration gates

Russian version: [../ru/spark-race-gates.md](../ru/spark-race-gates.md).

2026-12-04. Evidence ID: SBEC3-stock/SPARK-RACE-GATES-01. CPU16 source inspection / constant propagation, no new machine or hardware execution. Source revision [24b645ae](https://github.com/DDex89/neon-sbec3-firmware/tree/24b645ae56027bd9ab1b864d6ca2105cd7b98391). Scope: 04887050, 05293013AC, 05269854, 05007038 (family C representative; not a claim of exact 05293148AA execution). Original ROM identities and hashes are in the stock ROM registry/catalogues. This qualifies, not deletes, the candidates in [ISR races](isr_races.md).

## SparkOcTime2/3: word reader and byte ramp are mutually exclusive

| ROM | Ramp gate (return if set) | OC2 gate (word path if set) | Stock option |
|---|---|---|---|
| 04887050 | $0323 mask $40 | same | $81 |
| 05293013AC | $0323 mask $40 | same | $05 |
| 05269854 | $0323 mask $40 | same | $0D |
| 05007038 | $0324 mask $20 | same | $08 |

A/05269854: bank1 SparkOcTimeRamp $1C94C region, separate stores $1C976/$1C980 to Z+$64/$65; bank0 Isr_GPT_OC2 selects the word routine SparkOutputOc2 $05D2E only if bit set, with word read/add and subtract at $05D7E/$05D92. Byte path loads one channel byte, then schedules using 8*byte+$109A plus prior compare. B: stores $14AD8/$14AE2, same bit and OC2 mode selection. C: stores $1DEE2/$1DEEC, same gate relationship with $0324 mask $20. See each bank's named routines. For both possible values of the immutable ROM option, the ramp and the particular OC2 word consumer cannot both run. Thus the reported torn-word pair is excluded under intact ROM and normal execution, irrespective of the stock value. This does not prove coherent updates among separate channel byte consumers, other word producers/consumers, or physical compare deadlines. No firmware change proposed.

## EventSpark: qualify the stock lost-update candidate

| ROM | $0323 | EventSparkControl bit7 | SurgeSparkControl bit4 | EventSparkInit | Both throttle cap curves |
|---|---|---|---|---|---|
| 04887050 | $81 | enabled | disabled | 0 | one point y=0 |
| 05293013AC | $05 | disabled | disabled | 0 | one point y=0 |
| 05269854 | $0D | disabled | disabled | 0 | one point y=0 |

For 05269854 the bytes were reconstructed from labelled table boundaries ($0300..$033A preceding BaroUpdateMapOffset, $1D1D..$1D30 after Tab2D_1D19). EventSparkInit $1D2C, caps $1D31/$1D3B. For A/B use named stock calibration. IC1 EventCorrections writes EventSparkInit (zero) at the event reset. A foreground increase paths load old EventSpark, add the step (reload old on overflow), then unsigned-limit to the Lookup2D result in B; because both cap tables return zero, the result is zero for all old byte values provided B and control flow remain intact. A decay path loads before ORP, so a stale nonzero value can be written under forced state; establishing ordinary nonzero provenance, word/indirect writers and lookup register preservation remains open. B/05269854 the two inspected foreground producers are option-excluded. These are narrow source proofs, not global zero invariants. Stock EventSpark is consumed in spark calculation; a modified calibration must requalify the race. For 05269854 direct consumer loads at bank1 lines 13874 (threshold path) and 19258 (signed spark term) also require future combined analysis. No claim of a measured ignition error.

## Remaining work

Do not rerun the existing stack and timer-arithmetic proofs. Verify byte-mode cross-channel update timing, other computed RAM writers and actual compare deadlines. For EventSpark prove ordinary nonzero provenance or exclude it, including indirect/overlapping accesses and diagnostic states, before proposing a fix. HighRpmTimer is a separate work package. Preserve stock ROM bytes, no CI or hardware during hold.

[Central register](https://github.com/DDex89/ECU-Test-Bench/blob/main/RESEARCH_REGISTER.md) (private bench repository) · [ReCore backlog](https://github.com/DDex89/recore-sbec3/blob/dinofuel-128k/TODO.md) (private ReCore repository).

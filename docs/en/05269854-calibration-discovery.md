# CAL-DISCOVERY-18 — lookup pointer preservation and scalar domain delta

Russian version: [../ru/05269854-calibration-discovery.md](../ru/05269854-calibration-discovery.md).

Date 2026-12-05. Stock 05269854, source pin a3bddbf39621320b752268720e90782040f5e265. Bank0 blob a29905d26d99f79d36cf41ae991b0f764dea5b11; bank1 d52ae25c07425b84b3b70d4dba4e6aa60cfc4d26. Reuse [CAL-SCALARS-16](05269854-calibration-scalars.md) and [CAL-XDF-17](05269854-curated-xdf-review.md). No fresh ROM hash or native execution.

## Lookup discovery

Read both complete source banks and tools/caltables.py (blob 53709f057d1cecdc724b26df5895f0996af96619). EepromReadByte (bank1 lines 5908–5927) does not explicitly modify X/XK. QspiWaitIdle (5814–5829) only has reachable branches to the shared RTS, without X/XK changes; bytes skipped by its BRA are not treated as executed. QspiCommandInit (5794–5807) pushes D,E,X,Y,K, uses TBXK/LDX and restores K,Y,X,E,D. Thus under intact stack, normal subroutine control flow and no interfering IRQ, both success and failure returns preserve X/XK. A/B/CCR are not inferred preserved. At bank0 lines 16509–16518 and bank1 2904–2921, X is loaded with 403E before EepromReadByte; alternate paths replace X with 4054 before Lookup2D. The stock backward walker terminates at JSR, so only the alternate pointer can be found on paths that reload X. Metadata alone cannot force a missing regular table.

A source-level bounded reverse graph scan in JavaScript: parse instructions/labels separately in each bank, fall-through except RTS/RTI/JMP/BRA/LBRA/STOP/WAI, no fall-through across dc/org directives; add local branch targets incl BRSET/BRCLR. For each exact symbolic JSR Lookup2D/Lookup2DRev/Lookup3D/Lookup3DNorm, traverse at most 30 predecessors, no revisiting nodes on a path, stop on X/XK writes (LDX, TZX, TSX, TYX, XGDX, XGEX, XGXY, PULM, AIX, ABX, ADX, AEX, TBXK, TXK, PULX, INX, DEX) or return. Collect immediate LDX reached across at least one intermediate JSR/BSR/LBSR; deduplicate pointer/call sequence, per-lookup guard 25000 states. 189 bank0 + 151 bank1 = 340 lookup sites. Two sites have a cross-call immediate pointer candidate, both 403E via EepromReadByte; no other candidate within this bounded lexical graph. Taken-carry witness paths bank0 lines 16509,16510,16511,16512,16517,16518; bank1 2904,2905,2906,2907,2908,2919,2920,2921. No indirect or cross-bank predecessor edges, computed pointer recovery or complete opcode clobber proof; no claim of exhaustive inventory or IRQ preservation.

Generator follow-up: scope an explicit validated X/XK preservation summary to exact ROM identity and EepromReadByte target, or a ROM-scoped explicit table layout with verified 403E header/extent and both call sites. Do not globally cross JSR or mark A/B preserved. Existing source_of() stops at calls independently, and by_call collapses multiple table pointers into a single table, requiring ambiguity-safe row provenance before broader rollout. Compare native stock generator with candidate in scratch output; regression across known families and xdfcheck + exact axis/stride checks required. No generator patch in this pass because native Python/ROM execution is unavailable in the current connector-only session.

## Raw pressure threshold domain

Reuse prior exact-ROM byte inventory [CAL-SCALARS-16](05269854-calibration-scalar-rom-check.json), not fresh ROM reads. Prior direct-reader inventory [JSON](05269854-calibration-scalars.json) has 42 pressure candidates. Fifteen all-site same-width direct MAP ($032B,Z) or BARO ($000D,Z) compares, plus 11CF: its two direct MAP compares and third CMPB after LDAB Map / CMPB 11CE / LBHI (no B write, no intervening label in the source window). 16 one-byte thresholds, 20 reader sites, 11 MAP and 5 BARO. Unsigned branch consumers; raw pressure count domain only, no kPa conversion or physical reachability claim.

| Address | Reference name | Domain | Stock raw | Bank:source line |
|---|---|---|---:|---|
| 1103 | EventFuelMapMin | MAP | 255 | 0:9011 |
| 1384 | PurgeMapMax | MAP | 255 | 0:20376 |
| 1486 | HotEngineMapMin | MAP | 255 | 0:8308 |
| 065B | IdleFuelMapMax | MAP | 253 | 0:8189 |
| 11CE | O2LearnMapMax | MAP | 255 | 0:12042 |
| 11CF | O2MapMin | MAP | 33 | 0:11198,12044; 1:16844 |
| 1A04 | AfterStartRetardBaroMin | BARO | 227 | 1:17963 |
| 19AB | TipInBaroMin | BARO | 194 | 1:18125 |
| 19AE | TipInMapMin | MAP | 81 | 1:18139 |
| 19C8 | TipInBaroMinKnock | BARO | 194 | 1:18161 |
| 19CB | TipInMapMinKnock | MAP | 81 | 1:18175 |
| 1BBD | SurgeMapMin | MAP | 81 | 1:18903 |
| 216D | IacCoastMapMax | MAP | 162 | 0:15158; 1:16236 |
| 26D6 | MisfireIdleMapMax | MAP | 97 | 1:13818 |
| 1DD4 | IdleRampBaroMin | BARO | 194 | 0:15628 |
| 3DCA | MapCheckBaroMax | BARO | 227 | 1:2406,16305 |

55/194 previously annotated or strict qualified; 16 additional raw-domain partial qualifications, 123 remaining other domain reviews; all 139 still require final unit disposition, including the 16 physical pressure conversions. No annotation promotion; the 26 other pressure candidates include offsets, differential pressure and derived operands. Stock raw values FF not evidence of reachable physical pressure.

## Inventory reconciliation

Set comparison of target addresses from [CAL-DELTA-12](05269854-calibration-delta.json) and [curated admission](05269854-curated-xdf-admission.json): 319 distinct ordinary target addresses, 45 curated, intersection 44, curated-only 403E, ordinary-only 275, known union 320. Curated XDF 121 nodes remains unchanged. Known union is not full table discovery and not a generated XML result. No new native xdf.py/xdfcheck.py/TunerPro, no new CPU16 runs, no ASM/FLASH/calibration values/published or research XDF/generator/CI/hardware changes. S01 OPEN.

Next: implement validated generator remedy and native regression, review derived pressure and other scalar domains, inventory computed and special-format tables separately; compare broad generated spans with 320 known addresses and curated XML.

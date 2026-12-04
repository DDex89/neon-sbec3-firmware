# Relocated Family A code in 05269854

The DOHC references share a decoded instruction stream. This map uses the SHA-256-verified 04887050 stock build and original 05269854 FLASH as inputs.

The map pairs decoded starts in $0B176–$0C586 with starts $10 lower. It checks opcode and non-target operands, static branch/call targets after translating addresses within that interval, and fall-through addresses. External destinations retain their addresses. Indirect targets and peripheral effects need separate evidence.

| Classification | Count |
|---|---:|
| Matched | 1510 |
| Instruction or operand | 4 |
| SOHC-only starts inside the mapped interval | 0 |

## Called entries inside the interval

Entries below are the destinations of decoded direct calls. A matched entry alone says nothing about its callees or external state.

| DOHC entry | SOHC entry | Entry instruction |
|---|---|---|
| `$0B486` | `$0B476` | Matched |
| `$0B4FA` | `$0B4EA` | Matched |
| `$0B5C2` | `$0B5B2` | Matched |
| `$0B628` | `$0B618` | Matched |
| `$0B670` | `$0B660` | Matched |
| `$0B8DE` | `$0B8CE` | Matched |
| `$0B984` | `$0B974` | Matched |
| `$0B9EE` | `$0B9DE` | Matched |
| `$0BA2C` | `$0BA1C` | Matched |
| `$0BB90` | `$0BB80` | Matched |
| `$0BBB2` | `$0BBA2` | Matched |
| `$0BD6C` | `$0BD5C` | Matched |
| `$0BE14` | `$0BE04` | Matched |
| `$0BF8A` | `$0BF7A` | Matched |
| `$0C116` | `$0C106` | Matched |
| `$0C574` | `$0C564` | Matched |

## Exceptions inside the map

| DOHC address | SOHC address | Classification | DOHC | SOHC |
|---|---|---|---|---|
| `$0BF8C` | `$0BF7C` | Instruction or operand | `LDX #$433F` | `LDX #$4333` |
| `$0C006` | `$0BFF6` | Instruction or operand | `LDX #$4333` | `LDX #$4327` |
| `$0C088` | `$0C078` | Instruction or operand | `LDX #$4333` | `LDX #$4327` |
| `$0C0E0` | `$0C0D0` | Instruction or operand | `LDX #$433F` | `LDX #$4333` |

The four differing operands reference two relocated IAC scale curves. Each complete 12-byte curve matches 04887050. The existing CPU16 simulator returned the same registers A and B for all 256 input bytes per curve. There are no unmatched starts or branch, call or fall-through mismatches inside the map after the address translation.

## Direct edges from outside the interval

| Address | DOHC target | SOHC target | Matches translated address |
|---|---|---|---|
| `$055BA` | `$0B4FA` | `$0B4EA` | Yes |
| `$0A200` | `$0BE14` | `$0BE04` | Yes |
| `$0A204` | `$0BF8A` | `$0BF7A` | Yes |
| `$0A208` | `$0BD6C` | `$0BD5C` | Yes |
| `$0A20C` | `$0C116` | `$0C106` | Yes |
| `$0A226` | `$0BA2C` | `$0BA1C` | Yes |
| `$0A232` | `$0B8DE` | `$0B8CE` | Yes |
| `$0A236` | `$0BBB2` | `$0BBA2` | Yes |
| `$0A23A` | `$0B670` | `$0B660` | Yes |
| `$0A23E` | `$0B9EE` | `$0B9DE` | Yes |
| `$0A306` | `$0BB90` | `$0BB80` | Yes |
| `$0A318` | `$0BB90` | `$0BB80` | Yes |
| `$0A620` | `$0B486` | `$0B476` | Yes |
| `$0A752` | `$0C574` | `$0C564` | Yes |
| `$0A762` | `$0C574` | `$0C564` | Yes |
| `$0A796` | `$0C574` | `$0C564` | Yes |
| `$0A88E` | `$0B486` | `$0B476` | Yes |
| `$0AB56` | `$0B208` | `$0B1F8` | Yes |
| `$0AB5C` | `$0B208` | `$0B1F8` | Yes |
| `$0AB82` | `$0B208` | `$0B1F8` | Yes |
| `$0AB8C` | `$0B208` | `$0B1F8` | Yes |
| `$0ACAE` | `$0B984` | `$0B974` | Yes |
| `$0ACB2` | `$0B484` | `$0B474` | Yes |
| `$0ACE8` | `$0B984` | `$0B974` | Yes |
| `$0ACEC` | `$0B484` | `$0B474` | Yes |
| `$0AD94` | `$0B484` | `$0B474` | Yes |
| `$0ADC4` | `$0B484` | `$0B474` | Yes |
| `$0ADCE` | `$0B484` | `$0B474` | Yes |
| `$0ADD8` | `$0B484` | `$0B474` | Yes |
| `$0ADEC` | `$0B484` | `$0B474` | Yes |
| `$0AE32` | `$0B484` | `$0B474` | Yes |
| `$0AE50` | `$0B484` | `$0B474` | Yes |
| `$0AE5A` | `$0B484` | `$0B474` | Yes |
| `$0AE64` | `$0B484` | `$0B474` | Yes |
| `$0AE78` | `$0B484` | `$0B474` | Yes |
| `$0AEB0` | `$0B484` | `$0B474` | Yes |
| `$0AECE` | `$0B484` | `$0B474` | Yes |
| `$0AED8` | `$0B484` | `$0B474` | Yes |
| `$0AEE2` | `$0B484` | `$0B474` | Yes |
| `$0AEFA` | `$0B484` | `$0B474` | Yes |
| `$0AF1A` | `$0B484` | `$0B474` | Yes |
| `$0AF46` | `$0B484` | `$0B474` | Yes |
| `$0AF50` | `$0B484` | `$0B474` | Yes |
| `$0AF5A` | `$0B484` | `$0B474` | Yes |
| `$0AFBC` | `$0B486` | `$0B476` | Yes |
| `$0B0FC` | `$0B486` | `$0B476` | Yes |
| `$0B100` | `$0B484` | `$0B474` | Yes |
| `$0B13E` | `$0B182` | `$0B172` | Yes |
| `$0B144` | `$0B182` | `$0B172` | Yes |
| `$0B150` | `$0B182` | `$0B172` | Yes |
| `$0B15C` | `$0B182` | `$0B172` | Yes |
| `$0B166` | `$0B176` | `$0B172` | Review |
| `$0B174` | `$0B182` | — | Review |
| `$0CEBE` | `$0B5C2` | `$0B5B2` | Yes |
| `$0D094` | `$0B628` | `$0B618` | Yes |

Of 55 reference edges entering the interval from outside it, 53 target the translated instruction. The other two are the branch at $0B166 and the coolant branch at $0B174 in the removed sequence. 04887050 and 04887051 enable that sequence with ROM $031D = $02. It exits early when coolant is at or below $231D = $9B. 05269854 begins directly with the throttle and timer gates. A 16-case comparison at $0B166 in the CPU16 simulator covered coolant counts $00/$9B/$9C/$FF with both states of the throttle and timer gates. The additional SOHC continuation occurred with the throttle flag and timer both clear and coolant at or below $9B.

## Remaining decoded changes outside the relocated code

After translating the direct edges and accounting for the four removed instructions, ten instruction sites outside the interval differ from 04887050.

| Sites | Exact-ROM result |
|---|---|
| $066F8 and $1B8AE | The two CollectBits descriptors move $0C lower. All 32 bytes of each descriptor match. The $066F8 descriptor passed all 16 combinations of its four active input tests on both ROMs in the CPU16 simulator. |
| $0F84C, $0F85C and $184F2 | References move $0C lower. The complete 10- and 6-byte lookup tables and the single compared byte at $4332/$4326 match. |
| $19B28 | The alternate misfire selector pointer changes from $42B6 to $42AA. ROM $031D bit 2 is clear in all three stock images, so the four-cylinder path falls through to the common $42AA table. All four 3-byte rows at $42AA match. |
| $0CAF0 | The cold/default initialization path calls ObdReadiness at $1F646 instead of MonitorFlagsClear at $1FBE6. Direct routine tests with initialization bytes seeded to $00/$55/$FF confirmed clearing by the reference and preservation by SOHC at offsets $B9/$BA/$BF/$C0. This was an isolated routine comparison, so subsequent reset code may still change those bytes. |
| $0DCFA, $0DEE8 and $0E0E6 | The word RMW at $F8862 still issues a write in the CPU16 simulator. At all three sites, five input words confirmed clearing of bits 15–14 on 04887050 and preservation of the full word on 05269854. Physical driver side effects remain open. |

These results cover the decoded instruction differences. Calibration differences, data-dependent reachability, reset-state propagation, and ReCore hook and RAM compatibility require their own review.

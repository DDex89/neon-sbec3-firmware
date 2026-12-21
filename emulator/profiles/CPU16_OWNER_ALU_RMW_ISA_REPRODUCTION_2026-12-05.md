# CPU16 owner ALU/RMW/ISA reproducibility — 2026-12-05

Documentation-only reconciliation of owner-supplied Windows CLI output with [CPU16 semantic qualification 01 manifest](https://github.com/DDex89/neon-sbec3-firmware/blob/aa1984f1721dd60c5e3ed302baf710b3c7124658/docs/en/cpu16-qualification-01-manifest.json). Not a new unique coverage increment.

## Reported input Git blob hashes

| File | Git blob |
|---|---|
| cpu16sim.py | f5c4cfb51094d65720a95ce361888025dac3b65c |
| cpu16frames.py | eb61ab99665496de6c06d94efd42b32c1cb49e58 |
| cpu16.py | 9da4a5068bda97cd35f7b0f7556c166edeee2085 |
| cpu16_isa.json | 63f0b9ba88564ec65ea8768e58d8545180a14047 |
| cpu16_alu_regression.py | bc778d3222e36b8ef35215fb91e67a2cd4c3748b |
| cpu16_alu8_exhaustive.py | 77ae203382105dd2bac3e00019116bc46b4c4065 |
| cpu16_alu_forms_regression.py | f094821380b3e19c48fc050c8769e33e44f04505 |
| cpu16_rmw_halfcarry_regression.py | 358388032087cf4cf1b9f9e4230a852634038a7c |
| cpu16_isa_inventory.py | cf340fb66a8422b0415cef8c0ebf67ab28eef65e |

## Owner-executed reproductions

All five runners reported exit code 0 and PASS.

| Suite | Reported cases |
|---|---:|
| Base ALU, 17 mnemonics | 531548 |
| Exhaustive ALU8, 16 mnemonics | 4194304 |
| ALU forms, 360 forms / 38 mnemonics | 233280 |
| SXT result/CCR | 2048 |
| RMW8 / RMW16 / byte ADD H (11264 / 704 / 32768) | 44736 |
| Subtotal ALU/RMW | 5005916 |
| ISA decoder comparisons | 4210 |
| ISA single-step dispatch | 1684 |
| ISA word bit-mask | 64 |

ISA inventory: page 00=246, 17=186, 27=202, 37=208, total 842 forms / 261 mnemonics, zero absent or raw-only entries. Decoder, dispatch and bit-mask metrics are separate from ALU/RMW count.

## Historical DSP/MAC logs (read only)

Owner supplied saved logs, not fresh executions: arithmetic 48160 (8556 manual-conflict policy cases separately reported); conversion 1318640 reported total, undefined-E exclusions and TMET policy subset reported; stack 16384 PSHMAC + 16384 PULMAC (section-11 model policy); state 299008 reported total; MAC 6568 / RMAC 2524 / 149162 iterations / 12 undefined mask stops. Do not add these saved log counts to this run or treat policy-specific cases as architectural conformance.

## Reconciliation

Existing Q01 manifest owns these suites. Q03 transfer/integer 9472 already registered separately. Canonical register reports 842/842 targeted forms and 805/842 selected whole modeled CCR, 37 outstanding as of the checked Q03 entry. No new unique forms, no new firmware cases, no core/firmware/CI/hardware changes. Owner transcripts only; no independent execution by this agent. No transfer of qualification to different input hashes. Full architectural conformance and timing/hardware qualification remain open.

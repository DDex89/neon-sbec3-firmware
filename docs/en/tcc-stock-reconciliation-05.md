# TCC-05 — stock cross-family operand and calibration reconciliation

Date: 2026-12-05. Scope: static comparison of ordinary stock TCC control. No new processor execution, firmware/calibration edits, CI or hardware work.

Preflight: reviewed TCC-04 and register blob 97cec18018a026140696a76a4b049da505d1f467. Source revision 6572a6d0705ce6c81fe3d039e7a2636df0a3533d.

## D/E/F/G
Reused the four bank2 spans from TCC-03. Removed comments, whitespace and data directives; replaced local label references and definitions by ordinal tokens. All four spans contain 107 normalized statements (90 instructions and 17 labels), with zero differences including symbolic operands. This is normalized source equality, not proof of identical linked operands, calibrations, scheduler behavior or physical operation. AJ source identity remains reused from the earlier published sibling comparison.

| ROM | Bank2 blob |
|---|---|
| 05269833AH | f580286079b645daee46325971dfc29bedf27808 |
| 05269833AI | 9b699e53e3c8c1a55ca521d9674bff7bfeb7d6d3 |
| 05293190AC | ed73be48b05a050e275c65a268cad0921046d3e1 |
| 05032017AA | 214d9156b12e4bf49ecfe1a6cd75982e1622c85a |

## A/B
The 24 textual differences identified in TCC-04 consist of 15 references consistent with a common calibration relocation, seven references consistent with relocation of two working variables, and two changed diagnostic-condition operands. No mnemonic or normalized local branch-reference pattern changes. The two diagnostic conditions are not yet semantically qualified. Relocation correspondence is not full runtime equivalence.

Sequential data-directive accounting in bank0 resolved every byte of the corresponding 58-byte calibration regions. Comparison counts include headers and padding.

| Region | Bytes | 04887050 vs 05293013AC different | 05269854 vs 05293013AC different |
|---|---:|---:|---:|
| Scalar region | 10 | 0 | 6 |
| Table 1 | 12 | 0 | 5 |
| Table 2 | 12 | 0 | 0 |
| Table 3 | 12 | 0 | 4 |
| Table 4 | 12 | 0 | 0 |
| Total | 58 | 0 | 15 |

All four table-header pairs match in all three comparisons. Preserve the stock SOHC ATX calibration distinction from TCC-02; data equality of the other pair does not establish equal stock option configuration or operating behavior.

Bank0 blobs: 04887050 601d59d4e39ce5623a2b7960d8de913c3d9b0c11; 05293013AC 81aa8e6db5ed95e74c9b8a05034ba09bb72c181d; 05269854 a29905d26d99f79d36cf41ae991b0f764dea5b11. Bank1 inputs retained from TCC-04.

## Disposition
D/E/F/G normalized source comparison PASS. A/B calibration-region comparison PASS; relocation classification partial pending semantic confirmation. Two diagnostic-condition changes remain OPEN. Separate calibration/configuration applicability, complete dynamic and physical qualification remain OPEN. No cosmetic source renaming. No new execution or modification of executable code.

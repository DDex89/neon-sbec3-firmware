# TCC-27 — nominal startup TPS sample provenance
2026-12-06. Owner Stock SBEC3/main. Preflight central JSON 6ea712437a6adfb91357cbf12d70a9d1751e671f (461 researchDeltas), MD 227db2a5eb9533fbdc7e79c5d714693307909ee0, worklist 16736a780057ebf78f438e11448534289cb4ae98, Stock references a6125134755a12aee6c0dc48aeaf8add2e544b38. TCC-26 report ed4211ab405bb3776c509762c157e27c4c2e1607 retained. Reuse TCC-23–26, MAIN-43 and HC11-142–144; previous source and execution counts not incremented.

## Selected ordinary source provenance
Read seven bank0 sources at the same blob identities as TCC-26. Within the named Reset routine the selected direct publication of the ordinary TPS measurement to ThrottleRaw is preceded by a read of the ADC result for channel 6 in all seven representatives, consistent with bench-io-128k.md blob 44e021e93ae159e3969eaeb00abe3e2425713fb1. Each selected publication lexically precedes the previously reviewed raw-to-processed assignment. Seven new grouped source observations, not seven new executed startup cases. The previous assignment and relative arithmetic observations are reused without recount.

| ROM | Bank0 blob | Selected ADC source and local order |
|---|---|---|
| 04887050 | 4b588fa332115c59ed2ec72bea10d6ed20ff3084 | STATIC PASS |
| 05293013AC | 051bb694603e73b9fbbb5d63f6fc37ca7a1f4211 | STATIC PASS |
| 05007038 | 9f891de94d0274ce6e78847e1414ecd3db3097fb | STATIC PASS |
| 05269833AH | 25ed3adeccca9779e85bd9e87e071c8d08dcf107 | STATIC PASS |
| 05269833AI | 11ee87b1dd371da1cf9bb6922b3895cc985c04b7 | STATIC PASS |
| 05293190AC | 0e75dba4e18e598fde263433f114903218c996e6 | STATIC PASS |
| 05032017AA | 09b7d689212daf6cd42c8d53485a6d8fe502b3c0 | STATIC PASS |

## Disposition
Selected ordinary startup sample source STATIC PASS 7/7. Distinguish ADC result provenance, source order, actual fresh completed conversion, electrical validity, learned baseline validity and first valid downstream observation. Source order alone is not complete runtime reachability or acquisition timing evidence. No independent execution or physical validation in this pass. Retained baseline recovery, first valid TPS observation, siblings/05269854 applicability and functional TPS/TCC integration OPEN. Physical deferred. No firmware, calibration, XDF, emulator, CI configuration or hardware changes.

# TCC-26 — nominal startup baseline evidence boundary
2026-12-06. Owner Stock SBEC3/main. Preflight central JSON 58c83b1cd2dd8a17a65dfd5c467c0b58a3e23846 (457 researchDeltas), MD cbc350fca184fe2f09af96d2a51a0bac9acd1d3b, worklist 8dcf40e2e7e1c20c1e0c4c4a839a3b17bc1f129c, Stock references 5aa5f9674469d323b2f0ac4e61976883fcbdf269. TCC-25 report 7f294c79f9dca8922f30df49da6aeef08e5b6e4f registered. Reuse HC11-143/144 and MAIN-43; no historical count increment.

## Nominal startup source scope
All seven bank0 identities changed since TCC-25; selected default assignment and baseline-before-relative-publication order were rechecked and remain consistent (reproduction only, not new independent observations). Both selected publications occur within the named Reset routine in each representative. Seven scoped static control-flow observations establish that loading the default is conditional rather than universal in the reviewed startup source. This does not establish actual warm/cold admission, retained-state validity, power-loss persistence, or first valid physical TPS acquisition. No inference of EEPROM persistence from a retained baseline. No changes to startup or control logic.

| ROM | Current bank0 blob |
|---|---|
| 04887050 | 4b588fa332115c59ed2ec72bea10d6ed20ff3084 |
| 05293013AC | 051bb694603e73b9fbbb5d63f6fc37ca7a1f4211 |
| 05007038 | 9f891de94d0274ce6e78847e1414ecd3db3097fb |
| 05269833AH | 25ed3adeccca9779e85bd9e87e071c8d08dcf107 |
| 05269833AI | 11ee87b1dd371da1cf9bb6922b3895cc985c04b7 |
| 05293190AC | 0e75dba4e18e598fde263433f114903218c996e6 |
| 05032017AA | 09b7d689212daf6cd42c8d53485a6d8fe502b3c0 |

## Disposition
Conditional default initialization STATIC PASS 7/7 in representative sources, not full lifecycle qualification. Actual retained learned-position recovery and first valid observed TPS remain OPEN; 05269854 and sibling applicability and functional TPS/TCC integration remain OPEN. Physical qualification deferred. Existing reset and shutdown evidence does not close these TPS-specific gates. No new native/model execution, firmware, calibration, XDF, emulator, CI configuration or hardware changes.

# Group07 dependency recheck — 2026-12-18

Scope: read-only coordination; Group07 Bench intake HEAD 1495947a9d98bf43ce2bde7719d18113d1d07b93; stock HEAD 4415c69cdf4aa334d4d20a5066e9f5ce0644a06e. No claim of group-level closure or integration of other branches.

| Dependency | Exact inspected head | New evidence and disposition |
|---|---|---|
| Group03 | 74dc28bfd82ad1b5c20449768898f059d957b16d | +2 / -0 commits relative to ef86e95b2f1aff1bd81dbb822ff59c546897d38d; two static sibling ADC/mux-role and fault-table evidence JSONs and original archive. Six candidate static roles across two sibling ROMs, four without identified direct Z-relative consumer. Fault-table comparison reports five aligned attribute-byte changes per sibling; no runtime lifecycle proof. No transfer to 05269854. TPS natural baseline learning/retention remains BLOCKED_DEPENDENCY. |
| Group05 | 1545561054ffef7cb638ba7a481c93f2e32d4a09 | +11 / -0 commits relative to 6d8f545bc07868597f5e3fc86b0b369295bfbcaa. Reviewed WAI01, LOWPOWER01, PERIPHERAL_CLOCK01, TIMER_MMIO01 RESULT.md. New synthetic routed timer MMIO and independent tick/IARB tests are scoped fixture work; they explicitly do not qualify actual firmware or physical timing. Neither exact historical EDIVS incident nor CPU16/SBEC3 ADC conversion lifecycle addressed in these deltas. |
| Issue #14 | OPEN, 0 comments | IAC07 original signed-division overflow at 0A414 stays BLOCKED. Need actual fault operands / flags / clock and qualified historical model disposition. |
| Issue #16 | OPEN, 0 comments | ADC command/read observation retained; conversion completion and separate latch remain unmodeled. |

Group03 evidence blobs: d854b12a678e3cbfd6e8906ec9b7c5027eac05bf (fault table owner receipt), d3e293c97078a4439fe9bc86aa254bd5e79eae09 (mux consumer static roles).
Group05 reviewed result blobs: 1adf523b29878d68c0c70d8ba43f1508727fa28a (WAI), 6fcdb2b59aa2c6540e7cf9b507db9115098098b4 (LOWPOWER), 75b7fdf439dcc515740881e71268ee50fc968198 (PERIPHERAL_CLOCK), f67f1fb2ebb17d8c248ecb96107ee6e5c6ef0251 (TIMER_MMIO).

CONSUMER10 is now admitted in exact 05269854 scope (11/16 selected sites and 9/9 gate sites observed, 5489 records). MAP/TPS history arithmetic and selected actual consumer access closed in one stationary trajectory. Five unvisited TCC sites explicitly remain open. Do not extrapolate to other images, physical calibrations or hardware.

No modifications to other groups, shared model, firmware, calibrations, registry, CI or main; no new native execution by this documentary recheck and zero additive global coverage.

# DEVICE_CLOCK_DELIVERY01 — connector UNIT PASS / primary publication COMPLETE

Group 05. Prior generic tick accumulator and explicit nominal epoch accounting reused without new CPU replay. New isolated synthetic periodic-event delivery uses supplied nominal increments and explicit epoch-local period/phase configuration. Independent per-tick BigInt oracle, three small sink configurations and one large-period/phase edge. All two-cut partitions of totals 0..16, including zero increments; independent epoch transitions and unknown-duration histories. Events ordered by local tick then sink identifier for simultaneous events, uniquely identified within epoch and sink by sequence. This order is a deterministic fixture convention, not an architectural arbitration rule. New epoch resets the synthetic counters, not a claim about actual peripheral reset behavior. Unknown/unanchored coordinates suppress nominal event generation; known subtotal can continue but no synthetic catch-up or implicit reanchor. Suppression is not a statement that a physical clock stops.

| Metric | Count |
|---|---:|
| Histories | 11783 |
| Prefix checks | 61764 |
| Event comparisons | 105418 |
| Assertions | 331908 |
| Partition comparisons | 8721 |
| Unknown-duration prefixes | 3348 |
| Unanchored prefixes | 4935 |
| Rejection controls | 18 |
| Actual CPU executions | 0 |
| Actual device executions | 0 |

Initial publication 0587da380a9dd5f6ca176a7b7c8110c616222d64. Follow-up audit hardened phase arithmetic against unsafe intermediate Number addition using BigInt modular arithmetic and added a large-period fixture. Revised publication d66d5001a230bcb4e8127cbfe676376e7b41891b. Final source ad9699237a639e0f6cde7e5ec3de41256d5efab3, stdout d1c425edc57fb508761f33511df34681453b8c79, report a030a6ba0f791ce6e0e1ca569d3f3328d00a4869. Actual synchronous connector execution, then exact published source fetched and replayed; stdout and counters match. Superseded and repeated counts not added. Primary files verified by exact Git identity. No standalone Node run, ZIP, SHA-256 manifest or separate physical observation in this cycle.

Scope limitations: pure synthetic event list, not real callbacks or MMIO, no actual timers or clock rates, no device state mutation, no global cross-epoch timeline, no physical bus phase or interrupt arbitration. Bounded increments at most 64, selected configuration cases not exhaustive. New fixed-form and unique semantic coverage zero. Fixed 793/793 and disposition 842/842 unchanged. Central main a4c99e614dd7d69fbaa5a2050acb9d56919884c7. Next candidate: a bounded non-device-specific event consumer that checks exactly-once application and explicit event acknowledgement without asserting physical clock behavior. Actual CPU/peripheral integration remains OPEN. No main, firmware, core, central register or other-group changes.

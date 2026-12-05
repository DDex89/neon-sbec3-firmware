# CPU16-NOMINAL-REFERENCE-ACCOUNTING-01

2026-12-06. Isolated documentary reference aggregation; not emulator execution or bus timing.

Candidate at initial inspection afa7bdb4043e2b3341a329a5c1bcca48dba3304e unchanged. Registry 329 researchDeltas, three new entries since DATA-HANDOFF-01; NOP CCR checks are planned, not new executed evidence. No new CPU16 timing implementation located in these sources.

[Reference helper](https://github.com/DDex89/neon-sbec3-firmware/blob/9d3604b2a6f1887fe267807079c61eeaa62aef6a/tools/cpu16_nominal_reference_accounting.mjs), blob e1141e9f83339dac424dedb2f4255760d0f088e2, is a pure reference-row aggregation function. It separates fixed subtotals from incomplete totals, rejects malformed rows and unsafe integer sums, and never invents a scalar for nonfixed or restricted entries. It does not decode or execute instructions, access firmware, or model events or bus timing.

Source [reference v1](https://github.com/DDex89/neon-sbec3-firmware/blob/6f97cc22f0b00ac8c9cd21c15f5dfc1bd760270f/docs/en/cpu16-timing-reference-v1.json), blob 5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14. Ran the same function body in the connector JavaScript evaluation environment, then published its serialized source. Published source read back exactly. No standalone Node module invocation claimed.

| Check | Count | Result |
|---|---:|---|
| Individual reference rows | 842 | PASS |
| Fixed-only aggregate, mixed aggregate, reverse ordering, empty aggregate | 4 | PASS |
| Invalid input rejection | 10 | PASS |
| Total | 856 | PASS |

793 fixed rows sum to 4578 CLT (catalogue checksum-like subtotal only, not program duration); 49 nonfixed rows have no assigned scalar. Full catalogue total is null. The ten rejection cases cover non-array inputs, invalid kind, zero/odd/negative/fractional scalars, nonfixed row with scalar, null row, and integer overflow. No new native CPU executions, semantic coverage or firmware cases. No modifications to candidate core, firmware, calibration, CI or hardware. Integration with emulator execution and physical qualification remain OPEN.

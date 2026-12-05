# CPU16-TIMING-DATA-HANDOFF-01

2026-12-06. Reference dataset publication and identity validation; no emulator execution or implementation.

## Independent reference

[Timing reference v1](https://github.com/DDex89/neon-sbec3-firmware/blob/6f97cc22f0b00ac8c9cd21c15f5dfc1bd760270f/docs/en/cpu16-timing-reference-v1.json), blob 5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14, derived from the corrected Q03 matrix c8371d442d55ce718b83ecb1982f5ecef29f0187 and ISA 63f0b9ba88564ec65ea8768e58d8545180a14047 at afa7bdb4043e2b3341a329a5c1bcca48dba3304e. 842 unique keys, all 842 mnemonic/mode/length identities agree. Exact published content readback. All three STD corrections retained. No timing values newly inferred.

| Kind | Forms |
|---|---:|
| Fixed | 793 |
| Conditional reference | 30 |
| Parameterized reference | 2 |
| Entry-only reference | 1 |
| Restricted source order | 14 |
| Restricted iteration | 1 |
| Not applicable | 1 |
| Total | 842 |

Only fixed entries have a numeric fixed_clt field; others retain source text with null scalar. No fallback timing value. Reference data separated from changing semantic evidence to avoid reintroducing the prior STD transcription error. This is documentary data, not an execution model or independent measurement. REFERENCE-13 restrictions remain intact.

## Parallel evidence

Candidate HEAD unchanged at initial read; registry 325 entries, four new since REFERENCE-13. CPU16-DAA-NOP-CCR-REFERENCE-20261206 records DAA's undefined V and pending NOP comparisons. Full modeled CCR comparisons on selected inputs remain 805/842. Do not require architectural equality of undefined bits. No new native runs or unique coverage. Future acceptance must distinguish defined-flag assertions, preserved bits, explicit model policy and undefined outputs. No change to core, firmware, CI or hardware; S01/B03/B04 OPEN.

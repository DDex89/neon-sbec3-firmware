# Group 03 — ROM-PROFILE-11 extended natural ADC conditions

2026-12-18. Prior group HEAD `4e08e732ffba2df8aac7c166a94ad2f4d698278d`. Builds on ROM-PROFILE-10. Forty consecutive first-after-reset natural MainLoop iterations per independent session: five sweeps, three model inputs, five digest-matched exact owner ROMs. No RAM/ROM patch, counter seeding, external crank/cam edges, or change to core/loader. Two sessions per case, traced/untraced; every pass boundary has identical complete observed-state hash and step/clock counts.

| Model scenario | New sessions | Passes | Checks |
|---|---:|---:|---:|
| Default | 10 | 400 | 2840/2840 |
| Cold / low battery raw / changed MAP | 10 | 400 | 2845/2845 |
| Unresolved raw mux markers | 10 | 400 | 2845/2845 |
| Total | 30 | 1200 | 8530/8530 |

Cold fixture inputs: CoolantC=-10, AirC=-5, BatteryVolts=0xA8, MapRaw=64. These are model inputs, not calibrated physical hardware measurements. Raw markers are distinct by unresolved raw offset/key (not by aliasing channel/selector); original loader mapping is unchanged. Each raw-key pair receives its marker for all five sweeps. All own ADC byte stores and all subsequently observed live producer reads match; all expected direct/mux producer counts verified. Every completed condition has precisely four of ten mux pairs with a live-producer read. Six remain unobserved under these bounded conditions; this does not imply they are unused.

## Fourth mux consumer — fuel sender processing candidate

| Mux ch / selector | Family A (04887050/051, 05269854) | Family B (05293013AC/014AC) | Reads per case |
|---|---|---|---:|
| 1 / 4 | $0316 | $032D | 10 |
| 2 / 4 | $0312 | $0329 | 5 |
| 1 / 6 | $0314 | $032B | 5 |
| **2 / 7** | **$0328** | **$033F** | **2 (3 for 05269854)** |

There are 22 cross-pass mux reads in each case, plus one same-pass mux read in each 05269854 case. The new pair is last produced at zero-based pass 28 and read twice at pass 31 (32nd iteration). In nominal case first/second PCs A siblings $11000/$11048, B $10F00/$10F48; cold case A $1100C/$11054, B $10F0C/$10F54. 05269854 uses $1100C/$11054 even at nominal inputs; it also reads the same freshly produced byte in pass 28 at $14B90 (exact instruction LDAA $0328,Z, stock branch gated by $031D bit 0, stores $1C to $0425 then returns A with B cleared). This third site is sibling-specific; its external protocol semantics are not asserted. Marker scenario delivers $6F to both reads on all five ROMs; nominal $80. Exact matching source shows battery-voltage compensation, lookup tables, writes to FuelSenderScaled/FuelSenderFiltered/FuelLevelScaled in FuelLevelProcess (A) / Sub_10EE8 (B). This is a strong fuel sender processing-path candidate, not a proven physical sensor/pin or calibration. Group 07 may consume witness evidence; do not rename loader mappings without independent review.

Each condition observes 207 live ADC-address reads (208 for 05269854), 136 reads without a live producer, zero value mismatches. Address observation only, not full data-flow taint.

## Remaining six mux pairs

- Ch2/sel6 ($031E/$0335): own code FlexSensorCheck / Sub_11112 has `BRSET $0324,#$01` ahead of the raw consumer. Exact entry bytes `3b0103240006` on all five ROMs; stock option bytes at $0324 are 72,32,32,72,64 hex in PN order 04887050,04887051,05293013AC,05293014AC,05269854. Bit 0 clear on all; this statically explains a gated candidate path, not all possible consumers. Do not force the option or patch ROM.
- Ch1/sel5 ($052C/$053B) downstream O2-related candidate: no live ADC read observed here; operating-state dependencies remain open.
- Ch2/sel5 and ch1/sel7 share scratch destination ($03B0/$02FE); observed producer lifetime, not physical semantics. Need write/read-path disambiguation.
- Ch1/sel3 and ch2/sel3 ($0345/$0346, $035F/$0360): no observed read-before-overwrite in this bounded path; consumers unresolved.

All 15 evidence ZIPs independently checked for archive CRC, internal SHA-256, own ROM digest, per-pass equality and fuel candidate witness; see [receipt and exact original archive names](ROM-PROFILE-11-adc-conditions-2026-12-18.json). The exact runner-generated summary JSON is preserved inside the summary ZIP. Replay: `python tools/qualification/run_group03_profile_adc_conditions.py --rom-dir PATH --out PATH --workers 5` or `--owner-search`. No full runtime profile qualification, physical validation, or historical native coverage additions: 417 unchanged.

Next: normal stock startup/crank/running transitions using existing validated crank/cam fixtures, exact-clock boundaries and no counter seeding, to reach remaining ADC read consumers where options permit; distinguish output transitions and report natural monitor call-site evidence.

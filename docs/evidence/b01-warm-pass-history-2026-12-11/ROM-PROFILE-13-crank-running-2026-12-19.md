# Group 03 — ROM-PROFILE-13: natural crank/cam and running candidate

2026-12-19 local date. Inspection HEAD `3924cf1bd95d6d5520726a700317cf7d9af377f9`.

The independently pinned, research-only NEON_420A_CANDIDATE_01 from ECU-Test-Bench (blob `871b4bc3e744a8e79d1b9dbb78d709c1a030a873`) is reproduced byte-for-byte in the group fixture directory. Candidate pin polarity is inverse crank and inverse cam, phase shift zero. Physical polarity, absolute TDC and hardware are unverified. External rpm is an imposed timeline; this is not a mechanical engine/combustion simulation. Exact five catalogued FLASH identities, no host RAM edits, direct routine calls, forced flags, modified core, counter seeding or ROM patches.

| Scenario (5 cycles) | Cases | Sessions | MainLoop passes (traced + untraced) | Corrected checks |
|---|---:|---:|---:|---:|
| steady 800 rpm | 5 | 10 | 630 | 3835/3835 |
| 150 to 1500 rpm over first 720 degrees | 5 | 10 | 450 | 2755/2755 |
| 800 rpm, cam signal held low from cycle 3 | 5 | 10 | 630 | 3820/3820 |
| Total | 15 | 30 | 1710 | 10410/10410 |

Each traced/untraced pair matches at every natural entry-to-entry boundary, on the final state, edge/IRQ/output event hashes, and model steps/clocks; 1232 naturally executed post-boot ReportFault entries in traced sessions. All scheduled CKP/CMP edges delivered in order. Both healthy cases on all ROMs acquire sync around 50-51.1 candidate crank degrees, no drop, four expected candidate cylinder indices after settling (0:1, 180:2, 360:3, 540:0). Cam-loss cases each lose sync once around candidate angle 1551 degrees and do not regain sync by end, record one cam-error event, and reach a P0340 ReportFault entry. These are consistent with the existing candidate model behavior, not calibrated physical angles or a proven MIL/DTC latch.

## Important correction to the initial test

Original run **9595/10410 FAIL**, only because the predicate 'scan counter equals absolute iteration ordinal' was carried over from the no-edge phase. The model executes the stock CLRW Count3s,Z both when first reference activity begins and when sync is acquired. Each trace shows two complete IRQ-owned word clears and one ordinary INC low-byte per main iteration. Group A ($010B): IRQ $508A/$5130, INC $E680. Group B ($013B): IRQ $508A/$513C, INC $E780.

Original ZIPs and summary retained unchanged. Separate revalidator replays every observed counter R/W event from zero, checks exact ROM decode and write values (including both bytes of each word clear), scan reads, ordinary low-byte increment and traced/untraced equality in all **855 traced passes**; finds 30 IRQ clears. Replaces just the one wrong predicate per pass, without rerunning or deleting original results. All 815 failed ordinal assertions explained by stock counter clears; other predicates were already successful. Revised verdict **10410/10410 PASS**. No new native sessions counted for the replay; historical 417 unchanged, runtime-qualified profiles 0.

## ADC behavior

No new mux-read pair beyond ROM-PROFILE-11. Four pairs (1/4, 2/4, 1/6, 2/7) in steady and cam-loss; ramp observes only first three on four ROMs because the 32-count scheduled path has not been reached after the IRQ clears. 05269854 additionally reads the 2/7 byte at its previously observed same-pass site. Six other pairs remain unobserved in these bounded conditions. All observed read-before-overwrite values match.

## Natural FaultTable consumer and static callsites

Ramp reaches the P1487 consumer six times for each of 04887050/051 and 05293013AC/014AC, at QspiOutputStatus call PCs $13E26 / $17048. Exact stock row attributes C3 for 050/014AC and 03 for 051/013AC. 05269854 does not call P1487 in these scenarios: exact variant gate reads $031D bit 0 set and skips the path. Six entries do not demonstrate reaching the 27-call latch threshold. QSPI is a simplified model; entry is not proof of a physical circuit malfunction.

| DTC | Group A direct call PC(s) | Group B direct call PC(s) |
|---|---|---|
| P1698 | $14972 | $192B2 |
| P1899 | $1B3EA, $1B476 | $1DCB8, $1DD44 |
| P0700 | $1B5A6 | $1DE74 |
| P1487 | $13E26 (table-driven) | $17048 (table-driven) |
| P0703 | $1B916, $1B976 | $1E232, $1E292 |

Exact independent static decoding for all five ROMs in the separate revalidator: six immediate LDY/JSR witnesses plus QSPI slot 2 (pointer A $3A73, B $3A9E), compare, variant gate and branch-to-ReportFault. Park/neutral switch and brake switch monitor gates, and manual-transmission skip, discriminate 051/013AC from 050/014AC. 05269854 has those option gates open but disabled FaultTable rows. No natural calls to the four other changed rows in these short stimuli. Monitor-entry gating and attribute-gating are distinct.

## Reproduction and handoff

- `python tools/qualification/run_group03_profile_crank_running.py --rom-dir PATH --out PATH --workers 5`
- `python tools/qualification/verify_group03_profile_crank_counter.py --rom-dir PATH --summary PATH_TO_ORIGINAL_SUMMARY_JSON --out PATH`
- See [receipt](ROM-PROFILE-13-crank-running-2026-12-19.json) for full checks and immutable archive hashes; original summary inside the summary ZIP.
- Next: longer natural QSPI monitor path for P1487; count actual calls, pending count and latch/MIL changes in model, without forcing RAM or options. For other changed DTCs, characterize naturally modeled bus/switch prerequisites; avoid assuming missing hardware capabilities. Handoff ADC observations to group 07 as address evidence only. No branch cross-edits or main merge.

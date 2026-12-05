# MAIN-62 — cross-repository reuse gate and missing-only work selection

2026-12-05. Owner directive: do not repeat partially overlapping work; execute only missing cases. This is an index reconciliation and work-selection review, not a new CPU16 execution result. Preserve the previous owner deferral of disputed Lookup2D.

## Reviewed sources

Account repository listing returned 17 repositories. Reviewed untruncated trees of eight automotive-related repositories: neon-sbec3-firmware, neon-fcc-firmware, recore-sbec3 (main and dinofuel-128k), dinofuel (master), ECU-Test-Bench, turbonator-wiki, arduino-automotive-diagnostic-logger and GS500-EFI. Nine other repositories screened by project name, not content-audited. Relevant index blobs inspected:

- Stock RESEARCH_REFERENCES.md: 6271e863d847d24617afeb345b1a7468d35ce4ef.
- Bench RESEARCH_REGISTER.md: 6ee4fc6e33df3cc58797708fa479381e634a1e11; STOCK_S01_WORKLIST.md: c05ede1054b5fdcc22bbbb76a89ec60112e4bcae.
- FCC RESEARCH_REFERENCES.md: 0240464f3606446bf80b77a75ccd6343e0cae040.
- ReCore dinofuel-128k RESEARCH_REFERENCES.md: da2495ae35f9bf24b8a7a98304d5d1d2763f0a7b; DOC_RECONCILIATION.md: f9997ff2fc713db9b754f7b8516b42450905deb7.
- DinoFuel RESEARCH_REFERENCES.md: 299eb46497ecb6b31dd83c827ebdafccaeeb6c83 and README.md: 25149bb0811ae57cc01839ed014b89b4d17c4b8e.
- Wiki README: 9cbfa7ca61eb778be09b6827477fccdba362b2d7; logger README: 4789be38ac9e86c288684f7167e6b853a2efb532; GS500 README: 1fa108956d9624bcefed71da712bcb6d5fa0cc66.

Scope is default-branch tree and targeted index/README review, not every historical branch, commit, document or runner. No exact case-level global deduplication claimed where only aggregate historical evidence exists. The central worklist has explicit MAIN-39 through MAIN-44 entries but not MAIN-45 through MAIN-61; the stock index has all of those stage labels. Central register already has a mandatory reuse rule. Link the current stock evidence rather than copying large reports.

## Missing-only selection

| Existing evidence | Disposition for subsequent MAIN work |
|---|---|
| MAIN-39–43 and MAIN-46/47/49/51/52: nominal filter and acquisition matrices and repeated core comparisons | Reuse existing scoped results; no repeat of same fixtures on already tested revision. Replacement matrices remain distinct from historical exact cases. |
| MAIN-55: retained input/runner/log identity review | Reuse reported provenance checks unless new or changed artifact requires verification. |
| MAIN-56–58: fixed-target filter settling mathematical domain | Closed for defined model; no further enumeration of same domain. |
| MAIN-59–60: mathematical unit-step adaptation tracking | Closed for defined synthetic contract; no extra synthetic schedules merely to enlarge counts. |
| MAIN-61: RawScaleF4 all input bytes in 12 ROMs; arithmetic RawScale69 all input bytes in five 256-KB ROMs across five tested revisions | Reuse nominal coverage. G saturation not exercised with stock coefficients; not a requirement to change coefficients or invent cases. Physical scale and complete side-effect claims not established. |
| CAL49/53: bounded-step and normalization evidence | Reuse documented scoped arithmetic; overlap with MAIN-59–61 not additional unique coverage. |
| CAL55: DelayLoop selected nominal tests | Reuse documented tested branches only; other contexts remain unqualified. |
| CAL56–68: Lookup2D reference, observations and provenance discrepancy | DEFERRED / BLOCKED_PROVENANCE; preserve original records and avoid redundant exploration. |
| FCC, Bench HC11 work | Separate architecture; reuse mathematical methods only unless actual target-specific equivalence is established. |
| ReCore and original DinoFuel | Preserve experimental and stock scopes; no automatic equivalence. |
| Bench, logger, GS500 | Reuse measurement/reporting methods, not evidence of SBEC3 internal sample cadence or retention. |
| Wiki | Documentation mirror, not additional independent experiment. |

Open evidence categories are actual measurement provenance/cadence, remaining auxiliary functional contracts, adaptation lifecycle, and independent physical verification. These are gaps, not an instruction to reproduce abnormal memory behavior or repeat completed matrices. Physical work remains TODO. For each proposed check, record canonical evidence ID, model/revision, routine/behavior, input domain and expected observations, then compare to previous coverage. If equivalence is unknown, label UNKNOWN and do not claim either duplicate or new unique coverage. Only missing safe nominal cases may be selected. Repeat execution only if explicitly requested or necessary for an identified changed artifact/result, with justification and separate accounting. If parallel work owns a scope, reference its result rather than duplicate it.

Historical reported MAIN execution count 1,144,640 is not a unique-case count. No new execution, firmware/calibration/XDF/core/CI/hardware change, or DNS probe in this review. MAIN-62 documentary reconciliation only; B03/B04/S01 OPEN.

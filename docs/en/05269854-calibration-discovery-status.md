# 05269854 calibration discovery — consolidated status through CAL80

Updated 2026-12-05. Scope: SBEC3 stock 05269854, read-only calibration discovery and isolated research XDF generator. This is the consolidated navigation/status report, not a replacement for the underlying evidence or a new release approval. Earlier native counts are taken from the linked published protocols; they were not rerun as part of CAL48–60. S01 OPEN.

## Inventory

| Class | Spans | Bytes |
|---|---:|---:|
| Tables | 347 | 7189 |
| Scalars | 194 | 228 |
| Separately classified condition lists | 39 | 731 |
| Direct-index structures | 3 | 27 |
| Previously reviewed additional flag storage | 5 | 5 |
| Supplementary union | 588 | 8180 |

CAL29 original baseline: 583 spans / 8175 bytes. CAL46 supplementary union: 172578 pair comparisons, zero reported overlaps or invalid spans. The extra flag bytes are prior reviewed storage, not new calibration admission. Counts refer to inventory, not exhaustive coverage of the firmware.

[Discovery and layout CAL19–23](05269854-calibration-discovery-23.md); [geometry CAL24](05269854-calibration-discovery-24.md); [direct-index CAL25](05269854-calibration-discovery-25.md); [CAL26](05269854-calibration-discovery-26.md); [CAL28](05269854-calibration-discovery-28.md); [original inventory CAL29](05269854-calibration-discovery-29-inventory.json); [supplementary inventory CAL46](05269854-calibration-discovery-46-inventory.json).

## XDF generation and validation

Published canonical: 37 definitions (6 tables, 4 constants, 27 flags). Published curated: 121 (45 tables, 49 constants, 27 flags). CAL36/CAL43 isolated full research generation: 424 definitions (348 table nodes, 49 constants, 27 flags). Of those table nodes, 347 match the table manifest; one belongs to a separately inventoried structure class. The strict full geometry validator remains FAIL, despite 347/347 matched and zero missing/geometry errors. Do not treat class-shape checks as a waiver or release gate.

Prior reported native regression sets: 19 geometry + 13 envelope + 24 identity-model + 17 integration = 73/73 PASS. CAL45 separate class-shape scratch checks 11/11 are separate, unpublished as a portable test, not added to that regression total. Repeated runs are not new unique cases.

[Geometry validator CAL27](05269854-calibration-discovery-27.md); [curated CAL30](05269854-calibration-discovery-30.md); [envelope CAL32–33](05269854-calibration-discovery-32-33.md); [native recovery CAL34](05269854-calibration-discovery-34.md); [generation CAL35](05269854-calibration-discovery-35.md); [synchronized generation CAL36](05269854-calibration-discovery-36.md); [compatibility CAL37](05269854-calibration-discovery-37.md); [axis precision CAL38](05269854-calibration-discovery-38.md).

## Stable IDs

Research-only opt-in persistent ledger implemented and tested under Linux; 424 unique IDs, all 37 canonical and 121 curated preserved. No-ID legacy generation preserved. Historical CAL43 full-generation source pins: helper 7eecbe1480421a912086b589f7c0741a6bd0f6b5, wrapper e5464ae369b91e234f824cb9a15dcd1e3d37a7c3, integration test cb7a82435e9262fcdf499d687d043faa6f243ff4. CAL72 helper 0d08781df3dfce168b6665c317607b7802fba2cf includes the LF serialization fix; synthetic portability test f04a8139b9c6b3dcb1c4943576f44e1314007ca9. Current CAL79 helper 8e70a77277925d9dd11498965f14f19edfebd841 adds publication path preflight. Full integrated generation has not been rerun with these later helpers. Preserve the same ledger between runs; per-file atomicity is not a two-file transaction; hard-link support and lock recovery limitations apply. No published full XDF or saved allocation ledger. Windows and TunerPro not qualified.

[Persistent policy CAL39](05269854-calibration-discovery-39.md); [native model CAL40](05269854-calibration-discovery-40.md); [coverage CAL41](05269854-calibration-discovery-41.md); [integration CAL42–44](05269854-calibration-discovery-42-44.md); [usage and actual-file checks CAL45](05269854-calibration-discovery-45.md).

## Scalar disposition

194 digitally classified rows; 55 represented by 49 numeric definitions and shared flag storage, 89 source-qualified but not represented, 50 physical-pending. Of the 89, 87 have prior nominal unit metadata and two intentionally raw coefficients. CAL47 checked 89 widths, 82 nominal values, seven historical records, 48 reference calculations. The 50 pending remain raw, with two deliberately lacking a nominal formula. These checks do not establish physical units or authorize promotion.

[Metadata CAL23](05269854-calibration-discovery-23-metadata.json); [CAL46](05269854-calibration-discovery-46.md); [CAL47](05269854-calibration-discovery-47.md).

## Adaptation lifecycle

CAL31 established conditional initialization and separate runtime paths. CAL48 independently re-read both unchanged source banks and decoded the pinned original ROM. All 16 candidate array bytes are inside retained-RAM checksum coverage; neither reviewed RAM-clear range intersects the arrays. The 51-entry EEPROM direct restore table has zero matching destinations. The stock seed-copy gate is inactive, which does not establish that the arrays are zero or unused. Source review is not a power-cycle or CPU16 execution test.

CAL49 reviewed selected-index publication and the bounded-step helper. Isolated JavaScript arithmetic: 131072 selection/index evaluations (partially overlapping CAL28) and 131072 byte-pair/gate step evaluations, zero discrepancies or range failures. These are not native CPU16 calls, proof of runtime reachability, or physical retention evidence. Full ownership and reset behavior remain open.

CAL50 extended the lexical fixed-write census to 119 EQU definitions and both source banks. Of 5501 explicit write sites, 5081 fixed Z-relative sites have no candidate-array overlap in the ordinary Z context; 420 computed sites remain to qualify. Stack and exceptional contexts remain separate. Startup lexical interval includes 27 direct calls to 12 distinct callees; transitive effects remain open.

CAL51 reviewed all 12 distinct named callees in the scoped startup interval, with 33 explicit write sites (30 fixed-Z, three computed). No unresolved or escaping branch targets in the scanned subset. Four scoped computed sites including the caller clear loop have source-derived offset-range accounting: peripheral buffer and clear ranges do not intersect the candidate arrays; two intended conditional seed writes do. Global indirect ownership and dynamic first-use remain open.

[CAL31](05269854-calibration-discovery-31.md); [CAL48](05269854-calibration-discovery-48.md); [CAL49](05269854-calibration-discovery-49.md); [CAL50](05269854-calibration-discovery-50.md); [CAL51](05269854-calibration-discovery-51.md); [CAL52](05269854-calibration-discovery-52.md); [EEPROM audit](eeprom-128k-audit.md).

CAL52 refined the 420-site indirect-write census into 98 named source sections (333 byte, 87 word writes), without newly qualifying computed destinations. Local abstract register-set stack model for the 12 scoped startup callees: 334 states, 14 return sites, 12/12 positive checks and 8/8 omitted-restore negative controls rejected. Hardware stack depth, IRQ nesting and actual CPU16 execution remain unqualified.

CAL53 recovered four exact CPU16/ISA files from the archived repository (all Git hashes match current tree), but DNS still blocks full checkout. Executed two isolated exact stock routine excerpts: 65,792 distinct nominal input cases in each of CPU and RawFrameCPU (131,584 calls, 853,268 modeled instructions), zero arithmetic, restored-SP or unexpected-write discrepancies. Stronger synthetic register save/restore probe: 496/496 PASS. Shared interpreter, sparse ROM excerpts, no full startup, IRQ, timing or hardware qualification. [CAL53](05269854-calibration-discovery-53.md).

CAL54 reran three exact published CPU16 synthetic regressions: 729552 executions PASS. Added and published exhaustive immediate byte ALU extension, 4194304 executions PASS across 16 mnemonics, complementary to existing ADDA/SUBA. Combined final successful runs 4923856 (not unique historic coverage); all 18 byte immediate ALU mnemonics now exhaustively exercised in both shared-interpreter frame modes. Two DSP shifts remain unsupported. Ordinary synthetic tests only, no new stock ROM execution, full startup, IRQ, timing or hardware qualification. [CAL54](05269854-calibration-discovery-54.md).

CAL55 executed isolated original DelayLoop nominal instruction sequences: 2565 distinct combinations in each of two shared-interpreter frame modes (5130 calls, 3043820 instructions), all register/stack and closed-form count assertions passed. Published exact tested portable script, repeat output identical. ASLM short-delay branch excluded. RawScaleF4 and DelayLoop now have partial isolated nominal instruction-level evidence among the 12 CAL51 startup callees; full startup and actual timing/physical retention remain unqualified. [CAL55](05269854-calibration-discovery-55.md).

CAL56 executed isolated original Lookup2D on valid synthetic unsigned tables: 16384 fixture/input combinations in each of two shared-interpreter modes, 32768 calls and 1704276 modeled instructions, exact A output and preserved E/Y/Z/K/SP/SK throughout. Preliminary B-output assumption not confirmed; source/binary annotation and side-effect contract open. Exact tested portable regression published. Historical count of three partial helper entries is superseded by CAL63/76; Lookup2D stock provenance remains blocked. No full stock startup, physical timing, IRQ or retention qualification. [CAL56](05269854-calibration-discovery-56.md).

CAL57 reran the same 32768 nominal Lookup2D calls (1704276 modeled instructions), adding transfer-instruction observation. A and prior preservation checks pass; B differs from A in 30400 cases, equals A in 2368, and TAB is not executed in this population. Therefore B duplication is not a universal nominal output contract. Annotation comparison: 128 source mnemonics versus 125 decoded instructions, 124 aligned matches, one replacement region; 34/34 static targets on valid decoded boundaries. Decoder/annotation reconciliation remains open; no code correction. Exact observational runner published. No new unique inputs or callee qualification. [CAL57](05269854-calibration-discovery-57.md).

CAL58 independently compared 12 CPU16 transfer/exchange encodings and semantics against manufacturer AN1283 Table 9 and executed 196608 new synthetic regression calls, all PASS for registers/CCR/PC and no data-memory access. Exact portable test published. Archived bank0 source independently hash-matched the pinned source, reproducing the CAL57 128/125 mnemonic discrepancy; not a connector artifact. Evidence supports tested decoder interpretation, not complete semantics or the origin of the annotation discrepancy. No new stock execution or additional startup callee qualification. [CAL58](05269854-calibration-discovery-58.md).

CAL59 rechecked local DNS: no address for three GitHub hosts, curl exit 6 and Git exit 128; connector still available. Retained core and excerpt verified. New nominal signed-format hypothesis review: 16384 calls, 886392 modeled instructions, 8852 signed-reference discrepancies (56 exact knots and 8796 interiors; no clamped discrepancy), zero checked preservation or fixture-integrity discrepancies. Signed contract OPEN; cause unresolved, no proven core defect or changes. Portable observation runner published, intentionally exits 1 on discrepancies. [CAL59](05269854-calibration-discovery-59.md).

CAL60 reproduced CAL59 exactly (exit 1, byte-identical log). An independently formulated rational oracle agrees with prior directional truncation in all 16384 shared-interpreter calls. 8830 outputs outside floor/ceil, 6450 differ by more than one from exact rational, 2934 of 10032 exact-integral cases disagree. Rounding-only explanation rejected. Source and XDF generator signed-format annotations agree, but are not independent OEM qualification. Exact tested rational observation runner published; exit 0 denotes completed observation, not signed PASS. Root cause remains OPEN; no new unique input or callee coverage. [CAL60](05269854-calibration-discovery-60.md).

CAL61 partial: independent arithmetic-only screening of five nominal representation countermodels over the same 8192 synthetic tuples. None reproduces CAL60 aggregate signatures. Unsigned interpolation followed by signed decoding produces 1629 mismatches, all cross-sign interiors, versus CAL59 observed 4426 including 28 exact knots. No new ECU execution or unique coverage; signed contract/root cause and S01 OPEN. [CAL61](05269854-calibration-discovery-61.md).

CAL62 aggregate overlap analysis: 219 feasible integer overlap counts; at least 2769/2987 same-sign interiors disagree with the signed reference and at least 2797 equal-reference outputs disagree with both references per mode. All 28 failing knots disagree with both references; individual identities not available in published counters. No new emulator execution or unique input coverage. Root cause, signed contract and S01 OPEN. [CAL62](05269854-calibration-discovery-62.md).

**CAL63 provenance gate:** both recovered full original copies match ROM SHA-256 and CAL56 Git blob; all four CPU16/ISA pins match. The actual documented 272-byte slice differs from the historical excerpt hash, and none of 130801 contiguous windows matches that historical hash. Independent isolated scratch nominal check aborted at the existing integrity guard, with no completed numerical evidence. Historical CAL56–62 observations remain documented, but stock-image correspondence and unsigned/signed Lookup2D qualification require provenance reconciliation. Numerical reproduction BLOCKED_PROVENANCE; S01 OPEN. [CAL63](05269854-calibration-discovery-63.md).

CAL64 recovery census: rehashed both original copies; confirmed CAL63 discrepancy. Three recovered ZIP archives, 939 non-directory members, no 272-byte member; no loose 272-byte file under /mnt/data. Six indexed GitHub text references to the historical pin, no recovered artifact or acquisition log. Scoped search only. Numerical reproduction remains BLOCKED_PROVENANCE; no new execution. [CAL64](05269854-calibration-discovery-64.md).

CAL65 independent reference: arithmetic-only sweep of all 16809345 signed-delta/span/progress tuples, 635841 integral rational results, zero discrepancies in seven numerical properties. Canonical endpoints plus integer translation identity, not an exhaustive execution of every endpoint pair or an OEM contract validation. Historical provenance gate unchanged; no new ECU execution. [CAL65](05269854-calibration-discovery-65.md).

CAL66 independent arithmetic width review: 16809345 tuples, 944292 products outside signed int16, zero outside unsigned 16-bit magnitude or signed 17-bit. Truncated 8/12/16 fractional-bit coefficient models yield 4088992/446400/281152 mismatches respectively, all at most one unit, no endpoint discrepancies. Mathematical countermodels only. Historical provenance gate unchanged; no new ECU execution. [CAL66](05269854-calibration-discovery-66.md).

CAL67 portable reference: published and locally executed standalone Python synthetic reference generator, 8192 individual rows and 5016 integral rational results; remote Git blob matches local. Canonical JSONL digest independently reproduced. Reference predictions only, not observed ECU outputs. Original-image and slice hashes rechecked; historical provenance gate unchanged. [CAL67](05269854-calibration-discovery-67.md).

CAL68 independent comparator: canonical CAL67 reference digest independently reproduced, 8192 rows. Published standalone numeric JSONL comparator; 12/12 function-level synthetic tests pass, including 28 deliberate artificial knot discrepancies and rejection of incomplete/invalid data. Actual observation rows absent; historical provenance gate unchanged. No ECU execution. [CAL68](05269854-calibration-discovery-68.md).

CAL69 read-only XDF inventory review: 10/10 manifest consistency assertions pass; 347 unique table headers and embedded Z identifiers, 45 curated, 39 unique condition-list headers disjoint from table headers. Explicit class-specific publication admission and independently verified actual XML remain necessary; strict geometry FAIL unchanged. Lookup2D paused at provenance gate. [CAL69](05269854-calibration-discovery-69.md).

CAL70 published-file readback: canonical and curated XDF contain 37 and 121 items; zero duplicate IDs, zero unknown table Z addresses, all 37 canonical IDs/types/titles/primary addresses preserved, 33 inner bodies identical and four differ. Curated 45/45 table-address membership matches manifest. Historical full scratch XDF not recovered; its separate extra node remains unqualified. Limited lexical checks, no native validation. Strict full geometry FAIL retained. [CAL70](05269854-calibration-discovery-70.md).

CAL71 checkout portability: 9/9 Linux synthetic filesystem assertions and 4/4 isolated Git checkout assertions PASS. Added scoped .gitattributes -text for the SHA-pinned curated seed; seed Git blob unchanged. Native Windows/TunerPro and actual generation remain untested. Strict full geometry FAIL and Lookup2D provenance gate unchanged. [CAL71](05269854-calibration-discovery-71.md).

CAL72 deterministic ledger serialization: explicit LF in identity helper, current blob 0d08781df3dfce168b6665c317607b7802fba2cf supersedes historical CAL43 helper pin. Published portable synthetic regression, 13/13 PASS; 14/14 scratch checks overlap. 424 synthetic items, 121 seed reservations, no actual integrated regeneration or native Windows/TunerPro test. Full geometry FAIL and Lookup2D provenance gate unchanged. [CAL72](05269854-calibration-discovery-72.md).

CAL73 physical metadata disposition: exact CAL23 metadata re-read; 50 unique raw one-byte records remain physically unqualified across 18 domains. Planning groups: 18 MAP absolute/boundary/base/learned-limit, five BARO absolute, 17 pressure differences/margins/offsets with nominal references, eight voltage, two special domains without nominal reference. Existing 48 nominal references retained without promotion. Native Windows and TunerPro qualification DEFERRED_POST_S01 by agreement; strict full geometry FAIL retained. [CAL73](05269854-calibration-discovery-73.md).

CAL74 physical evidence reuse: MAIN-62/63/64 and CAL22/24/47 reconciled; targeted cross-repository and Library searches located no independently calibrated physical SBEC3 capture in returned results. Seven dependency groups cover all 50 physical-open records (18 MAP, five BARO, 17 pressure differences/margins/offsets, five corrected voltage, three voltage margins, two special). No new physical qualification or execution; reuse existing stationary bench plan and logger references. Windows/TunerPro DEFERRED_POST_S01. [CAL74](05269854-calibration-discovery-74.md).

CAL75 adaptation evidence reconciliation: reuse CAL48–55 and MAIN45/54/59–62; separate O2-cell, cam-correction and fuel-trim results do not establish the candidate arrays' retention. RawScaleF4 and DelayLoop retain partial isolated stock evidence, Lookup2D historical stock correspondence blocked per CAL63. MAIN61 corroborates CAL53 normalization provenance only. CAL37 historical extra-node shape (six rows, 25 bytes including header) narrows CAL21 inventory to one candidate out of 39; actual historical XML not recovered and strict geometry FAIL retained. Restored CAL63–75 index links. No new execution or physical qualification. [CAL75](05269854-calibration-discovery-75.md).

CAL76 composed startup evidence: MAIN66 reused without repeating its arithmetic review. Catalogue identifies existing scoped composed observations for ObdReadiness and NvChecksum, in addition to prior partial isolated RawScaleF4 and DelayLoop. Twelve-helper navigation partition: two partial isolated, two partial composed, one provenance-blocked, seven without comparable confirmation in this scoped review. Two corresponding runner files retrieved; no historical local identity claim or new execution. Full lifecycle remains OPEN. [CAL76](05269854-calibration-discovery-76.md).

CAL77 current artifact identity: six remote Git blobs match CAL71/72 and CAL43 pins as applicable. Current versus historical ledger helper pin corrected. MAIN67 corroborates CAL55 fragment provenance and adds distinct 256-KB representative nominal evidence; no duplicate run. CAL45 historical class-shape confirmation retained separately from CAL75 documentary narrowing; strict geometry FAIL. No new functional qualification. [CAL77](05269854-calibration-discovery-77.md).

CAL78 native CLI: exact CAL67/68 published sources reconstructed and verified. Initial CLI checks found duplicate JSON fields accepted. Fixed parser with explicit UTF-8 and unique fields; published comparator and portable test, both remote blobs match tested local bytes. Two complete Linux Python 3.13.5 runs, 15/15 each and identical stdout. This closes CAL68 CLI testing gap only; synthetic observations, no new stock execution or provenance resolution. [CAL78](05269854-calibration-discovery-78.md).

CAL79 publication path preflight: current helper now rejects accidental file-role aliases before publication. Native Linux disposable filesystem regression 11/11 PASS, exact remote/local helper and test blobs matched. Existing seed digest requirement retained; actual pinned curated seed unavailable locally, no full publication or integrated generation. [CAL79](05269854-calibration-discovery-79.md).

CAL80 native synthetic publication lifecycle on current CAL79 helper: 10/10 PASS twice, identical output. Full synthetic publish/check cycle preserves 121 seed IDs and 424 active items, retirement/reactivation and failed-publication retry reservations. Test-only independently hashed synthetic seed; production hash unchanged. Published exact test, no actual pinned XDF generation or stock execution. MAIN70 short nominal DelayLoop evidence reused without repetition. [CAL80](05269854-calibration-discovery-80.md).

## Open work, ordered

1. Complete adaptation lifecycle qualification (computed ownership, reset branches, controlled read-only stationary bench observations, retained-supply versus complete power loss).
2. Reconcile strict table scope and separate class verification without suppressing unexpected structures; retain explicit failure status until the intended contract is validated.
3. Independently qualify physical sensor units and ensure nominal/display metadata is not confused with physical measurement; no automatic admission of unrepresented records.
4. Windows filesystem and TunerPro compatibility, including external ID references — DEFERRED_POST_S01; not a prerequisite for S01 closure.
5. Continue discovery completeness and native scheduling/timing qualification where evidence is available.

No automatic release, no stock calibration edits, no ASM/FLASH changes, no CI invocation. This status report should be updated on later qualified stages; it does not supersede individual evidence documents.

# SBEC3 and CPU16 research register / Реестр исследований SBEC3 и CPU16

Split from the central register of ECU-Test-Bench on 2026-12-22 (owner decision). Each entry keeps its ID, evidence commit, level and open items; `Moved to` gives the new place of files that moved out of the bench. Generated from [research_register.json](research_register.json) by `registry/check_registry.py --write`; edit the JSON, then regenerate.

Выделен из центрального реестра ECU-Test-Bench 22.12.2026 (решение владельца). Каждая запись сохраняет ID, коммит доказательств, уровень и открытые пункты; `Moved to` — новое место файлов, перенесённых со стенда. Собирается из [research_register.json](research_register.json) командой `registry/check_registry.py --write`; правится JSON, затем пересборка.

Entries / записей: 447. Source / источник: ECU-Test-Bench `04b8d8b9bc` (private bench repository / приватный репозиторий стенда).

## CPU16-emulator (73)

### CPU16-G05-FIRST-MAIN-EXECUTION-01-20261211
- **ROM:** Synthetic flat RAM; no stock ROM
- **Architecture:** CPU16
- **Level:** Scoped owner native instruction-model PASS, original package and native primary artifacts reconciled; no rerun
- **Scope:** 32 distinct model scenarios across CPU and RawFrameCPU, four addresses, two reset types, two CCR representatives. 128 loops / 512 Main instructions / 192 supporting startup instructions. 32/32 trace chains continuous; prepared 12/12, native 3/3 SHA-256; six dependencies and runner match; four pinned Git source blobs matched. Both original ZIP CRCs pass. No stock image, MMIO, peripherals, observed or physical CLT, new ISA forms or additive unique coverage. Reset Handler prepared package preserved separately; prior native archive not supplied.
- **Path:** validation/nominal_2026-12-11/cpu16_first_main_execution01/README.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-11/cpu16_first_main_execution01/README.md
- **Evidence commit:** eb74f3f36ee51b3842e90d49b7916898d263b702
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Standalone Reset Handler native primary archive; Reset ingress native primary archive; Synthetic peripheral lifecycle; stock Reset-to-Main; observed and physical CLT

### CPU16-G05-MMIO-FAULT-REQUAL-01-20261212
- **ROM:** Synthetic CPU-only fixture; no stock ROM
- **Architecture:** CPU16
- **Level:** Owner native scoped PASS; coordinator independently verified original ZIP, manifest hashes, source identities and row-level offline invariants; no new runtime
- **Scope:** Owner native PASS of replacement synthetic host fault-session policy, not original historical package. Both CPU and RawFrameCPU: 8 cases each, 42 decision rows, 18 dispatch attempts, 4 completed, 12 access faults, 2 internal faults, 4 admission denials, 18 latched denials, 2 boundary faults, 16 reset vector word reads. Coordinator separately recomputed all row totals and 152 offline predicates: 84 boundary receipt matches, 24 unchanged no-dispatch snapshots, 18 step increments, 14 fault effect policy checks, 4 reset trace checks, 4 callback mutation/no-success-trace checks, 2 partial RAM and 2 partial MMIO checks. Retained partial effects are intentional; no rollback or retry claim. Original 9031-byte attachment published byte-identically; ZIP CRC PASS and 3/3 internal SHA-256 entries matched. Four pinned core files verified by Git blob and SHA-256; runner verified by blob/SHA-256; eight embedded dependencies independently hashed and matched reported pins. No historical coverage, no new ISA forms, no nominal/observed/physical CLT, no stock ROM, no hardware exception or bus timing claim. No coordinator native rerun; S01 C01 OPEN.
- **Path:** validation/nominal_2026-12-12/cpu16_mmio_fault_requal01/RESULT.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-12/cpu16_mmio_fault_requal01/RESULT.md
- **Evidence commit:** a38e78bf98c1c4c630cc8e4027751e03093f2773
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Original historical fault package not recovered; no historical parity; IRQ recognition integration separate; IRQ7/arbitration/entry and physical behavior outside scope; S01 C01 OPEN

### CPU16-G05-IRQ7-RECOGNITION-CONTRACT-01-20261212
- **ROM:** Synthetic host unit contract; no stock ROM
- **Architecture:** CPU16
- **Level:** Owner native contract unit PASS; coordinator independently verified 3/3 primary hashes, runner SHA-256/Git blob, exit and count arithmetic
- **Scope:** 4900 assertions across 19 categories; launcher and unit counts agree, exit 0. No new CPU execution or ISA forms, no observed/physical/nominal CLT. Original ZIP not reopened by coordinator; owner reports CRC PASS. No additive coverage.
- **Path:** validation/nominal_2026-12-12/cpu16_irq7_contract01/RESULT.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-12/cpu16_irq7_contract01/RESULT.md
- **Evidence commit:** c980c718bba0e46626110200ecbaef780e1e3dc3
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Actual CPU retirement/IP transition integration; LPSTOP, arbitration, exception entry and physical timing

### CPU16-G05-IRQ7-INTEGRATION-01-20261212
- **ROM:** Synthetic CPU-only fixtures; no stock ROM
- **Architecture:** CPU16
- **Level:** Owner native scoped PASS; coordinator independently verified 3/3 primary member hashes, three runner SHA-256 pins, four firmware SHA-256/Git blob pairs and 914 offline event consistency predicates
- **Scope:** 24 cases, 300 events: 90 samples, 118 decisions, 46 receipts, 44 mock acceptance outcomes, two resets. 38 completed retirements, four admission denials, two access faults, two latched denials; 34 accepted and ten rejected mock acceptances. All final states and 12 paired CPU/RawFrameCPU histories match. Independent checks cover event totals, counters, decision consistency, null timing, fault-delay preservation, mock acceptance counters and unchanged CPU PC/IP/step count, final/pair equality; not a full independent contract replay. Owner reports full replay and eight dependency checks; coordinator did not repeat those checks or reopen original ZIP. No actual IRQ entry, IACK, arbitration, hardware wake, LPSTOP qualification, CLT or ROM. No new ISA forms or additive coverage.
- **Path:** validation/nominal_2026-12-12/cpu16_irq7_integration01/RESULT.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-12/cpu16_irq7_integration01/RESULT.md
- **Evidence commit:** 8c1467b9d651545c283c0d69c83d7e7c69ca2505
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** IRQ arbitration attempt 01 blocked by DNS before execution; 5395 assertions pending; Actual IRQ entry/IACK, LPSTOP wake and physical timing; Original ZIP not independently rehashed; S01 C01 OPEN

### CPU16-G05-IRQ7-ENTRY-01-20261212
- **ROM:** Synthetic CPU-only fixtures; no stock ROM
- **Architecture:** CPU16
- **Level:** Owner scoped native PASS; coordinator independently checked original ZIP, all member SHA-256 and Git blob identities, exact 2048-case matrix, serialized states/traces and 16 guard labels
- **Scope:** Isolated synthetic supplied-handler entry and return. Exact designed matrix of two CPU variants, 64 PC values, eight IP levels and two correlated fixture configurations (flags/stack/handler), not full independent Cartesian product of all six individual fields. All 2048 serialized entry states, final states and ordered stack traces match independent arithmetic checks, 1024 CPU-pair histories match, all 16 guard statuses present. 1536 return bank carries including 96 wraps, 1024 stack bank crossings. Owner full register preservation and rejection snapshots not serialized; not independently replayed. No actual arbitration-to-entry integration, IACK, vector acquisition, wake, bus fault policy, physical timing or stock ROM. No coordinator native rerun, new ISA forms or additive unique coverage. Owner repeat 02 remains separate and no additional coverage claimed.
- **Path:** validation/nominal_2026-12-12/cpu16_irq7_entry01/RESULT.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-12/cpu16_irq7_entry01/RESULT.md
- **Evidence commit:** 850709a184a078647ce8591f3ad408ff56405633
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Arbitration contract and integration evidence review; IRQ7 entry integration and IACK contract review; Full register and rejected guard snapshots not available in serialized record; S01 C01 OPEN

### CPU16-G05-IRQ-ARBITRATION-CONTRACT-01-20261212
- **ROM:** Synthetic host model; no stock ROM
- **Architecture:** CPU16
- **Level:** Owner contract unit PASS; published result manifest 3/3 and runner SHA-256 independently matched
- **Scope:** 5395 assertions across 27 categories; 1152 priority matrix checks, 897 eligible and 255 empty selections. Exit 0. Serialized synthetic host priority-selection contract only; no actual CPU instruction execution, IRQ entry, IACK, same-level arbitration, vector selection, wake or physical timing. Owner ZIP reported CRC and SHA-256 checked; original container not independently reopened by this reconciliation. Earlier failed attempts retained, not counted as successful executions.
- **Path:** validation/nominal_2026-12-12/cpu16_irq_arbitration_contract01/RESULT.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-12/cpu16_irq_arbitration_contract01/RESULT.md
- **Evidence commit:** 878f52d72dcb42bc3a985e88fc85b396e7b30528
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Physical and derivative-specific behavior; Actual hardware wake and timing

### CPU16-G05-IRQ-ARBITRATION-INTEGRATION-01-20261212
- **ROM:** Synthetic host model; no stock ROM
- **Architecture:** CPU16
- **Level:** Owner scoped native PASS; 3/3 primary manifest hashes and runner SHA-256 independently matched; owner offline replay reported
- **Scope:** 20 synthetic cases, 214 events, 76 samples, 56 offers, 46 mock commits, 26 step receipts (20 completed instructions, two denials, two access faults, two latched denials), two warm resets and eight window changes. Owner independent replay reported 599 checks. No actual IRQ entry, physical IACK, hardware wake, stock ROM or timing. Exit 0; original ZIP owner-reviewed, not independently reopened here. No new aggregate credit.
- **Path:** validation/nominal_2026-12-12/cpu16_irq_arbitration_integration01/RESULT.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-12/cpu16_irq_arbitration_integration01/RESULT.md
- **Evidence commit:** 878f52d72dcb42bc3a985e88fc85b396e7b30528
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Physical arbitration and wake; Derivative-specific behavior

### CPU16-G05-IRQ7-ENTRY-INTEGRATION-01-20261212
- **ROM:** Synthetic host model; no stock ROM
- **Architecture:** CPU16
- **Level:** Owner scoped native PASS; 3/3 primary manifest hashes and runner SHA-256 independently matched; owner offline replay reported
- **Scope:** 18 cases, 172 events, 16 entry transitions, 32 completed instructions, 18 rejected entries, 72 samples, 32 offers, two synthetic fault guards. Owner reported 297 grouped offline checks. Synthetic running-boundary entry with supplied handler, not actual IACK/vector lookup, wake, fault recovery or physical hardware qualification. Fresh session is not hardware reset. Exit 0. Owner ZIP reported CRC/SHA-256 verified; original container not independently reopened here. Separate repeat evidence not added.
- **Path:** validation/nominal_2026-12-12/cpu16_irq7_entry_integration01/RESULT.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-12/cpu16_irq7_entry_integration01/RESULT.md
- **Evidence commit:** 878f52d72dcb42bc3a985e88fc85b396e7b30528
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Physical entry and timing; Hardware fault recovery and wake

### CPU16-G05-IACK-VECTOR-CONTRACT-01-20261212
- **ROM:** Synthetic host model; no stock ROM
- **Architecture:** CPU16
- **Level:** Cloud pure contract unit PASS; 3/3 canonical manifest hashes, canonical runner SHA-256 and 6/6 independent audit manifest hashes independently matched
- **Scope:** Canonical 40244 assertions across 15 categories, exit 0. Separate independent reference 16432 assertions and 9296 grouped cross-comparisons, all reported PASS; these are overlapping checks, not additional coverage. 1806 normalized outcome choices, 1421 admitted and 385 blocked. Explicit synthetic host admission policy, not a silicon rejection claim. No actual CPU execution, physical IACK, same-level arbitration, hardware bus fault recovery, wake, or stock ROM. Canonical and independent audit ZIPs not independently reopened in this reconciliation.
- **Path:** validation/nominal_2026-12-12/cpu16_iack_vector_contract01/RESULT.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-12/cpu16_iack_vector_contract01/RESULT.md
- **Evidence commit:** 878f52d72dcb42bc3a985e88fc85b396e7b30528
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Physical IACK and hardware-specific behavior; Bus fault recovery and timing

### CPU16-G05-IACK-VECTOR-INTEGRATION-01-20261212
- **ROM:** Synthetic host model; no stock ROM
- **Architecture:** CPU16
- **Level:** Owner scoped native PASS; six published JSON parts independently hashed and reassembled exactly; launcher, exit code and runner SHA-256 verified
- **Scope:** 580 cases and 18 guards, 3596 events, 580 frames, 1160 logical acknowledge observations, 406 logical fetch attempts (348 successful reads, 58 injected faults), 290 transfers and 290 blocked transactions, 580 completed instructions. Owner reported 4485 grouped offline checks and 290 matching CPU/RawFrameCPU pairs. Synthetic flat-memory, caller-selected level only; no recognition-to-IACK binding, real IARB, physical bus or hardware fault recovery/wake/timing. Original ZIP owner-reviewed, not independently reopened; 4765639-byte native JSON reassembled with exact SHA-256, separate owner provenance retained. No repeat or additive coverage.
- **Path:** validation/nominal_2026-12-12/cpu16_iack_vector_integration01/owner_144937/REVIEW.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-12/cpu16_iack_vector_integration01/owner_144937/REVIEW.md
- **Evidence commit:** 878f52d72dcb42bc3a985e88fc85b396e7b30528
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Recognition/arbitration-to-entry integration; Physical bus, wake, reset and hardware timing

### CPU16-G05-IARB-CONTRACT-01-20261212
- **ROM:** Synthetic host contract; no stock ROM
- **Architecture:** CPU16
- **Level:** Owner cloud native contract unit PASS; coordinator independently verified 4/4 manifest hashes, 1904 distinct serialized rows and assertion count
- **Scope:** 9649 reported assertions, 1904 distinct serialized matrix rows, scoped synthetic host model. No CPU execution or new ISA forms; actual derivative/module mapping and physical arbitration remain open. Original ZIP and supplementary triple audit not independently reopened by coordinator.
- **Path:** validation/nominal_2026-12-12/cpu16_iarb_contract01/RESULT.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-12/cpu16_iarb_contract01/RESULT.md
- **Evidence commit:** 3634c8a4f307fb7354d93a3cb2b741ddea4050ae
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Actual SBEC3 module-map applicability and physical qualification; Supplementary independent audit manifest review

### CPU16-G05-IARB-IACK-OWNERSHIP-01-20261212
- **ROM:** Synthetic host contract; no stock ROM
- **Architecture:** CPU16
- **Level:** Owner cloud native contract unit PASS; coordinator independently verified 6/6 manifest hashes including canonical sibling dependencies and 154 distinct rows
- **Scope:** 154 distinct serialized rows, 2514 reported grouped assertions; host-only composition. No actual CPU execution, peripheral mapping, physical IACK or CLT. Original ZIP not independently reopened; supplementary matrix review remains separately auditable. No unique coverage increment.
- **Path:** validation/nominal_2026-12-12/cpu16_iarb_iack_integration01/RESULT.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-12/cpu16_iarb_iack_integration01/RESULT.md
- **Evidence commit:** 3634c8a4f307fb7354d93a3cb2b741ddea4050ae
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** CPU integration and derivative applicability; Physical qualification

### CPU16-G05-IARB-UNIFIED-CPU-01-20261212
- **ROM:** Synthetic / reference only
- **Architecture:** CPU16
- **Level:** Owner scoped native PASS; full primary publication independently verified by coordinator
- **Scope:** Owner reports 100 cases, 1252 events, 50 paired fixtures and 10125 documentary predicates PASS; second owner archive reports same primary digest and 9871 documentary predicates, not a second execution credit. Historical pin had only 3 segments (1800000 bytes); superseding CPU16-G05-IARB-PRIMARY-PUBLICATION-20261212 verified 8/8 segments, 4326413 bytes, exact primary SHA-256 and 3/3 manifest hashes. No new coordinator execution, ISA or aggregate unique coverage. Subsequent ALL06 owner receipt reports exact original ZIP publication and remote SHA-256 readback PASS; coordinator verified receipt CRC and 4/4 receipt member digests, and independently matched repository tree blob and byte length at 58f7bef218a7d733af0361ec9a1ea3f61cdb2a4f. Prior missing-original statements refer to earlier evidence pins and are superseded for this exact archive. No new execution or coverage.
- **Path:** validation/nominal_2026-12-12/cpu16_iarb_unified_cpu01/OWNER_REVIEW_161425.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-12/cpu16_iarb_unified_cpu01/OWNER_REVIEW_161425.md
- **Evidence commit:** 7ba6da3b3164275528825cb07cceebb5c9f25821
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Physical, derivative, wake and timing qualification

### CPU16-G05-IARB-SUPPLEMENT-01-20261212
- **ROM:** Synthetic / reference only
- **Architecture:** CPU16
- **Level:** Owner scoped native PASS; coordinator independently verified original ZIP and published primary bytes
- **Scope:** Four exact primary segments reassembled to 2198712 ASCII bytes, SHA-256 matches published manifest; 4/4 member hashes match including launcher, revisions and exit 0. Parsed 42 distinct case keys, 574 event rows, totals match owner report. Owner reports 4880 documentary predicates PASS; coordinator did not repeat semantic checks or CPU run. Base and supplement reported 142 cases and 1826 events, not ISA or unique coverage. Original ZIP not independently reopened. Subsequent direct Python ZIP read: 68279 bytes, SHA-256 cef45fa081a4dc70e660b7bbd3f12f5222a7a45b7bcf23f5e4e5e9b80b34b5b4; CRC PASS, 4/4 manifest hashes match, same native JSON identity as published, 42 distinct case keys, 574 event records, 238 reject records and 21/21 identical cross-core pairs. Original ZIP recovery gate closed. No independent CPU rerun. Subsequent ALL06 owner receipt reports exact original ZIP publication and remote SHA-256 readback PASS; coordinator verified receipt CRC and 4/4 receipt member digests, and independently matched repository tree blob and byte length at 58f7bef218a7d733af0361ec9a1ea3f61cdb2a4f. Prior missing-original statements refer to earlier evidence pins and are superseded for this exact archive. No new execution or coverage.
- **Path:** validation/nominal_2026-12-12/cpu16_iarb_supplement01/RESULT.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-12/cpu16_iarb_supplement01/RESULT.md
- **Evidence commit:** 7ba6da3b3164275528825cb07cceebb5c9f25821
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Physical and derivative qualification, actual timing and wake

### CPU16-G05-RESET-REFERENCE-01-20261212
- **ROM:** Synthetic / reference only
- **Architecture:** CPU16
- **Level:** Owner reference reviewed / standalone unit PASS and owner-scoped CPU integration PASS recorded separately
- **Scope:** Owner distinguishes routine initialization from architectural reset. Reference report reviewed; underlying manual and core audit not independently repeated. 6160 planned base cases, zero executed under this reference report. Separate CPU16-G05-RESET-CONTRACT-01-20261212 establishes pure contract UNIT PASS (22607 assertions, not CPU execution). Reset CPU integration README at group pin 002d5c8f0da9a318c3f342720b8ccc481312f88a describes 56 planned synthetic cases and a mock-qualified launcher; native execution pending, RESULT.md absent at pin. No new qualification credit under this reference ID. Subsequent CPU16-G05-RESET-CPU-INTEGRATION-01-20261212 records owner-scoped CPU integration native PASS; independent primary verification pending. No additional credit under this ID. Subsequent complete primary publication independently verified under CPU16-G05-RESET-CPU-INTEGRATION-01-20261212 (4/4 hashes, 56 distinct cases, 748 events, 28 equal cross-core pairs). This is documentary verification, not a CPU rerun.
- **Path:** validation/nominal_2026-12-12/cpu16_reset_reference01/REFERENCE.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-12/cpu16_reset_reference01/REFERENCE.md
- **Evidence commit:** 7ba6da3b3164275528825cb07cceebb5c9f25821
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Independent architectural reference verification; Actual reset recovery, repeated reset lifecycle, wake and physical timing

### CPU16-G05-IARB-PRIMARY-PUBLICATION-20261212
- **ROM:** Synthetic / reference only
- **Architecture:** CPU16
- **Level:** Coordinator primary publication reconciliation PASS; canonical supplement original ZIP recovered; base original ZIP not reopened
- **Scope:** Supersedes partial publication in CPU16-G05-IARB-UNIFIED-CPU-01-20261212. All 8 base segments reassembled, 4326413 ASCII bytes, exact SHA-256 183289d0895813c0ddc38eed2364eda62695c09c184cdc50833b09237831aef0; 3/3 published manifest hashes PASS; 100 distinct keys, 1252 events, exit 0. Canonical supplement already verified 4/4 hashes, 42 distinct keys and 574 events; owner repeat review reports 4418 documentary predicates including reconstructed synthetic memory, no additional execution credit. Base and supplement primary files copied by exact Git blob identity into central tree. 142 reported cases / 1826 event rows combined, no new coordinator execution or additive unique coverage. Canonical supplement original ZIP independently reopened and matched: 4/4 manifest hashes and exact native JSON; base original ZIP remains unrecovered.
- **Path:** validation/nominal_2026-12-12/cpu16_iarb_unified_cpu01/owner_161624/SHA256SUMS.txt
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-12/cpu16_iarb_unified_cpu01/owner_161624/SHA256SUMS.txt
- **Evidence commit:** 82fd138d8431c04a2ebcdfecff84dc511ef4f78a
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Base original ZIP recovery if required; physical/derivative/wake/timing qualification remain separate; Full branch ancestry synchronization after pending candidates reviewed

### CPU16-G05-IARB-CPU-SUPPLEMENT-01-20261212
- **ROM:** Synthetic / reference only
- **Architecture:** CPU16
- **Level:** Owner scoped native PASS / complete primary JSON independently readback verified / original ZIP published
- **Scope:** Historical summary reports 42 cases, 322 rejections, exit 0; expected and observed agree. CPU16-G05-IARB-GUARDED-OWNER-AUDIT-20261212 records owner audit: original ZIP CRC and 19/19 manifest PASS, 392 CPU events, 5552 documentary predicates, 21 equal cross-core pairs; exact RESULT.md archived. Native JSON (3588769 bytes) and full log still unpublished at audited pin. Distinct adapter, overlaps canonical Composite supplement (238 rejections); no additive coverage or repeat execution credit. Subsequent coordinator direct Python ZIP inspection: exact 164523-byte archive SHA-256 d1d7791d2cfcb04a5176fde2dcad4fc56a091851f2f466935eeaed6b5e5e7522, CRC PASS, 19/19 member hashes verified, 3588769-byte native JSON SHA-256 35bddda608bfcc679eac8172e5427c29967f4adc7bf274a7ef99cc2090afc125, Git blob e3c1844b165809e63cbb8243216cd94b2defc549. 42 distinct case keys, 392 CPU events independently recounted, 322/322 equal logged rejection snapshots, 21/21 identical cross-core pairs, summary expected/observed and native totals agree, exit 0 reported and stderr empty. All 12 archived Bench source SHA-256 and Git blob identities match source_manifest; four recorded firmware core files absent from archive. Owner's 5552-predicate review not independently repeated. Primary bytes verified locally; complete primary publication remains pending. No CPU rerun, ISA or unique aggregate credit. Primary publication 621cba64a19b571678cab088305fe50254669bfc: original ZIP and complete native JSON stored, 3588769 bytes, SHA-256 35bddda608bfcc679eac8172e5427c29967f4adc7bf274a7ef99cc2090afc125, exact previously recorded Git blob e3c1844b165809e63cbb8243216cd94b2defc549. Coordinator retrieved complete JSON, independently matched SHA-256 and parsed PASS with 42 cases and expected aggregate counters. Owner publication log records CRC and 19/19 manifest hashes PASS; binary ZIP not independently reopened in this cycle because connector is text-only. No new execution or additive coverage.
- **Path:** validation/nominal_2026-12-12/cpu16_iarb_cpu_supplement01/owner_162937/summary.json
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-12/cpu16_iarb_cpu_supplement01/owner_162937/summary.json
- **Evidence commit:** 82fd138d8431c04a2ebcdfecff84dc511ef4f78a
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Physical/derivative/wake/timing qualification remains open; Independent ZIP container readback in this cycle unavailable through text-only connector; physical qualification remains open

### CPU16-G05-RESET-CONTRACT-01-20261212
- **ROM:** Synthetic / reference only
- **Architecture:** CPU16
- **Level:** Owner native Python pure contract UNIT PASS; coordinator verified 4/4 manifest hashes and reconciled counts
- **Scope:** Owner reports 22607 assertions PASS, exit 0. Published unit report, launcher and exact runner verified by SHA-256 against manifest. Count reconciliation: 4096 banks + 2048 warm CCR + 16 POR + 16384 partial-known + 63 phase/input/failure = 22607. Pure synthetic projection only; host admission policies are not silicon claims. No new coordinator execution, CPU execution, ISA, stock ROM or aggregate unique coverage. Initial tee failure retained in owner narrative. Original ZIP not independently opened. Subsequent CPU16-G05-RESET-CPU-INTEGRATION-01-20261212 records owner-scoped CPU integration native PASS; independent primary verification pending. No additional credit under this ID. Subsequent complete primary publication independently verified under CPU16-G05-RESET-CPU-INTEGRATION-01-20261212 (4/4 hashes, 56 distinct cases, 748 events, 28 equal cross-core pairs). This is documentary verification, not a CPU rerun.
- **Path:** validation/nominal_2026-12-12/cpu16_reset_contract01/RESULT.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-12/cpu16_reset_contract01/RESULT.md
- **Evidence commit:** 5410d2001a45b192e2911b03890f7caf83afccd2
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Independent architectural source review; actual reset, wake, recovery and physical timing remain open

### CPU16-G05-IARB-GUARDED-OWNER-AUDIT-20261212
- **ROM:** Synthetic / reference only
- **Architecture:** CPU16
- **Level:** Owner scoped native PASS / complete primary JSON independently readback verified / original ZIP published
- **Scope:** Supersedes summary-only evidence for CPU16-G05-IARB-CPU-SUPPLEMENT-01-20261212 in documentary detail, not independent primary verification. Owner reports original ZIP CRC and 19/19 manifest PASS, 42 cases, 322 rejection records, 392 CPU event records, 5552 documentary predicates PASS and 21 equal cross-core pairs. Distinct Guarded adapter, overlaps canonical Composite; zero additive credit. Exact RESULT.md archived. Native JSON 3588769 bytes and full log still unpublished at pin, original ZIP not independently reopened by coordinator. Subsequent coordinator direct Python ZIP inspection: exact 164523-byte archive SHA-256 d1d7791d2cfcb04a5176fde2dcad4fc56a091851f2f466935eeaed6b5e5e7522, CRC PASS, 19/19 member hashes verified, 3588769-byte native JSON SHA-256 35bddda608bfcc679eac8172e5427c29967f4adc7bf274a7ef99cc2090afc125, Git blob e3c1844b165809e63cbb8243216cd94b2defc549. 42 distinct case keys, 392 CPU events independently recounted, 322/322 equal logged rejection snapshots, 21/21 identical cross-core pairs, summary expected/observed and native totals agree, exit 0 reported and stderr empty. All 12 archived Bench source SHA-256 and Git blob identities match source_manifest; four recorded firmware core files absent from archive. Owner's 5552-predicate review not independently repeated. Primary bytes verified locally; complete primary publication remains pending. No CPU rerun, ISA or unique aggregate credit. Primary publication 621cba64a19b571678cab088305fe50254669bfc: original ZIP and complete native JSON stored, 3588769 bytes, SHA-256 35bddda608bfcc679eac8172e5427c29967f4adc7bf274a7ef99cc2090afc125, exact previously recorded Git blob e3c1844b165809e63cbb8243216cd94b2defc549. Coordinator retrieved complete JSON, independently matched SHA-256 and parsed PASS with 42 cases and expected aggregate counters. Owner publication log records CRC and 19/19 manifest hashes PASS; binary ZIP not independently reopened in this cycle because connector is text-only. No new execution or additive coverage.
- **Path:** validation/nominal_2026-12-12/cpu16_iarb_cpu_supplement01/RESULT.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-12/cpu16_iarb_cpu_supplement01/RESULT.md
- **Evidence commit:** 5410d2001a45b192e2911b03890f7caf83afccd2
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Physical/derivative/wake/timing qualification remains open; Independent ZIP container readback in this cycle unavailable through text-only connector; physical qualification remains open

### CPU16-G05-RESET-CPU-INTEGRATION-01-20261212
- **ROM:** Synthetic / reference only
- **Architecture:** CPU16
- **Level:** Owner scoped native PASS; coordinator independently verified complete published primary bytes, manifest and logged case/event counts
- **Scope:** Owner reports 56 cases, 748 events, 56 assertions/releases, 200 vector attempts, 28 projections, 28 blocked, 14 warm NOP retirements, 374 rejection events, 20 IARB identity probes, 28 equal cross-core pairs, 7446 documentary predicates PASS, exit 0, original ZIP CRC and 4/4 member hashes PASS. Coordinator independently matched runner and launcher SHA-256 against published pins and verified 56=2*2*14=28+28, 28 pairs and 14 warm NOPs consistent with plan. Native JSON 1525355 bytes, declared SHA-256 7d58b9cc967d8da24641d4ab15fb993a2cb1eb066c450535e13ffcccf88747bf, reported blob 43d3f4e93e555ef42186f46c1a43acdbe5dac48d returned 404. Library archive located but raw-byte materialization denied. Owner result only, not independent replay or actual silicon reset, repeated reset lifecycle or hardware recovery. No new coordinator executions, ISA or additive coverage. Subsequent publication at f72ff5dcce162949f17899f04c9aa5d9a169fb29 resolves the historical 404 and raw-access gap for primary records: four ordered parts reassembled to 1525355 ASCII bytes with exact declared SHA-256; 4/4 manifest hashes independently match, exit 0; 56 distinct CPU/kind/case keys, 748 event rows (56 assert, 56 release, 200 vector, 28 commit, 14 step, 374 reject, 20 owner_probe), 28/28 cross-core pairs equal after removing CPU label. Published exact blobs archived in central branch. Original ZIP container not independently reopened; owner's 7446 predicates not independently repeated. No CPU rerun or added coverage. Subsequent ALL06 owner receipt reports exact original ZIP publication and remote SHA-256 readback PASS; coordinator verified receipt CRC and 4/4 receipt member digests, and independently matched repository tree blob and byte length at 58f7bef218a7d733af0361ec9a1ea3f61cdb2a4f. Prior missing-original statements refer to earlier evidence pins and are superseded for this exact archive. No new execution or coverage.
- **Path:** validation/nominal_2026-12-12/cpu16_reset_cpu_integration01/OWNER_REVIEW_164724.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-12/cpu16_reset_cpu_integration01/OWNER_REVIEW_164724.md
- **Evidence commit:** 7ec1e88855da4f9990471d829c4a1556e629ecbb
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Independent architectural reference verification, repeated reset lifecycle, actual hardware reset/recovery, wake and timing

### CPU16-G05-WAI-WAKE-INTEGRATION-01-20261212
- **ROM:** Synthetic / reference only
- **Architecture:** CPU16
- **Level:** Owner scoped native PASS / complete primary JSON independently readback verified / original ZIP published
- **Scope:** Owner reports 112 cases, 1960 events, 56 wakes, 54 masked and 2 IRQ7/IP7 deferred; 112 WAI retirements plus 168 further retirements, 840 rejection observations, 56 cross-core pairs and 20500 documentary predicates. Coordinator independently verified SHA-256 of three published original log/revision/exit members and the pinned runner against the 16-entry original manifest. Original native JSON (4338826 bytes, SHA-256 2c688637c7e013442467d9810bf8d24934f4e2ce36230564b7aff924476125eb) and archive-contained dependencies not present in central tree; original ZIP not reopened by coordinator in this cycle. No new execution or additive unique coverage. Primary publication 621cba64a19b571678cab088305fe50254669bfc: original ZIP and complete native JSON stored, 4338826 bytes, SHA-256 2c688637c7e013442467d9810bf8d24934f4e2ce36230564b7aff924476125eb, exact previously recorded Git blob 60794a75c052cfe838b9b997bb25383a46fa4e6c. Coordinator retrieved complete JSON, independently matched SHA-256 and parsed PASS with 112 cases and expected aggregate counters. Owner publication log records CRC and 16/16 manifest hashes PASS; binary ZIP not independently reopened in this cycle because connector is text-only. No new execution or additive coverage.
- **Path:** validation/nominal_2026-12-12/cpu16_wai_wake_integration01/OWNER_REVIEW_165805.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-12/cpu16_wai_wake_integration01/OWNER_REVIEW_165805.md
- **Evidence commit:** 23d97351e700a570ca74646b6923bd68d155874c
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Physical wake, IRQ7/IP7, derivative mapping, clock/bus timing and stock ROM remain unqualified; Independent ZIP container readback in this cycle unavailable through text-only connector; physical qualification remains open

### CPU16-G05-LPSTOP-ADMISSION-01-20261212
- **ROM:** Synthetic / reference only
- **Architecture:** CPU16
- **Level:** Owner cloud native pure contract UNIT PASS; coordinator verified 4/4 manifest hashes
- **Scope:** Owner reports 6186 assertions: 32 entry, 512 mask pairs, 4096 saved-IP invariance, 512 IRQ7 deferred, 512 S=1 bypass, 512 withdrawal, 10 invalid inputs; 321 admit and 191 stopped. Coordinator independently verified all four original manifest-member SHA-256, including runner and unit JSON, and reconciled counts. Pure synthetic admission model only, not CPU execution. No new coordinator execution, ISA, physical wake or additive coverage.
- **Path:** validation/nominal_2026-12-12/cpu16_lpstop_admission01/RESULT.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-12/cpu16_lpstop_admission01/RESULT.md
- **Evidence commit:** 23d97351e700a570ca74646b6923bd68d155874c
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Original ZIP container not independently reopened; Physical stop-clock sampling, restart, IRQ7 and architectural/derivative qualification remain open

### CPU16-G05-LPSTOP-CPU-INTEGRATION-01-20261212
- **ROM:** Synthetic / reference only
- **Architecture:** CPU16
- **Level:** Owner scoped native PASS / complete original ZIP and primary JSON published / coordinator exact Git identities and full JSON SHA-256 verified
- **Scope:** Owner reports 160 cases, 2220 events, 54 full wakes, 58 masked, 16 S=1 bypass, 16 withdrawn, 16 IRQ7 deferred, 338 retirements, 1058 rejection observations, 80 cross-core pairs and 16408 documentary predicates. Coordinator independently verified six available original manifest members (runner, oracle, exit, log, review JSON and revisions). Full native JSON (2948348 bytes, SHA-256 1d1aed664dad489ab9cc575991ef03d760fee79c35b697af72d286abf17baa5c) and archived dependency copies not present in central tree; original ZIP not reopened by coordinator. No new execution or additive unique coverage. Subsequent coordinator reconciliation matched all 13 dependency content SHA-256 values against the LPSTOP archive manifest: eight Bench sources at 23d97351e700a570ca74646b6923bd68d155874c, four firmware core sources at afa7bdb4043e2b3341a329a5c1bcca48dba3304e, and run_integration.py from original uploaded Guarded supplement (sources/run_integration.py, SHA-256 f5842342513020c71726bf47e0c61934f59b1be2e809b138d8308250fef96d71). The similarly named arbitration-integration source does not match and was excluded. Combined with six previously verified published manifest members, 19/20 content digests now have matching evidence; this is not verification of 19 members read from the original LPSTOP ZIP. Only native.json remains unmatched. Library located exact named 121818-byte ZIP but raw-byte materialization denied. No rerun. Coordinator directly reopened the exact uploaded original LPSTOP ZIP (121818 bytes, SHA-256 e1a67b72f76e47f7905942ea878c557a0a178562c615155ebf75479064fcb745, Git blob 759baf07482d223e654ca291b6c230eecba2b0ec). CRC PASS, all 20 original manifest-member SHA-256 PASS. Primary native JSON 2948348 bytes, SHA-256 1d1aed664dad489ab9cc575991ef03d760fee79c35b697af72d286abf17baa5c, Git blob 48f671a1e10b8e96136d14a226e1b34a991152ec. Independent recount: 160 cases, 2220 events, 54 returned, 58 masked, 16 inhibited, 16 withdrawn, 16 IRQ7 deferred, 1058 rejection events, 80/80 identical cross-core pairs excluding CPU label, exit 0. Exact primary bytes recovered and verified locally, not yet transferred to GitHub. No new execution or additive coverage. Primary publication at f291e052a6555e83d45c81077bd48e10e4bfa0a5: the exact original ZIP (121818 bytes, Git blob 759baf07482d223e654ca291b6c230eecba2b0ec) and native JSON (2948348 bytes, Git blob 48f671a1e10b8e96136d14a226e1b34a991152ec) are archived in Git. Both original Git identities and lengths verified against the published tree; full native JSON independently retrieved from GitHub and SHA-256 1d1aed664dad489ab9cc575991ef03d760fee79c35b697af72d286abf17baa5c matched. Original ZIP locally reopened with CRC and 20/20 manifest hashes PASS; binary ZIP remote readback limited to Git object identity and size, not a second raw-byte download. 160 cases and 2220 events, no new native execution or additive coverage.
- **Path:** validation/nominal_2026-12-12/cpu16_lpstop_cpu_integration01/RESULT.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-12/cpu16_lpstop_cpu_integration01/RESULT.md
- **Evidence commit:** 23d97351e700a570ca74646b6923bd68d155874c
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Repeated stop/reset lifecycle, IRQ7, actual SIM requests and physical clock restart/timing remain unqualified

### CPU16-G05-RESET-EPOCHS-01-20261212
- **ROM:** Synthetic / reference only
- **Architecture:** CPU16
- **Level:** Owner synthetic NATIVE PASS; independent archive review PASS; native evidence package publication COMPLETE
- **Scope:** 12 preflight scenarios, 204 checks; 48 unique synthetic native cases, 24 matching cross-core pairs and 1056 events. ZIP CRC, all 12 manifest entries, four core Git blob and SHA-256 pins, three test source SHA-256 pins verified. Owner archive SHA-256 4d07a450f6b28fb8311190246dbcba77257adc72407da27e58575dde9274b72a, 86943 bytes. Exact preflight, log, exit code, revisions and full native.json published. The latter is 1895354 bytes and its Git blob matches the original archive. Exact original owner ZIP published and verified by repository directory readback (86943 bytes, original Git blob 0b5ef71175af3afe5343bd9d551ed351c993bc91). Native evidence package publication complete. No new coordinator CPU execution, physical recovery, ROM or timing qualification or aggregate unique coverage. Historical preflight: exact reconstructed ZIP published (11965 bytes; SHA-256 b4321ac224b5bfaaef142711236aed6f0ad95dbebe7f7c2bde50e42f1396c4cb; Git blob 9d286fd8354dd521da616ed73ddca04b6a1a5c90); 5/5 reconstruction manifest hashes verified, four exact historical payloads recovered. Distinct historical original container remains unrecovered; no new execution or coverage. Subsequent ALL06 owner receipt reports exact original ZIP publication and remote SHA-256 readback PASS; coordinator verified receipt CRC and 4/4 receipt member digests, and independently matched repository tree blob and byte length at 58f7bef218a7d733af0361ec9a1ea3f61cdb2a4f. Prior missing-original statements refer to earlier evidence pins and are superseded for this exact archive. No new execution or coverage.
- **Path:** validation/nominal_2026-12-12/cpu16_reset_epochs01/RESULT.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-12/cpu16_reset_epochs01/RESULT.md
- **Evidence commit:** df28bf2259b8ede845a1349bcb54c599973ae335
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Original distinct standalone preflight ZIP still unrecovered; verified payload reconstruction published, no repeat recovery required; Physical reset/wake recovery, ROM mapping and timing remain unqualified

### CPU16-G05-RESET-BDM-TERMINAL-01-20261212
- **ROM:** Synthetic / reference only
- **Architecture:** CPU16
- **Level:** Synthetic NATIVE PASS; coordinator archive verification and structural recount PASS; evidence ZIP publication COMPLETE
- **Scope:** Existing software fixture only. No physical/debug protocol, hardware recovery, ROM or timing qualification; no general production core implementation claim. Coordinator reopened exact ZIP and recounted primary native JSON without executing the runner.
- **Path:** validation/nominal_2026-12-12/cpu16_reset_bdm_terminal01/RESULT.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-12/cpu16_reset_bdm_terminal01/RESULT.md
- **Evidence commit:** effdb3c271a4339567926f8d6aec4c4e0e449d8e
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Physical reset and timing, actual debugger behavior and production integration remain unqualified

### CPU16-G05-TDP-LPSTOP-SEAM-01-20261212
- **ROM:** Synthetic / reference only
- **Architecture:** CPU16
- **Level:** Scoped native seam PASS; coordinator documentary readback PASS; primary files published
- **Scope:** Owner reports 256 fixtures, 512 instruction steps and 2690 assertions. Independent readback documented in lifecycle audit: 1923 predicates, 128 matched pairs, 96 logical admissions, 128 inhibited, 32 remain stopped. Logical admission only, no full wake dispatch through combined arbiter. Reconstructed archive published, 411861 bytes, SHA-256 56deff80031588a635e241ba3ea0be5f2bed74fedbeff1cf99eb500e51fa3e02, Git blob c8811c7290fdcef1623c1b0b0d896c767ada5501. Independently verified all three original manifest SHA-256 entries and five reconstructed member CRCs; repository readback matched. Original historical ZIP remains unavailable; no rerun or additive coverage. Subsequent ALL06 owner receipt reports exact original ZIP publication and remote SHA-256 readback PASS; coordinator verified receipt CRC and 4/4 receipt member digests, and independently matched repository tree blob and byte length at 58f7bef218a7d733af0361ec9a1ea3f61cdb2a4f. Prior missing-original statements refer to earlier evidence pins and are superseded for this exact archive. No new execution or coverage.
- **Path:** validation/nominal_2026-12-12/cpu16_tdp_lpstop_seam01/RESULT.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-12/cpu16_tdp_lpstop_seam01/RESULT.md
- **Evidence commit:** 3842128012c98770dbc42b195102476c424b0561
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Combined runtime wake dispatch, broader cases and physical timing remain unqualified

### CPU16-G05-DOUBLE-BUS-FAULT-CONTRACT-01-20261212
- **ROM:** Synthetic / reference only
- **Architecture:** CPU16
- **Level:** Pure contract UNIT PASS reported; coordinator accounting readback PASS; primary files published
- **Scope:** Owner reports 33614 five-event sequences and 327795 assertions. Coordinator read full unit.json, log and manifest, and verified nine accounting/status conditions: matrix size, outcome sum, assertion sum, comparisons per sequence, equal rejection counts, zero CPU executions, zero new ISA forms, exit code and eight examples. No new execution, original archive not reopened or independently rehashed in this cycle. Reconstructed archive published, 18352 bytes, SHA-256 f6f5c714a923e0ae4ec8023d8c7d32f01e21bb60abb0d3ba5e58b9e9d6e4b3c5, Git blob 70e3597cbd7c96b90d37ef5c7d83fffbae9ed26f. Independently verified all four original manifest SHA-256 entries and six reconstructed ZIP members by CRC, byte identity and central directory; repository readback matched. Recounted recorded totals of 33614 sequences and 327795 assertions; eight serialized examples; exit 0. The historical original container remains unavailable; no new execution, hardware qualification or additive coverage. Subsequent ALL06 owner receipt reports exact original ZIP publication and remote SHA-256 readback PASS; coordinator verified receipt CRC and 4/4 receipt member digests, and independently matched repository tree blob and byte length at 58f7bef218a7d733af0361ec9a1ea3f61cdb2a4f. Prior missing-original statements refer to earlier evidence pins and are superseded for this exact archive. No new execution or coverage.
- **Path:** validation/nominal_2026-12-12/cpu16_double_bus_fault_contract01/RESULT.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-12/cpu16_double_bus_fault_contract01/RESULT.md
- **Evidence commit:** 3842128012c98770dbc42b195102476c424b0561
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Native composition, physical timing and production behavior remain unqualified

### CPU16-G05-LIFECYCLE-AUDIT-01-20261212
- **ROM:** Synthetic / reference only
- **Architecture:** CPU16
- **Level:** Documentary audit PASS; production composition OPEN
- **Scope:** Ten previously qualified software-fixture directions reconciled; directed TDP/LPSTOP documentary readback belongs to the corresponding seam evidence and must not be counted twice. No universal runtime state machine or physical qualification established.
- **Path:** validation/nominal_2026-12-12/cpu16_lifecycle_audit01/AUDIT.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-12/cpu16_lifecycle_audit01/AUDIT.md
- **Evidence commit:** 3842128012c98770dbc42b195102476c424b0561
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Global lifecycle and production composition remain OPEN; Publication of distinct original evidence containers must be tracked independently

### CPU16-G05-ORIGINAL-ZIP-ALL06-20261213
- **ROM:** Synthetic / reference only
- **Architecture:** CPU16
- **Level:** ALL06 original archive publication COMPLETE; receipt and remote tree verification PASS
- **Scope:** Owner WSL ALL06 receipt (2644 bytes, SHA-256 435a87c72d11ac42db6cd591d0eee728880902aa2529fc1418a42a75d70ac802): CRC PASS, 4/4 receipt member hashes, exit 0, no missing archives. Owner reports original CRC and 30/30 member checks plus remote SHA-256 readback for six exact ZIPs. Coordinator independently checked remote Git tree identities and lengths 6/6 at publication commit 58f7bef218a7d733af0361ec9a1ea3f61cdb2a4f. Five newly added, one already present. This closes ALL06 only; distinct historical standalone preflight container not covered. No new CPU execution or ISA coverage.
- **Path:** validation/nominal_2026-12-12/cpu16_original_zip_publication01/ALL06_RESULT.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-12/cpu16_original_zip_publication01/ALL06_RESULT.md
- **Evidence commit:** b26987e7b61107dc20373280eda8cf703ac386dd
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Other historical archives and physical/production qualification remain separate

### CPU16-G05-DOUBLE-BUS-FAULT-CPU01
- **ROM:** Synthetic / scoped owner evidence
- **Architecture:** CPU16
- **Level:** Owner scoped NATIVE PASS / primary publication COMPLETE; archive Git identity readback
- **Scope:** 136 cases, 944 events, 68 pairs, 8595 owner documentary predicates. Owner remote digest verification reported; coordinator checked archive Git identity, no rerun, no physical or semantic ISA credit.
- **Path:** validation/nominal_2026-12-12/cpu16_double_bus_fault_cpu01/PUBLICATION_COMPLETE.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-12/cpu16_double_bus_fault_cpu01/PUBLICATION_COMPLETE.md
- **Evidence commit:** 0cdc333e3a3e40b9129591d4e0a83bafdb286240
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Physical qualification and broader integration OPEN

### CPU16-G05-ANDP-ORP-TAP-LPSTOP-01-20261213
- **ROM:** Synthetic / scoped owner evidence
- **Architecture:** CPU16
- **Level:** Owner scoped NATIVE PASS / primary publication COMPLETE; archive Git identity readback
- **Scope:** 388 synthetic cases, 194 pairs, 1420 instruction steps, 5213 runner checks and 3691 documentary predicates reported; no new ISA credit or physical wake qualification.
- **Path:** validation/nominal_2026-12-12/cpu16_andp_orp_tap_lpstop01/PUBLICATION_COMPLETE.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-12/cpu16_andp_orp_tap_lpstop01/PUBLICATION_COMPLETE.md
- **Evidence commit:** 0cdc333e3a3e40b9129591d4e0a83bafdb286240
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Physical qualification and broader integration OPEN

### CPU16-NOMINAL-RMW121-NATIVE-20261213
- **ROM:** Synthetic / scoped owner evidence
- **Architecture:** CPU16
- **Level:** Published owner native PASS; coordinator independent per-form documentary nominal admission
- **Scope:** Selected historical fixture; 121 forms, 256 completions each; published original ZIP. Coordinator verified fixed catalogue identity, disjoint baseline, per-core histogram and reference arithmetic; this is not new semantic qualification or observed timing.
- **Path:** validation/nominal_2026-12-13/cpu16_rmw121/RESULT.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-13/cpu16_rmw121/RESULT.md
- **Evidence commit:** 0cdc333e3a3e40b9129591d4e0a83bafdb286240
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Observed timing and physical qualification OPEN; remaining fixed forms

### CPU16-NOMINAL-REGISTER22-NATIVE-20261213
- **ROM:** Synthetic / scoped owner evidence
- **Architecture:** CPU16
- **Level:** Published owner native PASS; coordinator independent per-form documentary nominal admission
- **Scope:** Selected historical register transfer fixture, 22 forms, 800 completions each; full CCR not asserted. Saved exit 0 and PASS report, outer execution tool status 1 retained; no claim of second clean process exit. Coordinator verified fixed catalogue identity, disjoint baseline, per-core histogram and reference arithmetic; this is not new semantic qualification or observed timing.
- **Path:** validation/nominal_2026-12-13/cpu16_register22/RESULT.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-13/cpu16_register22/RESULT.md
- **Evidence commit:** 0cdc333e3a3e40b9129591d4e0a83bafdb286240
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Observed timing and physical qualification OPEN; remaining fixed forms

### CPU16-NOMINAL-BITBYTE14-NATIVE-20261213
- **ROM:** Synthetic / scoped owner evidence
- **Architecture:** CPU16
- **Level:** Published owner native PASS; coordinator independent per-form nominal admission and original archive SHA-256 readback
- **Scope:** Owner native PASS on 14 disjoint fixed forms; coordinator independently verified six published primary SHA-256 entries, exact original ZIP SHA-256/size/Git blob, 725-form baseline union with REGISTER22, per-form reference metadata and completion histograms, equal per-core counts and nominal arithmetic. Owner reports CRC and 12/12 internal manifest PASS; coordinator did not decompress archive or rerun CPU. No observed or physical CLT, no new unique semantic coverage.
- **Path:** validation/nominal_2026-12-13/cpu16_bitbyte14/RESULT.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-13/cpu16_bitbyte14/RESULT.md
- **Evidence commit:** 0b66d2b563370ae416341d3be2711c5a5091b64c
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Remaining 54 fixed forms; observed timing and physical qualification OPEN

### CPU16-G05-LPSTOP-HISTORIES-01-20261213
- **ROM:** Synthetic
- **Architecture:** CPU16
- **Level:** Owner scoped native PASS; primary published; coordinator independently verified exact original ZIP and native JSON SHA-256, review summary readback and exit 0; no rerun
- **Scope:** 512 directed synthetic cases; normalized sample history and fixture handoff, not production scheduler, hardware wake or physical timing; owner reports documentary review. No coordinator execution or new ISA credit.
- **Path:** validation/nominal_2026-12-13/cpu16_lpstop_histories01/RESULT.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-13/cpu16_lpstop_histories01/RESULT.md
- **Evidence commit:** 74e26e60a9247b1c72b05de0284aee1696d2ebfc
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Independent nested manifest and detailed native case review; IRQ7 wake semantics, actual clock restart, physical timing and production composition

### CPU16-NOMINAL-GAPDATA9-NATIVE-20261213
- **ROM:** Synthetic historical model fixture; no ECU ROM execution
- **Architecture:** CPU16
- **Level:** Owner native PASS; coordinator independent nominal documentary admission
- **Scope:** Exact remote original ZIP SHA-256, size and declared blob matched; four published primary files matched manifest SHA-256; exit 0; exact fixed catalogue metadata, baseline union, disjoint selected forms, per-form/per-core counts and nominal arithmetic verified. Controls and policy stops excluded. No new semantic or physical qualification. Original nested archive not independently decompressed this cycle; owner reports internal manifest PASS.
- **Path:** validation/nominal_2026-12-13/cpu16_gapdata9/RESULT.md
- **Evidence commit:** cc25d64b359037863429f0d0071a863126dc7466
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Observed/physical timing, semantic qualification beyond selected scope, remaining fixed forms

### CPU16-NOMINAL-DSPSTATE6-NATIVE-20261213
- **ROM:** Synthetic historical model fixture; no ECU ROM execution
- **Architecture:** CPU16
- **Level:** Owner native PASS; coordinator independent nominal documentary admission
- **Scope:** Exact remote original ZIP SHA-256, size and declared blob matched; four published primary files matched manifest SHA-256; exit 0; exact fixed catalogue metadata, baseline union, disjoint selected forms, per-form/per-core counts and nominal arithmetic verified. Controls and policy stops excluded. No new semantic or physical qualification. Original nested archive not independently decompressed this cycle; owner reports internal manifest PASS.
- **Path:** validation/nominal_2026-12-13/cpu16_dspstate6/RESULT.md
- **Evidence commit:** cc25d64b359037863429f0d0071a863126dc7466
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Observed/physical timing, semantic qualification beyond selected scope, remaining fixed forms

### CPU16-NOMINAL-CCRTRANSFER6-NATIVE-20261213
- **ROM:** Synthetic historical model fixture; no ECU ROM execution
- **Architecture:** CPU16
- **Level:** Owner native PASS; coordinator independent nominal documentary admission
- **Scope:** Exact remote original ZIP SHA-256, size and declared blob matched; four published primary files matched manifest SHA-256; exit 0; exact fixed catalogue metadata, baseline union, disjoint selected forms, per-form/per-core counts and nominal arithmetic verified. Controls and policy stops excluded. No new semantic or physical qualification. Original nested archive not independently decompressed this cycle; owner reports internal manifest PASS.
- **Path:** validation/nominal_2026-12-13/cpu16_ccrtransfer6/RESULT.md
- **Evidence commit:** cc25d64b359037863429f0d0071a863126dc7466
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Observed/physical timing, semantic qualification beyond selected scope, remaining fixed forms

### CPU16-NOMINAL-STACKDATA4-NATIVE-20261213
- **ROM:** Synthetic historical model fixture; no ECU ROM execution
- **Architecture:** CPU16
- **Level:** Owner native PASS; coordinator independent nominal documentary admission
- **Scope:** Exact remote original ZIP SHA-256, size and declared blob matched; four published primary files matched manifest SHA-256; exit 0; exact fixed catalogue metadata, baseline union, disjoint selected forms, per-form/per-core counts and nominal arithmetic verified. Controls and policy stops excluded. No new semantic or physical qualification. Original nested archive not independently decompressed this cycle; owner reports internal manifest PASS.
- **Path:** validation/nominal_2026-12-13/cpu16_stackdata4/RESULT.md
- **Evidence commit:** cc25d64b359037863429f0d0071a863126dc7466
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Observed/physical timing, semantic qualification beyond selected scope, remaining fixed forms

### CPU16-NOMINAL-DSPSTACK2-NATIVE-20261213
- **ROM:** Synthetic historical model fixture; no ECU ROM execution
- **Architecture:** CPU16
- **Level:** Owner native PASS; coordinator independent nominal documentary admission
- **Scope:** Exact remote original ZIP SHA-256, size and declared blob matched; four published primary files matched manifest SHA-256; exit 0; exact fixed catalogue metadata, baseline union, disjoint selected forms, per-form/per-core counts and nominal arithmetic verified. Controls and policy stops excluded. No new semantic or physical qualification. Original nested archive not independently decompressed this cycle; owner reports internal manifest PASS.
- **Path:** validation/nominal_2026-12-13/cpu16_dspstack2/RESULT.md
- **Evidence commit:** cc25d64b359037863429f0d0071a863126dc7466
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Observed/physical timing, semantic qualification beyond selected scope, remaining fixed forms

### CPU16-NOMINAL-MAC1-NATIVE-20261213
- **ROM:** Synthetic historical model fixture; no ECU ROM execution
- **Architecture:** CPU16
- **Level:** Owner native PASS; coordinator independent nominal documentary admission
- **Scope:** Exact remote original ZIP SHA-256, size and declared blob matched; four published primary files matched manifest SHA-256; exit 0; exact fixed catalogue metadata, baseline union, disjoint selected forms, per-form/per-core counts and nominal arithmetic verified. Controls and policy stops excluded. No new semantic or physical qualification. Original nested archive not independently decompressed this cycle; owner reports internal manifest PASS.
- **Path:** validation/nominal_2026-12-13/cpu16_mac1/RESULT.md
- **Evidence commit:** cc25d64b359037863429f0d0071a863126dc7466
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Observed/physical timing, semantic qualification beyond selected scope, remaining fixed forms

### CPU16-NOMINAL-RELBRANCH4-NATIVE-20261213
- **ROM:** Synthetic historical model fixture; no ECU ROM execution
- **Architecture:** CPU16
- **Level:** Owner native PASS; coordinator independent nominal documentary admission
- **Scope:** Exact remote original ZIP SHA-256, size and declared blob matched; four published primary files matched manifest SHA-256; exit 0; exact fixed catalogue metadata, baseline union, disjoint selected forms, per-form/per-core counts and nominal arithmetic verified. Controls and policy stops excluded. No new semantic or physical qualification. Original nested archive not independently decompressed this cycle; owner reports internal manifest PASS.
- **Path:** validation/nominal_2026-12-13/cpu16_relbranch4/RESULT.md
- **Evidence commit:** cc25d64b359037863429f0d0071a863126dc7466
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Observed/physical timing, semantic qualification beyond selected scope, remaining fixed forms

### CPU16-NOMINAL-JUMPCALL7-NATIVE-20261213
- **ROM:** Synthetic historical model fixture; no ECU ROM execution
- **Architecture:** CPU16
- **Level:** Owner native PASS; coordinator independent nominal documentary admission
- **Scope:** Exact remote original ZIP SHA-256, size and declared blob matched; four published primary files matched manifest SHA-256; exit 0; exact fixed catalogue metadata, baseline union, disjoint selected forms, per-form/per-core counts and nominal arithmetic verified. Controls and policy stops excluded. No new semantic or physical qualification. Original nested archive not independently decompressed this cycle; owner reports internal manifest PASS.
- **Path:** validation/nominal_2026-12-13/cpu16_jumpcall7/RESULT.md
- **Evidence commit:** cc25d64b359037863429f0d0071a863126dc7466
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Observed/physical timing, semantic qualification beyond selected scope, remaining fixed forms

### CPU16-NOMINAL-SYSTEM4-NATIVE-20261213
- **ROM:** Synthetic historical system model; no ECU ROM execution
- **Architecture:** CPU16
- **Level:** Owner native PASS; coordinator independently verified nominal documentary admission
- **Scope:** Four disjoint fixed forms, 512 selected completions, 6736 reference-derived nominal CLT. Exact original remote ZIP size/SHA-256/declared Git blob matched; five published primary hashes, saved exit 0, exact reference metadata, baseline union and expected asymmetric per-variant counts verified. 177 control completions excluded; total fixture 689. Owner reports internal manifest 10/10; coordinator did not decompress ZIP or execute fixture. No external IRQ recognition, measured/physical timing or new semantic qualification.
- **Path:** validation/nominal_2026-12-13/cpu16_system4/RESULT.md
- **Evidence commit:** 8a56c804fe58db1775f2841457267d5c0c3d0eef
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Remaining 11 fixed forms; Observed/physical timing and external IRQ recognition remain outside scope

### CPU16-NOMINAL-FRAMES3-NATIVE-20261213
- **ROM:** Synthetic historical fixtures; no ECU ROM execution
- **Architecture:** CPU16
- **Level:** Owner NATIVE PASS; coordinator independent nominal documentary admission PASS
- **Scope:** Ordinary in-bank synthetic call/return fixture only; shared interpreter. Supporting controls excluded. No raw-frame selftest, injected frames or physical qualification. Coordinator verified raw outer ZIP size, SHA-256 and reported Git blob identity; five primary manifest hashes; saved exit 0; exact reference metadata, disjoint selection, adjacent baseline union and selected totals. No coordinator CPU execution or nested archive decompression.
- **Path:** validation/nominal_2026-12-13/cpu16_frames3/RESULT.md
- **Evidence commit:** 45e9a0365f9b744b6ff9038027d112b3dc8a8a09
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Observed/physical timing, full semantic and target-ROM qualification outside scope; Owner branch integration OPEN; Nonfixed catalogue 49 entries require separate scoped accounting

### CPU16-NOMINAL-ISAINVENTORY8-NATIVE-20261213
- **ROM:** Synthetic historical fixtures; no ECU ROM execution
- **Architecture:** CPU16
- **Level:** Owner NATIVE PASS; coordinator independent nominal documentary admission PASS
- **Scope:** Selected synthetic word-mask cases only. Full-table dispatch smoke (1684) excluded; 4210 decoder comparisons are not instruction executions. No complete ISA semantics or hardware claim. Coordinator verified raw outer ZIP size, SHA-256 and reported Git blob identity; five primary manifest hashes; saved exit 0; exact reference metadata, disjoint selection, adjacent baseline union and selected totals. No coordinator CPU execution or nested archive decompression.
- **Path:** validation/nominal_2026-12-13/cpu16_isainventory8/RESULT.md
- **Evidence commit:** 45e9a0365f9b744b6ff9038027d112b3dc8a8a09
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Observed/physical timing, full semantic and target-ROM qualification outside scope; Owner branch integration OPEN; Nonfixed catalogue 49 entries require separate scoped accounting

### CPU16-CONDITIONAL30-NATIVE-20261214
- **ROM:** Synthetic model evidence; no target-ROM claim
- **Architecture:** CPU16
- **Level:** Coordinator documentary disposition admission only
- **Scope:** Owner native model-outcome PASS; coordinator documentary arithmetic/readback PASS; original ZIP hash not independently recomputed this cycle
- **Path:** validation/nominal_2026-12-14/cpu16_conditional30/RESULT.md
- **Evidence commit:** 82afb0c21c88f70adc930e1c5b4178d93f3bf9fc
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Observed and physical timing not qualified; Full semantics and branch integration OPEN; Conditional native archive independent byte/hash verification pending

### CPU16-PARAMETERIZED2-REFERENCE-ACCOUNTING-20261214
- **ROM:** Synthetic model evidence; no target-ROM claim
- **Architecture:** CPU16
- **Level:** Coordinator documentary disposition admission only
- **Scope:** Reused native controls; coordinator reference arithmetic and prior report counts verified
- **Path:** validation/nominal_2026-12-14/cpu16_parameterized2/RESULT.md
- **Evidence commit:** 82afb0c21c88f70adc930e1c5b4178d93f3bf9fc
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Observed and physical timing not qualified; Full semantics and branch integration OPEN; Conditional native archive independent byte/hash verification pending

### CPU16-BITBRANCH14-RESTRICTED-ACCOUNTING-20261215
- **ROM:** Synthetic model evidence; no target-ROM claim
- **Architecture:** CPU16
- **Level:** Coordinator documentary disposition admission only
- **Scope:** Documentary disposition PASS; source-order restriction retained; no accepted nominal timing
- **Path:** validation/nominal_2026-12-15/cpu16_bitbranch14/RESULT.md
- **Evidence commit:** 82afb0c21c88f70adc930e1c5b4178d93f3bf9fc
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Observed and physical timing not qualified; Full semantics and branch integration OPEN; Conditional native archive independent byte/hash verification pending

### CPU16-SPECIAL3-DISPOSITION-20261215
- **ROM:** Synthetic model evidence; no target-ROM claim
- **Architecture:** CPU16
- **Level:** Coordinator documentary disposition admission only
- **Scope:** Documentary disposition PASS; entry-only LPSTOP, restricted RMAC, BGND N/A
- **Path:** validation/nominal_2026-12-15/cpu16_special3/RESULT.md
- **Evidence commit:** 82afb0c21c88f70adc930e1c5b4178d93f3bf9fc
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Observed and physical timing not qualified; Full semantics and branch integration OPEN; Conditional native archive independent byte/hash verification pending

### CPU16-G05-NOMINAL-DISPOSITION-COMPLETE-20261215
- **ROM:** Synthetic model evidence; no target-ROM claim
- **Architecture:** CPU16
- **Level:** Coordinator documentary disposition admission only
- **Scope:** Coordinator exact catalogue classification PASS; not complete timing qualification
- **Path:** validation/nominal_2026-12-15/cpu16_special3/RESULT.md
- **Evidence commit:** 82afb0c21c88f70adc930e1c5b4178d93f3bf9fc
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Observed and physical timing not qualified; Full semantics and branch integration OPEN; Conditional native archive independent byte/hash verification pending

### CPU16-MMIO-CLOCK-BINDING01-20261216
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner scoped native PASS; coordinator 10/10 raw hashes
- **Scope:** Synthetic bounded ledger, no physical timing or new ISA.
- **Path:** validation/nominal_2026-12-16/cpu16_mmio_clock_binding01/RESULT.md
- **Evidence commit:** be82adb815e5004b139d8ae5450fd992e013df81
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### CPU16-RESET-MMIO-NATIVE01-20261216
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner scoped native PASS; coordinator 13/13 member hashes
- **Scope:** Reconstructed ZIP verified, original container OPEN; no actual IRQ or physical timing.
- **Path:** validation/nominal_2026-12-16/cpu16_reset_mmio_native01/RESULT.md
- **Evidence commit:** be82adb815e5004b139d8ae5450fd992e013df81
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### CPU16-PARTIAL-TRANSFER01-20261216
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner scoped native PASS; coordinator runner SHA256 matches
- **Scope:** Aggregate output read, no per-case raw telemetry or original ZIP; partial effects preserved, no physical timing.
- **Path:** validation/nominal_2026-12-16/cpu16_partial_transfer01/RESULT.md
- **Evidence commit:** be82adb815e5004b139d8ae5450fd992e013df81
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### CPU16-PARTIAL-LEDGER01-20261216
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner scoped native PASS; coordinator reconstructed ZIP 11/11 payloads
- **Scope:** Partial effects and coordinate invalidation; original container OPEN.
- **Path:** validation/nominal_2026-12-16/cpu16_partial_ledger01/RESULT.md
- **Evidence commit:** be82adb815e5004b139d8ae5450fd992e013df81
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### CPU16-IRQ-LEDGER01-20261216
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner scoped native PASS; coordinator runner and stdout SHA256 2/2
- **Scope:** Explicit accepted injections only; no IRQ recognition, IACK, IRQ7, real reset or physical timing. Entry duration unknown.
- **Path:** validation/nominal_2026-12-16/cpu16_irq_ledger01/RESULT.md
- **Evidence commit:** be82adb815e5004b139d8ae5450fd992e013df81
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### CPU16-IRQ-RESET01-20261216
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner scoped native PASS; coordinator original outer and 12/12 inner hashes
- **Scope:** Explicit accepted maskable IRQ injection and synthetic serialized reset policies; partial stack effects retained; no real silicon recovery, recognition or timing.
- **Path:** validation/nominal_2026-12-16/cpu16_irq_reset01/RESULT.md
- **Evidence commit:** e7893aaa45a6c621298558f0ff36339c79892493
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### CPU16-IRQ7-LEDGER01-20261216
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner scoped native PASS; independent original ZIP and 14/14 internal hashes PASS
- **Scope:** Fixture-local serialized recognition/offer glue only; no production Arbiter or asynchronous scheduler, no wake/IACK/physical timing. Combined fail-closed controls not isolated predicates.
- **Path:** validation/nominal_2026-12-16/cpu16_irq7_ledger01/RESULT.md
- **Evidence commit:** 65af1440853719be068a1b510c16474aa8157469
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### CPU16-COORDINATOR01-20261217
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner scoped native PASS; independent original ZIP and 15/15 internal SHA256
- **Scope:** Reusable serialized fixture coordinator, isolated epoch/foreign/unknown CCR denials. No production asynchronous scheduler, IACK, wake or physical timing.
- **Path:** validation/nominal_2026-12-17/cpu16_coordinator01/RESULT.md
- **Evidence commit:** 2191f304257afc0f2eac685e669b7fc9491236e7
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### CPU16-COORDINATOR-HARDENED01-20261217
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner scoped native PASS
- **Scope:** 98 new fixture cases and 42 regression scenarios; reentrant public call and external mutation diagnostic guards, not production scheduler or arbitrary callback protection. Full memory hashing diagnostic only.
- **Path:** validation/nominal_2026-12-17/cpu16_coordinator_hardened01/RESULT.md
- **Evidence commit:** bc0c2e3af638502fd647dc3b1c65d03499d86c5f
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### CPU16-COORDINATOR-AUDIT01-20261217
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner scoped native PASS; independent original and 21/21 hashes
- **Scope:** Detached diagnostic receipt chain with trusted-head controls; not durable or tamper-proof, full state replay, real IACK or scheduler. Counts 200 receipts/38 completed main matrix only.
- **Path:** validation/nominal_2026-12-17/cpu16_coordinator_audit01/RESULT.md
- **Evidence commit:** db6be2544a7d0a63694fd6b362b37d0477a6a7a0
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### CPU16-COORDINATOR-IACK01-20261217
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner scoped native PASS; documentary readback
- **Scope:** Logical caller-origin IACK and vector fetch, not physical IACK or same-level arbitration. 120 new suite fixtures, 183 prior regressions kept separate; transaction audit and low-power OPEN.
- **Path:** validation/nominal_2026-12-17/cpu16_coordinator_iack01/RESULT.md
- **Evidence commit:** 0262ef4d471056922ae2cbb7f320495cc5fda417
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### CPU16-COORDINATOR-IARB01-20261217
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner scoped native PASS; coordinator remote outer SHA256 verified
- **Scope:** Logical same-level selection and ownership integrated with running-boundary IACK/RESET. Host snapshots not actual peripheral line model; low power and transaction audit OPEN.
- **Path:** validation/nominal_2026-12-17/cpu16_coordinator_iarb01/RESULT.md
- **Evidence commit:** 9592870ef296d07c985f8f60faf1d6e79ed0fcf9
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### CPU16-COORDINATOR-UNIFIED-AUDIT01-20261217
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner scoped native PASS
- **Scope:** In-memory transaction receipt chain, fail-closed on audit failure, no durable logging or physical timing.
- **Path:** validation/nominal_2026-12-17/cpu16_coordinator_unified_audit01/RESULT.md
- **Evidence commit:** 9d3cc77fb0354c04c62cf0804b1dbd25982b3e13
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### CPU16-COORDINATOR-WAI01-20261217
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner scoped native PASS
- **Scope:** Actual WAI and bounded wake/RTI with logical module snapshots; no real elapsed peripheral time or IRQ7/IP7 wake qualification.
- **Path:** validation/nominal_2026-12-17/cpu16_coordinator_wai01/RESULT.md
- **Evidence commit:** 9d3cc77fb0354c04c62cf0804b1dbd25982b3e13
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### CPU16-COORDINATOR-LOWPOWER01-20261217
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner scoped native PASS
- **Scope:** LPSTOP entry-only and BGND conservative host policy; no physical timing, actual debug resume or BGND handler continuation. Fixture correction reported.
- **Path:** validation/nominal_2026-12-17/cpu16_coordinator_lowpower01/RESULT.md
- **Evidence commit:** 9d3cc77fb0354c04c62cf0804b1dbd25982b3e13
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### CPU16-COORDINATOR-PERIPHERAL-CLOCK01-20261217
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner scoped native PASS; independent remote container/member integrity PASS
- **Scope:** Independent explicit synthetic periodic ticks and sticky IRQ flags, same-state canonical IARB input, no inferred tick or retirement coupling. No actual MMIO timer registers, physical clock, automatic IACK, mixed-level integration or pending-phase tick policy. 379 prior regression cases not new coverage.
- **Path:** validation/nominal_2026-12-17/cpu16_coordinator_peripheral_clock01/RESULT.md
- **Evidence commit:** 138cdbeab1c208a80865f308c75f0b65e9f061ab
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### CPU16-G05-ARCHIVE-INDEX-DELTA-20261218
- **ROM:** See pinned evidence
- **Architecture:** CPU16
- **Level:** transport — scoped owner evidence read back
- **Scope:** Four incremental coordinator ZIPs (TIMER_MMIO, AUTO_IACK, PENDING_CLOCK, DELAYED_IACK); Transport only; older archive receipts not recounted.
- **Path:** validation/nominal_2026-12-16/G05_BINARY_ARCHIVE_INDEX.md
- **Evidence commit:** 02458402a57cf058c4e6c24fa4f1c527ec218b37
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Preserve owner scope and open gates. Documentary staging only.

### CPU16-COORDINATOR-TIMER-MMIO01-20261217
- **ROM:** See pinned evidence
- **Architecture:** CPU16
- **Level:** native — scoped owner evidence read back
- **Scope:** Opt-in synthetic mapped timer bank, routed CPU byte accesses; Synthetic map only; no actual timer hardware or ISA credit.
- **Path:** validation/nominal_2026-12-17/cpu16_coordinator_timer_mmio01/RESULT.md
- **Evidence commit:** 02458402a57cf058c4e6c24fa4f1c527ec218b37
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Preserve owner scope and open gates. Documentary staging only.

### CPU16-COORDINATOR-AUTO-IACK01-20261218
- **ROM:** See pinned evidence
- **Architecture:** CPU16
- **Level:** native — scoped owner evidence read back
- **Scope:** Opt-in explicit host automatic interrupt response; No real electrical arbitration or peripheral map.
- **Path:** validation/nominal_2026-12-18/cpu16_coordinator_auto_iack01/AUTO_IACK_RESULT.md
- **Evidence commit:** 02458402a57cf058c4e6c24fa4f1c527ec218b37
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Preserve owner scope and open gates. Documentary staging only.

### CPU16-COORDINATOR-PENDING-CLOCK01-20261218
- **ROM:** See pinned evidence
- **Architecture:** CPU16
- **Level:** native — scoped owner evidence read back
- **Scope:** Opt-in explicit pending IACK/fetch independent clock; Host phase policy; no measured timing.
- **Path:** validation/nominal_2026-12-18/cpu16_coordinator_pending_clock01/PENDING_CLOCK_RESULT.md
- **Evidence commit:** 02458402a57cf058c4e6c24fa4f1c527ec218b37
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Preserve owner scope and open gates. Documentary staging only.

### CPU16-COORDINATOR-DELAYED-IACK01-20261218
- **ROM:** See pinned evidence
- **Architecture:** CPU16
- **Level:** native — scoped owner evidence read back
- **Scope:** Opt-in explicit delay, inclusive deadline and reset/lease/timeout policy; Consumer admission required; synthetic 793/793 semantic and 826/842 nominal unchanged.
- **Path:** validation/nominal_2026-12-18/cpu16_coordinator_delayed_iack01/DELAYED_IACK_RESULT.md
- **Evidence commit:** 02458402a57cf058c4e6c24fa4f1c527ec218b37
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Preserve owner scope and open gates. Documentary staging only.

### CPU16-STOCK-PROFILE-ADMISSION01-20261219
- **ROM:** See pinned evidence
- **Architecture:** CPU16
- **Level:** scoped model evidence
- **Scope:** 17 replay streams match. 32 ADC waits, 8 pacing waits, 24 full first iterations. Synthetic coordinator NOT_ADMITTED.
- **Path:** validation/nominal_2026-12-19/cpu16_stock_profile_admission01/RESULT.md
- **Evidence commit:** d5850bf148d3ac2f3a92d5a85a530f1f4e79a7bd
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Preserve owner scope and open gates. Documentary staging only.

## Common (52)

### Common/S01-STOCK-RECONCILIATION-03
- **ROM:** 05007038 Family C stock
- **Architecture:** CPU16
- **Level:** source and raw calibration inspection; no native execution
- **Scope:** Five relay thresholds 58/118/16/24/69; FD4E and FD51 decoded. RESET checksum and clear ranges; qualified key-off debounce, QSPI output shutdown, power hold, retained checksum and rekey reset path mapped.
- **Path:** RESEARCH_REGISTER.md
- **Evidence commit:** 8ba4e1fa4aa67b35b274a4353137af96555ec2c2
- **Owner:** DDex89/ECU-Test-Bench

### Common/TCC-02
- **ROM:** 04887050 and 05269854
- **Architecture:** SBEC3-CPU16
- **Level:** Static operand and calibration reconciliation; no execution
- **Scope:** 30/30 textual operand differences resolve to equal numeric operands; 15 unique symbols. Factory configuration differs; 15/58 calibration-region bytes differ, four table headers match.
- **Path:** docs/en/tcc-stock-reconciliation-02.md
- **Evidence commit:** 9cb41050762bfd7127c0cbd1e3f42fcd9c6d1e54
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Exact-ROM dynamic and physical qualification, other families OPEN. Naming cleanup deferred.

### Common/TCC-03
- **ROM:** Families B/C/D/E/F/G
- **Architecture:** SBEC3-CPU16
- **Level:** Static cross-family structural comparison; no execution
- **Scope:** C two spans identical, 91 instructions; D/E/F/G four mnemonic sequences identical, 90 instructions. AJ sibling code identity reused from published diff. B exact-label identification unresolved.
- **Path:** docs/en/tcc-stock-reconciliation-03.md
- **Evidence commit:** 56269a5f98c404dda8daaaea1dc98ac817759c74
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** B identification, 256 KiB operand equivalence, calibration and full functional/physical coverage OPEN.

### Common/TCC-04
- **ROM:** 04887050 and 05293013AC
- **Architecture:** SBEC3-CPU16
- **Level:** Static functional identification; no execution
- **Scope:** Family B unnamed TCC routine identified; 86 instructions, 19 labels, two Lookup sites, same ordered mnemonic and local reference patterns as Family A. 81/105 normalized statements match.
- **Path:** docs/en/tcc-stock-reconciliation-04.md
- **Evidence commit:** 379504f8ca270ea23499992ad7053719a956c252
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** 24 textual operand differences not semantically qualified; configuration, calibration, dynamic and physical coverage remain OPEN.

### Common/TCC-05
- **ROM:** Families A/B/D/E/F/G
- **Architecture:** SBEC3-CPU16
- **Level:** Static operand and calibration comparison; no execution
- **Scope:** D/E/F/G 107 normalized statements identical. A/B 22 consistent relocation references, two unqualified diagnostic changes. 58-byte calibration region equal in 04887050/05293013AC, 15 differences in SOHC comparison.
- **Path:** docs/en/tcc-stock-reconciliation-05.md
- **Evidence commit:** 8fdfb6c547911eb86147c225133450a6e9c5e076
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Diagnostic semantic correspondence, linked operand identity, separate configurations and full functional/physical qualification OPEN.

### Common/TCC-06
- **ROM:** Families A/B/C/D/E/F/G
- **Architecture:** SBEC3-CPU16
- **Level:** Catalogue and diagnostic annotation reconciliation; no execution
- **Scope:** 50 scalar entries and 20 table geometries compared. C differs from D in one scalar, E/F match D, G differs in all ten and two table geometries. One A/B named diagnostic distinction recorded, another unresolved.
- **Path:** docs/en/tcc-stock-reconciliation-06.md
- **Evidence commit:** ebd7d32e6a091f88887868f3365d4091b1f514e8
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Second diagnostic identity, table cell values, stock applicability and full dynamic/physical qualification OPEN.

### Common/TCC-07
- **ROM:** C/D/E/F/G representative ROMs
- **Architecture:** SBEC3-CPU16
- **Level:** Original-ROM nominal static table content; no execution
- **Scope:** 5/5 original ROM SHA-256 match; 20/20 table records, 52 point pairs, 144 active bytes; D/E/F exact 4/4, C 2/4, G 0/4 versus D. 100 catalogue scalars reconciled; C monitor 6/10.
- **Path:** docs/en/tcc-stock-reconciliation-07.md
- **Evidence commit:** 65196435653a442a92480cc5412e236dfc7c088e
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Table content comparison CLOSED for five representatives. Additional ROMs, A/B diagnostic identity, applicability, units and dynamic/physical qualification OPEN.

### Common/TCC-08
- **ROM:** 05293148AA, 05269834AJ; reference C/D/E
- **Architecture:** SBEC3-CPU16
- **Level:** Original-ROM nominal static table content and documented application; no execution
- **Scope:** Five digest matches; eight new records, 24 pairs, 64 bytes. 148AA=05007038 and AJ=AI=AH for all four active records. Cumulative reported 7 ROMs/28 records/76 pairs.
- **Path:** docs/en/tcc-stock-reconciliation-08.md
- **Evidence commit:** 3f0f8376b88170716f58cce0f206f75d8c9904d6
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** New table comparison CLOSED. A/B mapping, G application, additional scalar values, physical units and dynamic/physical qualification OPEN.

### Common/TCC-09
- **ROM:** A/B DOHC four originals, C–G seven reread
- **Architecture:** SBEC3-CPU16
- **Level:** Original-ROM nominal static active-table comparison and catalogue reconciliation; no execution
- **Scope:** 4 new digest matches, 16 new records/48 points/128 bytes. All four A/B DOHC ROMs match D 4/4. Reproduced seven previous inputs. Direct totals 11 ROMs, 44 records, 124 points, 336 bytes. Eight ROMs share all four records.
- **Path:** docs/en/tcc-stock-reconciliation-09.md
- **Evidence commit:** 73feae9fe140bb2a8a9e2426717a802e08be6a79
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** 05269854 direct table reread, exact per-table semantic naming, A/B residual diagnostic identity, G application, units and dynamic/physical qualification OPEN.

### Common/TCC-10
- **ROM:** 05269854, 04887050
- **Architecture:** SBEC3-CPU16
- **Level:** Pinned source nominal active-table comparison; no execution
- **Scope:** 4 valid source records, 12 points, 32 bytes, 4/4 headers equal, 2/4 complete records equal, six axis and three value byte differences. Separate SOHC ATX content group.
- **Path:** docs/en/tcc-stock-reconciliation-10.md
- **Evidence commit:** a70fba7cead525c2a0aee80309befbd85bfc8178
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** PARTIAL: direct original 05269854 reread not recovered; prior 11/12 count unchanged. Exact semantic naming, residual A/B diagnostic correspondence and dynamic/physical qualification OPEN.

### Common/TCC-11
- **ROM:** A–G representatives and 05269854
- **Architecture:** SBEC3-CPU16
- **Level:** Existing annotation and architecture documentation; no execution
- **Scope:** Nine inventories inspected, eight annotated ROMs across seven families, seven unique annotated blobs. Family C distinct command container; common nominal state vocabulary.
- **Path:** docs/en/tcc-stock-reconciliation-11.md
- **Evidence commit:** b69e54c4714a378d2e7bb2f0da8face9160466fe
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** 05269854 and three sibling annotation gaps, exact A/B table semantics, residual diagnostic correspondence and dynamic/physical qualification OPEN.

### Common/TCC-16
- **ROM:** 05269854 owner-supplied original
- **Architecture:** SBEC3-CPU16
- **Level:** Original-ROM nominal static active-table verification; no execution
- **Scope:** FLASH SHA-256 matches manifest; 4/4 records, 32/32 bytes match source. Original-only cumulative coverage 12 ROMs/48 records/136 pairs/368 bytes. EEPROM identified, not interpreted.
- **Path:** docs/en/tcc-stock-reconciliation-16.md
- **Evidence commit:** fbb911de5f1a30750ad8b99350af53a610c25893
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Original 854 nominal-table gap CLOSED. Remaining A/B semantics, VSS/TPS processing, dynamic qualification OPEN; physical tests deferred.

### Common/TCC-17
- **ROM:** 05269854 original and archived builds
- **Architecture:** SBEC3-CPU16
- **Level:** Archive inventory and selected original/saved-build identity verification; no execution
- **Scope:** 2578 archive entries; four selected members digest match separate uploads; repeated 4/4 nominal TCC table checks, 32/32 bytes; prior coverage unchanged. Archive register 168 vs 343 current.
- **Path:** docs/en/tcc-stock-reconciliation-17.md
- **Evidence commit:** 5b244351d46c85a7d571798c04382bb6cd7e15d5
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** TPS, VSS cross-family and dynamic qualification OPEN. Archive-wide integrity not tested; physical qualification deferred.

### Common/SBEC3-RECORE-TPS-DIAGNOSTIC-CATALOGUE-20261206
- **ROM:** Seven SBEC3/ReCore family representatives A-G
- **Architecture:** CPU16 documentary catalogue reconciliation
- **Level:** Selected catalogue comparison
- **Scope:** 7/7 representative pairs agree, 14/14 selected catalogue observations. Five additional Stock variants unresolved by this catalogue method. Existing FCC TPS and TCC evidence reused; zero new native/model coverage.
- **Path:** profiles/SBEC3_RECORE_TPS_DIAGNOSTIC_CATALOGUE_2026-12-06.md
- **Evidence commit:** a885ccfcf7e0879b0452121a21fae2bfec245b1e
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Five sibling catalogue gaps; Actual diagnostic value provenance and runtime equivalence; Physical TPS and FCC VBAT transfer; F02/S01

### Common/SBEC3-TPS-SIBLING-CATALOGUE-20261206
- **ROM:** 04887051, 05293014AC, 05293148AA, 05269834AJ, 05269854
- **Architecture:** CPU16 documentary catalogue reconciliation
- **Level:** Documentary evidence boundary
- **Scope:** Four published sibling difference reports located; reported code identity retained as historical evidence. All four omit the selected TPS availability field and retain unclassified differences. 05269854 has no explicit TPS PID description in two checked documents. Five exact availability gaps remain open. No new native/model coverage.
- **Path:** profiles/SBEC3_TPS_SIBLING_CATALOGUE_RECONCILIATION_2026-12-06.md
- **Moved to:** DDex89/neon-sbec3-firmware:research/profiles/SBEC3_TPS_SIBLING_CATALOGUE_RECONCILIATION_2026-12-06.md
- **Evidence commit:** 69afafc6446382a2fbbd6043a85161adbf321931
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Five exact variant TPS availability gaps; Actual diagnostic value provenance; Physical calibration; F02/S01

### Common/B04-CALIBRATION-OUTPUT-UNIT-PROVENANCE-20261206
- **Architecture:** CPU16 software calibration metadata
- **Level:** Aggregate documentary metadata comparison
- **Scope:** 347 ordinary definitions joined uniquely by ID and title to existing CAL85 provenance; 330 blank output unit labels (2 canonical, 26 curated-only, 302 research-only), 17 explicit labels. 1394 metadata checks PASS. No new qualified unit assignments.
- **Path:** profiles/B04_CALIBRATION_OUTPUT_UNIT_PROVENANCE_2026-12-06.md
- **Evidence commit:** bef7467170cfbde49485c0ecfe63c4ddd1480450
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Reviewed output unit semantics for 28 baseline definitions; Research-only output metadata qualification; B04/F02/S01

### Common/B04-BASELINE-OUTPUT-METADATA-20261206
- **Architecture:** CPU16 software calibration display metadata
- **Level:** Documentary metadata consistency
- **Scope:** 28 baseline blank output definitions, 30 paired comparisons, 243 checks PASS; existing CAL85/87 overlap, no new unique semantic coverage or unit assignments.
- **Path:** profiles/B04_BASELINE_OUTPUT_METADATA_2026-12-06.md
- **Evidence commit:** a2517c3137856c581497b5cba5b4106eb0782e54
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Reviewed software output unit semantics; B04/F02/S01

### Common/B04-BASELINE-OUTPUT-SEMANTIC-REUSE-20261206
- **Architecture:** CPU16 documented calibration representation
- **Level:** Documentary prior-evidence reconciliation
- **Scope:** 28 baseline blank-output definitions uniquely matched to existing Stock annotations; five disjoint digital representation groups. Prior CAL-SELECTORS-14, CAL-UNITS-15, CAL-SCALARS-16 and CAL22 reused; no new unit assignments or unique technical coverage.
- **Path:** profiles/B04_BASELINE_OUTPUT_SEMANTIC_REUSE_2026-12-06.md
- **Evidence commit:** 7632e06a8623e888cada5f4e40ed454c9fb93849
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Full software unit semantics and runtime processing; Cross-family equivalence; B04/F02/S01

### Common/B04-UNIT-DISPLAY-VOCABULARY-20261206
- **Architecture:** FCC/CPU16 nominal display vocabulary
- **Level:** Documentary metadata comparison
- **Scope:** Stock/ReCore dinofuel-128k manual 13/13 and generator 15/15 literal unit records agree. Four generator rows overlap prior crosswalk; 11 additional paired metadata rows only. rpmw absent from both manual tables, raw intentionally unitless; fuelcorr factor and percent-change compatible. FCC nominal temperature/RPM/angle references and CAL-UNITS-15/MAIN-65 reused.
- **Path:** profiles/B04_UNIT_DISPLAY_VOCABULARY_2026-12-06.md
- **Evidence commit:** 131d89303ebc714f2b68559a9bfe3ef79ed279a3
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Documentation-only rpmw clarification; Full cross-family processing and output engineering-unit assignments; B04/F02/S01

### Common/B04-CALIBRATION-REPRESENTATION-CROSSWALK-20261206
- **Architecture:** FCC/CPU16 calibration representation
- **Level:** Documentary representation reconciliation
- **Scope:** Seven documented representation categories: normalized row, column axis, 2D format, 3D format, signed values, main fuel map, pressure fuel factor. Common vocabulary distinguished from architecture-specific representation; no automatic raw encoding or functional equivalence. Prior B04/CAL14/CAL15 and temperature evidence reused.
- **Path:** profiles/B04_CALIBRATION_REPRESENTATION_CROSSWALK_2026-12-06.md
- **Evidence commit:** fb111d7ef1940b1b40fc366d96280ee59fce105c
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Per-table sign, scaling and integer interpolation; Cross-family functional equivalence; B04/F02/S01

### Common/TCC-22
- **ROM:** Eleven readable variant files; separate root annotation
- **Architecture:** SBEC3-CPU16 documentary annotation provenance
- **Level:** Selected annotation presence and blob identity
- **Scope:** 66 exact-name checks, 57 present, 9 absent; four identical sibling blob pairs; six separate root observations not attributed to F. 854 raw-name JSON gap narrowed; TCC-15/20/21 reused, no new runtime coverage.
- **Path:** docs/en/tcc-stock-reconciliation-22.md
- **Evidence commit:** 1a13b072227ea9f2c10618fd7bcc5c99a9355a84
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** PARTIAL: F port provenance, 854 remaining annotation names, ordinary producer equivalence, learning lifecycle and first use OPEN; physical deferred.

### Common/TCC-23
- **ROM:** Seven A-G representatives
- **Architecture:** SBEC3-CPU16 selected ordinary source arithmetic
- **Level:** Selected static nominal sensor arithmetic and catalogue metadata
- **Scope:** 14 selected source publications agree on relative TPS subtraction with zero lower bound, same mathematical form as FCC TCC-21. 21 catalogue input observations agree; C geometry differs. No new runtime/model coverage.
- **Path:** docs/en/tcc-stock-reconciliation-23.md
- **Evidence commit:** 0e6e87e3f16a6757c422fda222c26137806f4bfb
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** PARTIAL: raw/processed provenance, learned lifecycle, first use, siblings and 854, complete cross-architecture equivalence and functional TPS/TCC integration OPEN; physical deferred.

### Common/TCC-24
- **ROM:** Seven A-G representatives
- **Architecture:** SBEC3-CPU16 selected ordinary source representation
- **Level:** Selected static nominal sensor assignment
- **Scope:** Seven selected direct assignments of measured throttle code to Throttle agree, no intervening arithmetic. MAIN-43 43200 historical calls reused without increment. No new execution.
- **Path:** docs/en/tcc-stock-reconciliation-24.md
- **Evidence commit:** 7d799f467c51f29eb3eea06e740a35bc9f5f06c9
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** PARTIAL: full ordinary representation lifecycle, first use, learned baseline, siblings/854 and functional integration OPEN; physical deferred.

### Common/B04-IAC-AIS-REPRESENTATION-20261206
- **Architecture:** FCC/CPU16 IAC AIS representation
- **Level:** Documentary representation reconciliation
- **Scope:** 14 selected Stock IAC/Idle annotations partitioned into two normalized coordinates, two step-format outputs, one special coefficient and nine signed raw corrections; prior CAL13/14/15 reused. Nine selected FCC dictionary definitions; MPHPOS RPM input label conflicts with documented speed role, no replacement scale assigned. TABLEc690 and MAIN-74 prior coverage retained. SBEC3 follow-up: 42/42 selected SBEC3 catalogue table observations across seven reference ROMs, all six selected table roles per ROM in IdleRpmLoop; 14 scalar catalogue observations, IacStepSumMax=6 all seven, reset=0 six and 1 in 05007038. Accumulator limit not FCC AISHLM. Nine signed target definitions partitioned into four selector, two accumulator, two target-request and one BARO-weighted roles using CAL-UNITS-15. Close-factor target encoding and accumulator-to-position transfer remain open. Prior report commit 7162ef66361969d14046360f6746b9fd94a7d3cd retained; no new runtime coverage. Stock 05269854 nominal transfer follow-up: close factor flag80 ordinary b/256 versus open flag40 unity sentinel. 1536 nominal arithmetic comparisons (768/direction), no differences between signed product byte extraction and floor reference. Target accumulator literal threshold/reset 6/1; selected directional request-to-digital-position semantics statically established, not universal accumulator conversion or physical motion. Prior report commit 015e7e0320bb0d82a0b859ad92a0122fe205eb41 retained; no native execution. Nominal controller and commanded-step cadence crosswalk: FCC foreground 10.75 ms, TOC1 1.906 ms; SBEC3 foreground 11.962890625 ms, IAC drive 6.8359375 ms; selected FCC CALRAT/DECAIS nominal schedules 86/43 ms. Conditional immediate reversal timing distinguished from same-direction opportunities; MAIN-74 movement evidence reused. SBEC3 separate error/deadband and step accumulation admission distinguished; no universal correction interval. Prior report f464e2b3a43201ca131c6d69747db5debdbbab88 retained; no new native coverage. Conditional small-error two-stage dynamics: four fixed nominal deadband thresholds and four signed internal error codes; 80 closed-form request-ordinal/direction comparisons, zero discrepancies. 16 variable-input histories, 8192 modeled passes, not independent validation cases. Conditional cancellation/history dependence; no physical RPM or closed-loop stability inference. Prior report c4bd9cdcd7d8b8bb36cb9553656247c2e26e1996 retained; no new native execution. Conditional direct versus accumulated correction classification: 638 selected internal error/factor-knot combinations, 508 direct/125 fallback/5 zero. No new independent arithmetic or runtime conformance count. FCC closed-throttle states 5/13 share CalculateAisPosition1; numerical equivalence not established. Prior report ff2b26980ca290aa8e546b097556107a365f1bf1 retained. FCC nominal MAP reference producer qualification: CalculateAisPosition1 is MAP reference, not complete RPM regulator; 28 normalized lines identical across four families, two callers each. Selected bases 20/24/43; 196608 product/shift and 65536 independent final saturation comparisons, zero differences. CALRAT/LC892/DCALRT conditional schedules 86/688/1376 ms. Prior report f788e78bc3a4986e1021aba2d09dcc644c5da7d4 retained; no new native execution. FCC nominal deceleration MAP reference producer: CalculateAisPosition2 57 normalized lines identical across four families, six callers each. Var_01CD calibrated floor distinct from MAPReferenceValueAIS. Selected 5007033/5269718 knot tuples: 3500/1750 mathematical comparisons, zero disagreements; output ranges 30..255/26..255. Prior report 333cfcf4356347d8458e21652cfe248f718b4ffb retained; no new native execution or interpolation qualification. FCC nominal DACAL adaptation and digital position reconciliation: AIS_Subroutine_12 identical 120 normalized lines per four families, 480 observations; 67084 nominal mathematical comparisons, zero differences, shared unit-step model counted once. Ordinary base reconciliation publishes desired and current digital position together, distinct from motion. Var_01CD selected MAP threshold consumer corroborated in four families. Prior report 91314ed43657741e165acc963ec1bef85ff3af04 retained; no new native execution. FCC nominal RPM feedback and calibration role crosswalk: 351 normalized lines identical across four families, 1404 observations. 25 stored knots in four selected curves, seven shared coordinate comparisons; TABLEc6cd/c6ec RPM error inputs distinct from ambient label. MAIN-74 schedule evidence reused without recount. Prior report 5787e7d7713edb83489c72645d3719719a84d5a2 retained; no new native execution. FCC nominal RPM error units and AMBAIS metadata distinction: 0.125 rpm per full-word count, selected RPM-error coordinate 16 rpm/count centered at 64; 16001 mathematical comparisons in nominal region, zero disagreements. Actual AMBAIS ambient input corroborated in four families; adjacent feedback tables are distinct. Prior report 62599831cc82af1b79a4838c12ecc56f8e119bd5 retained; no new native execution. FCC nominal dynamic filter coefficient and response: ordinary complementary weights for LC6CC=38/64/96, zero coefficient separate direct path. 3072 ideal recurrence/closed-form comparisons, zero disagreements above tolerance, max residual 5.684341886080802e-14. Admitted-update ordinals, not actual timing or native execution. Prior report bdb6c54cf8dbea3aff320b19606444b0a211723b retained. Prior report 2dc480f777aedc44d58c35488a55a4a66546aae6 retained. Conditional independent rounding sensitivity, abstract unsigned grid and assumed nearest/upward ties: 196608 comparisons, 49152 expected model differences, maximum one count. Not native or stock bit-level qualification. Prior report fef528601f78fddfd41fa1cb44c3fe81808fdece retained. Four identical selected ScaleYbyA bodies, HC11-77 carry evidence reused. 393216 abstract fractional-rounding comparisons, zero disagreements, 50176 exact-half cases included. Historical 334478 math and 2224 lexical subtotals reconciled without recount. No native execution. Prior report b1fc434aa3d87af618f5d50e49a0de54d0c0088a retained. Digital dynamic normalization ratio 16:1; 4096 normalization and 65536 isolated centered correction comparisons, zero discrepancies. Physical rate scale, downstream composition and native evidence OPEN. Prior report 1164eb3b1d055e7e94ec8c544141c0c5e7b340c5 retained. Centered saturating accumulation and bounded threshold addition: 65536/65536 mathematical comparisons each, 131072 total; not native or calibration interpolation. Accumulation classification 8256 lower, 49152 within interval, 8128 upper. Complete request composition remains open. Prior report a0e0c5bf1df9173d0fb2b5af9da7002ccb3d0fc2 retained. Four directional calibration payload pairs, two identical/two different. Generic rounded-product crosscheck 65536/65536 agrees, overlaps prior domain and excluded from unique coverage. Request generation remains PARTIAL. Prior report 612e7836dd87831b08690d873a2f42ce9a0f87dd retained. Four distinct monotonic curves, 1024/1024 ideal interpolation comparisons, 12 knots reproduced, no interval-bound deviations. c729 excluded based on existing RAWREF-34; stock slope, rounding, native lookup and composition remain open. Prior report 462b49e4a215fa63c871ed7bf0273fea21a5cfa5 retained. Four distinct monotonic curves, eight stored segments and 270 in-segment coordinates; 1024/1024 ordinary stored-slope semantic comparisons, 12 knots, no interval-bound deviations. Six differences versus rounded ideal reference, maximum one count. Overlapping coordinate domain, no added unique coverage. c729, native and composed position constraints OPEN. Prior report 08e2205584da48cbf60b52dadef45c1fa96ce3d2 retained. Conditional additional digital position interval, neutral BARO and ordered endpoints: 54784/54784 mathematical comparisons, 22791 raise, 9202 hold, 22791 lower. Full constraints and admitted composition OPEN; no native execution. Prior report 978499fa48271f1e4fe552ce319e26e8aa1b8744 retained. Selected identical BARAIS payloads; nonneutral valid ordered position interval reference: 8132 intervals, 2081792 comparisons, zero disagreements, 932037 raise, 366897 hold, 782858 lower; 708 upper endpoints at 255. Neutral cases not recounted. No native or reachable-state qualification. Prior report 0c392054dc8342cc2781f9b8ee3a27368fe451be retained. Selected 5269718 c729 is monotonic; 256/256 stored-slope comparisons, 4/4 knots, no differences versus rounded ideal reference. Nonmonotonic 5007033 remains OPEN. Ordinary selected opening limit 1208/1208 mathematical comparisons, 28 upper-limit selections, 158 unchanged, 1050 increases; no native execution. Prior report 5bb1259110fac715964616e51c9d3680e78d9486 retained. Selected 5007033 c729 original record order: 256/256 nominal mathematical comparisons agree; two of four stored coordinate/value pairs reproduce directly, two differ as expected from nonmonotonic order. Both selected c729 nominal models reconciled; no native execution. Prior report 4400629972a8f9acaaa14dc29339b462ba062960 retained. MAIN-74 owner nominal and dynamic reports reopened; existing 198 unit digital steps, 603 matching ordered tuples and 76 differing timestamps reused without recount. Cross-architecture functional boundary documented; ordinary sampled sensor transfer, target producer attribution, admission and electrical/physical response remain open. No new executions or aggregate increment. Prior report 2512b5ab16c6cf32c3ebb3fc83bb349dfc72b80c retained. MAIN-74 sensor transfer and TCC-30 reconciled: existing 442/442 virtual ADC return observations and 168 manager observations reused; processed MAP directional response PASS in observed scope. Exact selected TPS flag semantics, numeric TPS, learned baseline, ordinary idle admission, target attribution and integrated correction OPEN. Recovery evidence reused without recount; no new execution or aggregate increment. Prior report 75acf49eb2320b2184dac8828b6b965c30e195c4 retained. TCC-31/32 numerical TPS acquisition reconciled: existing owner trajectory 3164 rows, five of five changes reach requested numerical raw code, 3147 matching and 17 transitional rows, no steady mismatch. Scoped raw acquisition NATIVE PASS. Processed opening, baseline, retention, exact flags, idle admission and target attribution OPEN. Existing evidence reused without recount; no new execution or aggregate increment.
- **Path:** profiles/B04_IAC_AIS_REPRESENTATION_2026-12-06.md
- **Evidence commit:** c5001c3ffca9c58af6b0bbdde224302897acf766
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** FCC metadata clarification, rate input units, integer filter and feedback composition; Native interpolation and reachable accumulator/position lifecycle; Actual timing/admission and cross-family runtime equivalence; B04/F02/S01

### Common/TCC-25
- **ROM:** Seven A-G representatives
- **Architecture:** SBEC3-CPU16 selected nominal baseline initialization
- **Level:** Selected static nominal sensor lifecycle
- **Scope:** Seven selected default assignments and seven local baseline-before-relative-publication observations agree. Previous selected learning evidence retained, MAIN-43 and TCC-23/24 not recounted. No new executions.
- **Path:** docs/en/tcc-stock-reconciliation-25.md
- **Evidence commit:** a5a72b874e3f67e83e56c9243716b7c99519cbc2
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** PARTIAL: prior-state validity, warm/cold recovery, first valid acquisition, complete learning lifecycle, siblings/854 and functional integration OPEN; physical deferred.

### Common/TCC-26
- **ROM:** Seven A-G representatives
- **Architecture:** SBEC3-CPU16 nominal startup baseline
- **Level:** Scoped static nominal startup evidence
- **Scope:** Seven current bank0 source identities differ from TCC-25; selected earlier observations reproduced without recount. Seven new scoped observations confirm conditional default initialization. No new execution.
- **Path:** docs/en/tcc-stock-reconciliation-26.md
- **Evidence commit:** 9e5dd053f82a025aca272a07a54dacea81e09a44
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** PARTIAL: retained learned-position validity, actual warm/cold recovery, first valid acquisition, sibling/854 applicability and TPS/TCC integration OPEN; physical deferred.

### Common/TCC-27
- **ROM:** Seven A-G representatives
- **Architecture:** SBEC3-CPU16 nominal startup TPS provenance
- **Level:** Scoped static nominal ADC sample provenance
- **Scope:** Seven selected grouped observations establish channel-6 ADC result provenance and local source order before processed TPS assignment. TCC-23–26 and MAIN-43 not recounted. No new execution.
- **Path:** docs/en/tcc-stock-reconciliation-27.md
- **Evidence commit:** 0fde29c59333e677b04573347cb9c735d277761b
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** PARTIAL: fresh conversion and first valid observation, retained baseline recovery, siblings/854 and TPS/TCC integration OPEN; physical deferred.

### Common/TCC-28
- **ROM:** Four sibling variants and 05269854
- **Architecture:** SBEC3-CPU16 nominal TPS variant applicability
- **Level:** Scoped static and inherited documentary correspondence
- **Scope:** Four new selected static observations on 05293148AA; three sibling documentary code correspondences and prior 854 ADC mapping reused without recount. Eight direct source variants, three documentary siblings, 854 incomplete; no new execution.
- **Path:** docs/en/tcc-stock-reconciliation-28.md
- **Evidence commit:** 1a81a61bd23f624d856f0d1f377cabdc9001ba03
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** PARTIAL: first fresh conversion, retained baseline validity, exact 854 processed semantics and TPS/TCC integration OPEN; physical deferred.

### SBEC3-TEMP-STARTUP-OWNER-20261207
- **Architecture:** SBEC3 CPU16 nominal startup model
- **Level:** Owner native model replay; archive verified
- **Scope:** Owner archive verified: six nominal SBEC3 startup model runs, two ROM labels, three paired ECT/IAT inputs, all exit 0 and LOCK, 288 reference events, zero reported drops/index errors/cam errors/division overflows. Model boot_ms 16.18/16.18/20.88 and 16.73/16.71/21.45; observed paired difference +4.70/+4.72 ms, not independent temperature effect or physical timing. ROM hashes reported, not independently verified. No first-use or retention trace. F02/B04/S01 OPEN; physical DEFERRED.
- **Path:** profiles/FCC_SBEC3_TEMPERATURE_NOMINAL_CROSSWALK_2026-12-06.md
- **Evidence commit:** ccacd60ac1c3ecca4ae78640e4ee7dd96fe282fa
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Independent ECT/IAT effects; First-use and retained temperature history; Physical qualification

### SBEC3-TEMP-FACTORIAL-OWNER-20261207
- **Architecture:** SBEC3 CPU16 nominal startup model
- **Level:** Owner native model replay; archive verified
- **Scope:** Owner archive CRC verified, twelve new nominal model runs exit 0, 576 reference events, no reported drops, wrong-index entries, cam errors or division overflows. Combined with six prior registered runs: 18/18 model scenarios, 864 events (not all new). ECT 90 vs 0 contrast +4.70/+4.72 model ms at each sampled IAT; IAT contrasts and interaction zero at reported 0.01 ms resolution. ROM identities reported, not independently rehashed. Exact cause, first-use and retained history remain open; no physical timing claim. F02/B04/S01 OPEN; physical DEFERRED.
- **Path:** profiles/FCC_SBEC3_TEMPERATURE_NOMINAL_CROSSWALK_2026-12-06.md
- **Evidence commit:** fae1d6f0f5ad89f68c2cd3578be2c8bf0ae85448
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Cause of model startup time difference; First-use and retained temperature history; Additional variants and physical qualification

### SBEC3-TEMP-TRANSITION-OWNER-20261207
- **Architecture:** SBEC3 CPU16 nominal startup model
- **Level:** Owner native model replay; archive verified
- **Scope:** Owner archive CRC verified, eight new nominal model runs exit 0, 384 reference events, no reported drops, index errors, cam errors or division overflows. Combined 26 runs and 1248 events with prior evidence, not additive unique coverage. At IAT 25 C, sampled ECT change between 50 and 60 C produces +4.74/+4.76 model ms. Reported fixture and ROM identities match prior evidence; underlying files not supplied. Exact cause, first-use, retained history and physical qualification remain open. F02/B04/S01 OPEN.
- **Path:** profiles/FCC_SBEC3_TEMPERATURE_NOMINAL_CROSSWALK_2026-12-06.md
- **Evidence commit:** 495845c3b41f3594f2050f26dbefb235cbba0c49
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Cause of modeled startup time change; First-use and retained history; Physical qualification

### SBEC3-TEMP-STARTUP-RANGE-CORRESPONDENCE-20261207
- **Architecture:** SBEC3 CPU16 normal startup temperature
- **Level:** Source correspondence and nominal arithmetic
- **Scope:** Two stock source sets confirm ordinary startup temperature range selection, settling wait and repeated ADC acquisition. Existing fixture inverse interpolation predicts cold-range transition between 52 and 53 C; consistent with prior observed 50–60 C time change. Separate hot-start condition excluded for sampled inputs by documented 127 C thresholds. Documentary mechanism supported; no native branch trace, exact delay decomposition, first-use or retained history established. No new execution. F02/B04/S01 OPEN; physical DEFERRED.
- **Path:** profiles/FCC_SBEC3_TEMPERATURE_NOMINAL_CROSSWALK_2026-12-06.md
- **Evidence commit:** 6bacb2be01fe26216cc6ea2760b7c761ab9c7289
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Native startup branch observation; First-use and retained history; Physical qualification

### CPU16-NOMINAL-REPORT-AGGREGATOR-20261207
- **Architecture:** CPU16 offline nominal report aggregation
- **Level:** Native Node replay PASS / scoped reporting closure
- **Scope:** 3791 checks PASS, 343 synthetic scenarios, 15 expected rejection controls; four historical reports reconcile to 99/793 fixed forms, 694 remaining, 12 overlapping placements. No new CPU execution or timing evidence. Follow-up owner native execution PASS of aggregator and normalizer, 3791 and 640 checks; same historical coverage, not additive.
- **Path:** tools/cpu16_nominal_report_aggregate.mjs
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/tools/cpu16_nominal_report_aggregate.mjs
- **Evidence commit:** cc3e7ca60355ea01d8212e8512a4f96f7e22605f
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Collection from further compatible regression suites; Independent timing qualification

### CPU16-NOMINAL-COMPLETION-COLLECTION-20261207
- **Architecture:** CPU16 nominal regression reporting
- **Level:** Native end-to-end reporting integration PASS / scoped closure
- **Scope:** 3302 native Python checks on 1093 synthetic sequences, 2200 expected rejection observations; exact collector blob. Existing register runner emits completion histogram. Extended aggregator passes 640 connector JS checks in 124 scenarios and 20 rejection controls; synthetic reconstruction only. Pinned integration replay compiled, not executed end-to-end. No additional unique instruction coverage. Follow-up owner archive SHA-256 731a19aaa25e8f31e07ba7bc0c1d22e37fb845e3764536b6d91cc276f11babc8: exact bootstrap plus ten input Git blobs, all exit codes 0; 10875 grouped checks, 392 replay completions, 49 forms each 8 completions and 16 nominal CLT, exact historical normalization. New unique coverage 0. No new distinct admitted historical report.
- **Path:** tools/cpu16_nominal_completion.py
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/tools/cpu16_nominal_completion.py
- **Evidence commit:** 5bdb68c102d18dd0a4b93895febeb10509eef5ce
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Further compatible regression collection; Independent timing qualification; Peripheral integration

### Common/TCC-29
- **ROM:** 05269854
- **Architecture:** SBEC3-CPU16 nominal TPS observation
- **Level:** Owner native observation and independently compared archived CSV
- **Scope:** One owner trajectory, 3158 rows, five input changes, sampled throttle_state 144 throughout. 3153 paired shared numerical state rows agree with MAIN-74, 2268 clocks differ, two event labels reordered. No new execution in review or duplicate case count.
- **Path:** docs/en/tcc-stock-reconciliation-29.md
- **Evidence commit:** 0f05127ef512d7392e0a890f77712e1c71d4e2ac
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** PARTIAL: reuse MAIN-74 ADC-return evidence; actual conversion consumption, field identity, learning, retention and TPS/TCC integration OPEN. Physical DEFERRED.

### Common/TCC-30
- **ROM:** 05269854
- **Architecture:** SBEC3-CPU16 nominal TPS observation semantics
- **Level:** Documentary observation identity and archive integrity
- **Scope:** Original TCC-29 archive CRC and digests verified. Runner samples ThrottleState alias, not distinct ThrottleRaw measurement. Constant sampled 144 cannot prove constant opening. Existing 3158 rows and MAIN-74 ADC returns reused without recount.
- **Path:** docs/en/tcc-stock-reconciliation-30.md
- **Evidence commit:** 01ac50e6896b8d254fb4911e08d1e6c1aaad3415
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** PARTIAL: exact 854 bit semantics, raw acquisition, processing, learning, retention and TPS/TCC integration OPEN. Physical DEFERRED.

### CPU16-Q02-NOMINAL-INDEX-PREPARED-20261207
- **Architecture:** CPU16 ordinary register arithmetic nominal reporting
- **Level:** Owner native PASS / scoped nominal reporting closure
- **Scope:** 80 connector checks PASS; selected 17 of 22 pinned Q02 forms, excludes five credited forms; 8704 planned completed instructions, 21504 nominal CLT. No new execution or coverage. Existing per-case loop reused with collector. Owner archive verified: nine pinned input identities, all three exit codes zero, 17 forms each 512 completions, 8704 total and 21504 nominal CLT; raw report SHA-256 verified. Independent histogram and exact form union checks agree. Five distinct reports now cover 116/793, 677 remaining, 22780 completed, 56232 nominal CLT. No new semantic coverage or observed/physical timing; replayed normalizer and aggregator self-tests not additive.
- **Path:** tools/cpu16_q02_nominal_index_regression.py
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/tools/cpu16_q02_nominal_index_regression.py
- **Evidence commit:** 57b6f342fd2c898dd1a1dd142189dcc979faa417
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Broader nominal integration; Independent timing; Peripheral and physical qualification

### Common/TCC-31
- **ROM:** 05269854
- **Architecture:** SBEC3-CPU16 nominal sensor evidence crosswalk
- **Level:** Cross-project documentary reconciliation
- **Scope:** MAIN-74 report documents processed MAP directional response as a scoped positive control; numerical processed TPS, learned baseline and relative opening not observed. Existing 168 manager observations and 442 ADC records reused without recount. Original sensor archive not independently parsed here. No new execution.
- **Path:** docs/en/tcc-stock-reconciliation-31.md
- **Evidence commit:** 9a1476fe970cc65bd95b99aa74c5dfed458ad00e
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** PARTIAL: numeric TPS acquisition and processing, first valid sample, learning/retention, exact state flags and TPS/TCC integration OPEN. Physical DEFERRED.

### CPU16-NOMINAL-NUMERIC-ARITHMETIC-PREPARED-20261207
- **Architecture:** CPU16 synthetic numeric arithmetic nominal reporting
- **Level:** Owner offline native PASS / scoped nominal reporting closure
- **Scope:** 48 static checks PASS, eight uncredited fixed forms from two pinned numeric arithmetic suites. Planned 180608 completed instructions and 1468992 nominal CLT; no actual execution, independent timing or new coverage. DSP model-policy limitations retained. Pre-execution signed helper name collision corrected; final runner/replay pins supersede initial preparation. Native run pending. Owner archive independently inspected: 14 CRC-valid entries, nine input identities reported verified, all exits zero and stderr empty; eight fixed forms, 180608 completed instructions, 1468992 nominal CLT, no overlap with 116 prior forms. Raw report digest, histogram, normalized row and set union independently verified. ACED 8412 and ASLM 144 manual-policy observations retained. Six admitted reports now cover 124/793, 669 remaining, 203388 completed and 1525224 nominal CLT. No new unique semantic coverage or independent/physical timing.
- **Path:** tools/cpu16_nominal_numeric_arithmetic_regression.py
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/tools/cpu16_nominal_numeric_arithmetic_regression.py
- **Evidence commit:** a7c8c12ae767525b3f6c58fbc0f6af8bad475da5
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Broader nominal integration; Independent timing; Peripheral and physical qualification

### Common/TCC-32
- **ROM:** 05269854
- **Architecture:** SBEC3-CPU16 nominal TPS numerical acquisition
- **Level:** Owner nominal native observation, independently parsed archive
- **Scope:** 3164 rows, five ordinary input changes all reach requested raw code, six raw changes including preboot; 3147 matching rows, 17 transitional, no steady mismatch. Observed model delay 1.806–11.912 ms. State flags constant after boot. Exit 0, stdout equals summary, no cam errors or division overflows. One trajectory, no aggregate unique CPU16 count increment.
- **Path:** docs/en/tcc-stock-reconciliation-32.md
- **Evidence commit:** e625646341b73bb515e0f0d0839c515ec0c4ab80
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** PARTIAL: scoped numerical acquisition NATIVE PASS; first valid conversion, processed opening, learning/retention and TPS/TCC integration OPEN. Physical DEFERRED.

### SBEC3-TEMP-HISTORY-OWNER-20261207
- **Architecture:** SBEC3 CPU16 nominal temperature history
- **Level:** Owner native model snapshots; original archive verified
- **Scope:** Owner original archive independently SHA-256 and CRC verified, 2 COMPLETE nominal continuous model histories with 22 checkpoints plus 2 fresh-instance snapshots; seven values each, all corresponding A/B snapshots agree. Initial/final working ECT/IAT 30/16 and 33/23 C, fresh 70/25 C. Starting copies stable at sampled checkpoints. Actual first changed checkpoint raw both 400 ms, working IAT 500, ECT 800; not exact times or first use. No consumer observations, conversion identity, continuous trace, sync counters or physical timing. Fresh instance not rekey. First-use, actual age, retained power-loss history, FCC and remaining variants OPEN; F02/B04/S01 OPEN; physical DEFERRED.
- **Path:** profiles/FCC_SBEC3_TEMPERATURE_NOMINAL_CROSSWALK_2026-12-06.md
- **Evidence commit:** ba267644645cca0a0e4d6462fe33bc9f47b9b4b3
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Actual first use and acquisition age; Same-instance rekey and retained history; FCC and remaining SBEC3 variants; Physical qualification

### Common/TCC-33
- **ROM:** 05269854
- **Architecture:** SBEC3-CPU16 nominal relative TPS observation
- **Level:** Owner nominal native observation, independently parsed archive
- **Scope:** 3170 rows, five postboot raw-to-relative changes, four settled pairs, 3161/3166 postboot rows satisfy candidate = raw - 3; remaining five transitional. Observed delay 203.967–216.484 modeled microseconds. CRC and runner hash verified, exit 0, no reported CAM errors or division overflows. One trajectory, no aggregate unique CPU16 count increment.
- **Path:** docs/en/tcc-stock-reconciliation-33.md
- **Evidence commit:** f7e8a20af1763422800f23058524024231e4d5a7
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** PARTIAL: scoped relative candidate NATIVE PASS; baseline origin, full formula, learning/retention, first valid conversion and TPS/TCC integration OPEN. Physical DEFERRED.

### CPU16-NOMINAL-DIVISION-CONVERSION-PREPARED-20261207
- **Architecture:** CPU16 synthetic numerical division and DSP conversion nominal reporting
- **Level:** Owner offline native PASS / scoped nominal reporting closure
- **Scope:** Six uncredited fixed forms; normal division cases and DSP boundary cases selected from pinned suites. Planned 15600 completed instructions and 258240 nominal CLT; counts independently enumerated. Local runner matches published blob, both scripts compile, archive CRC valid. Current exact baseline bundled; nine input pins; offline replay requires existing matching cache. Defined-field restrictions retained, exceptional division excluded. No CPU execution or new coverage. Owner archive CRC-valid, seven entries, exit 0, both stderr logs empty. Reported identities match pins; archive baseline canonical Git blob matches prior aggregate. Histogram, totals and disjoint union independently reconciled: 15600 completions, 258240 nominal CLT, six added fixed forms, 130/793 covered. TMER and TMET defined-field restrictions retained. No independent timing or new unique semantic coverage; separate normalizer/aggregator replay not included.
- **Path:** tools/cpu16_nominal_division_conversion_regression.py
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/tools/cpu16_nominal_division_conversion_regression.py
- **Evidence commit:** 4ab85867161bc08941541296bbd39cc86ec54470
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Broader nominal integration; Independent timing; Peripheral and physical qualification

### Common/TCC-34
- **ROM:** 05269854
- **Architecture:** SBEC3-CPU16 nominal initial TPS comparison
- **Level:** Owner nominal native observations, independently parsed archives
- **Scope:** Two new fixed initial input trajectories (45 and 80), 1300 rows, 1292 postboot observations all satisfy raw minus relative = 3. Prior initial code 40 reused. All three initial raw and relative publication times match. Both exits zero; CRC and runner hash verified, no reported CAM errors or division overflows. No aggregate unique CPU16 count increment.
- **Path:** docs/en/tcc-stock-reconciliation-34.md
- **Evidence commit:** effd5fb841a8ed22ff1d4929179a89d97359ca53
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** PARTIAL: scoped initial input comparison NATIVE PASS; direct baseline origin, learning/retention, first valid conversion and TPS/TCC integration OPEN. Physical DEFERRED.

### Common/TCC-35
- **ROM:** 05269854
- **Architecture:** SBEC3-CPU16 nominal TPS baseline provenance
- **Level:** Selected source reconciliation and owner archive comparison
- **Scope:** Conditional initial ROM-sourced default 61 in pinned source differs from observed effective difference 3. Both TCC34 CSVs compared: 650/650 event labels and ten non-TPS state columns match; 58 clock coordinates match and 592 differ. Previously credited native coverage reused; no fresh FLASH read or new execution.
- **Path:** docs/en/tcc-stock-reconciliation-35.md
- **Evidence commit:** c7f4552b48fd0f85412a710d2f970831b8b06131
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** PARTIAL: direct baseline observation, source of effective difference, first valid acquisition, learning/retention and TPS/TCC integration OPEN. Physical DEFERRED.

### Common/TCC-36
- **ROM:** 05269854
- **Architecture:** SBEC3-CPU16 conditional nominal TPS baseline arithmetic
- **Level:** Selected source, conditional arithmetic and one owner nominal trajectory
- **Scope:** Source-derived increment 3 and default/limit 61; prior six conditional calculations retained. TCC-36 owner archive CRC and runner hash verified: 653 distinct-clock rows, 646/646 postboot samples raw=working=40, baseline=3, relative=37; baseline directly observed 0 then 3 before relative publication. One new trajectory, no aggregate unique CPU16 increment.
- **Path:** docs/en/tcc-stock-reconciliation-36.md
- **Evidence commit:** 872865b2946e67cc42f9513e7c4dbbbd0159cd5e
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** PARTIAL: scoped direct baseline observation NATIVE PASS; conditional default assignment admission, first valid conversion, full learning/retention and TPS/TCC integration OPEN. Physical DEFERRED.

### CPU16-NOMINAL-REMAINING-INVENTORY-20261207
- **Architecture:** CPU16 nominal reference evidence accounting
- **Level:** Pinned inventory CLOSED / native admission OPEN
- **Scope:** Full historical matrix and fixed reference reconciliation; 663 remaining forms in sixteen nonoverlapping reporting groups. 7010 validation checks passed, published manifest read back exactly. Historical group assignment does not confer native admission or new semantic qualification.
- **Path:** profiles/CPU16_NOMINAL_REMAINING_PLAN_2026-12-07.json
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/profiles/CPU16_NOMINAL_REMAINING_PLAN_2026-12-07.json
- **Evidence commit:** 74bb7a0c4aac88545ded1d840cd6393443c521eb
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Native nominal admission; Independent timing; Peripheral and physical qualification

### Common/TCC-37
- **ROM:** 05269854
- **Architecture:** SBEC3-CPU16 nominal TPS startup comparison
- **Level:** Independent comparison of existing owner archives
- **Scope:** CRC and archive SHA256 verified for TCC33/34/36. Both paired 650-row comparisons match all event labels and ten non-TPS state columns; clock equality 626/650 and 58/650. 646 postboot TCC36 rows hold baseline 3. No new target execution or duplicate trajectory count.
- **Path:** docs/en/tcc-stock-reconciliation-37.md
- **Evidence commit:** 85409ee0de881042e935b0f1d48fba85af492b6e
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** PARTIAL: holding observed, active ordinary learning and restart retention, first valid conversion and TPS/TCC integration OPEN. Physical DEFERRED.

### CPU16-NOMINAL-ALU-324-PREPARED-20261207
- **Architecture:** CPU16 synthetic ALU nominal reporting
- **Level:** Prepared / source identity and manifest checks PASS / native pending
- **Scope:** 324 fixed forms exactly match remaining ALU inventory; historical numerical assertions retained, completion accounting added. Owner baseline reconstructed to exact current blob. Local runner compiles and equals published blob; lowercase offline launcher payload round-trip verified. No new native CPU execution or measured CLT.
- **Path:** tools/cpu16_nominal_alu_regression.py
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/tools/cpu16_nominal_alu_regression.py
- **Evidence commit:** 73ceb8dcf7cb665ca81eff690f4b8927159b0109
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Owner native replay; Evidence admission; Independent timing

### CPU16-NOMINAL-ALU-324-NATIVE-20261209
- **Architecture:** CPU16 synthetic nominal reporting
- **Level:** Published owner native PASS; independent per-form and aggregate documentary reconciliation
- **Scope:** 324 disjoint fixed reference forms; 209952 completed instructions, 1254528 reference-derived nominal CLT. Published stdout and manifest inspected; no new unique semantic coverage, no observed or physical CLT. Supersedes ALU-324 PREPARED within scope.
- **Path:** validation/nominal_2026-12-09/cpu16_alu324/alu.json
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-09/cpu16_alu324/alu.json
- **Evidence commit:** 81bbf70e6f517ed72dbb5cba0051599977bf1331
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Independent observed timing; Physical qualification; Remaining fixed forms

### CPU16-NOMINAL-MEMORY-128-NATIVE-20261210
- **Architecture:** CPU16 synthetic nominal reporting
- **Level:** Published owner native PASS; independent per-form and aggregate documentary reconciliation
- **Scope:** 128 disjoint fixed reference forms; 53488 completed instructions, 301624 reference-derived nominal CLT. Published stdout and manifest inspected; no new unique semantic coverage, no observed or physical CLT. 454 prior forms; 128 new disjoint nominal forms.
- **Path:** validation/nominal_2026-12-10/cpu16_memory128/memory.json
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/validation/nominal_2026-12-10/cpu16_memory128/memory.json
- **Evidence commit:** 81bbf70e6f517ed72dbb5cba0051599977bf1331
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Independent observed timing; Physical qualification; Remaining fixed forms

### TCC-MAIN-COMPOSITION-01-20261212
- **ROM:** P05269854 candidate profile; owner-reported ROM SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38
- **Architecture:** CPU16
- **Level:** Group 07 owner native scoped PASS; coordinator offline verified archived trace against published runner oracle, original ZIP CRC, member SHA-256 and source blob pins; original ZIP published byte-identically
- **Scope:** Autonomous model RESET/MAIN with test-only IC3 and P/N overlays and MAP/TPS/ECT inputs; logical TCC only. 2625 trace rows, 753 control pairs and 377 monitor pairs. Independent replay of published runner oracle matches all 753 control pairs and observed five fields/event label, not independent ROM/silicon specification. Initial 0/50 on, apply 75/75 on, hold 84/84 on, release 0/38 on. 359 diagnostic REPORT_IN events across five descriptors; not a fault-free claim. Owner reports 1560 VSS edges, 780 captures/entries/returns, unchanged flash, no CAM errors/divide overflows; these are not independently reconstructed without ROM/edge trace. No ROM rehash or new CPU execution by coordinator. Physical speed scale OPEN, physical DEFERRED, approximate model timing. No additive global coverage.
- **Path:** validation/coordination_2026-12-12/tcc_main_composition01/REVIEW.md
- **Evidence commit:** e124a7d7d9099e1eff51b5ac32e97916f863b372
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Physical speed scaling and hardware TCC output/road qualification; Exact ROM binary rehash and edge-level evidence; S01 C01 OPEN

## MAIN-Sensors (16)

### MAIN-VBAT06-OUTPUT-OBSERVATION-20261216
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner native scoped PASS; coordinator original ZIP SHA256 verified
- **Scope:** Selected output observations 1053 PIT and 302 deadtime; same historical trace; nonneutral startup only.
- **Path:** validation/coordination_2026-12-15/group07_primary_recovery/VBAT06_NATIVE_RESULT.md
- **Evidence commit:** c54ea775059b2f3fcf935834e4ca9ec017427e1e
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### MAIN-MAPTPS07-OBSERVER-PREFLIGHT-20261216
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner static/host preflight PASS; native OPEN
- **Scope:** No real CPU steps, no independent lookup or physical qualification.
- **Path:** validation/coordination_2026-12-15/group07_primary_recovery/MAPTPS07_FILTER_PREFLIGHT.md
- **Evidence commit:** c54ea775059b2f3fcf935834e4ca9ec017427e1e
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### MAIN-MAPTPS07-NATIVE-OBSERVATION-20261216
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner scoped native PASS; coordinator original ZIP outer SHA256 PASS
- **Scope:** Selected recorded history/filter and coefficient-store comparisons, one new owner input profile; no independent lookup interpolation, physical qualification, or additive global coverage.
- **Path:** validation/coordination_2026-12-15/group07_primary_recovery/MAPTPS07_NATIVE_RESULT.md
- **Evidence commit:** 77b5acaff3f618497fe1a4c0da5f2eb89e0560d8
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### MAIN-TCC-RATIO08-OBSERVER-PREFLIGHT-20261216
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner static/host self-test PASS; independent runner and self-test hashes PASS
- **Scope:** Native downward ratio observation OPEN. Historical arithmetic recount 1618/1618 not new coverage; later store may overwrite immediate blend, observer separates them.
- **Path:** validation/coordination_2026-12-15/group07_primary_recovery/TCC_RATIO08_PREFLIGHT.md
- **Evidence commit:** 96b13430a4f4abf39a5a9871810c50b25b0b4f52
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### MAIN-TCC-RATIO08-RETROSPECTIVE-STORE-AUDIT-20261217
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner retrospective memory-store audit PASS; original BLOCKED_OR_FAIL retained
- **Scope:** 754 recorded outputs recomputed; 98 downward ratio stores. Observer A/D alias caused false operand assumption; actual saved stack not captured. Corrected R2 direct native gate OPEN, 14/14 host checks only.
- **Path:** validation/coordination_2026-12-15/group07_primary_recovery/TCC_RATIO08_NATIVE_INTAKE_R2.md
- **Evidence commit:** bb5da37e10b487c9e05d1e1a70334be34ea20712
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### MAIN-TCC-RATIO08-R2-DIRECT-OPERAND-STORE-20261217
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner native and independent operand/store audit PASS; coordinator outer hash
- **Scope:** R2 direct pre-push operands verified, 754 observations including 98 downward ratio stores; same R1 recorded trajectory, original R1 failed verdict retained. No new scenario or physical coverage.
- **Path:** validation/coordination_2026-12-15/group07_primary_recovery/TCC_RATIO08_R2_NATIVE_RESULT.md
- **Evidence commit:** cc6eda6c29ae484355a4b2764a0394f9e0c421f6
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### MAIN-ADC09-COMMAND-READ-PREFLIGHT-20261217
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Static limitation plus host self-test PASS; native OPEN
- **Scope:** Historical fixture samples at read, constant status, no conversion lifecycle. Passive observer planned; association is not acquisition identity.
- **Path:** validation/coordination_2026-12-15/group07_primary_recovery/ADC09_COMMAND_READ_PREFLIGHT.md
- **Evidence commit:** bee5f77e0c9a9cd733113dc6a42d3fc7304ee874
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### MAIN-ADC09-NATIVE-COMMAND-READ-20261217
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner native observation and owner independent audit PASS
- **Scope:** Same historical VBAT06 trajectory with additional observability. Constant ready status/read-time values; acquisition/completion null. Not conversion counts or physical timing.
- **Path:** validation/coordination_2026-12-15/group07_primary_recovery/ADC09_NATIVE_RESULT.md
- **Evidence commit:** 975afe9455bde4362a7092d1c3528ff96e83a45e
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### MAIN-CONSUMER10-PREFLIGHT-20261217
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Static and host self-test PASS; native OPEN
- **Scope:** 16 decoded sites, 23 host self-tests. Historical boundary differences are not direct bus-access observations.
- **Path:** validation/coordination_2026-12-15/group07_primary_recovery/CONSUMER10_PREFLIGHT.md
- **Evidence commit:** 975afe9455bde4362a7092d1c3528ff96e83a45e
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### MAIN-CONSUMER10-NATIVE-20261218
- **ROM:** See pinned evidence
- **Architecture:** CPU16
- **Level:** native — scoped owner evidence read back
- **Scope:** 05269854 exact historical stationary scenario and selected MAP/TPS accesses; Owner native, independent archive audit; no unique trajectory credit or full census.
- **Path:** validation/coordination_2026-12-15/group07_primary_recovery/CONSUMER10_NATIVE_RESULT.md
- **Evidence commit:** 0f0d2598054d35e1ed41d0b4ddbbdfcaca6e6bb8
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Preserve owner scope and open gates. Documentary staging only.

### MAIN-PRODUCER11-NATIVE-20261218
- **ROM:** See pinned evidence
- **Architecture:** CPU16
- **Level:** native — scoped owner evidence read back
- **Scope:** 05269854 pinned historical baseline, actual ADC read to raw/working MAP/TPS; No independent ADC completion model; no unique trajectory credit.
- **Path:** validation/coordination_2026-12-15/group07_primary_recovery/PRODUCER11_NATIVE_RESULT.md
- **Evidence commit:** 0f0d2598054d35e1ed41d0b4ddbbdfcaca6e6bb8
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Preserve owner scope and open gates. Documentary staging only.

### MAIN-TCC-ACCESS12-NATIVE-20261218
- **ROM:** See pinned evidence
- **Architecture:** CPU16
- **Level:** native — scoped owner evidence read back
- **Scope:** 05269854 existing RATIO08 R2 scenario, access/branch observers; Prior replay not new trajectory; MAPDROP14 subsequently reaches sites.
- **Path:** validation/coordination_2026-12-15/group07_primary_recovery/TCC_ACCESS12_NATIVE_RESULT.md
- **Evidence commit:** 0f0d2598054d35e1ed41d0b4ddbbdfcaca6e6bb8
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Preserve owner scope and open gates. Documentary staging only.

### MAIN-BATTERYTEMP13-NATIVE-20261218
- **ROM:** See pinned evidence
- **Architecture:** CPU16
- **Level:** native — scoped owner evidence read back
- **Scope:** 05269854 raw $0316 processing candidate, five digital input codes, G03 response; Candidate software role only; no pin/temperature conversion or alias promotion.
- **Path:** validation/coordination_2026-12-15/group07_primary_recovery/BATTERYTEMP13_NATIVE_RESULT.md
- **Evidence commit:** 0f0d2598054d35e1ed41d0b4ddbbdfcaca6e6bb8
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Preserve owner scope and open gates. Documentary staging only.

### MAIN-TCC-MAPDROP14-NATIVE-20261218
- **ROM:** See pinned evidence
- **Architecture:** CPU16
- **Level:** native — scoped owner evidence read back
- **Scope:** 05269854 two synthetic MAP drop stages, other inputs unchanged; No physical pressure/TCC actuator qualification; no global unique count.
- **Path:** validation/coordination_2026-12-15/group07_primary_recovery/TCC_MAPDROP14_NATIVE_RESULT.md
- **Evidence commit:** 0f0d2598054d35e1ed41d0b4ddbbdfcaca6e6bb8
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Preserve owner scope and open gates. Documentary staging only.

### MAIN-FUELSENDER15-20261219
- **ROM:** See pinned evidence
- **Architecture:** CPU16
- **Level:** scoped model evidence
- **Scope:** 05269854 only. Five raw $0328 inputs. Processing witness only.
- **Path:** validation/coordination_2026-12-15/group07_primary_recovery/FUELSENDER15_NATIVE_RESULT.md
- **Evidence commit:** 9159862a0b50f08830fe57e90c6cebaf9b11f3a0
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Preserve owner scope and open gates. Documentary staging only.

### MAIN-FUELSENDER16-20261219
- **ROM:** See pinned evidence
- **Architecture:** CPU16
- **Level:** scoped model evidence
- **Scope:** 05269854 only. Signed battery compensation and persistent filter, four 64-pass stages. No physical mapping.
- **Path:** validation/coordination_2026-12-15/group07_primary_recovery/FUELSENDER16_NATIVE_RESULT.md
- **Evidence commit:** 9159862a0b50f08830fe57e90c6cebaf9b11f3a0
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Preserve owner scope and open gates. Documentary staging only.

## SBEC3-CPU16 (77)

### CPU16-TIMING-REFERENCE-01-05
- **Architecture:** CPU16
- **Level:** retrospective documentary reconciliation; no new native execution
- **Scope:** 842 forms / 261 mnemonics inventoried; 637 ordinary forms screened for nonnegative timing residuals, zero negative residuals; 205 not yet screened. Preliminary assumptions, not independent per-form conformance. Canonical Work matrix retained; no duplicate executions or firmware counts.
- **Path:** docs/en/cpu16-timing-reference-01-05.md
- **Evidence commit:** 182bd85afaebea1b3dbad0798dd8b6549720ece8
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Independent per-form timing reference validation; 14 bit-branch reference conflicts, RMAC policy, BGND scalar; Cycle model and physical qualification; S01/B03/B04 remain OPEN

### CPU16-TIMING-REFERENCE-06
- **Architecture:** CPU16
- **Level:** documentary cross-matrix verification; no new native execution
- **Scope:** 842/842 identities match, 634/637 prior screened timing values agree; three confirmed STD reference transcription corrections to 6 CLT. Remaining 205 forms classified only. Historical matrix preserved.
- **Path:** docs/en/cpu16-timing-reference-06.md
- **Evidence commit:** a59fada4727bac3a29ecc7e177217385f97b4df9
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Apply three reference corrections in next matrix revision; Independent per-form timing validation and cycle model; 14 bit-branch source conflicts, RMAC policy, BGND scalar; S01/B03/B04 OPEN

### CPU16-TIMING-REFERENCE-07
- **Architecture:** CPU16
- **Level:** documentary comparison and arithmetic screen; no native execution
- **Scope:** 120 additional ordinary forms / 112 mnemonics compared with CPU16RM Table 6-36; 120/120 nominal matches and nonnegative residuals. Cumulative 757/842 screened; 85 outstanding. Three STD reference corrections still pending.
- **Path:** docs/en/cpu16-timing-reference-07.md
- **Evidence commit:** cdde1e8ee2060a3b4f05d6cab874688cb2347c9a
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Remaining 85 forms and unresolved reference conflicts; Apply previously confirmed STD reference corrections; Independent timing implementation and hardware qualification; S01/B03/B04 OPEN

### CPU16-TIMING-REFERENCE-08
- **Architecture:** CPU16
- **Level:** documentary reference comparison and corrected matrix publication; no native execution
- **Scope:** 85 remaining reference entries compared, 85 matches including restricted entries. Cumulative reference inventory 842/842; 826 nominal, 16 restricted. Previous arithmetic screen 757/842. Three STD reference corrections applied in new candidate matrix, 839 unchanged.
- **Path:** docs/en/cpu16-timing-reference-08.md
- **Evidence commit:** 5da333763efb1a5737d7faae662f3ff0e259411c
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** 14 source-order conflicts, RMAC iteration semantics and BGND scalar; Detailed arithmetic screen of remaining forms and cycle model; Hardware qualification; S01/B03/B04 OPEN

### CPU16-TIMING-REFERENCE-09
- **Architecture:** CPU16
- **Level:** cross-repository documentary reconciliation and basic reference-data checks; no native execution
- **Scope:** 17 repositories reviewed at commit-summary level; six new FCC deltas not CPU16 timing evidence. Q03 842 targeted forms and 805 selected whole-CCR forms; propagated three prior STD corrections to new matrix. 69 remaining nominal entries screened, 100 numeric alternatives or bases, zero failures; 16 restricted entries excluded. Historical estimated-access arithmetic screen remains 757 forms.
- **Path:** docs/en/cpu16-timing-reference-09.md
- **Evidence commit:** 48504d9ed30790dc5ef01fef9dc5f2f328069247
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Detailed operand/bus arithmetic for remaining forms; 14 bit-branch reference conflicts, RMAC iteration semantics, BGND no scalar; Timing implementation and physical validation; S01/B03/B04 OPEN

### CPU16-OWNER-ALU-RMW-ISA-REPRODUCTION-20261205
- **ROM:** Synthetic CPU16 candidate; no ROM execution
- **Architecture:** CPU16
- **Level:** Owner Windows CLI reproducibility of existing Q01 suites; no independent agent execution
- **Scope:** 5005916 ALU/RMW checks PASS; ISA inventory 4210 decoder comparisons, 1684 dispatch cases, 64 word bit-mask cases PASS; 842 forms / 261 mnemonics. Reported input Git blobs match Q01. Saved DSP/MAC logs historical only. Q03 9472 previously registered; zero new unique forms or firmware cases.
- **Path:** profiles/CPU16_OWNER_ALU_RMW_ISA_REPRODUCTION_2026-12-05.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/profiles/CPU16_OWNER_ALU_RMW_ISA_REPRODUCTION_2026-12-05.md
- **Evidence commit:** 9f70a5bf9d36acbd4c92e38df7d6f01a05363003
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** remaining selected whole modeled CCR gaps per canonical Q03; full architectural conformance; timing and hardware qualification

### CPU16-TIMING-REFERENCE-10
- **Architecture:** CPU16
- **Level:** documentary manufacturer-access arithmetic; no native execution
- **Scope:** 69 remaining nominal forms, 102 arithmetic checks based on CPU16RM section 8, zero failures. Historical 757 estimated-access forms remain at their prior evidence level; combined 826 forms screened, 16 restricted. Q03 corrected matrix unchanged; owner ALU/RMW/ISA replay not new coverage.
- **Path:** docs/en/cpu16-timing-reference-10.md
- **Evidence commit:** db27c2ce3e0c070207c07da623da963a9fe05053
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Historical estimated-access assumptions require independent review; 14 bit-branch reference conflicts, RMAC iteration semantics, BGND no scalar; Timing implementation and physical validation; S01/B03/B04 OPEN

### CPU16-CCR-RESIDUAL-ASSERTION-RECONCILIATION-20261206
- **ROM:** Synthetic candidate only
- **Architecture:** CPU16
- **Level:** Static assertion reconciliation of previously executed pinned Q01 suites; proposed credit, no new execution
- **Scope:** Eight ordinary data and sixteen DSP forms have direct or equivalent selected whole modeled CCR checks; model-policy and defined-state restrictions retained. 24/37 candidates; 829/842 if accepted by qualification owner. Authoritative Q03 matrix unchanged at 805/842. No new unique forms or firmware cases.
- **Path:** profiles/CPU16_CCR_RESIDUAL_ASSERTION_RECONCILIATION_2026-12-06.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/profiles/CPU16_CCR_RESIDUAL_ASSERTION_RECONCILIATION_2026-12-06.md
- **Evidence commit:** ba95b85ecb9d9e71071afc48fcad91f65abb2459
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** qualification-owner reconciliation; 13 remaining forms outside this review; full architectural conformance; timing and hardware

### CPU16-TIMING-REFERENCE-11
- **Architecture:** CPU16
- **Level:** documentary access-rule reconciliation; no native execution
- **Scope:** 637 existing ordinary forms rechecked; 406 zero and 231 two-clock residuals, zero negative or odd results. 11 INC/INCW forms use inferred RMW count, explicitly distinguished from listed examples. No new unique coverage.
- **Path:** docs/en/cpu16-timing-reference-11.md
- **Evidence commit:** 7e4943aef4958ebc7c570d99973b1319bcefd580
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Separate review of prior 120 forms; 16 restricted reference entries; Timing implementation and physical validation; S01/B03/B04 OPEN

### CPU16-TIMING-REFERENCE-12
- **Architecture:** CPU16
- **Level:** documentary access-rule reconciliation; no native execution
- **Scope:** 120 existing forms rechecked against CPU16RM access rules, zero arithmetic failures. LDHI EXT/INH source-label inconsistency documented without timing/decoder change. Combined 826/842 forms screened at stated documentary level, including operation-inferred access counts; 16 restricted reference entries.
- **Path:** docs/en/cpu16-timing-reference-12.md
- **Evidence commit:** 728c1af08266c96ff018cb761ff083fe33f35b28
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** 14 bit-branch reference conflicts, RMAC iteration semantics, BGND no scalar; Timing implementation and physical validation; S01/B03/B04 OPEN

### CPU16-TIMING-REFERENCE-13
- **Architecture:** CPU16
- **Level:** documentary reference closure with restrictions; no native execution
- **Scope:** 842/842 reference entries dispositioned; 826 prior nominal screens; 14 bit-branch restrictions, RMAC iteration-count conflict, BGND fixed scalar N/A. Both branch orderings checked: 28 comparisons, eight literal failures, zero reversed failures. Six short forms remain ambiguous. No authoritative erratum located.
- **Path:** docs/en/cpu16-timing-reference-13.md
- **Evidence commit:** 87cf16ad94ffa0fcc3ee22b7d26fa27b43c5f7b8
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Timing implementation and independent execution validation; Physical timing and source conflict resolution; Remaining architecture/CCR/system qualification; S01/B03/B04 OPEN

### CPU16-DAA-NOP-CCR-REFERENCE-20261206
- **ROM:** Synthetic candidate only
- **Architecture:** CPU16
- **Level:** Manufacturer reference and historical assertion reconciliation
- **Scope:** DAA V undefined; 40000 historical selected BCD steps cover defined CCR fields, not literal whole CCR. Six model stops separate. NOP 8192 planned ordinary comparisons, no execution. Authoritative matrix unchanged, zero new cases.
- **Path:** profiles/CPU16_DAA_NOP_CCR_REFERENCE_2026-12-06.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/profiles/CPU16_DAA_NOP_CCR_REFERENCE_2026-12-06.md
- **Evidence commit:** 5fba6e42c80004d0c2e35f57c29a4455d76655b6
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** NOP execution; qualification-owner reconciliation; remaining CCR forms; timing and hardware

### CPU16-TIMING-DATA-HANDOFF-01
- **Architecture:** CPU16
- **Level:** documentary dataset publication and identity validation; no native execution
- **Scope:** Independent reference JSON 6f97cc2, 842 unique forms, 842/842 identity checks against pinned ISA; 793 fixed, 33 nonfixed nominal, 16 restricted/N/A. Three STD corrections retained. Exact readback. DAA undefined V documented in parallel register evidence; no new execution.
- **Path:** docs/en/cpu16-timing-data-handoff-01.md
- **Evidence commit:** d7bf31f03213094141649aae5c7287e11f59bf16
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Timing integration and execution validation; Remaining defined CCR and system qualification; Physical timing and source restrictions; S01/B03/B04 OPEN

### CPU16-NOP-CCR-REGRESSION-20261206
- **ROM:** Synthetic candidate only
- **Architecture:** CPU16
- **Level:** Prepared runner, execution pending
- **Scope:** One ordinary NOP form; 8192 planned selected modeled CCR checks across two shared-interpreter modes. Four input Git blob pins. Zero new cases and unchanged authoritative coverage.
- **Path:** profiles/CPU16_NOP_CCR_REGRESSION_2026-12-06.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/profiles/CPU16_NOP_CCR_REGRESSION_2026-12-06.md
- **Evidence commit:** 376c241f42db8feb8585243131d9bce413e8a18b
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** owner local execution; qualification-owner reconciliation; timing and hardware

### CPU16-NOMINAL-REFERENCE-ACCOUNTING-01
- **Architecture:** CPU16
- **Level:** isolated documentary reference aggregation; connector JavaScript evaluation, no native CPU execution
- **Scope:** 856 assertions PASS, including 842 individual reference rows, 4 aggregate checks and 10 invalid input rejections. 793 fixed entries, 49 nonfixed entries. Exact helper source readback. No emulator integration.
- **Path:** docs/en/cpu16-nominal-reference-accounting-01.md
- **Evidence commit:** 12e3f5f4fd48250392685c965a9b79fe51407919
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Timing integration and physical validation; S01/B03/B04 OPEN

### CPU16-NOP-CCR-OWNER-PASS-20261206
- **ROM:** Synthetic candidate only
- **Architecture:** CPU16
- **Level:** Owner Windows execution PASS; independently verified newline hash equivalence
- **Scope:** 8192 ordinary NOP steps, exit 0; four candidate pins match. Published LF and owner CRLF runner blob hashes independently reproduced. One additional selected whole modeled CCR form; zero firmware cases. Supersedes preparation; authoritative matrix unchanged pending integration.
- **Path:** profiles/CPU16_NOP_CCR_REGRESSION_2026-12-06.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/profiles/CPU16_NOP_CCR_REGRESSION_2026-12-06.md
- **Evidence commit:** 3ee381f7536520c3767bd4ae5fb043a1449f3952
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** canonical matrix integration; remaining CCR forms; timing and hardware

### CPU16-NOMINAL-REFERENCE-ACCOUNTING-02
- **Architecture:** CPU16
- **Level:** cross-project documentary review and standalone Node projection replay; no CPU execution
- **Scope:** 17 repositories, 34 recent commit summaries and selected evidence files reviewed. Reuse FCC Node runner methodology and HC11 scoped counting. Owner NOP evidence supports 806 selected CCR forms, published Q03 matrix 805. Node v22.16.0 exact runner/helper blob projection replay 856 PASS; exact reference JSON inaccessible locally due DNS; owner full replay pending.
- **Path:** docs/en/cpu16-nominal-reference-accounting-02.md
- **Evidence commit:** c9434d2ac4e5d926e9d593cbc41052bae7a01913
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Timing integration and physical validation; S01/B03/B04 OPEN

### CPU16-MAC-RMAC-CCR-RECONCILIATION-20261206
- **ROM:** Synthetic candidate only
- **Architecture:** CPU16
- **Level:** Static assertion reconciliation of pinned previously executed Q01 fixture
- **Scope:** 9092 historical MAC/RMAC completed steps, complete modeled CCR assertions. Two proposed forms; RMAC model restrictions remain; zero new executions or firmware cases. Potential 832/842 whole modeled CCR, 833/842 defined-field scope including DAA, pending integration.
- **Path:** profiles/CPU16_MAC_RMAC_CCR_RECONCILIATION_2026-12-06.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/profiles/CPU16_MAC_RMAC_CCR_RECONCILIATION_2026-12-06.md
- **Evidence commit:** 81afaf779dd4408c35fba91d20e21e1b142ee6ab
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** canonical matrix integration; nine remaining forms; timing and hardware

### CPU16-SYSTEM-CCR-RESIDUAL-RECONCILIATION-20261206
- **ROM:** Synthetic candidate only
- **Architecture:** CPU16
- **Level:** Historical assertion reconciliation, no new execution
- **Scope:** Six system forms have selected whole modeled CCR assertions. Three ordinary call forms BSR/LBSR/residual JSR remain open. Potential 838/842 whole modeled CCR, 839/842 selected defined-field scope with DAA separately; pending matrix integration. No new cases.
- **Path:** profiles/CPU16_SYSTEM_CCR_RESIDUAL_RECONCILIATION_2026-12-06.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/profiles/CPU16_SYSTEM_CCR_RESIDUAL_RECONCILIATION_2026-12-06.md
- **Evidence commit:** 6c9b43ccf4dd6521d4f37fe1db54a8448bfcb46a
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** three ordinary call forms; canonical matrix integration; architecture lifecycle and timing and hardware qualification

### CPU16-ORDINARY-CALL-CCR-REGRESSION-20261206
- **ROM:** Synthetic candidate only
- **Architecture:** CPU16
- **Level:** Prepared runner, owner execution pending
- **Scope:** Three residual ordinary forms BSR/LBSR/JSR EXT20; 24576 planned primary and 24576 supporting ordinary return steps, pinned candidate, two shared-interpreter modes. Zero new cases or coverage.
- **Path:** profiles/CPU16_ORDINARY_CALL_CCR_REGRESSION_2026-12-06.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/profiles/CPU16_ORDINARY_CALL_CCR_REGRESSION_2026-12-06.md
- **Evidence commit:** 48e7aca9f935b3153bf3873b65f7cfd6e8301d89
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** owner execution; canonical matrix integration; timing and hardware

### CPU16-ORDINARY-CALL-CCR-OWNER-PASS-20261206
- **ROM:** Synthetic candidate only
- **Architecture:** CPU16
- **Level:** Owner execution PASS; exact published input and runner pins
- **Scope:** Three ordinary call forms, 24576 primary and 24576 supporting RTS steps. Three additional selected whole modeled CCR forms; zero firmware cases. Combined potential 841/842 whole modeled CCR and one DAA defined-field-only form. Historical Q03 matrix unchanged.
- **Path:** profiles/CPU16_ORDINARY_CALL_CCR_REGRESSION_2026-12-06.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/profiles/CPU16_ORDINARY_CALL_CCR_REGRESSION_2026-12-06.md
- **Evidence commit:** 664f5af346f1464f62f301c9ecafdda03e03293d
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** canonical matrix integration; timing and hardware; architecture-wide conformance

### CPU16-CCR-CONSOLIDATION-20261206
- **ROM:** Synthetic candidate only
- **Architecture:** CPU16
- **Level:** Consolidated selected modeled evidence, no additional execution
- **Scope:** 842 unique matrix rows with original Q03 columns preserved; 805 prior whole CCR, 32 historical reconciled whole CCR, 4 owner-tested whole CCR, 1 DAA defined-field-only. 841/842 selected whole modeled CCR; 842/842 combined scoped evidence. No new executions or firmware cases.
- **Path:** profiles/CPU16_CCR_CONSOLIDATION_2026-12-06.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/profiles/CPU16_CCR_CONSOLIDATION_2026-12-06.md
- **Evidence commit:** 5f0b2e89723a7490e480c9adb0016a88fe5c87ff
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** architecture-wide conformance; timing; hardware

### CPU16-SEMANTIC-TIMING-REFERENCE-RECONCILIATION-20261206
- **ROM:** Synthetic candidate only
- **Architecture:** CPU16
- **Level:** Three-way documentary data reconciliation; no execution
- **Scope:** 842/842 identities match across semantic matrix, timing reference and ISA. Three known STD corrections retained, 793 fixed, 33 nonfixed nominal, 16 restricted/N/A; 49 nonfixed null scalar. Exact joined row readback. No new CPU timing or firmware cases.
- **Path:** profiles/CPU16_SEMANTIC_TIMING_REFERENCE_RECONCILIATION_2026-12-06.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/profiles/CPU16_SEMANTIC_TIMING_REFERENCE_RECONCILIATION_2026-12-06.md
- **Evidence commit:** acf1fcce2f44a42d3c5024126af6593f82286a01
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** timing integration; independent measurement; physical qualification

### CPU16-TIMING-ACCOUNTING-OWNER-RECONCILIATION-20261206
- **ROM:** Synthetic candidate only
- **Architecture:** CPU16
- **Level:** Owner exact catalogue reference accounting replay PASS; no runtime measurement
- **Scope:** 856 assertions PASS, 842 reference rows, 793 fixed, 49 nonfixed, fixed subtotal 4578 CLT, total null. Existing replay gap closed; zero new unique coverage or CPU timing cases.
- **Path:** profiles/CPU16_TIMING_ACCOUNTING_OWNER_RECONCILIATION_2026-12-06.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/profiles/CPU16_TIMING_ACCOUNTING_OWNER_RECONCILIATION_2026-12-06.md
- **Evidence commit:** d96e6dbbdaa4e8b9149e144f66c6ddf4ca8deb99
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** timing integration; independent measurement; physical qualification

### CPU16-NOMINAL-REFERENCE-ACCOUNTING-03
- **Architecture:** CPU16
- **Level:** owner-host exact JSON aggregate replay, documentary reference data only
- **Scope:** Python 3.14.3 exact original catalogue aggregate agrees with Node; no new CPU coverage.
- **Path:** docs/en/cpu16-nominal-reference-accounting-03.md
- **Evidence commit:** 755fe95d4247b7abdbd2407df912ce0575adabde
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** General numeric representation parity; Integration and physical validation; S01/B03/B04 OPEN

### CPU16-NOMINAL-REFERENCE-ACCOUNTING-04
- **Architecture:** CPU16
- **Level:** bounded synthetic JSON scalar comparison, connector JS and Python
- **Scope:** Canonical integer producer contract proposed. 21 parsed scalar cases agreed; no CPU execution.
- **Path:** docs/en/cpu16-nominal-reference-accounting-04.md
- **Evidence commit:** b548bd9e58b85416f0729931d44854139fd81d0a
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Generic parser enforcement; Integration and physical validation; S01/B03/B04 OPEN

### CPU16-TIMING-IMPLEMENTATION-READINESS-20261206
- **ROM:** Synthetic candidate only
- **Architecture:** CPU16
- **Level:** Static readiness audit; no runtime timing
- **Scope:** Stock main and qualified candidate are different blobs; both inspected sources count instructions and exclude timing. Reference helper is documentary only. Actual timing integration and independent measurement remain open; zero new execution or firmware cases.
- **Path:** profiles/CPU16_TIMING_IMPLEMENTATION_READINESS_2026-12-06.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/profiles/CPU16_TIMING_IMPLEMENTATION_READINESS_2026-12-06.md
- **Evidence commit:** 0096ad10724a2e7c78aa07924365261d97438d84
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** version-pinned timing implementation; independent timing observations; physical qualification

### CPU16-NOMINAL-REFERENCE-ACCOUNTING-05
- **Architecture:** CPU16
- **Level:** synthetic JSON record and scalar-token checks in connector JavaScript
- **Scope:** Two data-format validation layers, overlapping inputs, no CPU execution or new unique CPU coverage.
- **Path:** docs/en/cpu16-nominal-reference-accounting-05.md
- **Evidence commit:** 14b0b121785d37e7bdc6d5af18e95a37ce38a22a
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Integration and physical validation; S01/B03/B04 OPEN

### CPU16-NOMINAL-REFERENCE-ACCOUNTING-06
- **Architecture:** CPU16
- **Level:** generic synthetic JSON document model in Python; standard JS parser observations
- **Scope:** 37 synthetic document checks and five duplicate-key replacement observations; no target parser or CPU execution.
- **Path:** docs/en/cpu16-nominal-reference-accounting-06.md
- **Evidence commit:** 9a2962b65908b2cc838b1f278cc6d620bfc9dd7d
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Integration and physical validation; S01/B03/B04 OPEN

### CPU16-ORDINARY-NOMINAL-TRACE-20261206
- **ROM:** Synthetic candidate only
- **Architecture:** CPU16
- **Level:** Prepared ordinary nominal trace runner; owner execution pending
- **Scope:** Nine ordinary forms in two bounded synthetic arithmetic sequences; 24 planned steps, four runs, 14 nominal CLT per run. Observed CLT null. Zero new execution or firmware cases.
- **Path:** profiles/CPU16_ORDINARY_NOMINAL_TRACE_2026-12-06.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/profiles/CPU16_ORDINARY_NOMINAL_TRACE_2026-12-06.md
- **Evidence commit:** 20b93da7a5941d429a305a17225d98478d268e27
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** actual timing model; independent measurement

### CPU16-NOMINAL-REFERENCE-ACCOUNTING-07
- **Architecture:** CPU16
- **Level:** offline original JSON catalogue integrity audit in connector JavaScript
- **Scope:** Exact catalogue key uniqueness, canonical numeric tokens, metadata and record shape; no CPU execution.
- **Path:** docs/en/cpu16-nominal-reference-accounting-07.md
- **Evidence commit:** 3a5c326608a1b9bf428b5c7a94b95379f18fd2d8
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Integration and physical validation; S01/B03/B04 OPEN

### CPU16-ORDINARY-NOMINAL-TRACE-OWNER-PASS-20261206
- **ROM:** Synthetic candidate only
- **Architecture:** CPU16
- **Level:** Owner nominal trace replay PASS; no measured cycles
- **Scope:** Six exact Git blobs verified, nine ordinary forms, 24 completed synthetic steps, four runs of 14 nominal CLT each, 56 aggregate nominal CLT, observedClt null. Archive newline mismatch resolved via binary-safe cat-file extraction. No new unique semantic forms or firmware cases.
- **Path:** profiles/CPU16_ORDINARY_NOMINAL_TRACE_2026-12-06.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/profiles/CPU16_ORDINARY_NOMINAL_TRACE_2026-12-06.md
- **Evidence commit:** 2626b3b67e6c100047f5c80ac9c7647de452eb74
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** actual timing model; independent measurement; physical qualification

### CPU16-NOMINAL-REFERENCE-ACCOUNTING-08
- **Architecture:** CPU16
- **Level:** offline documentary JSON validation module and connector JS execution
- **Scope:** 60 synthetic document checks, original catalogue acceptance; no CPU execution.
- **Path:** docs/en/cpu16-nominal-reference-accounting-08.md
- **Evidence commit:** 259caf84b0a39d71c4d7d112f337f3aa0d46137f
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Integration and physical validation; S01/B03/B04 OPEN

### CPU16-NOMINAL-REFERENCE-ACCOUNTING-09
- **Architecture:** CPU16
- **Level:** offline documentary JSON validation; owner-host standalone Node/Python parity
- **Scope:** 35 local Python synthetic checks PASS; owner shared parity run 68/68 PASS, exit 0, 13 accepted and 55 rejected. Closed within exercised scope. Connectivity retry reported; cause unverified.
- **Path:** docs/en/cpu16-nominal-reference-accounting-09.md
- **Evidence commit:** 5f3e08ced7762440e62cf827c8c6e5c45f1ffca3
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Integration and physical validation; S01/B03/B04 OPEN

### CPU16-NOMINAL-EVIDENCE-RECONCILIATION-20261206
- **Architecture:** CPU16
- **Level:** documentary reconciliation of previously reported owner evidence; no new execution
- **Scope:** Ordinary immediate owner PASS reported in Markdown register; retain existing evidence once. At that report's scope, 41 cumulative fixed nominal forms out of 793, 88 synthetic steps, 248 nominal CLT, observedClt null. ACCOUNTING-09 supersedes pending standalone validator parity items from earlier records within tested scope; no repeat required.
- **Path:** RESEARCH_REGISTER.md
- **Evidence commit:** bbe04eb62e0f0ed9e7c235a453bb49b9f7354e9b
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Independent runtime timing observations; Broader integration and physical qualification; S01/B03/B04 OPEN

### CPU16-TIMING-REUSE-PLAN-20261206
- **Architecture:** CPU16
- **Level:** documentary reuse roadmap; existing evidence only
- **Scope:** Index existing consolidated plan and avoid repeated reference accounting or owner replay. Preserve separate nominal, independently observed and physical timing evidence. Historical fixed-form inventory now closed (793/793); nominal integration remains 41/793. Existing B04/S02 synthetic capture reporting conventions may be reused, without transferring ADC evidence or physical qualification.
- **Path:** profiles/CPU16_TIMING_REUSE_PLAN_2026-12-06.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/profiles/CPU16_TIMING_REUSE_PLAN_2026-12-06.md
- **Evidence commit:** 2d82a29593fd61550a044f3697eacc51fd81107c
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Remaining nominal integration and scope review; Independent timing qualification; Physical qualification; S01/B03/B04 OPEN

### CPU16-NOMINAL-EVIDENCE-CONSOLIDATION-20261206
- **Architecture:** CPU16
- **Level:** documentary reconciliation of existing aggregate evidence
- **Scope:** 15/15 aggregate and provenance predicates PASS; six unique evidence IDs, 793 fixed / 41 previously associated / 752 remaining. Existing FCC replay reused for reporting methodology only. No new execution or CPU coverage.
- **Path:** profiles/CPU16_NOMINAL_EVIDENCE_CONSOLIDATION_2026-12-06.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/profiles/CPU16_NOMINAL_EVIDENCE_CONSOLIDATION_2026-12-06.md
- **Evidence commit:** 781c4ba707b42f29d329d433885ddabb939993e7
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Evidence eligibility and remaining scope review; Independent timing and physical qualification; S01/B03/B04 OPEN

### CPU16-NOMINAL-EVIDENCE-ELIGIBILITY-20261206
- **Architecture:** CPU16
- **Level:** documentary evidence provenance inventory
- **Scope:** 842 unique matrix identities; 793 fixed forms classified by existing evidence label, including 761 Q03, nine ordinary-tagged, 22 specialized-tagged, one defined-only. This is not complete ordinary eligibility classification or new execution. Q03 source provenance checked: all 842 original row prefixes preserved; all 805 Q03 rows have source links, limits and observations. Historical selected-input evidence retained without replay.
- **Path:** profiles/CPU16_NOMINAL_EVIDENCE_ELIGIBILITY_2026-12-06.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/profiles/CPU16_NOMINAL_EVIDENCE_ELIGIBILITY_2026-12-06.md
- **Evidence commit:** 472fc20f3f4d8e466ee490e6d09942918e871e7a
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Ordinary eligibility and wider nominal integration; Independent timing and physical qualification; S01/B03/B04 OPEN

### CPU16-HISTORICAL-Q02-Q03-NOMINAL-LEDGER-20261206
- **Architecture:** CPU16
- **Level:** Documentary historical evidence accounting
- **Scope:** Registration of the existing historical nominal reference ledger already linked in RESEARCH_REGISTER.md. Historical records and weighted reference totals are not new coverage or measured timing; no new execution or qualification is claimed.
- **Path:** profiles/CPU16_HISTORICAL_Q02_Q03_NOMINAL_LEDGER_2026-12-06.json
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/profiles/CPU16_HISTORICAL_Q02_Q03_NOMINAL_LEDGER_2026-12-06.json
- **Evidence commit:** 16e8413c9b8e07eb2062c56e36758d48e4d0e352
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Independent timing measurement and remaining nominal integration

### MAIN-74-COAST-REFERENCE-ENVELOPE-20261206
- **Architecture:** CPU16
- **Level:** Conditional documentary reference envelope
- **Scope:** Registration of the existing MAIN-74 conservative coast-reference report; not a reachable-state, runtime or physical qualification. No new tests, readback or changes. MAIN-74 PARTIAL; B03/B04/S01 OPEN.
- **Path:** docs/en/main73-adaptation-admission-cadence.md
- **Evidence commit:** 58ec26d5ce2d7e19093d18c67d94ed0a86fff08c
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Exact composed reachable range; Lifecycle and physical correlation

### CPU16-NOMINAL-HISTORICAL-REUSE-20261206
- **Architecture:** CPU16
- **Level:** registration of existing documentary evidence
- **Scope:** Index existing historical reuse report. 1677 reported documentary checks; 742 fixed IDs in historical union, including 41 previously nominally associated. No new qualification.
- **Path:** profiles/CPU16_NOMINAL_HISTORICAL_REUSE_2026-12-06.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/profiles/CPU16_NOMINAL_HISTORICAL_REUSE_2026-12-06.md
- **Evidence commit:** eee73782949489dd06a61b6ea85ae04ff0d650ca
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Independent timing and remaining integration; Physical qualification

### CPU16-FIXED-REFERENCE-HISTORICAL-CLOSURE-20261206
- **Architecture:** CPU16
- **Level:** registration of existing documentary evidence
- **Scope:** Index existing fixed-reference historical closure report. 184 reported documentary checks; all 793 fixed reference IDs linked to historical evidence. Inventory closure only, nominal integration remains 41.
- **Path:** profiles/CPU16_FIXED_REFERENCE_HISTORICAL_CLOSURE_2026-12-06.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/profiles/CPU16_FIXED_REFERENCE_HISTORICAL_CLOSURE_2026-12-06.md
- **Evidence commit:** 8496e176d540b1a278a58bcaa00f2933f0ea5fc0
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Independent timing and remaining integration; Physical qualification

### CPU16-HISTORICAL-NOMINAL-LEDGER-20261206
- **Architecture:** CPU16
- **Level:** registration of existing documentary evidence
- **Scope:** Index existing Q01 documentary weighted ledger; 1948 reported checks. Weighted historical counts are not duration, measured timing, or additional coverage.
- **Path:** profiles/CPU16_HISTORICAL_NOMINAL_LEDGER_2026-12-06.json
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/profiles/CPU16_HISTORICAL_NOMINAL_LEDGER_2026-12-06.json
- **Evidence commit:** 732f66b7cea0e211ed35e80cd80eae1f0c11c812
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Independent timing and remaining integration; Physical qualification

### MAIN-74-DECEL-REFERENCE-TERMINOLOGY-20261206
- **Architecture:** CPU16
- **Level:** Selected ordinary static source reconciliation
- **Scope:** 05269854 and 04887050: deceleration-reference lower-bound description and idle-mode terminology discrepancy documented; existing MAIN-73 evidence reused. No new runtime or mathematical cases. MAIN-74 PARTIAL; B03/B04/S01 OPEN.
- **Path:** docs/en/main73-adaptation-admission-cadence.md
- **Evidence commit:** aebc0195423e9362ab414860f48d3520aa78bbb1
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Full mode and counter lifecycle; Integrated execution; FCC correspondence; Physical qualification

### MAIN-74-GENERATOR-SOURCE-TERMINOLOGY-20261206
- **Architecture:** CPU16
- **Level:** Static cross-variant and documentary annotation correction
- **Scope:** Seven additional Stock source variants and separate ReCore reference reviewed; root descriptions corrected in Stock and ReCore, scalar name/unit/size/category retained. Three individual variants unavailable; generated descendants not regenerated. No new runtime or mathematical cases. MAIN-74 PARTIAL; B03/B04/S01 OPEN.
- **Path:** docs/en/main73-adaptation-admission-cadence.md
- **Evidence commit:** d6b4d4b9b571d6abfe30a3d1bf7ed962eab2f8da
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Derived catalogue regeneration; Three individual variants; Integrated lifecycle; FCC correspondence

### MAIN-74-CONDITIONAL-COAST-ENVELOPE-20261206
- **Architecture:** CPU16
- **Level:** Conditional mathematical envelope at documented coolant knots
- **Scope:** Refines existing MAIN-74 conservative envelope; alternative learned curves and optional steering term distinguished. At coolant code 205 and maximum nominal BARO factor independent pre-storage estimates 98 and 195 without or with both optional terms. Not joint reachability or physical position; no new execution, ROM extraction or coverage assertions. MAIN-74 PARTIAL; B03/B04/S01 OPEN.
- **Path:** docs/en/main73-adaptation-admission-cadence.md
- **Evidence commit:** 010097a6586b8f4f07b5be2b94113c838c4f26a1
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Joint component correlations; Full reachable range; Integrated lifecycle; FCC correspondence; Physical qualification

### CPU16-ORDINARY-NOMINAL-IMMEDIATE-GAP-20261206
- **ROM:** Synthetic candidate only
- **Architecture:** CPU16
- **Level:** Historical static selection; no execution
- **Scope:** 40 fixed A/B/D/E immediate forms; 8 previously nominally integrated and 32 selected remaining (96 reference CLT for one instance per remaining form). No new execution or semantic coverage. Selection fulfilled by subsequent owner PASS; no separate coverage increment.
- **Path:** RESEARCH_REGISTER.md
- **Evidence commit:** ec3b36ca84c869c98c0b7d7d66252cef384e1961
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Wider nominal integration; Independent timing and physical qualification

### CPU16-ORDINARY-NOMINAL-IMMEDIATE-PREPARED-20261206
- **ROM:** Synthetic candidate only
- **Architecture:** CPU16
- **Level:** Historical static fixture validation; owner execution subsequently verified
- **Scope:** 231/231 reported static checks. Planned 32 forms / 64 synthetic steps / 644 assertions / 192 nominal CLT; historical preparation only. Runner blob 22d2600ba33d55c63e8a488ee08f7744e2dbb845. Do not count planned executions.
- **Path:** tools/cpu16_ordinary_nominal_immediate_regression.py
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/tools/cpu16_ordinary_nominal_immediate_regression.py
- **Evidence commit:** 6ce779ab3bdf99be5f1205e3f6f1f96f3d5a20bd
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Independent timing and wider integration

### CPU16-ORDINARY-NOMINAL-IMMEDIATE-OWNER-PASS-20261206
- **ROM:** Synthetic candidate only
- **Architecture:** CPU16
- **Level:** Owner Windows synthetic execution and nominal lookup; no measured timing
- **Scope:** Owner reported six exact Git blobs, 644/644 PASS, exit 0, 32 additional nominal forms, 64 synthetic steps, 192 nominal CLT; cumulative 41/793 forms, 88 steps, 248 nominal CLT. Observed CLT null; zero new unique semantic or firmware coverage. Supersedes prepared scope.
- **Path:** RESEARCH_REGISTER.md
- **Evidence commit:** bbe04eb62e0f0ed9e7c235a453bb49b9f7354e9b
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Wider nominal integration; Independent timing and physical qualification

### CPU16-GENERIC-TICK-CONTRACT-20261206
- **ROM:** Synthetic candidate only
- **Architecture:** CPU16
- **Level:** Isolated synthetic integer tick arithmetic; exact-source standalone reproduction
- **Scope:** Connector result 418006/418006 PASS. During cross-chat reconciliation on 2026-12-06, independently reconstructed file verified Git blob d1e4e89ceb47c1fae1d847e5b38b5e9a7f8dd45a and executed Node v22.16.0, exit 0; identical 418006 assertions, 15624 histories, 74220 transitions, 89844 partitions, 32 rejection controls. Reproduction only; not additional unique cases. No CPU instruction timing, peripheral coupling, physical clocks or new CPU execution; observedClt null; nominal integration unchanged 41/793.
- **Path:** tools/verify_generic_tick_accumulator.mjs
- **Evidence commit:** c15e6fa8a8fde385fc0fa2be3298842117e67e16
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Instruction-duration model; Independent CPU timing; Peripheral and physical qualification

### MAIN-74-RPM-FIELDDUTY-CONDITIONAL-20261206
- **Architecture:** CPU16
- **Level:** Conditional documentary RPM knot comparison
- **Scope:** 05269854: five shared nominal RPM column knots; target term 21/28/40/54/54, FieldDuty maxima 9/15/21/25/25, conditional combined bounds 30/43/61/79/79. Reuses CAL24 and MAIN-73/74 evidence. Actual and target RPM are separate inputs. No new native execution, ROM readback or unique test coverage. MAIN-74 PARTIAL; B03/B04/S01 OPEN.
- **Path:** docs/en/main73-adaptation-admission-cadence.md
- **Evidence commit:** a54875e835b295cf0b7e3e9ac14ef203853f95d1
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Joint reachability; Composed interpolation and lifecycle; FCC correspondence; Physical qualification

### CPU16-NOMINAL-DURATION-PROJECTION-20261206
- **ROM:** No ROM
- **Architecture:** CPU16 (generic synthetic contract)
- **Level:** Synthetic arithmetic and standalone native reproduction
- **Scope:** 87677/87677 synthetic checks PASS; 4095 histories, 19116 prefixes, 10107 unknown coordinates, 13 rejection controls. Exact published source blob verified in native Node v22.16.0, exit 0; connector/native identical, counted once. Known subtotal retained, unknown absolute coordinate remains null, observed coordinate null. No CPU execution or independent timing; nominal integration remains 41/793. No emulator/firmware/calibration/CI/hardware changes.
- **Path:** profiles/CPU16_NOMINAL_DURATION_PROJECTION_2026-12-06.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/profiles/CPU16_NOMINAL_DURATION_PROJECTION_2026-12-06.md
- **Evidence commit:** a2a4ef29ae30dcc34c77d6762121c362de4d35b4
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Nominal fixture integration; Independent timing; Peripheral and physical qualification

### MAIN-74-RPM-FIELDDUTY-INDEPENDENT-KNOTS-20261206
- **Architecture:** CPU16
- **Level:** Conditional documentary nominal knot estimates
- **Scope:** 05269854: 20 additional off-diagonal arithmetic estimates for independent nominal target and actual RPM; five prior diagonal estimates reused. Nine above, nine below, two equal; delta -16..+16. Not integrated interpolation, joint reachability or physical position. No new native execution, ROM readback or unique test coverage. MAIN-74 PARTIAL; B03/B04/S01 OPEN.
- **Path:** docs/en/main73-adaptation-admission-cadence.md
- **Evidence commit:** 9f22c196f10d529d9196f2d23f2d3637626ef918
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Joint reachability and input correlations; Integrated interpolation and lifecycle; FCC correspondence; Physical qualification

### CPU16-NOMINAL-FIXTURE-BOUNDARY-20261206
- **ROM:** Synthetic candidate only
- **Architecture:** CPU16 documentary nominal evidence
- **Level:** Documentary reconstruction of existing fixture definitions and owner reports
- **Scope:** 360/360 documentary projection checks PASS in connector JS; 68 independent histories (4 continuous fixtures, 64 isolated), 88 reconstructed nominal coordinates, 248 aggregate reference CLT (56+192). Separate origins; no shared absolute coordinate or observed CLT. Existing owner evidence reused, no new CPU execution or semantic coverage. Nominal integration remains 41/793. No emulator/firmware/calibration/CI/hardware changes.
- **Path:** profiles/CPU16_NOMINAL_FIXTURE_BOUNDARY_RECONCILIATION_2026-12-06.md
- **Moved to:** DDex89/neon-sbec3-firmware:emulator/profiles/CPU16_NOMINAL_FIXTURE_BOUNDARY_RECONCILIATION_2026-12-06.md
- **Evidence commit:** 1955c0db2c12e280aec43b3b765ee7796a9ec9a3
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** S02 reporting compatibility; Independent timing; Peripheral and physical qualification

### MAIN-74-NOMINAL-INTERPOLATION-COMPOSITION-20261206
- **Architecture:** CPU16
- **Level:** Conditional independent mathematical composition
- **Scope:** 05269854: 300 nominal target/actual RPM coordinate pairs, 25 reused, 275 additional; 300 row-bound checks, zero violations; target plus field term 21..79. Discrete stored rows only. CAL65 reference reused, CAL63 stock provenance limitation retained. No new native execution or unique ECU coverage. MAIN-74 PARTIAL; B03/B04/S01 OPEN.
- **Path:** docs/en/main73-adaptation-admission-cadence.md
- **Evidence commit:** 76157d1228d4909d160172cd7bb8d7562398988f
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Load-row interpolation; OEM composed interpolation; Joint reachability and lifecycle; FCC correspondence; Physical qualification

### MAIN-74-NOMINAL-FIELDDUTY-ROW-INTERPOLATION-20261206
- **Architecture:** CPU16
- **Level:** Conditional independent mathematical row interpolation
- **Scope:** 05269854: 3765 additional nominal RPM/load coordinates excluding five prior load rows, zero bounds violations; 159 reverse-order and 344 single-rounding differences, max one code. Illustrative load axis, not verified OEM addressing or rounding; CAL63 limitation retained. No native execution or unique ECU coverage. MAIN-74 PARTIAL; B03/B04/S01 OPEN.
- **Path:** docs/en/main73-adaptation-admission-cadence.md
- **Evidence commit:** 68e54951a957ab40aad906b4a56de3247b5b17c3
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** OEM load-row addressing and rounding; Composed reachable range and lifecycle; FCC correspondence; Physical qualification

### MAIN-74-DERIVED-DESCRIPTION-ALIGNMENT-20261206
- **Architecture:** CPU16
- **Level:** Static branch check and byte-identical ROM round trip
- **Scope:** The reviewed rolling update selects the greater of IacDecelTargetMax and IdleTarget as its reference-RPM floor. Confirmed against byte-identical ASM on eleven archived ROMs. Generator input, port tables, source comments, catalogues and XDF descriptions aligned in Stock and ReCore. Wiki source, static mirror and search aligned. MAIN-74 PARTIAL; B03/B04/S01 OPEN.
- **Path:** docs/en/main73-adaptation-admission-cadence.md
- **Evidence commit:** a689b1b3fa3c1d011e54e19218c926b77a9f40a2
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Ordinary re-entry and coupled MAP/RPM lifecycle; Physical timing and correlation

### MAIN-74-ROLLING-MAP-CATALOGUE-CROSSWALK-20261206
- **Architecture:** CPU16
- **Level:** Documentary catalogue crosswalk
- **Scope:** Seven catalogue records, four distinct MAP parameter tuples; full-width RPM calibration values; unnamed hysteresis unknown. FCC role candidates only. No new runtime or numerical coverage. MAIN-73/74 PARTIAL; B03/B04/S01 OPEN.
- **Path:** docs/en/main73-adaptation-admission-cadence.md
- **Evidence commit:** 10947ec4b3bd2e109bdbf9bf7928aeeb7d52389e
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Global re-entry lifecycle; FCC equivalence; Physical qualification

### MAIN-74-COAST-MAP-ADMISSION-CROSSWALK-20261206
- **Architecture:** CPU16
- **Level:** Documentary coast MAP crosswalk
- **Scope:** Seven prior catalogue variants extended with coast MAP limits, coolant and timing metadata and curve geometry. Distinct timing roles; no new runtime or numerical coverage. MAIN-73/74 PARTIAL; B03/B04/S01 OPEN.
- **Path:** docs/en/main73-adaptation-admission-cadence.md
- **Evidence commit:** 34cbcaa807fa437bfcb751f63165f8c3b736586e
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Integrated MAP arbitration; Physical timing; Physical qualification

### MAIN-74-ROLLING-REENTRY-ORDINARY-20261206
- **Architecture:** CPU16
- **Level:** Selected static ordinary paths and abstract cadence
- **Scope:** Two pinned ordinary paths corroborate re-latch on admitted re-entry and retained local hold phase. Historical 120 abstract cadence comparisons, zero discrepancies; not rerun or native coverage. MAIN-73/74 PARTIAL; B03/B04/S01 OPEN.
- **Path:** docs/en/main73-adaptation-admission-cadence.md
- **Evidence commit:** 65ce3c1545c79fe588bcd43732816e8923ea0f36
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Global initialization; Full MAP arbitration; Physical qualification

### MAIN-74-ROLLING-MAP-LOCAL-ARBITRATION-20261206
- **Architecture:** CPU16
- **Level:** Selected static ordinary functional paths
- **Scope:** MAP target publication precedes correction admission; active rolling excludes selected correction, not all MAP processing. Separate cadence and hold phase. No new runtime or numerical coverage. MAIN-73/74 PARTIAL; B03/B04/S01 OPEN.
- **Path:** docs/en/main73-adaptation-admission-cadence.md
- **Evidence commit:** 16bff3ebc70ecb173c1f0bb2c1be91328af03eef
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Global initialization; Remaining arbitration; Lookup2D provenance; Physical qualification

### CPU16-GENERIC-REGISTER-RETIREMENT-CONTRACT-20261206
- **ROM:** No ROM
- **Architecture:** Generic synthetic register-only test double
- **Level:** Executed generic connector/Node contract and native CPU16 nominal adapter PASS
- **Scope:** 120 sequences, 22872 schedule/initial-value combinations, 365952 assertions PASS. Analytical prefix oracle verifies register publication and exactly-once ordered completion events; abstract durations only. No new CPU16 forms or execution; prior nominal integration 41/793 unchanged. Native Node v22.16.0 exit 0; identical result, not additive. Four candidate source identities confirmed remotely; local candidate absent. Follow-up 2026-12-07: independently repeated the generic contract on Node v24.22.1 and executed the exact CPU16 candidate with the Bench adapter. See the follow-up result fields.
- **Path:** profiles/CPU16_GENERIC_REGISTER_RETIREMENT_CONTRACT_2026-12-06.md
- **Evidence commit:** 11e4cbe41770715e72aa388e74c29a9d3cc5d911
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Broader nominal integration; Independent instruction timing; Peripheral and physical qualification

### MAIN-74-ROLLING-RESET-RECONCILIATION-20261206
- **Architecture:** CPU16
- **Level:** Selected static ordinary reset reconciliation
- **Scope:** 04887050/05269854 ordinary warm and cold reset clear four selected rolling/MAP working quantities. Local exit differs. Historical reset and scalar initialization reused; no new native or numerical coverage. MAIN-73/74 PARTIAL; B03/B04/S01 OPEN.
- **Path:** docs/en/main73-adaptation-admission-cadence.md
- **Evidence commit:** 5dbb5957dcdccf27f5d7e4327eafd0caf6afb31e
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** First admitted rolling call; Complete flag initialization; Other families and integrated lifecycle; Physical qualification

### MAIN-74-CRANK-TO-RUN-HANDOVER-20261206
- **Architecture:** CPU16
- **Level:** Selected static ordinary startup handover
- **Scope:** 04887050/05269854 startup hold initialization, target publication before release and admission sampling order. Conditional 04887050 release ordinal 66 for documented threshold 64; not elapsed time or new execution. MAIN-73/74 PARTIAL; B03/B04/S01 OPEN.
- **Path:** docs/en/main73-adaptation-admission-cadence.md
- **Evidence commit:** d65db8ad4c379aa5657f4a7de5a332aa70b6ed13
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** 05269854 calibration readback; First admitted ordinary control trajectory; Downstream arbitration and physical qualification

### MAIN-74-IAC-DIGITAL-POSITION-20261206
- **Architecture:** CPU16
- **Level:** Selected static ordinary drive and abstract position progression
- **Scope:** 04887050/05269854 ordinary digital position update and direction-only call distinguished. 91204 conditional abstract comparisons, zero discrepancies, not native execution. Fixed-target digital assignment distinct from measured displacement. Prior PIT and B04 evidence reused. MAIN-73/74 PARTIAL; B03/B04/S01 OPEN.
- **Path:** docs/en/main73-adaptation-admission-cadence.md
- **Evidence commit:** 2f3e5d9c2773e2e87f4aa082d05a3f75ece6bcfa
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Complete output arbitration; First-use trajectory; Physical response

### MAIN-74-FCC-AIS-DRIVE-CROSSWALK-20261206
- **Architecture:** CPU16 / HC11
- **Level:** Selected static ordinary cross-family driver comparison
- **Scope:** Four FCC ordinary driver bodies agree; direction-change behavior and delay, startup/link admission and output interface differ from SBEC3. Prior B04 and MAIN-74 evidence reused without duplicate counts. MAIN-73/74 PARTIAL; B03/B04/F02/S01 OPEN.
- **Path:** docs/en/main73-adaptation-admission-cadence.md
- **Evidence commit:** 771bbf39c627c7ad0c068e505fccf8e8c448a1c2
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Full cross-family timing and lifecycle; Native qualification; Physical response

### MAIN-74-IAC-NOMINAL-SCHEDULE-COMPOSITION-20261206
- **Architecture:** CPU16 / HC11
- **Level:** Conditional nominal schedule arithmetic
- **Scope:** B04 timing and small-error evidence reused without recount. Eight ideal relative phases, 40 abstract schedule count checks PASS, seven driver opportunities in four foreground intervals; not actual movement, native timing or integration. MAIN-73/74 PARTIAL; B03/B04/F02/S01 OPEN.
- **Path:** docs/en/main73-adaptation-admission-cadence.md
- **Evidence commit:** 2bdadd7d0c5076e9ae2d788d1a6a3d86b87d1b3b
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Actual admission and native integration; Target publication and driver observation in ordinary trajectory; Physical timing

### MAIN-74-IAC-NOMINAL-NATIVE-20261207
- **Architecture:** CPU16
- **Level:** User local nominal native trace, independently parsed
- **Scope:** Exact-image 05269854 24 cycles at 800 rpm, exit 0, 3153 rows, 198/198 observed digital unit steps and corresponding phase increments, final 150/150. One trajectory, no aggregate count increment; fixed sensor inputs, no dedicated IacSetTarget entry. Archive hash in owner report. MAIN-73/74 PARTIAL; B03/B04/F02/S01 OPEN.
- **Path:** docs/en/main73-adaptation-admission-cadence.md
- **Evidence commit:** a5be9643e32ec3e4576a9dd696b70aa7f29bca80
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Integrated RPM/MAP correction admission; Output command qualification; Physical response

### MAIN-74-IAC-DYNAMIC-TRACE-RECONCILIATION-20261207
- **Architecture:** CPU16
- **Level:** Owner dynamic trace and independent archive comparison
- **Scope:** Exact image, 10-second run exit 0, 2748 rows, five input schedule records; all 603 ordered digital state tuples equal nominal trace, 76 clocks differ. No new active-regulation coverage or aggregate increment. Actual sampled input transfer and target producer unobserved. MAIN-73/74 PARTIAL; B03/B04/F02/S01 OPEN.
- **Path:** docs/en/main73-adaptation-admission-cadence.md
- **Evidence commit:** ced97cf11ea3c440b1a3bb8adcd961b542407751
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Ordinary sensor transfer observation; Target producer attribution; Integrated RPM/MAP correction and output command; Physical response

### MAIN-74-ADC-INPUT-TRANSFER-20261207
- **Architecture:** CPU16
- **Level:** Owner nominal virtual ADC trace, independently parsed
- **Scope:** Two modeled seconds, three stages, exact ROM digest asserted, exit 0. MAP 274/274, TPS 168/168, 442/442 virtual ADC returned values agree with requested input. No aggregate CPU16 count increment; downstream consumption and filtered values not observed. MAIN-73/74 PARTIAL; B03/B04/F02/S01 OPEN.
- **Path:** docs/en/main73-adaptation-admission-cadence.md
- **Evidence commit:** 27e1b5ea6f656c441ff66e3154736cd76b019401
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Downstream ordinary sensor processing; Target producer attribution; Integrated correction and output observation; Physical response

### MAIN-74-PROCESSED-SENSOR-OBSERVATION-20261207
- **Architecture:** CPU16
- **Level:** Owner nominal sensor trace, independently parsed
- **Scope:** 168 manager observations, exit 0; MAP requested 77/55/95 -> processed 95/74/112; observed delays 27.660/33.510 ms. ThrottleState 0x90 in all observations; no sampled flag change, exact 05269854 flag semantics and closed-throttle transition unconfirmed (TCC-30; documentary correction 95966df). ADC CSV identical to prior evidence, no aggregate increment. MAIN-73/74 PARTIAL; B03/B04/F02/S01 OPEN.
- **Path:** docs/en/main73-adaptation-admission-cadence.md
- **Evidence commit:** de520ce4c22cddbdb25a9c3c634d5309a0803da4
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Numeric processed TPS and ordinary idle admission; Full MAP conversion qualification; Target producer attribution and integrated correction; Physical response

### MAIN-74-TPS-RECOVERY-20261207
- **Architecture:** CPU16
- **Level:** Independent archive integrity and archival comparison
- **Scope:** Recovery bundle and six nested ZIP CRC PASS; four registered archive digests match. 442 ADC records reused, 168 manager observations corroborated. Partial DYNAMIC_OPT: 1957 rows, 6.304245591 modeled seconds, completed=false; 603/603 ordered digital state tuples match completed DYNAMIC. No new execution or unique runtime count.
- **Path:** docs/en/main73-adaptation-admission-cadence.md
- **Evidence commit:** e6224858f06107d6e27af067ea3080d48ce56da3
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Numeric TPS processing, learned baseline and ordinary idle admission; Host optimization and physical qualification DEFERRED

### MAIN-74-TPS-01-20261207
- **Architecture:** CPU16
- **Level:** Owner nominal primary TPS trace independently parsed; scoped NATIVE PASS
- **Scope:** One completed ordinary trajectory; exit 0, archive CRC PASS. 442/442 virtual ADC samples agree, 168/168 primary TPS observations match 40/65/40; MAP fixed 77, processed 95. Sample intervals 0.669718/0.674725 ms after corresponding ADC observations, not exact latency. No aggregate independent CPU16 assertion increment.
- **Path:** docs/en/main73-adaptation-admission-cadence.md
- **Evidence commit:** cf6ce020f3d2ee3c0ae87cf7c7d1ff17db7435b0
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Processed TPS and learned baseline, relative opening; Exact flag semantics and IAC admission; Host optimization and physical qualification DEFERRED

### MAIN-74-SENSOR-CROSSCHECK-20261207
- **Architecture:** CPU16
- **Level:** Archived observation versus published numerical reference; documentary TPS reconciliation
- **Scope:** TCC-32 and TPS-01 primary acquisition evidence reused without recount. Recovered SENSOR CSV: 168 observations, 164 agree with current published MAP calculation, four transitional samples retain preceding value, 3/3 steady code pairs match. Existing relative throttle consumer annotation does not establish producer or baseline. No new native execution or aggregate count increment.
- **Path:** docs/en/main73-adaptation-admission-cadence.md
- **Evidence commit:** 226b0c3db9f0792a065735a9d209eb056bdbaad0
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Processed TPS, learned baseline, ordinary idle admission; Full native MAP range, averaging lifecycle and physical accuracy; Host optimization and physical qualification DEFERRED

### MAIN-74-TPS-02-RELATIVE-SOURCE-20261207
- **Architecture:** CPU16
- **Level:** Scoped ordinary source correspondence STATIC PASS
- **Scope:** Exact 05269854 selected startup and runtime publications both compute nonnegative working throttle minus closed baseline. Selected startup direct raw-to-working assignment and baseline-before-relative local order confirmed; runtime conditional update precedes relative publication. Existing TPS-01/TCC-32 and reference-family evidence reused, no new native execution or count. Subsequent TCC-33 shared evidence: four settled pairs and five transitions corroborate relative candidate response (scoped NATIVE PASS); mean reported observation interval 211.143494 modeled us. TCC-33 retains evidence ownership; no duplicate count or direct baseline observation.
- **Path:** docs/en/main73-adaptation-admission-cadence.md
- **Evidence commit:** 4af08369b32c5aca87ff0157fcc07b2ec2f70591
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Full working TPS lifecycle and baseline initialization/learning/retention; Exact flag semantics and ordinary IAC admission; Physical qualification and host optimization DEFERRED

### MAIN-74-TPS-03-BASELINE-INITIALIZATION-20261207
- **Architecture:** CPU16
- **Level:** Selected ordinary conditional startup assignment STATIC PASS
- **Scope:** Exact 05269854 selected startup source confirms conditional ROM-sourced initial closed-position baseline assignment. Later update and relative publication evidence reused; no numerical baseline or calibration value inferred from TCC-33. No new execution or count. TCC-34 shared evidence supports initial relative-response reproducibility at TPS 45 and 80 (1292/1292 postboot samples); initial code 40 reused from TCC-33. Direct baseline, learning and retention unobserved; native evidence counted by TCC-34 only. TCC-35 shared evidence: source-derived default 61 differs from effective raw-minus-relative difference 3. The latter does not identify baseline without independent working-TPS equality. No new FLASH read, execution or duplicate evidence count. TCC-36 shared evidence: source-derived calibration increment 3 is distinct from default 61. Conditional arithmetic supports the stated hypothesis, not actual initial-state or retention proof. Direct observation was pending under TCC-36; no duplicate execution or count. TCC-36 owner observation completed: 646/646 postboot rows raw=working=40, baseline=3, relative=37; sampled baseline zero then three before BootComplete. Scoped direct baseline NATIVE PASS; first valid acquisition, conditional default admission, broader adaptation and retention remain OPEN. TCC-36 owns the trajectory; no duplicate count.
- **Path:** docs/en/main73-adaptation-admission-cadence.md
- **Evidence commit:** ec3a19148e59921d148d973a527bca7c7c894fe3
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Actual baseline at first valid sample; Ordinary learning lifecycle and restart retention; Physical qualification and host optimization DEFERRED

### MAIN-74-IAC-CADENCE-OBSERVATION-CROSSCHECK-20261207
- **Architecture:** CPU16
- **Level:** Published nominal reference versus registered observation summary; numerical reconciliation
- **Scope:** Both recorded IAC and DYNAMIC driver median intervals 7.690430 ms are 12.500005% above nominal eight PIT intervals, numerically equal to nine intervals. Manager medians agree within 0.007% with nominal 14 ticks. No new trace or native count; no exact nine-tick contract inferred.
- **Path:** docs/en/main73-adaptation-admission-cadence.md
- **Evidence commit:** cd92bb2f9945d347892b1d4d83ef1198adcac4dd
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Cause of cadence discrepancy and ordinary same-clock event correlation; Physical output qualification and host optimization DEFERRED

## SBEC3-stock (229)

### SBEC3-stock/05269854/IRQ-COUNTERS-01
- **ROM:** 05269854
- **Architecture:** CPU16
- **Level:** source-only constant propagation
- **Scope:** Stock PIT IAC mask-drop route calibration-excluded; unmasked Count3s/RunTime race candidates; exact-ROM IRQ and physical reachability open.
- **Path:** docs/catalogue/05269854.md#stock-interrupt-mask-and-time-counter-follow-up-2026-12-04
- **Evidence commit:** 2d43eb2d7ce97e4d38034a4a762ff45a89395744
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/STOCK-EMULATOR-01
- **ROM:** 05269854
- **Architecture:** CPU16
- **Level:** Exact-ROM stock build and CPU16 emulator
- **Scope:** Byte-identical stock build; 2,494 stock CalcFuelPulse cases and four 52 × 52 lookup grids. Separate stock evidence covers 2,048 isolated limiter cases, selected combined cut paths, 22 BARO cases, 6,144 O2 transitions, and full plus 51 synthetic EEPROM restore controls. Spark event timing, physical reachability and peripheral timing remain open.
- **Path:** docs/catalogue/05269854.md#stock-fuel-and-spark-emulator-baseline
- **Evidence commit:** f2e4dcbfed0c675b3bd82c35b42b092f3f574562
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/RELOCATION-RESET-01
- **ROM:** 05269854
- **Architecture:** CPU16
- **Level:** Exact-ROM decode and selected CPU16 emulator cases
- **Scope:** Mapped 1,514 relocated instruction starts; four changed operands reference matching IAC curves. Confirmed stock idle gate difference, selected I/O word effects and six warm/cold OBD reset scenarios. No physical I/O or full reset timing result.
- **Path:** docs/diffs/family-a_05269854_relocation.md
- **Evidence commit:** 29f3e628afd057a7097bdfd0474b8b2d57014634
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/IRQ-COUNTERS-02
- **ROM:** 05269854
- **Architecture:** CPU16
- **Level:** Exact-ROM CPU16 accepted-IRQ fixture
- **Scope:** 48 PAI, 24 IC1 and 768 PIT/IAC cases. Stale Count3s and independent RunTime publication confirmed under forced accepted IRQ; ordinary predecessor reachability and hardware acceptance remain open.
- **Path:** docs/catalogue/05269854.md#exact-rom-counter-irq-and-pit-gate-regression
- **Evidence commit:** 5b216869c68c5d8b47c1ebcf85019c521fcfdd7f
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/ADDRESS-STACK-01
- **ROM:** 05269854
- **Architecture:** CPU16
- **Level:** Decoded-site comparison and exact-ROM accepted nested IRQ
- **Scope:** 421 matching computed store encodings; 120 accepted IRQ4-in-IC1 scenarios; minimum observed SP $F87D0 and no modeled $F85F2–$F85FF access. Selected FLASH literal domains resolved; global stack and ownership remain open.
- **Path:** docs/catalogue/05269854.md#stock-computed-stores-and-nested-stack-samples
- **Evidence commit:** dcf114001faff4229e47ab67123b80023d901714
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/SYNC-MONITOR-01
- **ROM:** 05269854
- **Architecture:** CPU16
- **Level:** source and conditional state model
- **Scope:** Diagnostic count/bit publication windows; event coalescing does not establish another lost bucket. Exact-ROM cuts, ordinary predecessor, computed readers and physical effects open.
- **Path:** docs/catalogue/05269854.md#camcrank-monitor-counter-publication-2026-12-04
- **Evidence commit:** 24b645ae56027bd9ab1b864d6ca2105cd7b98391
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/SPARK-RACE-GATES-01
- **Architecture:** CPU16
- **Level:** source and constant propagation
- **Scope:** Opposite immutable mode gates exclude specific ramp/OC2 word race; inspected stock EventSpark writers qualified by options, zero caps and zero init. Other producers, computed aliases, exact-ROM and physical timing remain open.
- **Path:** docs/en/spark-race-gates.md
- **Evidence commit:** eb61f01ad9940363209287a5e5b55b5aa6c2e169
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/SPARK-TRACE-01
- **ROM:** 05269854
- **Architecture:** CPU16
- **Level:** Exact-ROM stock CPU16 foreground and accepted IRQ
- **Scope:** 240 seeded spark foreground/event/compare scenarios, including 24 forced minimum-angle controls. Stock GPT writes observed; nonzero EventSpark seeded controls are not evidence of a normal producer. Physical compare timing remains open.
- **Path:** docs/catalogue/05269854.md#stock-spark-foreground-event-and-compare-traces
- **Evidence commit:** 375dec8f5dbd163e30e80810f2955a0282d277cc
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/GPT-RESCHEDULE-01
- **ROM:** 05269854
- **Architecture:** CPU16
- **Level:** Exact-ROM CPU16 selected instruction paths
- **Scope:** Two native later compare suffixes, 2,016 paired synthetic counter samples each. Unchanged unsigned rescheduling does not imply unchanged signed force decisions. Physical timing remains open.
- **Path:** docs/catalogue/05269854.md#stock-gpt-later-rescheduling-and-force-decisions
- **Evidence commit:** 8a5ad714cbfdbbc30a698b6714016178e5ba75c9
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/GPT-RESCHEDULE-02
- **ROM:** 05269854
- **Architecture:** CPU16
- **Level:** Exact-ROM CPU16 full accepted IC1 with supplied predecessor
- **Scope:** Stock late reschedule and force paths reached within native IC1 with seeded output-pin, channel and TCNT state. Physical predecessor reachability and deadlines remain open.
- **Path:** docs/catalogue/05269854.md#later-gpt-gates-in-the-full-accepted-ic1-path
- **Evidence commit:** 3cef952f65967aa433ea2de095be1f149116e3f5
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/GPT-RESCHEDULE-03
- **ROM:** 05269854
- **Architecture:** CPU16
- **Level:** Exact-ROM CPU16 stock controls across three accepted captures
- **Scope:** Native stock-word compare paths across one foreground run and three IC1 captures; selected TCNT and channel predecessors supplied. Physical timing and global stack remain open.
- **Path:** docs/catalogue/05269854.md#stock-comparison-traces-across-three-ic1-captures
- **Evidence commit:** bfca620b0020fb06baaa50692eb0bc4688e3849c
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/GPT-CHANNELS-01
- **ROM:** 05269854
- **Architecture:** CPU16
- **Level:** Exact-ROM native IC1 selected channel and compare paths
- **Scope:** Native OC3/OC4, early lead subtraction, direct timer writes and inactive controls tested with supplied port/control and TCNT states. Physical timing remains open.
- **Path:** docs/catalogue/05269854.md#both-gpt-channels-early-compares-and-direct-writes
- **Evidence commit:** 2c3e13d67a8b4ad9087fe00f0a57acc67f1081ea
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/OPTIONS-EXEC-03
- **ROM:** 05269854
- **Architecture:** CPU16
- **Level:** Exact-ROM isolated one-step execution at the direct option branches with EK=0
- **Scope:** 305 isolated branches match 87 address/mask groups across 13 bytes. Five ASD thresholds confirmed in FLASH. Ordinary callers, XDF options, native relay and reset/rekey remain open.
- **Path:** docs/catalogue/05269854.md#exact-rom-isolated-option-branches
- **Evidence commit:** c7f648ae7dab5b01a44a0af689833e384311c6d7
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/GPT-TIMING-01
- **ROM:** 05269854
- **Architecture:** CPU16
- **Level:** Exact-ROM selected native execution and CPU16 modeled instruction timing
- **Scope:** Two reset stores, 768 repair cases, 8640 stock slices covering seven TCNT reads and four IRQ4 bodies. Input samples are supplied; IRQ entry, whole-IC1 deadlines and physical timing remain open.
- **Path:** docs/catalogue/05269854.md#gpt-clock-and-selected-tcnt-path-timing
- **Evidence commit:** c7f648ae7dab5b01a44a0af689833e384311c6d7
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/GPT-REPLAY-02
- **ROM:** 05269854
- **Architecture:** CPU16
- **Level:** Exact stock CPU16 reset-to-main and modeled GPT pin/interrupt trajectory
- **Scope:** 48 IC1 entries per run at 600/800/1000 rpm with continuous synchronization. Fixed 1500/3000 and both ramped SOHC profiles halted at EDIVS $0A414; fixed 1500/3000 reproduced on 04887050. Idle-path admission and physical behavior remain open.
- **Path:** docs/catalogue/05269854.md#continuous-stock-ic1-and-oc3oc4-replay
- **Evidence commit:** 4e8369f03b449401a57674c5558231043335d5d7
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/IDLE-RATE-RESET-03
- **ROM:** 05269854
- **Architecture:** CPU16
- **Level:** Exact-ROM cold/warm native reset, RPM producers and idle consumer with isolated overflow continuations
- **Scope:** Fixed 1500/3000 overflow reproduced with zero retained RAM only. Cold and warm segment-constant seeded controls completed 800/1500/3000. Cold 800-to-1500 ramp completes; faster ramp to 3000 stops at $0A414 with q=39380. Physical reachability and CPU overflow behavior remain open.
- **Path:** docs/catalogue/05269854.md#idle-rpm-rate-and-reset-state
- **Evidence commit:** 8b575001f66e7d0b440e528c0ce696c5a465eb2f
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/OPTIONS-XDF-CHECK-11
- **ROM:** 05269854
- **Architecture:** CPU16
- **Level:** Exact-ROM XDF metadata and structural verification with generator control
- **Scope:** Published 37-element XDF passes with zero errors and one warning for 314 absent candidates. Metadata check reports 27 reviewed masks; scratch generator reproduces all 27 address/mask pairs. Wider semantic classification and TunerPro validation remain open.
- **Path:** docs/catalogue/05269854.md#exact-rom-validation-of-the-reviewed-option-xdf
- **Evidence commit:** 8b575001f66e7d0b440e528c0ce696c5a465eb2f
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/S01-05269854-SHUTDOWN-01
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** stock source and raw calibration data; no native execution
- **Scope:** Relay thresholds 58/118/16/24/69 at 51D6..51DC; Options031E=A2,0323=0D,0324=64; direct flex EEPROM write bypassed in stock. Shutdown max 65040 hold helper iterations, 32 key-off and 64 rekey polls; D40C ADC poll lacks local timeout/watchdog service. NvChecksum sums 258 bytes 8008..8109. Early rekey/flag lifetime remains open.
- **Path:** RESEARCH_REGISTER.md
- **Evidence commit:** 9d2e35a889f403d32944135a7d176302264cadb5
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** native full shutdown and reset trajectory; watchdog enable and expiry/reset model; ordinary relay and EEPROM persistence; transitive EEPROM writes and flag lifetime

### SBEC3-stock/HIGH-RPM-TIMER-01
- **ROM:** See original scope and pinned references
- **Architecture:** CPU16
- **Level:** Historical Markdown evidence index import; no new execution or defect count
- **Scope:** [Canonical stock ASM evidence](https://github.com/DDex89/neon-sbec3-firmware/blob/ee7096554b8c8a358d9ba27a6e216a89e81f3197/docs/en/high-rpm-timer-gates.md) — 05269833AH all four banks and 04887050 both banks, direct symbolic references. IC3 VSS rearm/reset requires $7F gate after prior VSS pulse; foreground two-read RMW and pending-bit clear are separate candidates; PIT timer 1 only, odd phase and heater gate. Bit 1 gates ASD/SCI/QSPI diagnostics (OBD instead of SCI on 04887050); no direct numerical limiter consumer found. $07D0 is incremented VssAA9 counter threshold, not raw VSS period. Instruction-order candidates only, accepted IRQ and legal trajectory unproven. Reuse existing CPU16 IRQ emulator; replay boundaries and indirect RAM access next, not FCC HC11 or automatic firmware changes. No CI/hardware/new machine replay.
- **Path:** docs/en/high-rpm-timer-gates.md
- **Evidence commit:** ee7096554b8c8a358d9ba27a6e216a89e81f3197
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/HIGH-RPM-TIMER-02
- **ROM:** See original scope and pinned references
- **Architecture:** CPU16
- **Level:** Historical Markdown evidence index import; no new execution or defect count
- **Scope:** [Canonical follow-up](https://github.com/DDex89/neon-sbec3-firmware/blob/02a9a8a0861d6273d5dc7a199c43499587724f8f/docs/en/high-rpm-timer-gates.md#follow-up-bounded-vss-producer-indirect-aliases-and-mask-gates-2026-12-04) — AH 05269833AH source-only: indexed PeriodChangeTrack producer of VssPulseIndex, stock VssPeriodMin=$1E and foreground VssStore clear imply conditional IC3 sample bound 61 (index>>1 <=30 vs reset threshold 127), after first accepted pulse with coherent flags/pointers and completed foreground checks. Reset FFFF seed, retained-state and other computed writers open. Seven PeriodChangeTrack callers, nearby CrankPeriodDelta/VssPulseCalc/RingFindLatest domains and FuelCutControl CollectBits map $7513 checked; no timer alias there. Existing 128KB A/B RAM inventory and latch regression reused, not repeated. PCI QspiCheck/BusEepromWrite establishes IPL0 predecessor; odd PIT branch distinct from known even ChargeControl mask-drop. No proof of actual hardware acceptance, full spark dependency or all RAM accesses; no firmware, CI or machine replay. Prioritize initial-state/indirect writer closure before forced-state race fixes.
- **Path:** docs/en/high-rpm-timer-gates.md#follow-up-bounded-vss-producer-indirect-aliases-and-mask-gates-2026-12-04
- **Evidence commit:** 02a9a8a0861d6273d5dc7a199c43499587724f8f
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/HIGH-RPM-TIMER-03
- **ROM:** See original scope and pinned references
- **Architecture:** CPU16
- **Level:** Historical Markdown evidence index import; no new execution or defect count
- **Scope:** [Canonical reset and VSS follow-up](https://github.com/DDex89/neon-sbec3-firmware/blob/c833b01b1ccbb82d3628d31e1785fae7bcfe37cf/docs/en/high-rpm-timer-gates.md#follow-up-reset-seed-abstract-vss-invariant-and-stock-irq-gates-2026-12-04) — AH stock cold/warm clear both timer words, CrankFlags2 and VssFlags; common index seed FF is discarded on first accepted VSS pulse. Abstract finite-state traversal (958 states, 2542 transitions including repeats) allows arbitrary IC3 between foreground phases, maximum subsequent sample 61 versus required 254. Conditional on reviewed writers, coherent flags/pointers, nonreentrant foreground; not machine execution or physical proof. Stock Options032E=$40 CCD, Options0335=$08 disables both odd-PIT valve calls, quiet CCD path preserves incoming IPL0. Same-level IC3 cannot preempt intact odd-PIT helper at IPL3. Distinguish separate even-phase ChargeControl mask drop. SparkEventCalc FuelModeFlags2.7 is ramp selection, not evidence of timer-imposed spark cut. Remaining AH computed writes, boot helpers, busy CCD paths and accepted native IRQ replay open. Reuses A/B evidence, no new CI/hardware/ROM changes.
- **Path:** docs/en/high-rpm-timer-gates.md#follow-up-reset-seed-abstract-vss-invariant-and-stock-irq-gates-2026-12-04
- **Evidence commit:** c833b01b1ccbb82d3628d31e1785fae7bcfe37cf
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/HIGH-RPM-TIMER-04
- **ROM:** See original scope and pinned references
- **Architecture:** CPU16
- **Level:** Historical Markdown evidence index import; no new execution or defect count
- **Scope:** [Canonical AH indirect inventory](https://github.com/DDex89/neon-sbec3-firmware/blob/700804fa6c727594b1ce6d10b534d0548b2185fa/docs/en/high-rpm-timer-gates.md#follow-up-ah-indirect-write-inventory-and-first-domain-closure-2026-12-04) — syntactic scan 675 candidate source lines (79/217/185/194 per bank), not decoded write inventory. 26 newly qualified GPT/CCD/SCI sites with no timer/VSS target overlap under intact pointers and reviewed state. IC1 compare descriptors resolve to TOC2/3; IRQ4 receive B<6 guard explicitly excludes near-alias $F89A8+FF=$F8AA7; SCI destination saturates at $F8A3B. Stock CCD option excludes PciPitTick via its PIT edge (88 syntactic sites; other callers not closed). Remaining indirect helpers, descriptors, stack and diagnostic paths open. Reuses A/B evidence without transferring addresses. No new machine/CI/hardware/ROM changes.
- **Path:** docs/en/high-rpm-timer-gates.md#follow-up-ah-indirect-write-inventory-and-first-domain-closure-2026-12-04
- **Evidence commit:** 700804fa6c727594b1ce6d10b534d0548b2185fa
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/HIGH-RPM-TIMER-05
- **ROM:** See original scope and pinned references
- **Architecture:** CPU16
- **Level:** Historical Markdown evidence index import; no new execution or defect count
- **Scope:** [Canonical AH helper and scratch audit](https://github.com/DDex89/neon-sbec3-firmware/blob/3a54caa8cb67696c993b4ea82f73076acb5acf70/docs/en/high-rpm-timer-gates.md#follow-up-isr-helpers-and-diagnostic-scratch-ownership-2026-12-04) — 21 additional source sites scoped, including ROM event counters, MAP/TPS filters, knock, ADC, misfire marks, fault clear and SCI checksum. No nominal timer/VSS overlap; checksum depends on intact published length (4/6/7/8/9/10), no local bound. New AH-specific scratch candidate: $F80F0 high byte becomes $10 via PIT SCI clear -> ObdClearCodes -> ObdRecordFlags (16 rows), not A/B MonitorFlagsClear/$0D. Live MaxStore X and ObdFaultProcess Y save/reload windows conditionally vulnerable; normal MaxStore ranges $F805A–8069/$F806D–807C; corrupted pointer outside reviewed RAM. Actual admitted IRQ, descriptor liveness and hardware response unproven. Reuse A/B regression methodology, not addresses. No native execution, ROM, calibration, CI or hardware changes.
- **Path:** docs/en/high-rpm-timer-gates.md#follow-up-isr-helpers-and-diagnostic-scratch-ownership-2026-12-04
- **Evidence commit:** 3a54caa8cb67696c993b4ea82f73076acb5acf70
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/HIGH-RPM-TIMER-06
- **ROM:** See original scope and pinned references
- **Architecture:** CPU16
- **Level:** Historical Markdown evidence index import; no new execution or defect count
- **Scope:** [Canonical AH scratch admission and OBD descriptors](https://github.com/DDex89/neon-sbec3-firmware/blob/c64f67a1098947e45e51dcd48e291c7bac944b13/docs/en/high-rpm-timer-gates.md#follow-up-ah-scratch-conflict-gates-and-obd-row-decode-2026-12-04) — stock source: CalcEngineRpm drops IPL even on long-period branch, stall clears CrankFlags2; mode04 guard admits high byte $31..FF, rich flags have normal PurgeCellCheck producers. No contradiction between MaxStore live pointer and diagnostic gates. Specified conditional PIT fixture and negative controls (not executed). 32 MaxStore calls, 30 positions with subsequent base use, conditional X=$105A/$106D. All 16 primary OBD descriptors decoded (12 enabled/4 disabled by stock options); nominal $F80A1–B0, corrupted Y $F10A1–B0. ObdMonitorMain post-return BSET can consume corrupted Y even when inner store bypasses. Native IRQ, natural rich/frame predecessor, physical address behavior open. No direct timer alias, no firmware/CI/hardware changes.
- **Path:** docs/en/high-rpm-timer-gates.md#follow-up-ah-scratch-conflict-gates-and-obd-row-decode-2026-12-04
- **Evidence commit:** c64f67a1098947e45e51dcd48e291c7bac944b13
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/HIGH-RPM-TIMER-07
- **ROM:** See original scope and pinned references
- **Architecture:** CPU16
- **Level:** Historical Markdown evidence index import; no new execution or defect count
- **Scope:** [Canonical VSS refinement](https://github.com/DDex89/neon-sbec3-firmware/blob/972ac881c226d5677683b6084078b873e3afa0ff/docs/en/high-rpm-timer-gates.md#follow-up-vss-atomicity-and-split-channel-mask-model-2026-12-04) — foreground PeriodChangeTrack calls are IPL7; split channel-disable VssStore model reproduces previous 958/2542 enumeration and refines to 962 states/2546 transitions, 500 subsequent samples, max 61 vs required 254. EquipmentInit option-only; correct explicit reset IPL clear line 16094. Conditional on intact state and reviewed writers, not native replay or exhaustive reset audit. Separate from -06 scratch admission and FCC agents. No firmware/calibration/CI/hardware change.
- **Path:** docs/en/high-rpm-timer-gates.md#follow-up-vss-atomicity-and-split-channel-mask-model-2026-12-04
- **Evidence commit:** 972ac881c226d5677683b6084078b873e3afa0ff
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/S01-FAMILY-C-01
- **ROM:** See original scope and pinned references
- **Architecture:** CPU16
- **Level:** Historical Markdown evidence index import; no new execution or defect count
- **Scope:** Stock source-only, 05007038 bank0 blob d169b26557a54632d84a84f7689c40bef04fb5d3, bank1 blob 0f1598661145e1fe54101e79036f4786defbb21b. [Reset/clear](https://github.com/DDex89/neon-sbec3-firmware/blob/972ac881c226d5677683b6084078b873e3afa0ff/src/05007038/bank0.asm#L10853-L11200), [NvChecksum](https://github.com/DDex89/neon-sbec3-firmware/blob/972ac881c226d5677683b6084078b873e3afa0ff/src/05007038/bank0.asm#L16439-L16457): clears F80F0–F80FF then sums F802A–F8173 (330 bytes, 314 potentially nonzero; mathematical maximum 80070 before 16-bit wrap). Reset matches sum -> 4AB5, mismatch -> 4AB6. Native clear-loop arithmetic: warm F8174–F877B, cold F8055–F877A (odd starting address); both additionally clear F800A–F8029. These are loop footprints, not full preservation guarantees. Cold SRI restore calls RingFindLatest on four receive words rather than the A/B first-word copy. Exact sibling 05293148AA has identical port label JSON blob 0cae24626fa5ad903a3aa24eaf8897ceecbe36e6 but checked-in bank source unavailable; prior exact-ROM diagnostic and build evidence does not prove S01 equivalence.

[EEPROM source](https://github.com/DDex89/neon-sbec3-firmware/blob/972ac881c226d5677683b6084078b873e3afa0ff/src/05007038/bank1.asm#L22288-L22580): decoded 352 data bytes at bank1 EA80–EBDF into 88 four-byte records, 88 unique EEPROM addresses and 88 unique destination offsets; 7 destinations in upper RAM page, 8 (114–11B) in checksum coverage. Queue cursor is a record index (multiply by four, FF seed, limit 58 hex), not A/B byte offset into paired tables. Source indicates split-word completion clears request via common A1 mask and invalidates address; no automatic second-byte continuation established. No execution of failure or interrupted-write tests in this pass.

[Shutdown](https://github.com/DDex89/neon-sbec3-firmware/blob/972ac881c226d5677683b6084078b873e3afa0ff/src/05007038/bank0.asm#L11816-L11938): countdown seed 20 or 8 decimal according to reference-period gate, 32 consecutive key-off checks, output shutdown and two retention checksum publications on completed key-off/rekey. No named direct EepromPowerDownWrite call in this body (do not infer absence in transitive callees). [Relay source](https://github.com/DDex89/neon-sbec3-firmware/blob/972ac881c226d5677683b6084078b873e3afa0ff/src/05007038/bank1.asm#L106-L137) and bank0 raw data at FD4C–FD52 confirm all five thresholds 58/118/16/24/69 in 05007038, including previously unnamed FD4E and FD51. Ordinary relay-off path requires both time and reference counter thresholds; diagnostics and other modes separate. Remaining: exact sibling data/source, stock full reset/shutdown and EEPROM device-model execution, SRI restore and physical persistence. S01 OPEN. No firmware/calibration/CI/hardware changes.
- **Path:** src/05007038/bank0.asm#L10853-L11200
- **Evidence commit:** 972ac881c226d5677683b6084078b873e3afa0ff
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/S01-SHUTDOWN-256K-01
- **ROM:** See original scope and pinned references
- **Architecture:** CPU16
- **Level:** Historical Markdown evidence index import; no new execution or defect count
- **Scope:** [Canonical 256 KiB shutdown comparison](https://github.com/DDex89/neon-sbec3-firmware/blob/564ef154aad23fe73a9e39cb94dd5c1bb0216e17/docs/en/shutdown-256k-audit.md): independent S01 slice, family C untouched. Four complete source bodies compared; 150/159/159/170 normalized nonempty lines (129/137/137/147 instructions) for AH/AI/F/G. AI/F identical after local-label normalization; AJ sibling diff reports zero code changes, no separate ASM. AH differs in checksum order, QSPI admission and output clears; G adds non-flex EEPROM persistence path. Common hold helper and 130320 nominal maximum hold iterations, not physical duration. All four stock Options032C=00 bypass flex write. S01 OPEN: native full entry/rekey paths, G extra EEPROM lifecycle, AJ exact calibration and ordinary relay sequencing. No firmware/calibration/CI/hardware changes or machine execution.
- **Path:** docs/en/shutdown-256k-audit.md
- **Evidence commit:** 564ef154aad23fe73a9e39cb94dd5c1bb0216e17
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/EEPROM-SPLIT-01
- **ROM:** See original scope and pinned references
- **Architecture:** CPU16
- **Level:** Historical Markdown evidence index import; no new execution or defect count
- **Scope:** [Canonical stock source trace](https://github.com/DDex89/neon-sbec3-firmware/blob/20b00eb4b9d9d74ca0aa89c20d3b26ca595e513c/docs/catalogue/05269854.md#eeprom-split-write-continuation--static-follow-up-2026-12-04): conditional split-write flags C0 -> 90 -> B0 -> 12, address invalidated FFFF after successful first-byte readback; next service returns with bit80 clear. Queue admission with bit10 is not autonomous second-byte continuation. External producer reachability, carry handling, native success/failure and physical persistence remain open. No machine execution or firmware/calibration/CI/hardware changes. S01 OPEN.
- **Path:** docs/catalogue/05269854.md#eeprom-split-write-continuation--static-follow-up-2026-12-04
- **Evidence commit:** 20b00eb4b9d9d74ca0aa89c20d3b26ca595e513c
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/S01-FAMILY-C-02
- **ROM:** See original scope and pinned references
- **Architecture:** CPU16
- **Level:** Historical Markdown evidence index import; no new execution or defect count
- **Scope:** Owner-supplied 05293063AC(1).bin: two identical 128 KiB halves, internal 05293148AA, correct sum 48, exact expected SHA-256 1c39aaef1f4702d2c4aeb1c35612083495a25a243705c62e99df11ba4ecb3951. Direct comparison of all 352 bytes of $1EA80–1EBDF against tracked 05007038 source confirms identical 88-row EEPROM table; raw ASD thresholds FD4C–FD52 = 003A0076101845 identical. Existing tracked XDF more complete than owner-uploaded copy (1308 vs 943 elements), all 295 dictionary table names and 87 reviewed option address/mask pairs present, 1644 embedded regions structurally in bounds; no duplicate IDs. 23 scalar name exceptions accounted for by bit groups and limiter aliases. [Canonical intake audit](https://github.com/DDex89/neon-sbec3-firmware/blob/faf5826551ef9d1388a358b1742e66f80b9e9103/docs/en/diagnostic-symbol-canonicalization.md#05293148aa--owner-rom-re-intake-and-xdf-dictionary-reconciliation-2026-12-04). Local repository clone blocked by DNS; no new generator, assembler or xdfcheck execution; no ASM commit, no full code/name equivalence claim. Preserve existing XDF; no firmware/calibration/CI/hardware changes. S01 remains open.
- **Path:** docs/en/diagnostic-symbol-canonicalization.md#05293148aa--owner-rom-re-intake-and-xdf-dictionary-reconciliation-2026-12-04
- **Evidence commit:** faf5826551ef9d1388a358b1742e66f80b9e9103
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/EEPROM-REUSE-02
- **ROM:** See original scope and pinned references
- **Architecture:** CPU16
- **Level:** Historical Markdown evidence index import; no new execution or defect count
- **Scope:** [Canonical reconciliation](https://github.com/DDex89/neon-sbec3-firmware/blob/0669190550901253acd1c314bd02d6fb932f80ea/docs/catalogue/05269854.md#eeprom-a-family-evidence-reconciliation-2026-12-04): EEPROM-SPLIT-01 duplicates the earlier [A/B audit](https://github.com/DDex89/neon-sbec3-firmware/blob/20b00eb4b9d9d74ca0aa89c20d3b26ca595e513c/docs/en/eeprom-128k-audit.md); no new defect count. BRSET mask03 requires both bits, split only address mod4=3. 292 normalized source lines across writer, queue, restore, status and paired tables match 04887050; 103 additional lines across bus writer and three QSPI helpers match; SRI 69 lines each, one equivalent destination spelling (encoding not rechecked). Previous A/B dynamic results not counted as 854 execution. Main order confirmed. Prioritize 854-specific calibration/option and producer differences and native full reset/shutdown evidence. S01 OPEN. No executable source, calibration, CI or hardware changes.
- **Path:** docs/catalogue/05269854.md#eeprom-a-family-evidence-reconciliation-2026-12-04
- **Evidence commit:** 0669190550901253acd1c314bd02d6fb932f80ea
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/OPTIONS-DELTA-01
- **ROM:** See original scope and pinned references
- **Architecture:** CPU16
- **Level:** Historical Markdown evidence index import; no new execution or defect count
- **Scope:** [Canonical option delta](https://github.com/DDex89/neon-sbec3-firmware/blob/bf99a7d59eed86b9a377d3c978234457a6d1174d/docs/catalogue/05269854.md#stock-family-a-option-delta-2026-12-04): 59 raw bytes 0300–033A anchored; nine named option bytes compared with both Family A DOHC images, eight differ from 050 (031E identical). 854 speed limit/surge gates enabled, per-event spark option disabled; automatic gear path retained, both 0321.5/0324.6 select same branch; idle flare non-skipping, purge-flow mask28 clear, LDP mask80 clear, additional direct gates and raw deltas recorded. XDF option generator excludes 854 (stats via rather than hand), requires validated option groups before applying dictionary. 051 values documentary, not new ROM decode. Next exact-ROM changed gate audit, 854-specific annotations and XDF validation. S01 remains open; no new native execution, firmware/calibration/XDF/CI/hardware changes.
- **Path:** docs/catalogue/05269854.md#stock-family-a-option-delta-2026-12-04
- **Evidence commit:** bf99a7d59eed86b9a377d3c978234457a6d1174d
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/S01-FAMILY-C-03
- **ROM:** See original scope and pinned references
- **Architecture:** CPU16
- **Level:** Historical Markdown evidence index import; no new execution or defect count
- **Scope:** [Exact stock source recovery, canonical dictionary and validation](https://github.com/DDex89/neon-sbec3-firmware/commit/f3a9edbb7f562a78168b71859d54d1a0962c955b): owner-supplied 05293063AC(1).bin verified as 05293148AA (identical 128 KiB halves). Recovered full ASM using canonical generator and ROM-specific annotations at bf99a7d59eed86b9a377d3c978234457a6d1174d; added variant manifest and verified normal build.py rebuild is byte-identical, SHA256 1c39aaef1f4702d2c4aeb1c35612083495a25a243705c62e99df11ba4ecb3951. 33142 instructions, 5960 labels, 19 jump tables, zero unresolved indirect jumps/analysis problems, one jump into RAM remains a boundary. All 1166 RAM equates, 94 register equates, 18 low-byte aliases, 1014 bit descriptions, 458 port labels, 295 named tables and 864 named constants match applicable dictionary. xdfcheck.py 1308 elements, zero errors, one existing non-monotonic LimpRpmThrottle warning; stock_xdf_options.py --check 87 reviewed bits, 23 unverified inherited masks, metadata OK. Current XDF unchanged; ASM blobs verified against local Git hashes after publication. Original image local, no calibration/firmware modifications, CI/hardware not launched. S01 remains OPEN for remaining functional validation; source-recovery gap closed.
- **Evidence commit:** f3a9edbb7f562a78168b71859d54d1a0962c955b
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/OPTIONS-XREF-02
- **ROM:** See original scope and pinned references
- **Architecture:** CPU16
- **Level:** Historical Markdown evidence index import; no new execution or defect count
- **Scope:** [Direct option source inventory](https://github.com/DDex89/neon-sbec3-firmware/blob/536cd20a2862f42f5ec825949be2187a4c386fc3/docs/en/05269854-option-xrefs.md): 305 absolute BRSET/BRCLR sites, 87 address/mask groups across 13 selected ROM bytes, raw masked values and pinned source-line links. Excludes indexed RAM, non-branch and computed consumers; labels are navigation hints. [EEPROM RAM annotations](https://github.com/DDex89/neon-sbec3-firmware/commit/2f210be901ff7aad72f70010e7e9f9419e575399): six canonical names 0486–048B added, 15 total port RAM entries; no ASM regeneration. [Catalogue reconciliation](https://github.com/DDex89/neon-sbec3-firmware/commit/26a8b299e5b4692341b775558fcc251fdb592ca6). Next additional option readers, reviewed bit metadata and exact-ROM XDF generation/validation. S01 OPEN; no new native execution, firmware/calibration/XDF/CI/hardware changes.
- **Path:** docs/en/05269854-option-xrefs.md
- **Evidence commit:** 536cd20a2862f42f5ec825949be2187a4c386fc3
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/S01-FAMILY-C-04
- **ROM:** See original scope and pinned references
- **Architecture:** CPU16
- **Level:** Historical Markdown evidence index import; no new execution or defect count
- **Scope:** [Family C source reconciliation and EEPROM scheduling](https://github.com/DDex89/neon-sbec3-firmware/blob/a3cf7c2777178af2e51da68c27750cbce9d3fd64/docs/en/s01-family-c-reset-shutdown.md): source pin c7f648ae7dab5b01a44a0af689833e384311c6d7; 05007038 vs 05293148AA normalized Reset-to-CheckPowerDown 958, shutdown 117, NvChecksum-to-DelayLoop 61, full bank1 22764 lines identical. Eleven directly read option bytes, only 0335 B7->95; 24 branch sites, one differing predicate (LDP EquipmentFlags.3). Main EEPROM service/queue precede shutdown; MonStartDelay F8602 new successful setup raises nonzero <8 to8 with P1696 clear, not every busy pass. Abstract 393216 selected-state checks, zero discrepancies, 256 prevented delay=1 admissions. 130320 uninterrupted hold-helper iterations, not physical time. Source and model only, not native CPU16 execution. Remaining exact dynamic reset/shutdown/EEPROM plus 05269854 specific qualification. No firmware/calibration/CI/hardware changes. S01 OPEN.
- **Path:** docs/en/s01-family-c-reset-shutdown.md
- **Evidence commit:** a3cf7c2777178af2e51da68c27750cbce9d3fd64
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/OPTIONS-READERS-04
- **ROM:** See original scope and pinned references
- **Architecture:** CPU16
- **Level:** Historical Markdown evidence index import; no new execution or defect count
- **Scope:** [Additional source inventory](https://github.com/DDex89/neon-sbec3-firmware/blob/2bf652cdce528be6c890c5213da9c84a8c91cd2c/docs/en/05269854-option-readers.md): 42 absolute non-BRSET/BRCLR reads, 35 first immediate BIT tests, 11 changed zero/nonzero outcomes versus 050, seven dynamic-mask sites outstanding. Conditional FanRelayControl selector 854 62FA vs 050 62DA / 051 62EA; CCD L14B7A publication differs. [Curated port bits](https://github.com/DDex89/neon-sbec3-firmware/commit/c35798e6287d27ac562a4c5a57be65799772e6fb): 23 gate descriptions, no unproved hardware names. [Catalogue](https://github.com/DDex89/neon-sbec3-firmware/commit/1a922d50c6c81f192218fe73b5d9275ebc62acb5). Existing independently reported OPTIONS-EXEC-03 already checked all 305 isolated native branches and five ASD thresholds; not rerun or counted as new execution. S01 OPEN. No generator integration, executable ASM/ROM/calibration/XDF/CI/hardware changes. Next descriptor and dynamic-mask ownership, reviewed XDF generation and exact-ROM validation.
- **Path:** docs/en/05269854-option-readers.md
- **Evidence commit:** 2bf652cdce528be6c890c5213da9c84a8c91cd2c
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/S01-FAMILY-C-05
- **ROM:** See original scope and pinned references
- **Architecture:** CPU16
- **Level:** Historical Markdown evidence index import; no new execution or defect count
- **Scope:** [Native Family C qualification](https://github.com/DDex89/neon-sbec3-firmware/blob/8cdc32cf283e87d6661799f7d853ed5dcc9d9d1e/docs/en/s01-family-c-reset-shutdown.md#native-cpu16-qualification--s01-family-c-05-2026-12-04): both ROM builds hash-verified, existing simulator blobs match current GitHub. 4338 selected native instruction scenarios all pass: 64 RESET checksum/marker cases, 178 EEPROM restore cases (full 88 records and every individual read timeout per ROM with synthetic QSPI status/data, actual read/wait/recovery instructions), 4096 CheckPowerDown entry cases (all 256 delays x four reference-byte boundaries x two key states x two ROMs). Cold-path D oracle corrected to LookupResult, exploratory run excluded. [Executed and saved runner](https://github.com/DDex89/neon-sbec3-firmware/blob/9d848d55dd9d421dc28a654e34d3fdd8ef4bd80a/tools/stock_family_c_s01_audit.py) blob 04cdabcd8b1c40b7765ace4279574729c20e5235 verified exact. No full boot, write lifecycle, physical timing, or IRQ claim. Reuse FCC-stock HEATER-RETENTION-07 and HEATER-LINK-COP-08 as FCC-only selected evidence; 05269854 option/XREF ownership stays with parallel agent; no Enhanced results counted as Stock. No executable firmware/calibration/CI/hardware changes. S01 OPEN; next native Family C EEPROM write lifecycle and shutdown-to-rekey.
- **Path:** docs/en/s01-family-c-reset-shutdown.md#native-cpu16-qualification--s01-family-c-05-2026-12-04
- **Evidence commit:** 8cdc32cf283e87d6661799f7d853ed5dcc9d9d1e
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/S01-FAMILY-C-06
- **ROM:** See original scope and pinned references
- **Architecture:** CPU16
- **Level:** Historical Markdown evidence index import; no new execution or defect count
- **Scope:** [Native EEPROM write qualification and producer witness](https://github.com/DDex89/neon-sbec3-firmware/blob/db567a5781f8d511d7ba66067a13a0df838ecf1b/docs/en/s01-family-c-reset-shutdown.md#native-eeprom-write-lifecycle--s01-family-c-06-2026-12-04): hash-verified 05007038/05293148AA. 2048 byte/word transactions across all 512 addresses each, 256 split words (mod4=3), 64 selected error scenarios (P1696 seeded), 16 write/queue/key-off scheduling checks, two actual producer chains and two clean controls. All selected assertions passed; actual stock behavior includes continuation defect. OutputTestEeprom selected request 0097=4AB5 writes only 4A, completion leaves flags12/addressFFFF; native queue leaves10; NvWriteRequest selected C4=1234 then flagsD0, service increments address and issues C5=3434 rather than C4=1234. Native composed calls with seeded producer conditions and synthetic QSPI, not continuous Main reachability or physical durability. Related to known A/B split continuation behavior, distinct Family C native evidence; do not double count as new A/B finding. [Executed hash-gated runner](https://github.com/DDex89/neon-sbec3-firmware/blob/5506a0022d0c4708cbcd9ad9223ea36a8281bc22/tools/stock_family_c_eeprom_write_audit.py) verified Git blob 7a8db53eaa39202cf6501fe21785d539beeed6c1. Next natural Main scheduling/flag-clearing paths, fault maturation, status-read carry, interrupted writes and shutdown-to-rekey. Stock-only; no firmware/calibration/CI/hardware changes. S01 OPEN.
- **Path:** docs/en/s01-family-c-reset-shutdown.md#native-eeprom-write-lifecycle--s01-family-c-06-2026-12-04
- **Evidence commit:** db567a5781f8d511d7ba66067a13a0df838ecf1b
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/OPTIONS-DESCRIPTORS-05
- **ROM:** See original scope and pinned references
- **Architecture:** CPU16
- **Level:** Historical Markdown evidence index import; no new execution or defect count
- **Scope:** [Source descriptor and CCD report](https://github.com/DDex89/neon-sbec3-firmware/blob/3b8b7f0887fef9b40d2129170c9c8e3aaf075b46/docs/en/05269854-option-descriptors.md): seven dynamic-mask sites resolved via five tables (18 rows,424 bytes), plus four fan descriptors (64 bytes). 031E=A2 admits 80/20; rejects 40/10. 0329=97 and 031E=A2 admit mask80 O2MonitorB and reject mask40 O2IdleMonitor common gate. CCD schedule 128 words, eight 4B7A selections at 7+16n, dispatch 145C6, ID1C and payload RAM0328/00, additive checksum conditional on queue admission. [Catalogue](https://github.com/DDex89/neon-sbec3-firmware/commit/7b8127c8d77bb0721e258ce71d0d3967797ca937). Static only; physical timing, payload producer, full paths and XDF validation open. No executable firmware, calibration, XDF, CI or hardware changes. S01 OPEN.
- **Path:** docs/en/05269854-option-descriptors.md
- **Evidence commit:** 3b8b7f0887fef9b40d2129170c9c8e3aaf075b46
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/ADC-CCD-06
- **ROM:** See original scope and pinned references
- **Architecture:** CPU16
- **Level:** Historical Markdown evidence index import; no new execution or defect count
- **Scope:** [ADC and CCD source report](https://github.com/DDex89/neon-sbec3-firmware/blob/67eb1e7724a85a7bd0b058f84910a452f9fd9f52/docs/en/05269854-adc-ccd.md): eight PORTC masks and eight ADC destination pairs extracted; selector RAM010B&7=4, maskFF, RJURR2_L writes F8328 through E,Z. Four direct reads in FuelLevelProcess, one in CCD handler 1C; raw byte sent before correction/scaling. Physical pin, units and native full paths open. Documentation sync: [README EN](https://github.com/DDex89/neon-sbec3-firmware/commit/80106dbaf11d5994b9950a11b7e026e576a2cb94), [README RU](https://github.com/DDex89/neon-sbec3-firmware/commit/86f3d1946927fa6a4198ae8f8ac5cf0c4b1683a9), TunerPro and RAM maps EN/RU, [reference index](https://github.com/DDex89/neon-sbec3-firmware/commit/c981a64b389c8bc72b957485c597f45a19fee903), image and calibration notes EN/RU through cb4511fe07cbbc26fcdfe6b9281798d3591ac654. Original eleven-image claims distinguished from twelve-image inventory. No new native execution, ASM/ROM/calibration/XDF/CI/hardware changes. S01 OPEN; next exact-ROM ADC selector and CCD queue tests, XDF metadata integration. Wiki not verified separately.
- **Path:** docs/en/05269854-adc-ccd.md
- **Evidence commit:** 67eb1e7724a85a7bd0b058f84910a452f9fd9f52
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/ADC-RAM-07
- **ROM:** See original scope and pinned references
- **Architecture:** CPU16
- **Level:** Historical Markdown evidence index import; no new execution or defect count
- **Scope:** [Port RAM dictionary update](https://github.com/DDex89/neon-sbec3-firmware/commit/ec341b8db4709a20944cc1aeb407fe40b59e9509): 15->40 explicitly named offsets, 19 acquisition destinations (10 direct, nine distinct indexed), five fuel/CCD fields and Count3s. Shared F83B0 LookupResult remains scratch; F8345/F8346 neutral mux labels, F8328 FuelSenderAdcRaw. [RAM map EN](https://github.com/DDex89/neon-sbec3-firmware/commit/a8bc871da33db695ea30ad27c5669b12a3d0b2e7), [RU](https://github.com/DDex89/neon-sbec3-firmware/commit/c701436f75bdc9aa7d7b087e85ad03ddf69317d2), [catalogue](https://github.com/DDex89/neon-sbec3-firmware/commit/eb66f9c9fd9cb0f7a7ce73bd70b5ccc9882f2722), ADC report and bench I/O EN/RU updated through 78170222ee05d9f2b2c03671917e41e1491691cd. Source evidence only; full native byte-level RAM inventory of 854, physical pin/units and exact-ROM ADC/CCD tests remain open. Original four-ROM coverage not changed. No ASM regeneration, ROM/calibration/XDF/CI/hardware changes. S01 OPEN.
- **Evidence commit:** ec341b8db4709a20944cc1aeb407fe40b59e9509
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/S01-FAMILY-C-07
- **ROM:** See original scope and pinned references
- **Architecture:** CPU16
- **Level:** Historical Markdown evidence index import; no new execution or defect count
- **Scope:** [Producer scheduling and timeout readback source audit](https://github.com/DDex89/neon-sbec3-firmware/blob/e6ac1812bdcf363cd059558d07314a64b0ef5d2f/docs/en/s01-family-c-reset-shutdown.md#producer-scheduling-stale-continuation-and-timeout-readback--s01-family-c-07-2026-12-04): source pin 78170222ee05d9f2b2c03671917e41e1491691cd. 256 dispatcher values: 128 OutputTestEeprom, one NvUpdate/FaultPendingAge, 127 other. Conditional repeated OutputTestEeprom with stale flag4/low B5 may redirect 0009=00 to 000A=B5; not a new native witness. Direct decoded flag clear inventory: EepromReadByte full clear, service entry bit4 clear; queue does not clear continuation; indirect/reset/unlabelled paths remain. Specific EepromStatusRead SPIF timeout returns D=0008,C=1; caller ignores carry; finite predicate enumeration one byte collision 00 and one word collision 0008. P1696 descriptor threshold9; two pending slots and counter80 aging qualify the threshold. No new native execution or separate defect count for previous A/B analogue. Next native timeout/P1696 and repeated producer scheduling, full shutdown-to-rekey. Parallel 05269854 ADC/CCD untouched. No firmware/calibration/CI/hardware changes. S01 OPEN.
- **Path:** docs/en/s01-family-c-reset-shutdown.md#producer-scheduling-stale-continuation-and-timeout-readback--s01-family-c-07-2026-12-04
- **Evidence commit:** e6ac1812bdcf363cd059558d07314a64b0ef5d2f
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/RAM-DELTA-08
- **ROM:** See original scope and pinned references
- **Architecture:** CPU16
- **Level:** Historical Markdown evidence index import; no new execution or defect count
- **Scope:** [Machine-readable mass source inventory](https://github.com/DDex89/neon-sbec3-firmware/blob/eedffc305922c0ae7f56be86641baa18e9ed756e/docs/en/05269854-ram-delta.json): 877 reference port names classified, 32 existing,165 strict read/write context matches,156 additional context matches,481 different,43 insufficient direct sites. [RAM update](https://github.com/DDex89/neon-sbec3-firmware/commit/03add4c20b8f033479e880aa596f08a1892ebbfe) imports 165 inherited aliases,205 explicit names total. Five-instruction normalized source windows with masked local labels; strict subset also matches bank/nearest label and read/write presence (RMW counts as both), excludes selected ambiguous owners/record prefixes and collisions. Not full semantic, CFG, byte-lane, computed-reference or alternate-Z proof. EN/RU RAM maps, catalogue and reference index updated through abd5a64e8ad52adc8485708858d75a587855fd28. Remaining 680 reference names and full native 2048-byte 854 RAM export; prior four-ROM inventory unchanged. No new native execution, ASM regeneration, firmware/calibration/XDF/CI/hardware changes. S01 OPEN.
- **Path:** docs/en/05269854-ram-delta.json
- **Evidence commit:** eedffc305922c0ae7f56be86641baa18e9ed756e
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/S01-FAMILY-C-08
- **ROM:** See original scope and pinned references
- **Architecture:** CPU16
- **Level:** Historical Markdown evidence index import; no new execution or defect count
- **Scope:** [Native failure qualification and early rekey](https://github.com/DDex89/neon-sbec3-firmware/blob/f0178be00f14920ce33b5d533be1a8c08a0845f3/docs/en/s01-family-c-reset-shutdown.md#native-failure-qualification-and-early-rekey--s01-family-c-08-2026-12-04): exact Family C ROM hashes checked. 1042 selected read-timeout transactions, EEPROM array deliberately unchanged: 6 direct false confirmations and 10 after second timeout (word flag6 cleared before CMPB; retry checks only high byte); 1026 remaining pending reports. 96 write-enable failure attempts in eight 12-attempt sequences, P1696 matures at ninth with available slot1/2, not with both occupied or per-attempt aging. Two repeated OutputTestEeprom chains reproduce 0009=00 redirected to 000A=B5, two native EepromReadByte clear controls correct. [Executed fault runner](https://github.com/DDex89/neon-sbec3-firmware/blob/71291c179c4c8e013d6a5637371561b8e956b7e6/tools/stock_family_c_eeprom_fault_audit.py) blob 2d5fc6bdbbb6e708f9be51c3944c2572f721c4b5. Two uninterrupted early-rekey trajectories from seeded admission to first Main, actual checksum/save/RESET, 298774/298721 instructions, saved sums0024/0020, warm4AB5 SP F:87FE. [Executed rekey runner](https://github.com/DDex89/neon-sbec3-firmware/blob/6bcd46356219bf66780457c0d1da733e0bbc7264/tools/stock_family_c_rekey_audit.py) blob 12583d900a9b233c1f3411f0bce9babeacd88395. Synthetic immediate peripheral readiness, rekey at first hold, heaters bypassed by native branch. Initial retry oracle corrected and ADC-not-ready exploratory runs excluded. Natural Main producers, prolonged shutdown, interrupted writes, hardware timing open. No firmware/calibration/CI/hardware changes. S01 OPEN.
- **Path:** docs/en/s01-family-c-reset-shutdown.md#native-failure-qualification-and-early-rekey--s01-family-c-08-2026-12-04
- **Evidence commit:** f0178be00f14920ce33b5d533be1a8c08a0845f3
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/RAM-LANES-09
- **ROM:** See original scope and pinned references
- **Architecture:** CPU16
- **Level:** Historical Markdown evidence index import; no new execution or defect count
- **Scope:** [Full static SRAM byte-lane inventory](https://github.com/DDex89/neon-sbec3-firmware/blob/a1d3e1318d4cd9eab736d712f2209252d3a30330/docs/en/05269854-ram-lanes.json): 2048 offsets,1277 with direct Z references including word lanes,11069 occurrences,771 without direct reference (not free). Corrected reference namespace: 877 dictionary entries include43 outside SRAM;834 SRAM names. 197 reference offsets previously named,18 additional matched normalized owner-block aliases,327 lane-signature candidates,292 lane deltas. [RAM dictionary](https://github.com/DDex89/neon-sbec3-firmware/commit/afd1598dc2db8a62b38f4e96ccd5a86dd4876b29) now223 names (215 reference,8 target-specific);619 remaining reference SRAM aliases. EN/RU maps, catalogue and reference index updated through c9b136ff9048739243490cd1c58e072cfd7730f3. Source-only, assumed Z base, normalized local branch targets, no native instruction/indirect/CFG/physical ownership proof. Existing four-ROM native map unchanged. No ASM regeneration, firmware/calibration/XDF/CI/hardware changes. S01 OPEN.
- **Path:** docs/en/05269854-ram-lanes.json
- **Evidence commit:** a1d3e1318d4cd9eab736d712f2209252d3a30330
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/S01-FAMILY-C-09
- **ROM:** See pinned source
- **Architecture:** CPU16
- **Level:** Concurrent published evidence index; not independently rerun
- **Scope:** [Prior SRI restart reconciliation and Family C delta](https://github.com/DDex89/neon-sbec3-firmware/blob/5db822e24d076a4db86f4e3900cd92226c7a8141/docs/en/s01-family-c-reset-shutdown.md#sri-restart-delta-and-shared-ring-scratch--s01-family-c-09-2026-12-04): reuse 256 previously qualified paired A/B cold/warm SRI checks, no rerun. Both hash-verified Family C images: 128 selected native RESET branches with supplied old/new/mixed ring words, 48/64 cold publications differ from first word, warm retains seeded SRI. 128 separately invoked next SRI requests, 16 completed-rollover repeat cases. Six invalid-ring selected controls: clear Scratch8.0 reports P1697/no write; stale bit allows 0002=0101; actual independent NvInit ring search sets bit then SriMileageStore invalid-ring queues same write without P1697 (both ROMs, no injected bit in latter chain). No natural Main or electrical persistence claim. [Executed runner](https://github.com/DDex89/neon-sbec3-firmware/blob/bf58bd8f52c00d5793da91081f871deabe33d200/tools/stock_family_c_sri_restart_audit.py) verified exact blob 6fa7f6c1725d92b221309a86d6674a45def0d60e. Remaining software: intervening Scratch8 owners, actual Main reachability, prolonged shutdown. Physical interruption/brownout durability deferred HIL. No firmware/calibration/CI/hardware changes; S01 OPEN.
- **Path:** docs/en/s01-family-c-reset-shutdown.md#sri-restart-delta-and-shared-ring-scratch--s01-family-c-09-2026-12-04
- **Evidence commit:** 5db822e24d076a4db86f4e3900cd92226c7a8141
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/OPTIONS-XDF-10
- **ROM:** See pinned source
- **Architecture:** CPU16
- **Level:** Concurrent published evidence index; not independently rerun
- **Scope:** [Expanded XDF](https://github.com/DDex89/neon-sbec3-firmware/commit/1f3a8d977ff22b76462250cafa182f1310e4b712): 10->37 items; original 10 nodes unchanged, 27 reviewed flags at 11 ROM addresses,18 raw bits set. All 27 masks have direct single-bit source branches. [Bits](https://github.com/DDex89/neon-sbec3-firmware/commit/67a7409195b16b6f0a416766822566cb426f132d), [scalars](https://github.com/DDex89/neon-sbec3-firmware/commit/da94bea924f4c38247ed37301706aabb55e8686c), [generator option metadata](https://github.com/DDex89/neon-sbec3-firmware/commit/dea04bcc7aed31a42f699c25f3c439b1d2952709): ROM-specific port dictionary, no borrowed DOHC names. Source and structural metadata checks in-session, not native generator/stock_xdf_options --check/xdfcheck/TunerPro execution. Old 314 coverage warning historical; residual not remeasured. EN/RU README, image/TunerPro notes, catalogue, reference index updated through 1f88ca0bac236c24b412604d472adcd45f31219f. Owner-approved XDF metadata expansion only, no stock ASM/FLASH/calibration-value/CI/hardware changes. RAM-LANES-09 residual deferred per subsystem; global S01 remains OPEN, this supporting task does not advance Stock-first stage. Next table/constant classification and exact-ROM validation.
- **Evidence commit:** 1f3a8d977ff22b76462250cafa182f1310e4b712
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/CAL-DELTA-12
- **ROM:** 05269854
- **Architecture:** CPU16
- **Level:** Static generated source candidate inventory
- **Scope:** Static inventory: 319 regular table headers in each ROM source; 175 normalized call-list/shape candidates (90 equal data,81 different,4 unknown),85 call-list matches with changed shapes,59 address-only/ambiguous. Four documented -0C relocations;206 table candidates carry reference axis/value metadata. 696 scalar entries:695 same direct first-operand mnemonic multiset,1 delta;194 matched with explicit reference unit. No inferred units promoted, no native execution, stock values/ASM/XDF/CI unchanged; S01 OPEN. Next consumer and layout review against scratch XDF 351 entries. Catalogue af325faaf854b69d1b89d57aa3ba4f649d1a9964.
- **Path:** docs/en/05269854-calibration-delta.json
- **Evidence commit:** a0b54e5b243a2ddd7806d0ea5cc1b1bab8a806ab
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/CAL-SEMANTICS-13
- **ROM:** 05269854
- **Architecture:** CPU16
- **Level:** Static source context and layout; reused exact-ROM relocation evidence
- **Scope:** Static consumer and layout audit:319 paired regular tables,289 strict normalized lookup contexts,225 reference unit candidates,94 changed extents,101 equal data in matched group. All 30 residual tables have immediate LDX in both sources with shared selectors or longer chains. 690 strict scalar matches; five BITA/B sites recovered after scanner exclusion, 031D remains delta;194 strict unit candidates. Four relocated curve annotations added (8->12), pressure raw. Published XDF raw/kPa row-label inconsistency and 10 flag40 zero-as-256,4 flag10 step,21 flag20 signed formats require explicit review. Existing exact-ROM XDF validation reused; scratch XML unavailable, no new native execution. No ASM/FLASH/stock values/published XDF/CI changes. S01 OPEN. Next qualify selectors, units and exact scratch generation. Catalogue c235b458e1586318c57fc7997fbffa50adfb9485; inventory 55a8d0fcbdeb4b11037110e50ffcfac5d52cb79a; annotations 0a7afb6b507cec9cd36951df953943a3cc8e9e7a.
- **Path:** docs/en/05269854-calibration-semantics.md
- **Evidence commit:** a1e8d2c7cc1a3e0dc47422c112fe9e71425d0479
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/S01-RING-REUSE-10
- **ROM:** See original scope
- **Architecture:** CPU16
- **Level:** Concurrent published evidence index; not independently rerun
- **Scope:** [Cross-revision validity initialization](https://github.com/DDex89/neon-sbec3-firmware/blob/35448f0c77eacac7bbf1c7751ef2565bd319a40f/docs/en/s01-family-c-reset-shutdown.md#cross-revision-ring-validity-initialization--s01-ring-reuse-10-2026-12-04): source pin 8b575001f66e7d0b440e528c0ce696c5a465eb2f. Six 60-line RingFindLatest bodies, relocated-label comparison: C both and D AH identical; E AI, F 190AC and G 017AA replace CLRB with CLRW Scratch8 before CLRE, factory precedent clears validity. A/B representative and 854 inline scanner clears EepromData/Scratch0, different validity test. Three untracked siblings not independently compared. Prior AH ring indirect-domain result assumes intact scratch; reuse A/B prior tests, no new execution. C IdleControl/IdleStateFlags clears Scratch8 then can set bit0 on SensorFaultFlags.5; CrankFuel conditionally overwrites word later before phase80. NvInit-to-SRI direct witness not automatic natural persistence. Cold Reset all reviewed C-G stores returned E without Carry check; independent caller boundary. Next natural owner/IRQ ordering and negative-control delta, not re-run common matrices. Mandatory reuse gate established at register head. No firmware/calibration/CI/hardware changes; S01 OPEN.
- **Path:** docs/en/s01-family-c-reset-shutdown.md#cross-revision-ring-validity-initialization--s01-ring-reuse-10-2026-12-04
- **Evidence commit:** 35448f0c77eacac7bbf1c7751ef2565bd319a40f
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/CAL-SELECTORS-14
- **ROM:** 05269854
- **Architecture:** CPU16
- **Level:** Bounded static selector CFG and source arithmetic; reused existing exact-ROM evidence
- **Scope:** 30 residual LDX selector rows traced by bounded static CFG; 46 X-preserving Lookup paths per ROM, matching terminal class multisets in all 30; no unresolved/bound exits, not feasibility proof. Lookup2D 151/151 normalized source lines match; 04887051 full offset diff reused. Ten flag40 tables, two actual zero knots $1A33/$1E86 with explicit unity handling; four flag10 step; 21 flag20 signed,15 with negative knots. Common digital MAP formula min(255,floor((244*ADC+5596)/256)), 256 input model; physical kPa transfer unqualified. Eight annotations added,12->20. No repeated native tests, scratch XML unavailable, no fresh xdfcheck/TunerPro, no ASM/FLASH/stock values/published XDF/CI changes; S01 OPEN. Next sensor transfer/remaining signed units and exact scratch generation. Catalogue 8fad3b3c9c6e573178b01b4d37e63ff3a44c8a02; selector c9279a082c3e7c26b26fb20e5e13db8536dacd65; formats d405c5656fd91da214765ff1fb9f4c4377d9a8fc; annotations 7530fcc573eccbb2f86bc8daa328edbb8df40c64.
- **Path:** docs/en/05269854-calibration-selectors.md
- **Evidence commit:** 40b225333f3a138b4bc9dc7542229ceefb7ad504
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/CAL-UNITS-15
- **ROM:** 05269854
- **Architecture:** CPU16
- **Level:** Source-derived diagnostic conversion and signed consumer review; reused native evidence
- **Scope:** Mode01 PID05/0F confirms internal temperature raw-128 C (diagnostic clips below -40); PID0B model round(105*scaled/256) kPa, nominal Family A round(raw/2.428) differs 52/256 by at most 1 kPa; diagnostic source $0269 not yet proven live MAP. PID0C word/8 RPM, PID0E signed byte/2 degrees. Thermistor cold/hot payloads identical; battery alternate curve raw. All 21 signed tables reviewed and annotated (15 negative stock knots); 3 temperature curves added,20->44 tables. 194 scalar unit candidates inventoried,190 numeric windows,4 symbolic residual, SRAM/direct separation pending. Physical pressure/voltage and rate units pending; no bulk scalar promotion. Existing native evidence reused; no fresh native/xdfcheck/TunerPro run, scratch XML unavailable; no ASM/FLASH/stock values/published XDF/CI changes; S01 OPEN. Inventory f0cd02e79615e8e647a39a7040343b03c58677e8; annotations 7d2014f812a88f47a95aad27ac7041c3ab48c0cf. Catalogue 4cf270b3d0a22411973689566978a0cdf6cb250a.
- **Path:** docs/en/05269854-calibration-units.md
- **Evidence commit:** 69bc1aff4aacad958788dce0574d67349609bf94
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/SHUTDOWN-REKEY-04
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** exact stock native Reset/Main/shutdown/rekey with modeled inputs and devices
- **Scope:** Exact-stock CPU16 model from cold Reset and MainLoop with 48 IC1 captures. Cancellation control, early key return, ADC at/below threshold and bounded ADC stall. Three paths published two validated retained RAM checksums, passed 64 rekey polls and reached warm MainLoop. ADC code 61 took one conversion; code 60 took three and set the fault flag. Stuck CCF0 gave 256 polls at IPL 7 without SWSR writes. Early key return held $F8008.5 through first MainLoop and retained BARO $5F; both completed ADC paths stored scaled startup MAP $81.
- **Path:** docs/catalogue/05269854.md
- **Evidence commit:** 70794a9e115dcbfc2692a243d2296e0617479ff6
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** eight-call admission with running input and GPT-flag early exit; ordinary EEPROM/SRI producer, queued write/readback and restart; fault aging and ordinary ASD relay sequence; watchdog expiry and physical retention qualification

### SBEC3-stock/05269854/SHUTDOWN-BRANCHES-05
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** exact stock native cold admission and IC1F hold-exit rekey with modeled inputs
- **Scope:** Exact-ROM cold Reset with quiet crank left $F8363=$FF and qualified shutdown in eight calls. Continuous 800 rpm after 16 accepted IC1s left $F8363=$00 and qualified in twenty. At 33936 hold polls TFLG1=$5B with IC1F set and IC3F clear; stock exited to $0D436 while key was still off and IPL 7. Both paths bypassed ADC and reached warm MainLoop retaining $F8008.5 and BARO $5F rather than fresh scaled MAP $81.
- **Path:** docs/catalogue/05269854.md
- **Evidence commit:** b12c2f011b1e59bdaaedb831ab3feca944de5eaa
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** eight-call path after prior running and independent IC3F hold exit; ordinary EEPROM/SRI producer, queued write/readback and restart; fault aging, ordinary ASD sequencing and watchdog expiry

### SBEC3-stock/05269854/CAL-SCALARS-16
- **ROM:** 05269854
- **Architecture:** CPU16
- **Level:** Source direct-producer and independently hash-verified exact ROM byte/metadata checks
- **Scope:** 194/194 direct scalar readers resolved, including four symbolic rev limits and bit-test sites; 89 same-offset indexed occurrences excluded. 10 existing,45 new strict ECT/IAT or EngineRpm direct producer qualifications (30 tempc,14 rpm32,1 rpmw),139 remaining unit review. Original 131072-byte ROM fetched from ReCore pinned 93e9658b, SHA-256 independently recomputed matches aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38. All 194 stock bytes extracted, no overlap with 319 regular spans. 45 scalars added,15->60 dictionary entries; $403E ten-point battery temperature curve added,44->45 tables. Diagnostic MAP $0269 from RJURR0_L ReadAnalogInputs, distinct from filtered/limp live $032B. Exact curated metadata check 45/45 table headers/extents,49 non-bit scalars,27 flags (18 set),no scalar/table overlap,projected121 nodes vs37 published. Not generated XML, no native CPU16/xdf.py/xdfcheck/TunerPro run; no firmware, calibration values, ASM, published XDF, CI or hardware changes; S01 OPEN. Reader inventory eb90221f459bd7eefdbe899e4d991766a5552977; ROM check 94335681b76a9ef4c92e5c5fcdf18c078ccefc2a; annotations d401a2ff5ff3acaef02ab69110cbb3d5f1b96c97; admission 2e89a05f18980c18dfa962a01ff5ee1a4f867472. Catalogue d820aec27c639f1d23460f14d7612291c9459aa5.
- **Path:** docs/en/05269854-calibration-scalars.md
- **Evidence commit:** 8051f97c0ff8c2eb4995699a2fd9d06281b8b8e9
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/SRI-VSS-06
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** exact-ROM VSS ISR, native foreground schedule and reset with modeled QSPI/EEPROM
- **Scope:** The exact SOHC ROM accepted native VSS vector $43 from a supplied edge near the $F8032 boundary. From $FFFE it reached $FFFF without a request. From $FFFF it latched $F830E.2, waited for Main phase $80, programmed a word, verified both bytes and refreshed the ring. Six completed writes across nominal and rollover trajectories. Warm rekey retained $0304/$0000; a fresh cold Reset from the same device loaded slot 0 ($0301/$FFFD). The next VSS edge requested $0305 at $00 for the normal ring and repeated $0000 at $06 after rollover. A separate VSS edge at IPL 7 exited the shutdown hold via IC3F and reached warm MainLoop with retained BARO.
- **Path:** docs/catalogue/05269854.md
- **Evidence commit:** b9fb95a7ac2667ec7b91d28ca6c5cfbe3ef177c3
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** P1696/P1697 admission and aging, pending writers and split/readback/interruption boundaries; ordinary ASD sequencing and eight-call shutdown after prior running; watchdog expiry and physical EEPROM durability

### SBEC3-stock/05269854/CAL-XDF-17
- **ROM:** 05269854
- **Architecture:** CPU16
- **Level:** Separate generated research XML and independent exact-ROM metadata/cell readback; native tools pending
- **Scope:** Separate curated research XDF 121 nodes (45 tables,49 constants,27 flags) from published 37;84 additions, all37 original IDs preserved,33 structurally unchanged,4 fuel/spark MAP y-label axes unified to stock-derived raw counts. Re-fetched XML independent JS readback against previously hash-verified identical exact ROM blob: unique IDs/titles121,1306 non-flag data bytes,27 masks (18 set),zero errors/warnings, no duplicate/overlap; exact addresses,widths,counts,strides,sign,formulas and values checked. Not native xdf.py/xdfcheck/TunerPro, not flash-ready, no 351-node broad generation. Stock discovery stops at calls/14 instructions and ordinary metadata only decorates found tables; likely $403E omission requires targeted follow-up. 139 residual scalar candidates unchanged. No published XDF,ASM,FLASH,calibration values,generator code,CI or hardware changes; S01 OPEN. Candidate b58a1155de08af10a5258e2c888e625f511f3490; readback 848b24b1907a1764fec285a16e4c89a820dc2160. Catalogue 0c55d8b0b303d34b21417c480d533f51b77429dd.
- **Path:** docs/en/05269854-curated-xdf-review.md
- **Evidence commit:** bc840c527bef9a92794de5c5d5b7199b2bef002f
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/S01-RING-CALLERS-11
- **ROM:** 05007038, 05293148AA, 05269833AH, 05269833AI, 05293190AC, 05032017AA (scope per cited evidence)
- **Architecture:** CPU16
- **Level:** static source analysis; no new native execution
- **Scope:** six bank0 blobs, 18 direct calls, shared Reset/NvInit/NvUpdate contracts; distinct ring bases recorded. On no pair, slot-zero E is published by Reset and NvInit even on reported failure; source-derived unsigned maximum can prefer FFFF across rollover with valid predecessor. Conditional arithmetic only, actual domain/reachability and native traces pending. No new native tests or defect count; S01 OPEN. Next all-bank Scratch8 alias/IRQ and natural Main ownership, native callers and prolonged shutdown.
- **Path:** docs/en/s01-family-c-reset-shutdown.md
- **Evidence commit:** 6b52d59df7a5dc1283d32b64a4c330564ec2f250
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/S01-RING-OWNERS-12
- **ROM:** 05007038, 05293148AA, 05269833AH, 05269833AI, 05293190AC, 05032017AA (scope per cited evidence)
- **Architecture:** CPU16
- **Level:** static source analysis; no new native execution
- **Scope:** lexical direct symbolic Scratch7/8/9 destination scan across 20 bank files, six ROMs. Common additional owner ObdFaultProcess saves Y in Scratch8; D-G MisfireFaultRecord clears and conditional MisfireFaultLookup sets bit0 and writes Scratch9. Not natural last-writer or complete indirect/IRQ proof. Reuse C 16 native rollover repeats, AH scoped domains, C early rekey and 256K CheckPowerDown comparison; no repeat. Remaining targeted schedule/IRQ and prolonged no-rekey, native D-G and G persistence delta. No new native execution or defect count; S01 OPEN.
- **Path:** docs/en/s01-family-c-reset-shutdown.md
- **Evidence commit:** af6c260be851fd55799c45fd3623d41c4dd9d294
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/S01-RING-SCHEDULE-13
- **ROM:** 05007038, 05293148AA, 05269833AH, 05269833AI, 05293190AC, 05032017AA (scope per cited evidence)
- **Architecture:** CPU16
- **Level:** static source analysis; no new native execution
- **Scope:** all six direct foreground sequences IdleControl -> CrankFuel -> ObdMonitorMain -> conditional SriMileageStore -> NvUpdate. MisfireFaultRecord present also in C, but lacks reviewed D-G Scratch8/P0700 preservation sequence; correction to OWNERS-12 scope. AH conditional freeze-frame/counter gates documented; not proof of last writer or native reachability. Reused FCC scheduler methodology, stock ISR/AH and ReCore references; DinoFuel scope distinct. No new native execution, defect count or firmware changes. S01 OPEN.
- **Path:** docs/en/s01-family-c-reset-shutdown.md
- **Evidence commit:** cda5da12d3285c2b1d6491cc22c6f21ed4f65ef8
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/S01-RING-ADMISSION-14
- **ROM:** 05007038, 05293148AA, 05269833AH, 05269833AI, 05293190AC, 05032017AA (scope per cited evidence)
- **Architecture:** CPU16
- **Level:** static source analysis; no new native execution
- **Scope:** post-monitor call sequences C vs AH/AI/F vs G; representative direct bodies C/AH/G have no selected Scratch7/8/9 symbolic or exact 00F7..9 literal references, not transitive exclusion. Phase80 and SRI EEPROM/VSS/P1697 admission gates reviewed. Remaining helper, dispatch, alias and IRQ edges explicitly scoped. No new native execution or defect count; S01 OPEN.
- **Path:** docs/en/s01-family-c-reset-shutdown.md
- **Evidence commit:** 9590c6a6f9ae8be4aeb7080d328696af2d6d3cc8
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/S01-RING-HELPERS-15
- **ROM:** 05007038, 05293148AA, 05269833AH, 05269833AI, 05293190AC, 05032017AA (scope per cited evidence)
- **Architecture:** CPU16
- **Level:** static source analysis; no new native execution
- **Scope:** representative C/AH/G lexical helper inventory 70 fragments/41 computed write hits (raw, not complete CFG); corrected C BusRpmHold false dispatch successor after RTS. Selected Lookup3D and Blend16 stack writes and G seven Sub_16466 call sites are frame-local under intact ABI/stack; FaultListAdd ranges and ReportFault unsigned descriptor-offset domains exclude F80F8 under stock Z. Shared tails, other aliases and IRQ/native admission remain open. Reuse prior C native controls, no new native execution or defect count. S01 OPEN.
- **Path:** docs/en/s01-family-c-reset-shutdown.md
- **Evidence commit:** ac439de7d4967d863f886e816f467468529bcf4f
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/S01-RING-IRQ-16
- **ROM:** 05007038, 05293148AA, 05269833AH, 05269833AI, 05293190AC, 05032017AA (scope per cited evidence)
- **Architecture:** CPU16
- **Level:** static source analysis; no new native execution
- **Scope:** CALLERS-11 scope expanded from 18 bank0 sites to 24 reviewed direct sites including six SRI calls. RingFindLatest uses Scratch0 traversal count; ObdRecordFlags clears and leaves 0D in both C ROMs, 10 in D-G. Reuse AH diagnostic PIT evidence HIGH-RPM-TIMER-05/06; conditional competing consumer, not accepted SRI IRQ or new confirmed defect. E/F/G clear Scratch8 only. Targeted native admission, remaining aliases and prolonged Shutdown open. No new machine execution, firmware/calibration/XDF/CI/hardware changes. S01 OPEN.
- **Path:** docs/en/s01-family-c-reset-shutdown.md
- **Evidence commit:** dc6ce3237fc8ad25b84a9a32a12936b98a99c4d5
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/S01-RING-TAILS-17
- **ROM:** 05007038, 05293148AA, 05269833AH, 05269833AI, 05293190AC, 05032017AA (scope per cited evidence)
- **Architecture:** CPU16
- **Level:** static source analysis; no new native execution
- **Scope:** six pinned bank0 sources; normalized Lookup3D/Lookup3DNorm and Interpolate8 match within C and D-G groups. Interpolate8 has no explicit memory destination or further call; private frame writes reused from HELPERS-15, LookupResult equates F8627 (C), F8C5D (D-G) independently checked. Selected edge excluded as direct Scratch0/7/8/9 alias under intact stack/stock Z; other tails and IRQ/native reachability open. AJ not included. No new native execution, defect count or firmware/calibration/XDF/CI/hardware change. S01 OPEN.
- **Path:** docs/en/s01-family-c-reset-shutdown.md
- **Evidence commit:** fd6da4cca2ba0f15ed8cdfe5a4f186738affa9af
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/S01-RING-LAST-WRITER-18
- **ROM:** 05007038, 05293148AA, 05269833AH, 05269833AI, 05293190AC, 05032017AA (scope per cited evidence)
- **Architecture:** CPU16
- **Level:** static source analysis; no new native execution
- **Scope:** six source tables, 26 possible OBD descriptor pointers per ROM, C both 12/26 with Y bit8=1, AH/AI 13/26, F 11/26, G 7/26. STY Scratch8 writes high byte to F80F8, hence pointer bit8 (not pointer parity) determines Scratch8.0. Both validity states are possible at the reviewed conditional writer; no probability, proof of natural admission, actual last writer or new defect count. Selected native phase80 controls, later aliases/IRQ and prolonged shutdown open. AJ outside scope. No native execution or production changes; S01 OPEN.
- **Path:** docs/en/s01-family-c-reset-shutdown.md
- **Evidence commit:** 49f8bd8c0121b4b949b8824921b90377ce226f8f
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/CAL-DISCOVERY-18
- **ROM:** 05269854
- **Architecture:** CPU16
- **Level:** static source analysis; no new native execution
- **Scope:** Both EepromReadByte return branches preserve X/XK under normal stack/control flow. Bounded lexical predecessor scan of 340 symbolic lookup calls (189/151 banks) found two cross-call immediate pointer candidates, both 403E; not exhaustive computed/indirect discovery. 16 raw MAP/BARO scalar threshold domains at 20 reader sites (11 MAP/5 BARO), 123 other residual reviews; all 139 require final unit disposition. Known ordinary 319 + curated 45, overlap44, union320, 275 absent from curated. 121 research nodes unchanged. No new native xdf.py/xdfcheck.py/TunerPro/CPU16 or fresh hash; no generator/ASM/FLASH/calibration/XDF/CI/hardware changes. S01 OPEN. Next exact-ROM-scoped generator remedy and native regression, special/computed pointers and derived units.
- **Path:** docs/en/05269854-calibration-discovery.md
- **Evidence commit:** 9b23f91b1a41d4cde7f121f1620cb296dc468da1
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/S01-RING-LAST-WRITER-19
- **ROM:** 05007038, 05293148AA, 05269833AH, 05269833AI, 05293190AC, 05032017AA
- **Architecture:** CPU16
- **Level:** static source analysis; no new native execution
- **Scope:** six OBD sources and equates, five late OBD routine spans plus FreezeFrameSelect/Store/Clear. 90 revision-specific record-clear byte destinations and 30 status candidates resolved from stock table pointers; selected direct/decoded indexed writes exclude Scratch0/7/8/9 under normal Z/index/stack. C vs AH/AI/F vs shifted G domains documented; AH-only FreezeFrameSelect data fragment remains undecoded. MisfireFaultRecord successors, remaining alias edges and actual phase80/IRQ last writer open. Reuse 854 SRI-VSS-06, CAL-DISCOVERY-18 and FCC RUNNING-HEATER-31 as separate evidence. No new native tests, defect count or production changes. S01 OPEN.
- **Path:** docs/en/s01-family-c-reset-shutdown.md
- **Evidence commit:** 6a487e7c0c0a2d7dd0665f591f3f4456afdb333c
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/EEPROM-FAULT-07
- **ROM:** 05269854
- **Architecture:** CPU16
- **Level:** selected exact-ROM native execution, modeled peripheral/seeded predicates (parallel owner's evidence)
- **Scope:** selected P1696/P1697 fault aging and queue controls; free pending slot matures P1696 at nine reports, occupied or individually aged slots do not; immediate P1697 suppresses repeated SRI. Cold Reset through two consecutive phase80 SRI events shows other monitor faults occupying both slots; paired SRI/OutputTestEeprom requests serialize in both orders under supplied output-test predicate. Modeled EEPROM/QSPI, supplied VSS boundary and output-test predicate; natural predicate, other producers, ASD, watchdog and physical durability open. No transfer to C/D as native evidence; S01 OPEN.
- **Path:** docs/catalogue/05269854.md
- **Evidence commit:** 1b59e18aec4ae88d440bfa46a5d8cd8f91f7bdca
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/S01-RING-LAST-WRITER-20
- **ROM:** 05007038, 05293148AA, 05269833AH, 05269833AI, 05293190AC, 05032017AA
- **Architecture:** CPU16
- **Level:** static source and opcode analysis; no new native execution
- **Scope:** six source/equate sets, ClearFaultHistoryAndCurrentState bounded 71 C/79 D-G bytes and direct leaf clear domains exclude Scratch0/7/8/9. MisfireFaultRecord 90 table rows /180 row/destination pairs, all computed byte domains disjoint; C has no selected Scratch8 write, D-G admitted clear sets bit0 solely by whether P0700-triggered MisfireFaultLookup is called (conditional, not natural phase80 witness). AH six-byte fragment decoded as CLRB/TBYK/LDAA $00,Y, unreachable in reviewed ordinary entry; AH conditional branch differs from AI, not confirmed functional defect. Native Main/IRQ, AH read-path delta, residual cold/rollover and shutdown open. No new native execution or production changes. S01 OPEN.
- **Path:** docs/en/s01-family-c-reset-shutdown.md
- **Evidence commit:** f8722f898dc2cfc2368ab56e4db88aff4c4286f6
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/ASD-KEYOFF-08
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** native ASD, QSPI command and post-running key-off/rekey with modeled inputs
- **Scope:** Exact-ROM 28 native ASD threshold and eight feedback controls. Checksum-mismatch Reset commands both relays off and keeps them off without crank. A delayed 800 rpm waveform accepts 64 IC1 captures, enables both via the first PAI sync, and the stock foreground sets off after 24 half-wraps. After prior running, key-off at natural RefPeriod high 3 or 4 qualifies in 20 or 8 calls. Both prepare FFFF and reach warm rekey. The eight-call rekey primes and withdraws the command at foreground count 58 without another crank edge.
- **Path:** docs/catalogue/05269854.md
- **Evidence commit:** a6c98759c74ab30ad2c0903409b000f0da85f8b0
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** other EEPROM producers and split/readback/interruption boundaries; watchdog expiry and additional calibrated ASD operating paths; physical feedback and relay timing

### SBEC3-stock/05269854/EEPROM-BOUNDARY-09
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** native foreground split/producer controls and supplied EEPROM outcomes
- **Scope:** Exact 05269854 native MainLoop: split request 0097=4AB5 programs one byte, readback leaves flags 10 and the mixed marker 4A5A. With the residual flag, the next selected OutputTestEeprom or FuelTrimAdjustStore request uses stale B5 at 000A or 0091. An intervening stock EEPROM read restores the intended 0009 or 0090 command. Five timeout controls return D=0008/C=1; two clear requests without persistence or P1696 reporting and three enter ReportFault. Four supplied SRI restart outcomes distinguish a complete word from old or single-byte data. Six selected debounce controls distinguish verification deferral from cleanup with current P1696.
- **Path:** docs/catalogue/05269854.md
- **Evidence commit:** 14cc9f9cd6baa9cbbf2e10d98268986775dafe54
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** ordinary admission of output-test and fuel-trim repair; other EEPROM writers; watchdog expiry and physical interrupted-write durability

### SBEC3-stock/S01-RING-IRQ-16-HANDOFF
- **ROM:** 05007038, 05293148AA; seven-ROM comparison including scoped 05269834AJ
- **Architecture:** CPU16
- **Level:** independently rerun supplied static methodology; no independent checker implementation, native execution or HIL
- **Scope:** Archived static source and ROM comparison; seven independently matched ROM hashes, six independently reproduced in-memory byte-identical builds, scoped AI/AJ comparison, C IRQ/SCI/IC1 and 14 decoded internal targets. Manifest and source pin verified; original ROM checks and supplied static scripts independently rerun. Reuse RING-IRQ-16 and MAIN-23/24 without additional native count. S01/B03 OPEN.
- **Path:** docs/en/s01-family-c-reset-shutdown.md
- **Evidence commit:** 5aadd00abd2cab94494adf7d15f31420f215ca9f
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** actual IRQ admission and ordering; computed IC1 and QSPI effects; natural Main and full Shutdown; physical EEPROM interruption

### SBEC3-stock/S01-RING-CCD-PIT
- **ROM:** 05269833AH, 05269833AI, 05293190AC, scoped 05269834AJ
- **Architecture:** CPU16
- **Level:** independently rerun supplied static methodology plus selected nominal stock instruction-model execution; no autonomous IRQ timing or HIL
- **Scope:** Reported 384 schedule words, 18 entries per ROM, 196608 arithmetic checks, 44/45/45 fixed and 11 indexed PIT write sites per ROM; IRQ4/IRQ2 23/10, 25/10, 25/10 fixed sites, scoped receive/clear and AI/AJ comparison. Source pin and manifest verified; original ROM and supplied static checks independently rerun; no new native execution or HIL. Reuse MAIN-24 and HIGH-RPM-TIMER-04. S01/B03/B04 OPEN.
- **Path:** docs/en/s01-ring-ccd-pit.md
- **Evidence commit:** c28c8f1556204bba680dd3a95d66821cd22777ac
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** actual post-RTI IRQ ordering and natural Main; remaining IRQ2/foreground receive; full Shutdown and physical hold-up

### SBEC3-stock/05269854/EEPROM-PRODUCERS-10
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Scope:** 14 direct request-bit writers in ten routines. Native throttle input advances the retained cam-clear tally across warm rekeys. Third eligible cycle writes and verifies 000F=00. Scheduled SRI completes before the selected cam request. Directed SRI occupancy consumes that cycle’s cam-clear opportunity without replacing the queued SRI request. In a supplied post-dispatch state, ASD queues 000C before OutputTestEeprom queues 0097.
- **Path:** docs/catalogue/05269854.md
- **Evidence commit:** 50cabc5569cbb8a29c79859fb768b85a902c6f15
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** cam correction learning, remaining producers and external diagnostic dispatch; watchdog expiry and physical durability

### SBEC3-stock/05269854/CAM-LEARN-11
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Scope:** Selected CamCrankRelation admission and CamCrankMeasure thresholds were verified on exact ROM. Native IC1 traces with supplied permission and a seed of 105 qualify sample 3E at count 106. BatteryTempInputs reads 0099 and clears the queued cam write before service in one trace. A five-millisecond waveform shift permits programming before the same read cancels verification. A later sample queues the same byte again and verifies it. The occupied-slot control preserves the prior request.
- **Path:** docs/catalogue/05269854.md
- **Evidence commit:** 97ecf8927a7edcf5193c3e6ccc923e2a385d254c
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** unseeded cam learning and remaining EEPROM predecessors; watchdog expiry and physical durability

### SBEC3-stock/S01-CCD-RECEIVE-MAIN
- **ROM:** 05269833AI, 05293190AC, 05269834AJ
- **Architecture:** CPU16
- **Level:** Static source/exact ROM plus selected original CPU16 instruction-model execution
- **Scope:** AI/F/AJ, 12/12 selected instruction-model calls to original CcdReceive with supplied ready state and ordinary A/C status. Empty, each single buffer and both ready per ROM. Both-ready consumes $F89A8 before $F89A2. AI/F scoped 108 fixed write sites and three indexed clears per body miss RING scratch; AI/AJ receive body byte-identical. IRQ acceptance, continuous Main, conditional helper writes, Shutdown and HIL remain open. S01/B03/B04 OPEN.
- **Path:** docs/en/s01-ring-ccd-pit.md#selected-foreground-ccd-receive-on-ai-f-and-aj--2026-12-05
- **Evidence commit:** 2b9cded038990d6295fbd0b4fd3ada3a7540db28
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/S01-CCD-RECEIVE-IRQ2
- **ROM:** 05269833AI, 05293190AC, 05269834AJ
- **Architecture:** CPU16
- **Level:** Selected original CPU16 instruction-model composition
- **Scope:** AI/F/AJ original ROMs, 18/18 selected histories, 27 Irq2Dispatch and 18 CcdReceive calls. Original IRQ2 handler publishes ready bits and CcdReceive consumes them on the same CPU state. Normal completion, acceptance, checksum rejection, both-ready order and preservation after secondary rejection checked. No writes to RING scratch. Actual hardware IRQ admission, continuous Main and Shutdown/HIL remain open. S01/B03/B04 OPEN.
- **Path:** docs/en/s01-ring-ccd-pit.md#selected-irq2-to-foreground-ccd-receive-composition--2026-12-05
- **Evidence commit:** 7e32752418c327a4faa80731e12961bfeded8718
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/CAM-ACCUM-12
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Scope:** Directed tests on the exact 05269854 ROM execute native cam learning with initial EEPROM $00 and $FF. One sample establishes the reference and 106 further samples qualify $3E for programming, verification and refresh of $F8490. Existing $3E suppresses learning under the same inputs. In a separate continuous 800 rpm run from Reset, the fixture supplied only the elapsed counter at 7 modeled seconds. Stock foreground code set permission and accepted captures reached 65 stable samples at 17 seconds. The observed trace had no EEPROM command yet. An otherwise identical run without the supplied elapsed counter reached 17 modeled seconds with $F810B=$05, coolant $FD, permission clear and zero samples. The complete cam learning drive from Reset with a native elapsed counter remains open. During shutdown, holding CCF0 clear kept the exact ROM at $0D40C through the modeled 62.5 ms internal watchdog deadline without any more service writes, checksum publication or entry to key-wait. The ready control left the ADC poll before that deadline.
- **Path:** docs/catalogue/05269854.md
- **Evidence commit:** 677d33c86d48f3a773311c1df0c67abc17ff338d
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** cam learning from Reset with the elapsed counter produced entirely by firmware; remaining EEPROM predecessors and wider interruption controls; watchdog reset delivery, post-reset state and physical behavior

### SBEC3-stock/S01-CCD-RECEIVE-BYTES
- **ROM:** 05269833AI, 05293190AC, 05269834AJ
- **Architecture:** CPU16
- **Level:** Selected original CPU16 instruction-model composition
- **Scope:** AI/F/AJ original ROMs: 18/18 selected instruction-model histories, 81 IRQ4 body, 27 IRQ2 dispatch and 21 CcdReceive calls. Original code accumulates supplied bus bytes, publishes readiness after completion, then consumes frames on the same state. Checks cover dual-ready order, checksum rejection, primary buffer reuse and no RING workspace writes. Prior prepared-buffer executions excluded. Autonomous IRQ admission, bus timing, continuous Main and Shutdown/HIL remain open. S01/B03/B04 OPEN.
- **Path:** docs/en/s01-ring-ccd-pit.md#selected-ccd-byte-receive-through-foreground-consumption--2026-12-05
- **Evidence commit:** b379d92d9efe2f799c55bf4b55d810e12e55664e
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/CAM-WATCHDOG-13
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Scope:** In the continuous 800 rpm trace, supplying only the elapsed counter at seven modeled seconds allowed native foreground admission and IC1 accumulation. At 25 seconds the ROM had accepted 107 samples including the reference, reached the stability count of 106, programmed $000F=$3E once, verified it and refreshed $F8490=$3E. The trace recorded no canceled request. After the observed watchdog service deadline, a directed internal Reset with key-on available, retained SRAM and fresh modeled peripherals reaches the first native MainLoop. The retained checksum word from the interrupted path yields the cold marker $4AB6. A control with only the correct checksum supplied takes the warm marker $4AB5 under the same modeled watchdog cause. Neither modeled restart read RSR before MainLoop. In the run with no supplied elapsed counter, the 25-second checkpoint read $F810B=$08 and coolant $FD, with permission clear and zero samples. Full admission and learning in that run remain open.
- **Path:** docs/catalogue/05269854.md
- **Evidence commit:** a573cd7d5900382517bd40cedeca8f710739926a
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** full cam drive without supplying the elapsed counter; remaining EEPROM predecessors and interruption controls; watchdog reset with key-off held and physical timing and retention

### SBEC3-stock/S01-CCD-RECEIVE-MAIN-SLICE
- **ROM:** 05269833AI, 05293190AC, 05269834AJ
- **Architecture:** CPU16
- **Level:** Selected original CPU16 instruction-model foreground slice
- **Scope:** AI/F/AJ hash-verified originals: 21/21 new foreground slices reuse 18 histories to reach CcdReceive and return from BusEepromWrite through the actual stock Main selector. AI/AJ caller bytes match. Three earlier controls without supplied QSPI completion reach the selector after 1660 modeled instructions per ROM and show an SPCR2 write. No repeat counts for IRQ4/IRQ2. Actual IRQ admission, QSPI completion, continuous Main and Shutdown/HIL remain open. S01/B03/B04 OPEN.
- **Path:** docs/en/s01-ring-ccd-pit.md#selected-ccd-caller-slice-in-stock-main--2026-12-05
- **Evidence commit:** ad4bbd49e0a8b81099648a98c5b9ebd07ee0ad12
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/WATCHDOG-KEYOFF-14
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Scope:** After a directed watchdog reset with key-off held and the actual interrupted SRAM carried forward, the exact ROM reached cold MainLoop ($4AB6) and re-entered qualified shutdown after eight foreground checks with no new crank edges. In the ready ADC branch, it published the shutdown checksum, cleared the six modeled output words, set PORTC.4, and continued ordered $55/$AA service while waiting for key-on. Applying key-on took 64 rekey polls and reached warm MainLoop ($4AB5). Keeping CCF0 clear instead reached a second modeled deadline after 74,890 ADC polls without service, checksum publication or entry into key-wait. The continuous 800 rpm cam replay without supplied RAM state reached 49 modeled seconds with elapsed byte $0F, coolant byte $FD, permission clear and zero samples. The elapsed admission threshold is $13. The full learning drive without a supplied elapsed counter remains open.
- **Path:** docs/catalogue/05269854.md
- **Evidence commit:** 6d6fad08f2c37afa518697b7d679a7dc818adce4
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** complete cam learning without supplied elapsed counter; remaining EEPROM predecessors and interruption boundaries; physical watchdog reset, SRAM retention and output timing

### SBEC3-stock/S01-CCD-MAIN-QSPI-READ
- **ROM:** 05269833AI, 05293190AC, 05269834AJ
- **Architecture:** CPU16
- **Level:** Selected original CPU16 execution with read-only QSPI fixture
- **Scope:** AI/F/AJ manifest-matched originals, 30/30 selected QSPI-read-to-CCD Main runs across five conditions and two scan rows. 12 supplied-completion cases update the background destination. EEPROM busy, software QSPI ownership and missing SPIF preserve the destination. Missing SPIF shows 255 polls and the timeout flag. CCD foreground still completes. No EEPROM programming; actual QSPI/IRQ timing, continuous Main, Shutdown and HIL remain open. S01/B03/B04 OPEN.
- **Path:** docs/en/s01-ring-ccd-pit.md#selected-background-qspi-read-before-ccd-main--2026-12-05
- **Evidence commit:** 58b283f62a900f8ac067bee72586ae40d0d0cb80
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/CAM-TRIM-15
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Scope:** The 800 rpm replay starts from cold Reset with synthetic EEPROM $000F=$00 and modeled CKP/CMP and sensor inputs. The fixture supplies no elapsed, permission or stability values. At 57 modeled seconds elapsed is $12 and permission is clear. At 65 seconds the stable count is 43; at 73 it is 96. By the 81-second checkpoint the ROM took 107 samples including the initial reference, reached count 106, programmed $000F=$3D once, verified D=$3D5A with carry clear and refreshed $F8490=$3D. No pending cam request was canceled in this replay. At count 106 the previous sample sets the payload and range check. A fresh Reset reloads the programmed correction in independent directed controls. Selected internal FuelTrimAdjustStore inputs qualify mode, complement and occupied-slot checks, single-byte repair, readback and cold restart. With both signature bytes initially invalid, the foreground writes $0090=$19 and $0091=$87. BatteryTempInputs reads $0099 after the first $0091 program and before verification. The stock code repeats $0091, verifies it and applies trim $2A. A three-phase offset keeps that read away from the pending write, so each byte programs once. With a cold restart immediately after the first program, the modeled EEPROM reloads $19 and the previous $0091; reasserting the selected mode writes only $0091=$87.
- **Path:** docs/catalogue/05269854.md
- **Evidence commit:** 4b0dafb7aff484e5268c45008eab086f6c3da942
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** remaining EEPROM writer predecessors including normal entry into the directed trim mode; wider interruption and device persistence outcomes; hardware confirmation for the replay and watchdog timing

### SBEC3-stock/S01-KEYOFF-ADMISSION-256K
- **ROM:** 05269833AI, 05269834AJ, 05293190AC, 05032017AA
- **Architecture:** CPU16
- **Level:** Selected original CPU16 execution with supplied key and QSPI state
- **Scope:** AI/AJ/F/G manifest-matched originals: 168/168 selected CheckPowerDown histories through the pre-ChecksumCheck boundary (132 confirmation, 16 countdown, 20 QSPI gate). Verified 8/20-call threshold and retained countdown, 32 consecutive key-off reads, early key-on cancel and QSPI release/no-release controls. The 300-instruction held-busy trace takes zero confirmation samples. Prior MAIN-26 abstract cases excluded. Checksum execution, output disable, EEPROM, prolonged hold, rekey, continuous Main and HIL remain open. S01/B03/B04 OPEN.
- **Path:** docs/en/shutdown-256k-audit.md#selected-key-off-admission-on-four-256-kib-roms--2026-12-05
- **Evidence commit:** 4ebd2f0590bf003892f3649298cdc4c4aea88a30
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/TRIM-BOUNDARY-16
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Scope:** Directed fuel-trim repair of $0091 separates device contents, verification and the live RAM mirror. A cold restart before the program dispatch reloads the incomplete signature. After successful device programming, cold restart reloads the complete signature both before and after firmware verification, while the uninterrupted RAM mirror only updates when EepromWriteQueue runs. Discarding the program gives D=$002A, carry clear and one P1696 report, leaves the old descriptor through Reset and leads to one successful new program after writes are accepted. A verification timeout following a retained program gives D=$0008, carry set and one P1696 report. A cold restart reloads $87, and if the running fixture makes the device ready before queue refresh, the RAM mirror reloads $87 without a second program.
- **Path:** docs/catalogue/05269854.md
- **Evidence commit:** e953fbb763a48319d043b6de255d9e6b708bdd0c
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** normal entry into trim mode and other EEPROM producer predecessors; physical behavior under interrupted EEPROM programming; wider modeled interruption cases outside trim repair

### SBEC3-stock/S01-SHUTDOWN-OUTPUT-OFF-256K
- **ROM:** 05269833AI, 05269834AJ, 05293190AC, 05032017AA
- **Architecture:** CPU16
- **Level:** Selected original CPU16 execution with supplied key and QSPI completion
- **Scope:** AI/AJ/F/G manifest-matched originals: 8/8 selected CheckPowerDown runs through ChecksumCheck, output-disable commands and QSPI wait, stopping at the first PowerInputHold call. Original FLASH checksum matches independent modulo-256 sums. Six injector and seven driver words clear. Supplied third-poll SPIF and no-SPIF timeout both reach the hold call; the timeout sets the QSPI error flag. Earlier admission histories excluded. Hold execution, retention/EEPROM, warm rekey and actual IRQ/HIL remain open. S01/B03/B04 OPEN.
- **Path:** docs/en/shutdown-256k-audit.md#selected-shutdown-checksum-and-output-disable--2026-12-05
- **Evidence commit:** fbbf8e84cf08e0fbf9105685e3d0e313eced73a6
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/CAM-BOUNDARY-17
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Scope:** With initial modeled EEPROM $000F equal to $00 or $FF, cold Reset reloads the old cam correction before a pending command is dispatched. After successful programming it reloads $3D both before and after verification, while the uninterrupted RAM mirror stays old until queue refresh. Discarding the program produces verify D=$005A or $FF5A, carry clear and one P1696 report. Reset still reloads the old byte, and the next complete CamCrankMeasure with the supplied input requests a retry that succeeds. A verification timeout after programming produces D=$0008, carry set and one P1696 report, while a fresh Reset reloads $3D. Restoring the modeled response before queue refresh loads $3D into live RAM without a second program, and the next complete measurement leaves the request clear.
- **Path:** docs/catalogue/05269854.md
- **Evidence commit:** b933f3d922943d88acbbb6bd3e026098da938c95
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** remaining EEPROM writer predecessors and interruption cases beyond trim and cam; physical watchdog timing, SRAM retention and EEPROM persistence

### SBEC3-stock/05269854/CAM-WARM-18
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Scope:** Five directed cam-write outcomes feed into the native 05269854 early key-return path with a modeled EEPROM. Each takes eight foreground checks to qualified shutdown, three hold polls and 64 rekey polls, publishes both checksums and reaches warm MainLoop with marker $4AB5. EepromReadInit reloads $3D after a verified write, a programmed write awaiting verification at key-off, and a programmed write with a prior verification timeout. When programming was discarded, it reloads the prior $00 or $FF. The RAM mirror is zero at entry to EepromReadInit in each warm reset; the permission and stability count are clear at MainLoop. No additional program occurs in any key cycle.
- **Path:** docs/catalogue/05269854.md
- **Evidence commit:** 43d0c10a7f5e6e8c4577969449f25cdfa370aaff
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** other EEPROM writer predecessors and wider interrupt and reset conditions; physical retention, reset delivery and board timing

### SBEC3-stock/S01-SHUTDOWN-HOLD-256K
- **ROM:** 05269833AI, 05269834AJ, 05293190AC, 05032017AA
- **Architecture:** CPU16
- **Level:** Selected original CPU16 execution with supplied key and capture-flag state
- **Scope:** AI/AJ/F/G manifest-matched originals: 28/28 instruction-model holds and exit controls. Four complete traces each observe 130320 key reads, paired watchdog service and 25 GPT checks. Selected key-on, IC1F and IC3F exits retain SystemFlags00A.5 at the shared post-hold gate; uninterrupted completion clears it. A supplied OC2F permits another short window. Later hold entry states are supplied for isolated controls. Hardware power/time, actual capture and IRQ admission, EEPROM/retention and warm rekey remain open. S01/B03/B04 OPEN.
- **Path:** docs/en/shutdown-256k-audit.md#selected-shutdown-hold-and-early-exit--2026-12-05
- **Evidence commit:** 20e3c6bd1a72cc5191a7f404aa70a4317f87baf0
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/S01-SHUTDOWN-REKEY-GATE-256K
- **ROM:** 05269833AI, 05269834AJ, 05293190AC, 05032017AA
- **Architecture:** CPU16
- **Level:** Selected original CPU16 execution with supplied key samples
- **Scope:** AI/AJ/F/G manifest-matched originals: 276/276 selected post-hold CPU16 histories take the early key-on route to the software Reset entry. Verified 64 fresh confirmations after an interruption, both retained-RAM checksum publications and stock off-time/fuel sender thresholds. G has zero EngineOffTimeMin. No EEPROM programming in the exercised path. Reset execution, first warm Main, other post-hold paths and HIL remain open. S01/B03/B04 OPEN.
- **Path:** docs/en/shutdown-256k-audit.md#selected-post-hold-retained-state-and-rekey-gate--2026-12-05
- **Evidence commit:** 4a64c68a08ea9d84292cf708e8dd1fb222421ad3
- **Owner:** DDex89/neon-sbec3-firmware

### SBEC3-stock/05269854/CAL-DISCOVERY-77
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** published supporting evidence reconciliation
- **Scope:** Reconciled the published consolidated status through CAL77. Canonical and curated XDF files contain 37 and 121 entries respectively. The isolated full research generation is historical evidence and its strict geometry gate remains FAIL. CAL77 verified six current artifact blob pins and added no functional execution. Historical Lookup2D stock correspondence remains blocked at the CAL63 provenance gate. Fifty one-byte records still await physical qualification. Windows/TunerPro qualification is deferred until after S01.
- **Path:** docs/en/05269854-calibration-discovery-77.md
- **Evidence commit:** 2a7737dd741cd38ea4b537e201f3c48982db5a84
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** strict full research XDF geometry; Lookup2D stock provenance; physical metadata and deferred Windows/TunerPro qualification

### SBEC3-stock/05269854/CAM-CLEAR-19
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Scope:** Native throttle input and warm key cycles produce the three cam-clear votes on the exact 05269854 ROM. When the third-vote program is discarded by the EEPROM model, the native verify compares the previously stored correction, reports P1696 once, and the tally is already consumed. Repeated throttle input during that key cycle causes no additional request. After warm rekey the prior correction remains and three fresh key-cycle votes complete the clear. Separate modeled verification-timeout controls after retained and discarded programming show that the timeout result does not establish whether the zero byte persisted. A fresh reset and the restored descriptor refresh both observe the actual stored byte.
- **Path:** docs/catalogue/05269854.md
- **Evidence commit:** 443f7d9afa8c28fd87615e26b569e6d2b9f24ce8
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** remaining EEPROM writer predecessors and interruption cases; physical EEPROM durability and board timing

### SBEC3-stock/05269854/CAL-DISCOVERY-87
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Scope:** Consolidated published support through CAL87. CAL84 and CAL85 provide stable-ID crosswalks for the 424 research definitions. CAL87 reports all canonical and curated ordinary-table axis identities retained, 1792 modeled decimal-rounding cases and 11/11 consistency assertions passing. Actual TunerPro tie policy and physical units remain unqualified. Historical full research strict geometry remains FAIL, no new native ECU execution in CAL87.
- **Path:** docs/en/05269854-calibration-discovery-87.md
- **Evidence commit:** 804af3afbc053940aba680dd3c234df2c558ce55
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** strict full XDF geometry; physical units and actual TunerPro behavior

### SBEC3-stock/B04-OFFLINE-SYNTHETIC-REPLAY-20261206
- **Architecture:** Independent offline synthetic host components (Python)
- **Level:** Published offline synthetic regression and owner-host repeat; independent documentary and arithmetic reconciliation
- **Scope:** Consolidates existing December 6 evidence already in RESEARCH_REGISTER.md, STOCK_S01_WORKLIST.md and stock shutdown audit. Four suites and seven pinned files: 2,742 histories, 47,232 assertions PASS. Owner Windows Python 3.14.3, exit 0; reported suite and predicate totals independently reconciled. Not a new execution in this reconciliation and no new unique coverage credited. No stock ECU execution, integrated behavior, real timing or physical qualification. B03/B04/S01 OPEN; physical qualification separate.
- **Path:** validation/nominal_2026-12-06/b04_owner_windows_offline_replay.json
- **Moved to:** DDex89/neon-sbec3-firmware:research/validation/nominal_2026-12-06/b04_owner_windows_offline_replay.json
- **Evidence commit:** 3fd964e7d2e5e03b19c91ff438fba0c832fbbc03
- **Owner:** DDex89/ECU-Test-Bench
- **Open:** Fixture-specific independent replay outside this package; Integrated producer and observation behavior; Target-specific functional qualification; Physical qualification

### B04-AH-DIAG-MODE-20261210
- **ROM:** 05269833AH Family D, 262144 bytes
- **Architecture:** CPU16
- **Level:** Owner native offline selected model execution; coordinator independently verified published runner/log SHA-256, component Git blobs and count reconciliation; not rerun
- **Scope:** 2048 isolated diagnostic cases / 18432 instructions; 1024 continuous local initialization slices / 58112 instructions; 256 independent calibration-branch cases / 256 instructions. Total 3328 selected cases, 76800 modeled instructions, exit 0. The log field watchdog_writes counts all MMIO writes: 4096 total = 2048 watchdog + 2048 other port writes, derived from runner assertion; not 4096 watchdog writes. No complete Reset or First Main trajectory, no physical timing, no stock ECU hardware execution. The prior 24-ID local evidence index is not admitted or aggregated here.
- **Path:** docs/en/b04-ah-diag-mode-2026-12-10.md
- **Evidence commit:** a8b7c7e9922921c53adbe38619f5bcf3039e6c9d
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Full ordinary startup continuity and First Main; Matched AH EEPROM and ordinary startup/IRQ environment; B03/B04/S01 remain OPEN; physical DEFERRED

### B04-FOUR-RESET-RETENTION-20261210
- **ROM:** 05269833AI / 05269834AJ / 05293190AC / 05032017AA, original 256 KiB images
- **Architecture:** CPU16
- **Level:** Owner native offline selected Reset-retention model execution; coordinator independently verified published runner/log SHA-256, component Git blobs, ROM identity strings and log totals; not rerun
- **Scope:** 96/96 selected early Reset retention cases, 368256 modeled instructions, 71040 checksum byte reads, Python 3.13.5, exit 0. Per-ROM 24 cases, 92064 instructions and 17760 reads. Owner report distinguishes 64 matching-sum and 32 mismatch cases. Supplied synthetic initial RAM, not an actual shutdown snapshot. No complete reset, EEPROM, physical timing, IRQ or First Main claim. AJ canonical identity follows digest rather than misleading local filename; separate AJ source unavailable per owner. Prior 276 rekey histories and eight guarded-entry smoke runs reused; overlapping prefix not additional entry coverage.
- **Path:** docs/en/b04-four-reset-retention-2026-12-10.md
- **Evidence commit:** 79a52d62a5c006c94b7b5ddd7a2e32afe7589e96
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Full shutdown-to-First Main continuity; Matched EEPROM and qualified startup/peripheral environment; B03/B04/S01 OPEN; physical DEFERRED

### SBEC3-stock/05269854/CAL-DISCOVERY-19
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** Historical static source inventory; candidate prepared
- **Scope:** 22 additional ordinary tables (142 bytes), known union 342; 42 pressure candidates digitally classified; 133 final-unit dispositions pending at publication. Previous ROM digest reused; no full native generator or CPU16 execution. Historical snapshot, not a current gate transition. S01 OPEN.
- **Path:** docs/en/05269854-calibration-discovery-19.md
- **Evidence commit:** ba408a68a05dd9ddd4867fb10ce0705b5f001fe2
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Native generation and geometry; Physical units and residual inventory

### SBEC3-stock/05269854/CAL-DISCOVERY-20
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** Historical source model and isolated copied-function tests
- **Scope:** 71 additional scalar qualifications; 132/194 review addresses; five special tables, known union 347. 1280 source-model checks and seven isolated copied-function Python cases, not a full repository run. Prior digest reused. Historical snapshot, not a current gate transition. S01 OPEN.
- **Path:** docs/en/05269854-calibration-discovery-20.md
- **Evidence commit:** b77373755aab157674b6e113822029eaa30a00ac
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Full native generation/check at publication; Physical metadata

### SBEC3-stock/05269854/CAL-DISCOVERY-21
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** Historical static and source-model evidence
- **Scope:** Five raw grids (54 payload bytes); 39 separate read-only diagnostic lists. 133/194 reviewed addresses including ten existing; 61 final-unit dispositions pending. Source-model comparison 262144 cases, 2538 differences; no runtime equivalence claim. Union 347 unchanged; prior digest reused. Historical snapshot, not a current gate transition. S01 OPEN.
- **Path:** docs/en/05269854-calibration-discovery-21.md
- **Evidence commit:** 1971154c452f31120aa6f72938ccdcc33e914eab
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Actual generated geometry at publication; Physical units and residual source review

### SBEC3-stock/05269854/CAL-DISCOVERY-22
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** Historical source model and metadata review
- **Scope:** 512 modeled event-counter cases, zero mismatches; actual cadence pending. 256 nominal ADC arithmetic cases; distinct producers not physically equated. Eleven additional nominal scalar qualifications; 144/194 reviewed, 50 physical dispositions pending. Union 347 unchanged; prior digest reused. Historical snapshot, not a current gate transition. S01 OPEN.
- **Path:** docs/en/05269854-calibration-discovery-22.md
- **Evidence commit:** 15e36302ae156e8f063606f3da7613d4e8146f6c
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Actual cadence and physical sensor transfer; Full native generation/check at publication

### SBEC3-stock/05269854/CAL-DISCOVERY-23
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** Historical exact-ROM digest and isolated geometry tests
- **Scope:** 194/194 digital dispositions, including ten existing, 134 prior numeric and 50 retained raw pending physical evidence. Report records fresh ROM SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38 (131072 bytes, known-answer controls); not rehashed in this reconciliation. 24/24 isolated Python geometry cases including 22 negatives; no full module/ROM generation or CPU16 replay. Union 347 unchanged. Historical snapshot, not a current gate transition. S01 OPEN.
- **Path:** docs/en/05269854-calibration-discovery-23.md
- **Evidence commit:** 23640136115c70c945959322a08c4b3ee237fc35
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Full native scratch generation and independent XML coverage at publication; Physical units

### SBEC3-stock/05269854/CAL-DISCOVERY-24
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** Historical read-only geometry reconciliation
- **Scope:** 347-table inventory, 7189 bytes including 6454 payload; curated XML 121/121 elements (45 tables, 49 constants, 27 flags), effective stride equivalence. 139 additional reviewed definitions not automatically editable. Physical correlation plan unexecuted; full native generator/checker/TunerPro not run. Historical snapshot, not a current gate transition. S01 OPEN.
- **Path:** docs/en/05269854-calibration-discovery-24.md
- **Evidence commit:** 71299cb44180a180129bbd774a19cd4fca5f46f3
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Actual generated geometry at publication; Physical units and remaining source review

### SBEC3-stock/05269854/CAL-DISCOVERY-25
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** Historical static screening and isolated native Python checker tests
- **Scope:** Four helpers classified, 18 candidate sites screened, two separate read-only candidates totaling 19 bytes; table union 347 unchanged. 19/19 isolated checker tests including 16 negatives. Actual full/curated XDF not tested with new checker at publication; no CPU16 execution. Historical snapshot, not a current gate transition. S01 OPEN.
- **Path:** docs/en/05269854-calibration-discovery-25.md
- **Evidence commit:** 8e64d36f59e6139fe01014cfab98769c95e29e0f
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Actual generated full/curated geometry at publication; Physical metadata and remaining source review

### SBEC3-stock/05269854/CAL-DISCOVERY-26
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** Published historical evidence; scope and limitations retained
- **Scope:** Static source and published XML readback; 45/45 curated geometry. Adjacent selector candidate, no new editable admission. ROM not rehashed; persistence and full native generation open. Historical snapshot only. S01 OPEN.
- **Path:** docs/en/05269854-calibration-discovery-26.md
- **Evidence commit:** 5a490674cbb48e6b07d2ef1742e5ab73c4c39018
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Current release and physical qualification not established by this historical record; Retain strict geometry failure where applicable

### SBEC3-stock/05269854/CAL-DISCOVERY-27
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** Published historical evidence; scope and limitations retained
- **Scope:** Exact committed isolated geometry regression 19/19 PASS (3 positive,16 negative); resolves exact-run gap of CAL25, not additive unique tests. Candidate span nonoverlap against prior inventories. Actual native full/curated XDF and persistence open at this stage. Historical snapshot only. S01 OPEN.
- **Path:** docs/en/05269854-calibration-discovery-27.md
- **Evidence commit:** b312cc0d442f93bedf7485e6956cf6ee4923a6c5
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Current release and physical qualification not established by this historical record; Retain strict geometry failure where applicable

### SBEC3-stock/05269854/CAL-DISCOVERY-28
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** Published historical evidence; scope and limitations retained
- **Scope:** Historical fresh exact ROM SHA reported. Isolated 65536-case source-model range test; not CPU16 or actual reachability. Three read-only structures,27 bytes,347 table union unchanged. Physical/lifecycle open. Historical snapshot only. S01 OPEN.
- **Path:** docs/en/05269854-calibration-discovery-28.md
- **Evidence commit:** ba47d8e03d46f5db6b4c609f130188fc59fb71eb
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Current release and physical qualification not established by this historical record; Retain strict geometry failure where applicable

### SBEC3-stock/05269854/CAL-DISCOVERY-29
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** Published historical evidence; scope and limitations retained
- **Scope:** Documentary inventory 583 spans/8175 bytes,169653 pairs without intersection;347 geometries,6454 cell addresses,194 scalar rows,3 direct-index rows and 39 list headers reconciled. Prior digest reused; no native full generation or new editable admission. Historical snapshot only. S01 OPEN.
- **Path:** docs/en/05269854-calibration-discovery-29.md
- **Evidence commit:** dae88e9b982028cca12ad7bbb93843dc9f66fdbb
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Current release and physical qualification not established by this historical record; Retain strict geometry failure where applicable

### SBEC3-stock/05269854/CAL-DISCOVERY-30
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** Published historical evidence; scope and limitations retained
- **Scope:** Static curated XML metadata:121 items,135 axes,94 numerical definitions/139 embedded components,121 category references valid. Prior inventory unchanged; no native replay or retention proof. Historical snapshot only. S01 OPEN.
- **Path:** docs/en/05269854-calibration-discovery-30.md
- **Evidence commit:** ec5e67b9fa4482e24d6fd27f7b52d8e8ebd47243
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Current release and physical qualification not established by this historical record; Retain strict geometry failure where applicable

### SBEC3-stock/05269854/CAL-DISCOVERY-31
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** Published historical evidence; scope and limitations retained
- **Scope:** Static/ROM readback: zero seed vector and stock conditional seed-copy inactive; not whole routine inactivity. Prior SHA reused; reset,persistence,retention open. 583 spans unchanged. Historical snapshot only. S01 OPEN.
- **Path:** docs/en/05269854-calibration-discovery-31.md
- **Evidence commit:** 712ab3faf552ab894c9dad61417f979fe190fb3d
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Current release and physical qualification not established by this historical record; Retain strict geometry failure where applicable

### SBEC3-stock/05269854/CAL-DISCOVERY-32/33
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** Published historical evidence; scope and limitations retained
- **Scope:** Combined report:37 canonical IDs retained in curated; coverage 6/347 and45/347. Geometry regression19/19 repeated; envelope synthetic13/13 PASS. Actual published XDF equivalent lexical checks PASS, native tests synthetic only. No new inventory admission. Historical snapshot only. S01 OPEN.
- **Path:** docs/en/05269854-calibration-discovery-32-33.md
- **Evidence commit:** 94ae0e58710b6ad34f999410404e66522a7677a8
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Current release and physical qualification not established by this historical record; Retain strict geometry failure where applicable

### SBEC3-stock/05269854/CAL-DISCOVERY-34
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** Published historical evidence; scope and limitations retained
- **Scope:** Native actual canonical XDF envelope PASS (37 items), subset geometry6/6 and966 cells. Repeated32/32 not additional unique checks. Full/curated actual native validation and ROM absent at this stage. Historical snapshot only. S01 OPEN.
- **Path:** docs/en/05269854-calibration-discovery-34.md
- **Evidence commit:** 3f667de09a946013dbd4733da70b1e26ae90f73d
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Current release and physical qualification not established by this historical record; Retain strict geometry failure where applicable

### SBEC3-stock/05269854/CAL-DISCOVERY-35
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** Published historical evidence; scope and limitations retained
- **Scope:** Historical fresh ROM hash; curated actual native45/45. Three scratch generation runs; final424 items,wrapper/envelope PASS,347/347 known geometry. Strict full geometry FAIL: one extra separately inventoried condition node; ancillary inputs not fully synchronized. No release or physical validation. Historical snapshot only. S01 OPEN.
- **Path:** docs/en/05269854-calibration-discovery-35.md
- **Evidence commit:** 88a2e49dccb2aba474d089a04053765bdb88c263
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Current release and physical qualification not established by this historical record; Retain strict geometry failure where applicable

### SBEC3-stock/05269854/CAL-DISCOVERY-36
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** Published historical evidence; scope and limitations retained
- **Scope:** 30/30 selected inputs synchronized; two byte-identical native scratch generations,424 items,wrapper/envelope PASS. Strict full geometry exit1,347/347 matched,zero missing/errors,one extra; no waiver. Repeats not unique. Historical snapshot only. S01 OPEN.
- **Path:** docs/en/05269854-calibration-discovery-36.md
- **Evidence commit:** 7beb0eecfee355e804a4634a873b8f16cb6c83c9
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Current release and physical qualification not established by this historical record; Retain strict geometry failure where applicable

### SBEC3-stock/05269854/CAL-DISCOVERY-37
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** Published historical evidence; scope and limitations retained
- **Scope:** Readback actual CAL36 generated/curated:121/121 shared embedded/formula/category metadata; two formatting and two numeric label differences,4 stable IDs,106 reassigned,11 absent. Strict FAIL preserved; no new generation. Historical snapshot only. S01 OPEN.
- **Path:** docs/en/05269854-calibration-discovery-37.md
- **Evidence commit:** ff5dc04276a10fd8d0ed69fc7f11e2a5323678f0
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Current release and physical qualification not established by this historical record; Retain strict geometry failure where applicable

### SBEC3-stock/05269854/CAL-DISCOVERY-38
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** Published historical evidence; scope and limitations retained
- **Scope:** Native rational label comparison52/52 per artifact; differences rounding. In-memory identity candidate424 keys,121 curated/37 canonical retained,303 new IDs,9/9 checks. No migration or new generation; strict FAIL. Historical snapshot only. S01 OPEN.
- **Path:** docs/en/05269854-calibration-discovery-38.md
- **Evidence commit:** 0eaf4c33195331ee909880e58966ec8a9beeb46d
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Current release and physical qualification not established by this historical record; Retain strict geometry failure where applicable

### SBEC3-stock/05269854/CAL-DISCOVERY-39
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** Published historical evidence; scope and limitations retained
- **Scope:** Read-only identity model423 keys excluding condition node,11/11 JS checks. Persistent reservations retain302 new IDs under extension/removal; stateless control shifts them. No production implementation or native replay; strict FAIL. Historical snapshot only. S01 OPEN.
- **Path:** docs/en/05269854-calibration-discovery-39.md
- **Evidence commit:** 253418a3778ae1b244786f8fbc004faff20056c0
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Current release and physical qualification not established by this historical record; Retain strict geometry failure where applicable

### SBEC3-stock/05269854/CAL-DISCOVERY-40
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** Published historical evidence; scope and limitations retained
- **Scope:** Pinned native identity model24/24 includes previous21;37 canonical/121 curated retained. Geometry/envelope19/19+13/13 repeated,curated45/45,full347/347 with extra and strict FAIL. No migration. Historical snapshot only. S01 OPEN.
- **Path:** docs/en/05269854-calibration-discovery-40.md
- **Evidence commit:** d525e1f759429d077824ff549d8a93da61be922b
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Current release and physical qualification not established by this historical record; Retain strict geometry failure where applicable

### SBEC3-stock/05269854/CAL-DISCOVERY-41
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** Published historical evidence; scope and limitations retained
- **Scope:** Native metadata readback and independent inventory:49/49 scalar spans,27 flags in11 bytes; five reviewed extra addresses nonoverlap. Supplementary union588 spans/8180 bytes,prior583 retained. Strict FAIL; no new generation/admission. Historical snapshot only. S01 OPEN.
- **Path:** docs/en/05269854-calibration-discovery-41.md
- **Evidence commit:** 8a347829da2a80f929b17ef3ee03fda2bbf9f6e8
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Current release and physical qualification not established by this historical record; Retain strict geometry failure where applicable

### SBEC3-stock/05269854/CAL-DISCOVERY-42/43/44
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** Published historical evidence; scope and limitations retained
- **Scope:** Combined report: opt-in research identity ledger/read-only verification,424 unique IDs,121 curated/37 canonical retained,byte-stable repeat. Integration17/17 PASS,56 prior regression checks repeated. Strict full geometry exit1 (347/347,one extra); no waiver. 39 list/347 table spans nonoverlap;139 scalar rows absent,50 physical pending. No generated XDF or ledger published. Historical snapshot only. S01 OPEN.
- **Path:** docs/en/05269854-calibration-discovery-42-44.md
- **Evidence commit:** fc42ddc127e5da02dfee7a26f9ba1f086e2f0cdb
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Current release and physical qualification not established by this historical record; Retain strict geometry failure where applicable

### B04-DEADTIME-E1-E3-NATIVE-20261211
- **ROM:** 05269833AH / 05269833AI / 05269834AJ / 05293190AC / 05032017AA, original 256 KiB owner images; AH excluded from E3
- **Architecture:** CPU16
- **Level:** Scoped owner native offline model PASS; coordinator verified all ten published manifest SHA-256 values and the three log totals; no rerun
- **Scope:** CalcDeadTime 5120 cases / 330516 modeled instructions; E1 80 / 768 (64 skips, 16 G synthetic I/O calls); E3 4096 / 370484 (AH excluded, 5120 lookups). Three separate isolated matrices, not continuous Reset trajectories. All owner exit codes 0; independently read three log totals; E1/E3 exit codes from qualification JSON. No private ROM bytes independently read, no physical qualification or observed timing. Exact published ZIP Git blob preserved; binary SHA-256 and CRC not independently rechecked. No new executions or additive unique coverage in this reconciliation.
- **Path:** docs/en/b04-deadtime-e1-e3-native-2026-12-11.md
- **Evidence commit:** 66a4324b3f756f8340cc3ec1ce3c58a90d7cb3e1
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** E2 intermediate startup acquisition; Continuous Reset composition and First Main; Matched EEPROM and peripheral/IRQ environment; B03/B04/S01 OPEN; physical DEFERRED

### B01-AB-PRIMARY-WARM-PASS-10
- **ROM:** 04887050 / 05293013AC
- **Architecture:** CPU16
- **Level:** Historical partial run; selected blocked cases subsequently PASS in 10A; exact recovered originals published
- **Scope:** Historical run 10 remains 4 PASS/4 BLOCKED; the four 05293013AC cases are closed for selected scope by 10A and the recovered 10A/09B ZIPs are available inside published recovery V2. Historical intake and limitations retained in group03ArchiveIntegration.historicalRecordBeforeIntegration. No new execution or physical qualification.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/README.md
- **Evidence commit:** fd181a0842dd73cf791cd8741fdccadbab2093a8
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Other earlier runner-history archives not included in recovery V2, if required; independent group 01 nested review; Diagnostic call provenance beyond selected later observations, physical persistence and B01/B02 qualification

### B04-E2-ADC-RAM-EQUIPMENT-20261211
- **ROM:** 05269833AI / 05269834AJ / 05293190AC / 05032017AA
- **Architecture:** CPU16
- **Level:** Scoped owner native offline slices PASS; 9/9 published manifest hashes and three log totals verified; no coordinator rerun; published binary ZIP integrity verified
- **Scope:** E2 final ADC 4096 complete +16 bounded waits / 64864 instructions; RAM 4096 / 146656; equipment 4096 / 106496. Owner logs all exit 0. Total 12304 reported separate row keys /318016 modeled instructions, not continuous Reset. Four original ROM identities pinned by owner; shadow ADC and directed RAM seeds; no physical timing or hardware. Published binary ZIP verified 2026-12-12: 58251 bytes, Git blob 708948e160130caeb7f84d6406b0264c26b30996, SHA-256 684c2a034021f937b2da29898e57feaa0a7d366cef95e00fb5c0c26da0570bdf; 10/10 CRC-32, 9/9 member SHA-256 versus published manifest PASS, embedded manifest byte-identical. No original local ZIP comparison.
- **Path:** docs/evidence/b04-e2-adc-ram-equipment-2026-12-11/README_E2.md
- **Evidence commit:** fd181a0842dd73cf791cd8741fdccadbab2093a8
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** E2 G-specific preceding call and optional acquisition gate; Intervening peripheral sequence and EEPROM-dependent portion; Continuous Reset composition, First Main, hardware; B03/B04/S01 OPEN

### B04-E2-SWITCH-STATE-20261211
- **ROM:** 05269833AI / 05269834AJ / 05293190AC / 05032017AA
- **Architecture:** CPU16
- **Level:** Scoped owner native offline PASS; manifest hashes and log keys/step sums independently reconciled; published binary ZIP integrity verified
- **Scope:** Directed state publication and SwitchBitsCollect; four retained-word states and all 256 flags per ROM. Independently seeded RAM; no same-instance join. Published binary ZIP verified 2026-12-12: 30068 bytes, Git blob 29d4b0acfc1d9c14831c8b9f1eba59dbda66eb99, SHA-256 cb5334e452a58aaf8f07ab72121d0c0393d0f63f4ac694871633546b8b16f215; 7/7 CRC-32, 6/6 member SHA-256 versus published manifest PASS, embedded manifest byte-identical. No original local ZIP comparison. No coordinator execution or private ROM rehash.
- **Path:** docs/evidence/b04-e2-switch-state-2026-12-11/README_SWITCH_STATE.md
- **Evidence commit:** 4db6bce28202f9c8c60df24aca984a6da569646c
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** G-specific preceding call and optional acquisition gate; EEPROM-dependent state, same-instance joins, timeout/fault behavior; AH not tested; continuous Reset, First Main, physical; B03/B04/S01 OPEN

### B04-E2-QSPI-SHADOW-20261211
- **ROM:** 05269833AI / 05269834AJ / 05293190AC / 05032017AA
- **Architecture:** CPU16
- **Level:** Scoped owner native offline PASS; manifest hashes and log keys/step sums independently reconciled; published binary ZIP integrity verified
- **Scope:** Intermediate QSPI with synthetic successful completion; initial oracle failure before any PASS retained. Independently seeded RAM; no same-instance join. Published binary ZIP verified 2026-12-12: 23404 bytes, Git blob 6ff4d4b674d26ca5c194e465d649ff92d93ea545, SHA-256 65b27619cd1baf5f00053c208337be7fed4f1be6af50f4baf604ec2ed44ec521; 9/9 CRC-32, 8/8 member SHA-256 versus published manifest PASS, embedded manifest byte-identical. No original local ZIP comparison. No coordinator execution or private ROM rehash.
- **Path:** docs/evidence/b04-e2-qspi-shadow-2026-12-11/README_E2_QSPI.md
- **Evidence commit:** 4db6bce28202f9c8c60df24aca984a6da569646c
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** G-specific preceding call and optional acquisition gate; EEPROM-dependent state, same-instance joins, timeout/fault behavior; AH not tested; continuous Reset, First Main, physical; B03/B04/S01 OPEN

### B04-E2-BATT-CONVERSION-20261211
- **ROM:** 05269833AI / 05269834AJ / 05293190AC / 05032017AA
- **Architecture:** CPU16
- **Level:** Scoped owner native offline PASS; independent manifest and raw log reconciliation; published binary ZIP integrity verified
- **Scope:** 1036 unique row keys and 113424 retired instructions verified from log; G 1024 conversion cases, four identical 256-point vectors, monotone descending raw words 3413..39663. Other three ROMs 12 branch-only cases. All nominal option paths skip optional acquisition. Six manifest SHA-256 matches; Published binary ZIP verified 2026-12-12: 23369 bytes, Git blob c845d7dc099ebcc75963e37cdaf0fb818dc66f3f, SHA-256 93c3af5ca3e38201f54aaf229f667d27737e087db55f7c1899dc49463e534ac1; 7/7 CRC-32, 6/6 member SHA-256 versus published manifest PASS, embedded manifest byte-identical. No original local ZIP comparison. No private ROM rehash or continuous producer join.
- **Path:** docs/evidence/b04-e2-batt-conversion-2026-12-11/README_E2_BATT_CONVERSION.md
- **Evidence commit:** 5cd7a6e73a212b12083c9964d0bb8e2e87a72433
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** EEPROM-dependent state; QSPI held/error paths; Alternative option branch, AH, same-instance joins, continuous Reset, First Main; B03/B04/S01 OPEN; physical DEFERRED

### B01-AB-PRIMARY-WARM-PASS-10A
- **ROM:** 05293013AC
- **Architecture:** CPU16
- **Level:** Original evidence published; group 03 local archive review and remote tree identity verified; independent coordinator nested review retained where applicable
- **Scope:** The original 10A ZIP, log and JSON are available inside published recovery V2, locally reopened by group 03. Four original blocked cases superseded by owner 10A PASS; no additive execution credit. Historical intake and limitations retained in group03ArchiveIntegration.historicalRecordBeforeIntegration. No new execution or physical qualification.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/PRIMARY-WARM-PASS-10A-intake.md
- **Evidence commit:** b53473f9b38bf8d51d66623151b1c21205e0be9e
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Independent group 01 nested archive review; B01/B02 remain OPEN

### B01-WARM-DTC-PROVENANCE-11B
- **ROM:** 04887050 / 05293013AC
- **Architecture:** CPU16
- **Level:** Original evidence published; group 03 local archive review and remote tree identity verified; independent coordinator nested review retained where applicable
- **Scope:** Original 11B ZIP available in published recovery V2; selected later confirmation and retention covered separately. Historical intake and limitations retained in group03ArchiveIntegration.historicalRecordBeforeIntegration. No new execution or physical qualification.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/B01-WARM-DTC-PROVENANCE-11B-intake.md
- **Evidence commit:** b53473f9b38bf8d51d66623151b1c21205e0be9e
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Independent group 01 nested archive review; Broader natural repeat admissions and retention outside selected later qualification

### B01-WARM-DTC-PROVENANCE-11C
- **ROM:** 04887051 / 05293014AC
- **Architecture:** CPU16
- **Level:** Original evidence published; group 03 local archive review and remote tree identity verified; independent coordinator nested review retained where applicable
- **Scope:** Original 11C and 09B ZIPs available in published recovery V2; selected later confirmation and retention covered separately. Historical intake and limitations retained in group03ArchiveIntegration.historicalRecordBeforeIntegration. No new execution or physical qualification.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/B01-WARM-DTC-PROVENANCE-11C-intake.md
- **Evidence commit:** b53473f9b38bf8d51d66623151b1c21205e0be9e
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Independent group 01 nested archive review; Broader natural repeat admissions and retention outside selected later qualification

### B04-E2-POSTREAD-20261211
- **ROM:** 05269833AI / 05269834AJ / 05293190AC / 05032017AA
- **Architecture:** CPU16
- **Level:** Scoped owner native offline PASS; coordinator verified six published manifest hashes and primary log totals; no rerun; published binary ZIP integrity verified
- **Scope:** 16384 isolated cases, 133120 retired instructions, 4096 comparator matches, 6144 increments, 64 wraps. Four ROMs, four RAM patterns, 256 byte values, four selected synthetic return classes; not full 16-bit domain. Exit 0. Original instruction execution after EEPROM call; synthetic inputs, no external EEPROM operation, physical I/O, same-instance lifecycle or AH qualification. Cumulative owner E2 34332 separate outcomes /1557200 instructions; not additive unique coverage. Published binary ZIP independently decoded and decompressed: 7/7 CRC-32, 6/6 member SHA-256 versus published manifest, embedded manifest byte-identical; whole ZIP SHA-256 calculated, no original local ZIP comparison.
- **Path:** docs/evidence/b04-e2-postread-2026-12-11/README_E2_POSTREAD.md
- **Evidence commit:** c1c27611af370f5a1e6a0342215c2caac6e066d6
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** EEPROM call and matched EEPROM state; Bounded QSPI hold/error behavior; Continuous E2 and Reset joins; B03/B04/S01 OPEN

### B01-DTC-LIFECYCLE-12A
- **ROM:** 04887050 / 05293013AC
- **Architecture:** CPU16
- **Level:** Original evidence published; group 03 local archive review and remote tree identity verified; independent coordinator nested review retained where applicable
- **Scope:** Original 12A ZIP available in recovery V2. Historical observation limits remain; later selected aging/freeze-frame evidence is in the published final 14C–14F package. Historical intake and limitations retained in group03ArchiveIntegration.historicalRecordBeforeIntegration. No new execution or physical qualification.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/B01-DTC-LIFECYCLE-12A-intake.md
- **Evidence commit:** cc53da665fe600459a1f2f1ab2938375316ca0db
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Independent group 01 nested archive review; Remaining aging/freeze-frame cases outside the selected 14C–14F matrix, external EEPROM persistence and remaining profiles; B01/B02/S01 OPEN

### B01-DTC-LIFECYCLE-12B
- **ROM:** 04887050 / 05293013AC
- **Architecture:** CPU16
- **Level:** Original evidence published; group 03 local archive review and remote tree identity verified; independent coordinator nested review retained where applicable
- **Scope:** Original 12B ZIP available in recovery V2; later selected aging/freeze-frame evidence does not qualify physical retention. Historical intake and limitations retained in group03ArchiveIntegration.historicalRecordBeforeIntegration. No new execution or physical qualification.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/B01-DTC-LIFECYCLE-12B-intake.md
- **Evidence commit:** cc53da665fe600459a1f2f1ab2938375316ca0db
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Independent group 01 nested archive review; Remaining aging/freeze-frame cases outside the selected 14C–14F matrix, external EEPROM persistence and remaining profiles; B01/B02/S01 OPEN

### B01-DTC-LIFECYCLE-12C
- **ROM:** 04887051 / 05293014AC
- **Architecture:** CPU16
- **Level:** Original evidence published; group 03 local archive review and remote tree identity verified; independent coordinator nested review retained where applicable
- **Scope:** Original 12C ZIP available in recovery V2; later selected aging/freeze-frame evidence does not qualify physical retention. Historical intake and limitations retained in group03ArchiveIntegration.historicalRecordBeforeIntegration. No new execution or physical qualification.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/B01-DTC-LIFECYCLE-12C-intake.md
- **Evidence commit:** cc53da665fe600459a1f2f1ab2938375316ca0db
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Independent group 01 nested archive review; Remaining aging/freeze-frame cases outside the selected 14C–14F matrix, external EEPROM persistence and remaining profiles; B01/B02/S01 OPEN

### B04-E2-QSPI-TIMEOUT-20261212
- **ROM:** 05269833AI / 05269834AJ / 05293190AC / 05032017AA
- **Architecture:** CPU16
- **Level:** Owner scoped native offline PASS; coordinator verified published ZIP CRC/member hashes and independently reconciled primary log rows; no emulator rerun
- **Scope:** 224 unique isolated shadow cases, 56 per ROM; 376472 retired instructions, 81728 synthetic polls, 192 exhausted calls and 128 successful last-poll calls independently recomputed from PASS rows. 448 total calls, 256 successes by subtraction. Owner reports 80 newly set error latches (not independently recomputed). Selected completion/non-completion schedules, not physical bus validity or timing, external EEPROM, or a continuous lifecycle. Prior 512 nominal cases not credited again. Published primary log byte SHA-256 matches archive member. No original local ZIP or private ROM comparison by coordinator.
- **Path:** docs/evidence/b04-e2-qspi-timeout-2026-12-12/README_E2_QSPI_TIMEOUT.md
- **Evidence commit:** 995e494b0798decc2cf44babeebb1b481e585dfe
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Matched EEPROM and actual transaction provenance; earlier producer and post-read linkage; Full Reset to First Main, AH and B03/B04/S01; physical deferred

### B04-E2-CONTINUOUS-PREFIX-20261212
- **ROM:** 05269833AI / 05269834AJ / 05293190AC / 05032017AA
- **Architecture:** CPU16
- **Level:** Owner scoped native offline PASS; coordinator verified published ZIP CRC/member hashes and independently reconciled primary log rows; no emulator rerun
- **Scope:** 256 unique selected prefix trajectories, 64 per ROM; 227236 instructions, six stage sums, 960 ADC polls, 2752 QSPI polls and 1536 checkpoint digest fields independently reconciled from PASS rows. 1280 joins derived from five joins per case. Owner reports one CPU/RAM instance across six stages, ending before EEPROM call; synthetic initial and peripheral states, upper 32 stack bytes excluded from RAM equality. Checkpoint digests checked for format/count, not independently recomputed from machine state. Prior 34556 isolated outcomes not added as trajectories. Earlier ADC provenance, EEPROM and post-read/temperature links remain open. Published primary log byte SHA-256 matches archive member. No original local ZIP or private ROM comparison by coordinator.
- **Path:** docs/evidence/b04-e2-continuous-prefix-2026-12-12/README_E2_CONTINUOUS_PREFIX.md
- **Evidence commit:** 995e494b0798decc2cf44babeebb1b481e585dfe
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Matched EEPROM and actual transaction provenance; earlier producer and post-read linkage; Full Reset to First Main, AH and B03/B04/S01; physical deferred

### B04-TEMP-AUX-JOIN-20261212
- **ROM:** 05269833AI / 05269834AJ / 05293190AC / 05032017AA
- **Architecture:** CPU16
- **Level:** Owner scoped native offline PASS; coordinator verified published ZIP CRC/member hashes and independently reconciled primary log rows; no emulator rerun
- **Scope:** 1024 unique selected local trajectories, 256 per ROM; 232704 retired instructions (145152 + 87552), 2048 digest fields and endpoint split 512 call-gate / 512 skip independently reconciled. Owner reports 1024 same-instance joins and 4096 lookup calls; digests checked for format/count, not recalculated from machine state. E3 call excluded. Initial failed oracle/table-admission log preserved (AssertionError); owner reports zero prior PASS and corrected constant-table admission, final EXIT=0. Not full Reset, not independent semantic reference; no physical or EEPROM claim. Published primary log byte SHA-256 matches archive member. No original local ZIP or private ROM comparison by coordinator.
- **Path:** docs/evidence/b04-temp-aux-join-2026-12-12/README_TEMP_JOIN.md
- **Evidence commit:** 995e494b0798decc2cf44babeebb1b481e585dfe
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Matched EEPROM and actual transaction provenance; earlier producer and post-read linkage; Full Reset to First Main, AH and B03/B04/S01; physical deferred

### SBEC3-stock/05269854/CAL-DISCOVERY-45
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** Published historical evidence; scope and limitations retained
- **Scope:** Historical native retained-ledger check 424 matching IDs, envelope PASS; 39/39 class headers, 11/11 diagnostic shape predicates. Strict full geometry FAIL (347 matches, one extra); no new generation or admission. Historical snapshot only. S01 OPEN.
- **Path:** docs/en/05269854-calibration-discovery-45.md
- **Evidence commit:** a8f83c2c1877ae14b70a95c0ba94ab52b6564d84
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Current release and physical qualification not established by this historical record; Retain strict geometry failure where applicable

### SBEC3-stock/05269854/CAL-DISCOVERY-46
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** Published historical evidence; scope and limitations retained
- **Scope:** Historical supplementary union 588 spans/8180 bytes, 172578 pair comparisons, zero overlaps; 194 scalar, 49 curated numeric, 27 flag records match; 144 prior records preserved, 50 physical pending raw. Strict geometry FAIL unchanged. Historical snapshot only. S01 OPEN.
- **Path:** docs/en/05269854-calibration-discovery-46.md
- **Evidence commit:** cfc310ea6d239f4882dcc1b97456b50383c38965
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Current release and physical qualification not established by this historical record; Retain strict geometry failure where applicable

### SBEC3-stock/05269854/CAL-DISCOVERY-47
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** Published historical evidence; scope and limitations retained
- **Scope:** Historical read-only JS metadata audit: 89 width checks, 82 nominal arithmetic matches, seven prior-record consistency checks, 48 reference arithmetic matches, 50 raw pending dispositions. No fresh native execution or physical qualification. Historical snapshot only. S01 OPEN.
- **Path:** docs/en/05269854-calibration-discovery-47.md
- **Evidence commit:** 7154239d85e0fca006a656c8730db474db8a13d8
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Current release and physical qualification not established by this historical record; Retain strict geometry failure where applicable

### SBEC3-stock/05269854/CAL-DISCOVERY-48
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** Published historical evidence; scope and limitations retained
- **Scope:** Historical static source/ROM review: 16 candidate bytes covered by checksum, excluded from two reviewed clear ranges, zero direct restore destinations among 51 EEPROM entries. Indirect ownership and physical retention OPEN; no native execution. Historical snapshot only. S01 OPEN.
- **Path:** docs/en/05269854-calibration-discovery-48.md
- **Evidence commit:** 7dc809155728ab08ff2347d806aef4a51cc6c848
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Current release and physical qualification not established by this historical record; Retain strict geometry failure where applicable

### SBEC3-stock/05269854/CAL-DISCOVERY-49
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** Published historical evidence; scope and limitations retained
- **Scope:** Historical isolated JS arithmetic: 131072 selection and 131072 bounded-step evaluations, no discrepancies; selection overlaps CAL28. Model evaluations are not additive native coverage. Dynamic ownership and retention OPEN. Historical snapshot only. S01 OPEN.
- **Path:** docs/en/05269854-calibration-discovery-49.md
- **Evidence commit:** 3a60c824583cce98ce263b10d43a787cc2d5fa10
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Current release and physical qualification not established by this historical record; Retain strict geometry failure where applicable

### SBEC3-stock/05269854/CAL-DISCOVERY-50
- **ROM:** 05269854 stock 128 KiB
- **Architecture:** CPU16
- **Level:** Published historical evidence; scope and limitations retained
- **Scope:** Historical lexical census: 5501 explicit write sites, 5081 fixed-Z with no scoped overlap, 323 X/Y and 97 computed-Z sites pending; 27 startup calls/12 callees. Transitive, implicit stack, retention and computed ownership OPEN. No native execution. Historical snapshot only. S01 OPEN.
- **Path:** docs/en/05269854-calibration-discovery-50.md
- **Evidence commit:** 97616f1b836bcee4a429d60dc4711e19b2d202f5
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Current release and physical qualification not established by this historical record; Retain strict geometry failure where applicable

### B04-CRANKFUEL-TAIL-NATIVE-20261212
- **ROM:** 05269833AI / 05269834AJ / 05293190AC / 05032017AA
- **Architecture:** CPU16
- **Level:** Owner native isolated arithmetic tail PASS; coordinator independently verified 8/8 published member SHA-256 and log unique keys, instruction and saturation totals
- **Scope:** 16384 unique ROM/vector/coolant tuples, 979024 retired model instructions, 4096 saturated bank results, exit 0. Owner acceptance reports 65536 field comparisons and original ZIP CRC 9/9; coordinator did not independently reopen original ZIP or reexecute arithmetic. Synthetic suffix inputs only, no continuous CrankFuel or Reset-to-Main claim. No physical output/timing or private ROM rehash. B03/B04/S01 OPEN.
- **Path:** docs/evidence/b04-crankfuel-tail-native-2026-12-12/README.md
- **Evidence commit:** 937c6362ac425d3645ef52a50032ea3753c2c68a
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Upstream operand-production contract and composition with Late Join; Full CrankFuel and Reset-to-Main, matched EEPROM and physical

### B04-CRANKFUEL-LOOKUP2D-NATIVE-20261212
- **ROM:** 05269833AI / 05269834AJ / 05293190AC / 05032017AA
- **Architecture:** CPU16
- **Level:** Owner scoped native PASS; coordinator independently verified 8/8 published manifest member SHA-256, all case keys and instruction totals
- **Scope:** Eleven distinct upstream unsigned Lookup2D tables on four ROMs, all 256 byte inputs: 44 table instances, 11264 unique cases, 366542 model instructions, exit 0. Coordinator independently fetched eight exact published members and recomputed SHA-256, checked all PASS rows for valid ROM/table/input/result/step bounds, unique keys and per-ROM totals. Original ZIP CRC and table/output arithmetic comparison reported by owner, not independently rerun in this review. No original ROM rehash, no continuous CrankFuel, physical qualification or additive ISA coverage.
- **Path:** docs/evidence/b04-crankfuel-lookup2d-native-2026-12-12/README.md
- **Evidence commit:** 88335407eb0effd78785067e3da0d6bf4247eb3c
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Full upstream producer composition and original CrankFuel call/return; Continuous Late Join; physical DEFERRED; prior Lookup3D raw archive; S01 C01 OPEN

### B04-LOOKUP3D-NATIVE-20261212
- **ROM:** 05269833AI / 05269834AJ / 05293190AC / 05032017AA
- **Architecture:** CPU16
- **Level:** Owner scoped native PASS; coordinator independently verified 8/8 published SHA-256, all unique log keys and instruction totals
- **Scope:** 16384 unique rows, 2491637 retired model instructions, exit 0. Original two uploaded ZIPs owner-reviewed and reported identical decompressed members; one matrix only. Coordinator checked published files, not original ZIP containers or private ROM bytes. Stock repeated-row tables, isolated routine; no generic Lookup3D, complete CrankFuel or physical claim. B03/B04/S01 OPEN.
- **Path:** docs/evidence/b04-lookup3d-native-2026-12-12/README.md
- **Evidence commit:** bae8e7d2fdb5459fde96bb2b55bff119196be017
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Full generic table semantics and continuous CrankFuel integration; Matched EEPROM and physical qualification

### B01-FREEZE-FRAME-14C-14F-FINAL-20261212
- **ROM:** 04887050 / 04887051 / 05293013AC / 05293014AC
- **Architecture:** CPU16
- **Level:** Original evidence published; group 03 local archive review and remote tree identity verified; independent coordinator nested review retained where applicable
- **Scope:** Both exact partial and final original wrappers are published; group 03 rechecked all nested CRC and four final child digests. No addition for partial 14D or reused 14C. Historical intake and limitations retained in group03ArchiveIntegration.historicalRecordBeforeIntegration. No new execution or physical qualification.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/B01-FREEZE-FRAME-14C-14F-final-intake.md
- **Evidence commit:** 41260bed142e18a99933bced383dfeab917b2132
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Independent group 01 final/partial package and nested archive review; Individual ROM profiles, remaining EEPROM lifecycle, FaultPendingWork, B01/B02/S01 overall

### B04-CRANKFUEL-JOIN-NATIVE-20261212
- **ROM:** 05269833AI / 05269834AJ / 05293190AC / 05032017AA
- **Architecture:** CPU16
- **Level:** Owner reported scoped native PASS; coordinator independently verified all 13 published source/core SHA-256; primary log/ZIP archival and independent result verification OPEN
- **Scope:** Owner reports 1024 joined cases, 384 CALC, 128 EARLY_ZERO, 512 EARLY_RETAIN; 474408 reused prefix and 475028 incremental modeled instructions (949436 total). Original log and ZIP are not published in evidence directory; original manifest retains log hash as missing member. No coordinator replay or additive unique coverage. Scoped synthetic initial vectors, not complete CrankFuel, Reset-to-Main, physical output or timing qualification.
- **Path:** docs/evidence/b04-crankfuel-join-native-2026-12-12/README.md
- **Evidence commit:** d0811081d0b58d7d382effcdb89ff08483a22677
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Publish exact original primary log and ZIP; independently reconcile rows; Full CrankFuel semantic closure, EEPROM composition, Reset-to-First-Main, AH and physical qualification

### B02-ARCHIVE-INTAKE-20261212
- **ROM:** 05269854
- **Architecture:** CPU16
- **Level:** Original evidence published; group 03 local archive review and remote tree identity verified; independent coordinator nested review retained where applicable
- **Scope:** Group 03 reopened RAR and all 14 nested ZIP CRCs; owner historical 269 credit unchanged. Historical intake and limitations retained in group03ArchiveIntegration.historicalRecordBeforeIntegration. No new execution or physical qualification.
- **Path:** docs/evidence/b02-lifecycle-history-2026-12-09/B02-archive-intake.md
- **Evidence commit:** 6c81ea85b66e73e43b35086957227f92bd02b560
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Independent group 01 RAR member and nested ZIP review; outer SHA already verified by coordinator; Natural admission, peripheral integration, physical power interruption and remaining ROM profiles

### B04-CRANKFUEL-EVENT-REFERENCE-20261212
- **ROM:** AI / AJ / F / G
- **Architecture:** CPU16
- **Level:** Owner reference-only arithmetic PASS; coordinator checked published report/log and count arithmetic; no CPU execution
- **Scope:** Three excluded fields/four bytes identified by owner. Owner reports 262144 synthetic arithmetic cases, 1310720 component comparisons, zero discrepancies; published one-line log agrees on case count and no CPU execution. Original data values, dynamic stores/retention, native observer and full event semantics remain unqualified. Prior 45056 cases / 4312231 retired unchanged; original JOIN ZIP/log still unpublished; no new coordinator executions or aggregate increment.
- **Path:** docs/evidence/b04-crankfuel-event-reference-2026-12-12/README.md
- **Evidence commit:** 0cd6b641130cfad0b98540d84bb9b60b8b0799af
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Admit original data and collect passive metadata checkpoints on existing unmodified paths; Original JOIN primary archival, full CrankFuel, EEPROM composition, Reset-to-First-Main, physical qualification

### B01-PRIMARY-ARCHIVE-RECOVERY-V2-20261212
- **ROM:** B01; exact owner intake scope
- **Architecture:** CPU16
- **Level:** Original evidence published; group 03 local archive review and remote tree identity verified; independent coordinator nested review retained where applicable
- **Scope:** Published outer ZIP contains seven exact originals; group 03 rechecked all seven SHA-256 and nested CRC in this cycle. Historical intake and limitations retained in group03ArchiveIntegration.historicalRecordBeforeIntegration. No new execution or physical qualification.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/B01-recovered-primary-archives-2026-12-12.md
- **Evidence commit:** 0cca4dbbcd38ad7ec7ea8c98a554576eaf166069
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Independent group 01 nested archive/member review; outer SHA already verified by coordinator; Individual ROM profiles and physical retention remain open

### B01-EEPROM-15C01
- **ROM:** B01; exact owner intake scope
- **Architecture:** CPU16
- **Level:** Owner scoped directed native PASS; original ZIP published, local group 03 documentary review PASS and remote Git blob/tree identity verified
- **Scope:** 16/16 historical directed nominal PASS; exact result ZIP published. Owner-supplied launcher contains a compatible embedded runner, now extracted and published byte-exact; original archived run did not record its runner hash and has a different wrapper/log format. Exact historical source identity remains unproven. No new execution.
- **Path:** docs/evidence/b01-eeprom-producer-intersection-2026-12-12/15C01-intake.md
- **Evidence commit:** 0cca4dbbcd38ad7ec7ea8c98a554576eaf166069
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Exact historical runner identity (if recoverable); independent group 01 archive review; Remaining natural producer admission and physical EEPROM qualification

### B01-EEPROM-15C02
- **ROM:** B01; exact owner intake scope
- **Architecture:** CPU16
- **Level:** Owner scoped directed native PASS; original ZIP published, local group 03 documentary review PASS and remote Git blob/tree identity verified
- **Scope:** Exact original ZIP published and locally reopened by group 03: 12/12 recorded directed recovery cases, 108 stage rows and 864 documentary field checks. Included runner parsed successfully; recovery is a fresh directed request, not an automatic retry. Historical intake retained. No new native executions or independent history credit.
- **Path:** docs/evidence/b01-eeprom-producer-intersection-2026-12-12/15C02-intake.md
- **Evidence commit:** 0cca4dbbcd38ad7ec7ea8c98a554576eaf166069
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Independent group 01 archive/member review; Natural producer and physical EEPROM qualification

### B01-ROM-PROFILE-02-RECOVERY-DELTA-20261212
- **ROM:** B01; exact owner scope
- **Architecture:** CPU16
- **Level:** Group 03 scoped documentary PASS; coordinator pinned report readback
- **Scope:** Owner reports 308/308 predicates on 22 observations, 13 distinct baseline keys in recovered package. Not new independent histories. Selected 05293013AC histories supported by recovered 10A; 04887050 three other historical rows not reopened in this package. No fresh ROM rehash or automatic profile qualification.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-02-recovery-delta-2026-12-12.md
- **Evidence commit:** 3ad3079301b333bf9e9af0382dfe4ba30cdf853b
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Exact profile selection, checkpoint 12 and hardware remain open

### B01-ROM-PROFILE-03-DEPENDENCY-DELTA-20261212
- **ROM:** B01; exact owner scope
- **Architecture:** CPU16
- **Level:** Group 03 selected dependency identity PASS; coordinator pinned report readback
- **Scope:** Owner reports 13 individually compared tool paths, 9 unchanged and 4 changed, 4/4 CPU/ISA blobs identical across selected pins. Selected LF/CRLF identities reported PASS. This does not establish full runtime equivalence or full 122-path closure.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-03-model-dependency-delta-2026-12-12.md
- **Evidence commit:** 3ad3079301b333bf9e9af0382dfe4ba30cdf853b
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Full ROM-PROFILE-03, fixture compatibility when needed, B01/B02 and physical qualification remain open

### B01-EEPROM-15C03
- **ROM:** B01; owner scope
- **Architecture:** CPU16
- **Level:** Original evidence published; group 03 local archive review and remote tree identity verified; independent coordinator nested review retained where applicable
- **Scope:** Both original blocked and successful recovery ZIPs are now published; the recovered 8/8 result is the current selected scope. Historical intake and limitations retained in group03ArchiveIntegration.historicalRecordBeforeIntegration. No new execution or physical qualification.
- **Path:** docs/evidence/b01-eeprom-producer-intersection-2026-12-12/15C03-recovery-intake.md
- **Evidence commit:** d736d8dd62b519c53f805ddd2c085e38bf3114c9
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Independent group 01 nested review of successful recovery wrapper; blocked predecessor remains historical; Deferred transaction completion, natural scheduling and physical persistence remain open

### B01-EEPROM-15D01
- **ROM:** B01; owner scope
- **Architecture:** CPU16
- **Level:** Original evidence published; group 03 local archive review and remote tree identity verified; independent coordinator nested review retained where applicable
- **Scope:** Original 72 PASS archive published. Continuous nominal early/held and discarded modeled outcomes are now covered separately; selected partial continuous outcomes pending D. Historical intake and limitations retained in group03ArchiveIntegration.historicalRecordBeforeIntegration. No new execution or physical qualification.
- **Path:** docs/evidence/b01-eeprom-producer-intersection-2026-12-12/15D01-intake.md
- **Evidence commit:** d736d8dd62b519c53f805ddd2c085e38bf3114c9
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Independent group 01 inner-member review; Remaining continuous lifecycle outside 15D02A–D; physical retention OPEN

### B01-EEPROM-15D02A
- **ROM:** B01; owner scope
- **Architecture:** CPU16
- **Level:** HISTORICAL RUNNER FAIL — exact original published; R1 supersedes selected scope
- **Scope:** Original 12 FAIL archive published; never count as firmware failures or current pending scenarios. Historical intake and limitations retained in group03ArchiveIntegration.historicalRecordBeforeIntegration. No new execution or physical qualification.
- **Path:** docs/evidence/b01-eeprom-producer-intersection-2026-12-12/15D02A-failed-intake.md
- **Evidence commit:** d736d8dd62b519c53f805ddd2c085e38bf3114c9
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Historical original runner-interface failure only; selected scope superseded by R1; no stock failure inferred

### B01-EEPROM-15D02A-R1
- **ROM:** B01; owner scope
- **Architecture:** CPU16
- **Level:** Original evidence published; group 03 local archive review and remote tree identity verified; independent coordinator nested review retained where applicable
- **Scope:** Exact original 12 PASS ZIP now published; held nominal variant separately closed by 15D02B. Historical intake and limitations retained in group03ArchiveIntegration.historicalRecordBeforeIntegration. No new execution or physical qualification.
- **Path:** docs/evidence/b01-eeprom-producer-intersection-2026-12-12/15D02A-R1-intake.md
- **Evidence commit:** d736d8dd62b519c53f805ddd2c085e38bf3114c9
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Independent group 01 raw/nested archive review; Physical persistence and broader natural producer qualification

### B01-EEPROM-15D02B
- **ROM:** B01; owner scope
- **Architecture:** CPU16
- **Level:** Original evidence published; group 03 local archive review and remote tree identity verified; independent coordinator nested review retained where applicable
- **Scope:** Both original DNS-blocked and successful recovery ZIPs are published. 12/12 selected held nominal scenarios are closed. Original 12 BLOCKED remains historical; no active rerun needed. Historical intake and limitations retained in group03ArchiveIntegration.historicalRecordBeforeIntegration. No new execution or physical qualification.
- **Path:** docs/evidence/b01-eeprom-producer-intersection-2026-12-12/15D02B-recovery-intake-2026-12-13.md
- **Evidence commit:** 3cc1433a454d00926796db6f4983e108edea5892
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Independent group 01 raw/nested archive review; Physical EEPROM qualification

### B01-EEPROM-15D02C
- **ROM:** Synthetic / scoped owner evidence
- **Architecture:** CPU16
- **Level:** Original evidence published; group 03 local archive review and remote tree identity verified; independent coordinator nested review retained where applicable
- **Scope:** Original supplied outer wrapper already published and coordinator outer SHA verified; separate native ZIP not included. 8/8 supplied discarded-write selected scenarios closed. Historical intake and limitations retained in group03ArchiveIntegration.historicalRecordBeforeIntegration. No new execution or physical qualification.
- **Path:** docs/evidence/b01-eeprom-producer-intersection-2026-12-12/15D02C-intake-2026-12-13.md
- **Evidence commit:** a219cacd137ff17cad6e82aa7f64d8d4a32eceba
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Independent group 01 inner-member review; separate native ZIP unavailable; 15D02D now registered 16/16 owner PASS; physical retention OPEN

### B01-EEPROM-15D02D
- **ROM:** Four owner-selected B01 ROMs
- **Architecture:** CPU16
- **Level:** Owner 16/16 directed native PASS; group 03 original and nested archive, local documentary audit and remote tree identity verified
- **Scope:** Supplied partial high-only/low-only EEPROM persistence across early and held modeled key cycles. 1072 documentary predicates PASS; mirror restored from supplied mixed word; no post-reset programming. Selected continuous 15D02 matrix 48 PASS; series 15 total 156; directed reported B01 15238; independent historical 417 unchanged. No physical claim.
- **Path:** docs/evidence/b01-eeprom-producer-intersection-2026-12-12/15C01-runner-recovery-and-15D02D-intake-2026-12-13.md
- **Evidence commit:** f1fcb573781888954ee09c76d7ea6efdf8afb92e
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Independent group 01 archive review; Natural deferred producer completion, broader scheduling and physical EEPROM qualification

### B01-EEPROM-15C04
- **ROM:** 04887050, 04887051, 05293013AC, 05293014AC; exact owner-reported hashes in summary
- **Architecture:** CPU16
- **Level:** Owner directed synthetic consistency PASS; coordinator independently verified exact remote archive SHA-256, 6/6 CRC and summary/cases/log verdict readback
- **Scope:** 8 directed consistency suffixes accepted into reported directed execution ledger; 8 recreated prefixes excluded; 32 suffix rows and 248 owner documentary predicates. Raw ROMs not rehashed by coordinator. Owner manifest member hashes 5/5; not independently recomputed in this cycle. No independent history or physical credit.
- **Path:** docs/evidence/b01-eeprom-producer-intersection-2026-12-12/15C04-result-intake-2026-12-13.md
- **Evidence commit:** 02210f3b5a526c75da0fedb62d4031952f365b9f
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Natural producer scheduling and full payload oracle; Continuous key-cycle reachability, individual profiles and HIL

### B01-EEPROM-15C05
- **ROM:** Historical B01 owner-selected variants; no new ROM execution
- **Architecture:** CPU16
- **Level:** Historical archive publication COMPLETE for 12-file batch; natural scheduling OPEN
- **Scope:** Coordinator independently downloaded 12/12 containers and recomputed SHA-256, sizes and checked Git blob IDs against exact manifest; 168717 bytes. Only 15C04 nested contents reopened in this cycle. Two original COMBINED parent filenames unavailable; digest-derived names preserve bytes. Historical 84 matrix units/168 reported executions, 44 SRI histories/62 mixed units and four 08A histories receive no new credit. Blocked predecessors and duplicate children retained.
- **Path:** docs/evidence/b01-eeprom-producer-intersection-2026-12-12/15C04-15C05-originals-publication-verification-2026-12-13.md
- **Evidence commit:** 02210f3b5a526c75da0fedb62d4031952f365b9f
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Natural scheduling, payload oracle and HIL; Historical nested review and precise original COMBINED parent names if recovered

### B01-ROM-PROFILE-05-INSTANCE-ALLOCATION-20261213
- **ROM:** Synthetic constructor inputs; no stock execution
- **Architecture:** CPU16
- **Level:** Owner HOST PASS; coordinator original outer archive byte/hash readback PASS
- **Scope:** Owner constructor HOST PASS; synthetic allocation only; no instruction execution. Coordinator independently matched archive size, SHA-256 and reported Git blob; no nested extraction, rerun or fresh dependency hash check.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-05-instance-allocation-result-2026-12-13.md
- **Evidence commit:** 27098855f32afeb8e06f1e93f61ffd066becb877
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Full runtime and physical qualification OPEN

### B01-ROM-PROFILE-05-PERIPHERAL-ALLOCATION-20261213
- **ROM:** Synthetic constructor inputs; no stock execution
- **Architecture:** CPU16
- **Level:** Owner HOST PASS; coordinator original outer archive byte/hash readback PASS
- **Scope:** Owner constructor HOST PASS with independent synthetic inputs; three reported shared-input aliases excluded. Coordinator independently matched archive size, SHA-256 and reported Git blob; no nested extraction, rerun or fresh dependency hash check.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-05-peripheral-allocation-result-2026-12-13.md
- **Evidence commit:** 27098855f32afeb8e06f1e93f61ffd066becb877
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Full runtime and physical qualification OPEN

### B01-ROM-PROFILE-05-EEPROM-ALLOCATION-20261213
- **ROM:** Synthetic constructor inputs; no stock execution
- **Architecture:** CPU16
- **Level:** Owner HOST PASS; coordinator original outer archive byte/hash readback PASS
- **Scope:** Owner constructor HOST PASS; no EEPROM transaction or persistence qualification. Coordinator independently matched archive size, SHA-256 and reported Git blob; no nested extraction, rerun or fresh dependency hash check.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-05-eeprom-allocation-result-2026-12-13.md
- **Evidence commit:** 27098855f32afeb8e06f1e93f61ffd066becb877
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Full runtime and physical qualification OPEN

### B01-ROM-PROFILE-05-SESSION-FACTORY-20261214
- **ROM:** Synthetic constructor inputs; no stock execution
- **Architecture:** CPU16
- **Level:** Owner HOST PASS; coordinator original outer archive byte/hash readback PASS
- **Scope:** Owner constructor adapter HOST PASS with synthetic inputs; full runtime isolation OPEN. Coordinator independently matched archive size, SHA-256 and reported Git blob; no nested extraction, rerun or fresh dependency hash check.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-05-session-factory-result-2026-12-14.md
- **Evidence commit:** 27098855f32afeb8e06f1e93f61ffd066becb877
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Full runtime and physical qualification OPEN

### B01-ROM-PROFILE-05-SNAPSHOT-DESCRIPTOR-20261215
- **ROM:** Documentary or synthetic evidence only
- **Architecture:** CPU16
- **Level:** Coordinator documentary intake/readback
- **Scope:** Offline descriptor result readback; all 39 stored flags true; no runtime state restore or authentication qualification
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-05-snapshot-descriptor-result-2026-12-15.json
- **Evidence commit:** 27098855f32afeb8e06f1e93f61ffd066becb877
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Individual executable profile qualification and physical validation OPEN

### B01-ROM-PROFILE-01-IDENTITY-SOURCE-20261215
- **ROM:** Documentary or synthetic evidence only
- **Architecture:** CPU16
- **Level:** Coordinator documentary intake/readback
- **Scope:** Documentary identity-source report flags read back; five records, zero qualified runtime profiles; build inventory unchanged
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-01-identity-source-reconciliation-2026-12-15.json
- **Evidence commit:** 27098855f32afeb8e06f1e93f61ffd066becb877
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Individual executable profile qualification and physical validation OPEN

### B01-ROM-PROFILE-01-INDIVIDUAL-INDEX-20261215
- **ROM:** Documentary or synthetic evidence only
- **Architecture:** CPU16
- **Level:** Coordinator documentary intake/readback
- **Scope:** Coordinator matched five exact indexed profile Git blobs and part labels; all nonrunnable; owner documentary predicates retained, not independently rerun
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-01-individual-profile-index-2026-12-15.json
- **Evidence commit:** 27098855f32afeb8e06f1e93f61ffd066becb877
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Individual executable profile qualification and physical validation OPEN

### B01-ROM-PROFILE-02-ORDERED-EVIDENCE-20261215
- **ROM:** Documentary or synthetic evidence only
- **Architecture:** CPU16
- **Level:** Coordinator documentary intake/readback
- **Scope:** Five profile manifests, 60 checkpoint rows, all partial/nonqualified; owner documentary flags read back, no new history credit
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-02-ordered-evidence-manifest-v1-2026-12-15.json
- **Evidence commit:** 27098855f32afeb8e06f1e93f61ffd066becb877
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Individual executable profile qualification and physical validation OPEN

### B01-ROM-PROFILE-02-PRIMARY-LINKS-20261215
- **ROM:** Documentary or synthetic evidence only
- **Architecture:** CPU16
- **Level:** Coordinator documentary intake/readback
- **Scope:** Owner documentary publication links; stored checks 30/30; linked primary archives not rehashed this cycle
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-02-primary-baseline-and-publication-links-2026-12-15.json
- **Evidence commit:** 27098855f32afeb8e06f1e93f61ffd066becb877
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Individual executable profile qualification and physical validation OPEN

### B01-ROM-PROFILE-02-SIBLING-LINKS-20261215
- **ROM:** Documentary or synthetic evidence only
- **Architecture:** CPU16
- **Level:** Coordinator documentary intake/readback
- **Scope:** Owner partial documentary sibling links, zero new native credit; no execution or new qualification
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-02-sibling-primary-links-2026-12-15.json
- **Evidence commit:** 27098855f32afeb8e06f1e93f61ffd066becb877
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Individual executable profile qualification and physical validation OPEN

### B04-AH-CRANK-PURGE-RECOVERY-20261215
- **ROM:** B03/B04 historical offline evidence; no new execution
- **Architecture:** CPU16
- **Level:** Coordinator documentary intake; bounded archive identity verification where stated
- **Scope:** Historical report/log recovery; independently matched both published raw SHA-256 and sizes; owner recount only. Runner identity OPEN. Owner reports recovered B03 originals; private publication OPEN.
- **Path:** docs/evidence/b04-ah-crank-purge-recovery-2026-12-15/README.md
- **Evidence commit:** dd10e42734be50b38af339e882fce726cd1f3362
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Full lifecycle and physical validation OPEN; Main integration OPEN

### B04-AH-STARTUP-NV-RUNNER-RECOVERY-20261215
- **ROM:** B03/B04 historical offline evidence; no new execution
- **Architecture:** CPU16
- **Level:** Coordinator documentary intake; bounded archive identity verification where stated
- **Scope:** Owner archival closure of report/log/runner. Coordinator matched report and runner raw SHA-256, log blob and tail TOTAL only; log full hash not independently recomputed. No fresh execution.
- **Path:** docs/evidence/b04-ah-startup-nv-recovery-2026-12-15/README.md
- **Evidence commit:** dd10e42734be50b38af339e882fce726cd1f3362
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Full lifecycle and physical validation OPEN; Main integration OPEN

### B04-AH-FINAL-COMPOSITION-RECOUNT-20261214
- **ROM:** B03/B04 historical offline evidence; no new execution
- **Architecture:** CPU16
- **Level:** Coordinator documentary intake; bounded archive identity verification where stated
- **Scope:** Owner rendered-log recount, not independent coordinator primary recount; 48 MainLoop entries, eight bounded waits, not First Main.
- **Path:** docs/evidence/b04-ah-final-composition-recount-2026-12-14.md
- **Evidence commit:** dd10e42734be50b38af339e882fce726cd1f3362
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Full lifecycle and physical validation OPEN; Main integration OPEN

### B04-AH-O2-OBD-RECOUNT-20261214
- **ROM:** B03/B04 historical offline evidence; no new execution
- **Architecture:** CPU16
- **Level:** Coordinator documentary intake; bounded archive identity verification where stated
- **Scope:** Owner rendered-log recount; initial failed process retained, no fresh run or full diagnostic qualification.
- **Path:** docs/evidence/b04-ah-o2-obd-recount-2026-12-14.md
- **Evidence commit:** dd10e42734be50b38af339e882fce726cd1f3362
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Full lifecycle and physical validation OPEN; Main integration OPEN

### B04-AH-STARTUP-DIAG-RECOUNT-20261214
- **ROM:** B03/B04 historical offline evidence; no new execution
- **Architecture:** CPU16
- **Level:** Coordinator documentary intake; bounded archive identity verification where stated
- **Scope:** Owner historical recount with 2560 logged records, grouped MISFIRE counts not individually deduplicated.
- **Path:** docs/evidence/b04-ah-startup-diag-recount-2026-12-14.md
- **Evidence commit:** dd10e42734be50b38af339e882fce726cd1f3362
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Full lifecycle and physical validation OPEN; Main integration OPEN

### B04-AH-PRE-MAIN-TIMER-GATES-RECOUNT-20261215
- **ROM:** B03/B04 historical offline evidence; no new execution
- **Architecture:** CPU16
- **Level:** Coordinator documentary intake; bounded archive identity verification where stated
- **Scope:** Owner historical rendered-log recount; wait controls included, no continuous lifecycle claim.
- **Path:** docs/evidence/b04-ah-pre-main-timer-gates-recount-2026-12-15.md
- **Evidence commit:** dd10e42734be50b38af339e882fce726cd1f3362
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Full lifecycle and physical validation OPEN; Main integration OPEN

### B04-AH-TEMPERATURE-CURVE-IDENTITY-20261215
- **ROM:** B03/B04 historical offline evidence; no new execution
- **Architecture:** CPU16
- **Level:** Coordinator documentary intake; bounded archive identity verification where stated
- **Scope:** Owner data-only report, five FLASH identities and eight raw curve comparisons; no independent coordinator ROM rehash or hardware qualification.
- **Path:** docs/evidence/b04-ah-temperature-curve-identity-2026-12-15.md
- **Evidence commit:** dd10e42734be50b38af339e882fce726cd1f3362
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Full lifecycle and physical validation OPEN; Main integration OPEN

### B04-AUXILIARY-CURVE-IDENTITY-20261215
- **ROM:** B03/B04 historical offline evidence; no new execution
- **Architecture:** CPU16
- **Level:** Coordinator documentary intake; bounded archive identity verification where stated
- **Scope:** Owner data-only report; three curves, 12 raw comparisons and 768 arithmetic comparisons, not physical or runtime qualification.
- **Path:** docs/evidence/b04-auxiliary-curve-identity-2026-12-15.md
- **Evidence commit:** dd10e42734be50b38af339e882fce726cd1f3362
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Full lifecycle and physical validation OPEN; Main integration OPEN

### B04-TPS-SCALAR-IDENTITY-20261215
- **ROM:** B03/B04 historical offline evidence; no new execution
- **Architecture:** CPU16
- **Level:** Coordinator documentary intake; bounded archive identity verification where stated
- **Scope:** Owner data-only report; 24 catalogue matches and six candidate bytes. One documented variant difference retained. Private originals not published.
- **Path:** docs/evidence/b04-tps-scalar-identity-2026-12-15.md
- **Evidence commit:** dd10e42734be50b38af339e882fce726cd1f3362
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Full lifecycle and physical validation OPEN; Main integration OPEN

### B04-E2-CHAIN-AUDIT-20261213
- **ROM:** B03/B04 historical offline evidence; no new execution
- **Architecture:** CPU16
- **Level:** Coordinator documentary intake; bounded archive identity verification where stated
- **Scope:** Four exact outer ZIPs independently SHA-256/size/blob matched; owner archive internals and row links not rerun. E2.1–3 scoped same-instance sample 16; E2.4 0/16 completed; 16 interrupted counters excluded.
- **Path:** docs/evidence/b04-e2-stage4-admission-2026-12-13/README.md
- **Evidence commit:** dd10e42734be50b38af339e882fce726cd1f3362
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Full lifecycle and physical validation OPEN; Main integration OPEN

### GROUP04-AH-CONTINUITY-HANDOFF-20261215
- **ROM:** B03/B04 historical offline evidence; no new execution
- **Architecture:** CPU16
- **Level:** Coordinator documentary intake; bounded archive identity verification where stated
- **Scope:** Historical handoff readback. Earlier missing-input and Crank/Purge statements superseded by later recovery report; no dependency acceptance inferred.
- **Path:** docs/evidence/group04-ah-continuity-handoff-2026-12-15.md
- **Evidence commit:** dd10e42734be50b38af339e882fce726cd1f3362
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Full lifecycle and physical validation OPEN; Main integration OPEN

### B04-CRANKFUEL-JOIN-PRIMARY-PUBLICATION-20261213
- **ROM:** B03/B04 historical offline evidence; no new execution
- **Architecture:** CPU16
- **Level:** Coordinator documentary intake; bounded archive identity verification where stated
- **Scope:** Owner reports original log/ZIP publication closure, paths observed in branch comparison. Prior CrankFuel admission retained, no additional execution credit; exact bytes not rehashed by coordinator this cycle.
- **Path:** docs/evidence/b04-crankfuel-join-native-2026-12-12/README.md
- **Evidence commit:** dd10e42734be50b38af339e882fce726cd1f3362
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Full lifecycle and physical validation OPEN; Main integration OPEN

### CPU16-CORE-CLR-WRITE-ONLY-20261218
- **ROM:** All stock SBEC3 images (core semantics)
- **Architecture:** CPU16
- **Level:** Core correction; ReCore CI 50381714041 full PASS (30 jobs); coordinator local old/new comparison
- **Scope:** Memory CLR/CLRW write only (CPU16 Reference Manual 8.2.2.2); crank_cam_fixture clears TFLG1/TFLG2 bits only after a read as 1 (Motorola EB265). Previous core blob 6d3b53e241085d4f686af59a06cb5a3c05315d37. 22 pinned B04/AH runners (24 invocations) give identical output with the corrected core standing in for the pin; b04_e2_qspi_shadow read-list assertion differs. Owner decision 2026-12-19: re-pin, no parallel old core; existing evidence unchanged at its pins.
- **Path:** tools/cpu16sim.py
- **Evidence commit:** ad00ed9cdadcbedd02a4c4e3d37b2f8486296159
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Owner groups re-pin their runners (ECU-Test-Bench TODO, CPU16-CORE-CLR-WRITE-ONLY-20261218); b04_e2_qspi_shadow expected read list; Compare b04_deadtime_native, five run_b01_* and three qualification runners before re-pinning; cpu16_rmw_halfcarry_regression CLR read assertion; stock_05269854_cam_learning_audit CAM-LEARN-11; IDLE-RATE-RESET-03 values

### SBEC3-FAULT-BITMAP-NAMES-20261220
- **ROM:** 04887050, 04887051, 05293013AC, 05293014AC, 05007038, 05293148AA
- **Architecture:** CPU16
- **Level:** Annotation and generator correction; byte-identical rebuild; ReCore CI 50592691867 audit PASS
- **Scope:** Bitmap bytes at FaultSet00 + 5/$0D/$12 renamed FaultSet05/FaultSet0D/FaultSet12 (were FaultSet12/BusModuleFlags/SensorFaultFlags2; family C only $0D/$12). fault_bits finds bitmap bytes by address. Per-bit DTC comments checked against each FaultTable on seven images. 256 KiB images unchanged.
- **Path:** annotations/hand/<pn>/ram.json; tools/fault_helpers.py
- **Evidence commit:** 0615e2a
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Owner groups update local names and re-pin runners that pin changed blobs (ECU-Test-Bench TODO, SBEC3-FAULT-BITMAP-NAMES-20261220); Group 01 links records that cite the old names on 128 KiB images

### SBEC3-FUEL-TABLE-NAMES-20261220
- **ROM:** 04887050, 04887051, 05293013AC, 05293014AC, 05007038, 05293148AA
- **Architecture:** CPU16
- **Level:** Annotation correction from lookup comparison with 05293190AC; byte-identical rebuild; ReCore CI 50634259167 audit PASS
- **Scope:** Family C InjectorDeadTime/BaroFuel and CalcDeadTime/CalcBaroFuelAdder swapped back; C AccelEnrichFactors names shifted back; C StartCoolantTemp/StartCoolantTemp2 swapped back; A/B CrankFuel decay tables and CrankDecayIndex; A/B AcSensorCurve and FlexEthanolScaleCurve; unnamed clear matches named; x units from verified inputs. 256 KiB images and 05269854 unchanged.
- **Path:** annotations/hand/<pn>/tables.json, ram.json, labels.json
- **Evidence commit:** ecdc9c0
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Owner groups update local names and re-pin runners that pin changed blobs (ECU-Test-Bench TODO, SBEC3-FUEL-TABLE-NAMES-20261220); Re-check family C tunes made with the XDF before ecdc9c0 (InjectorDeadTime and BaroFuel titles were swapped); About 20 unnamed tables in the A/B FuelCorrections routine

### SBEC3-SPARK-TABLE-NAMES-20261221
- **ROM:** 04887050, 04887051, 05293013AC, 05293014AC, 05007038, 05293148AA
- **Architecture:** CPU16
- **Level:** Annotation correction from lookup comparison with 05293190AC; byte-identical rebuild; ReCore CI 50699620907 audit PASS
- **Scope:** TipInRetardAirScale -> TipInRetard (2D against ThrottleRise) and unnamed neighbour -> TipInRetardKnock on A, B and C; six x units where the input equals the reference.
- **Path:** annotations/hand/<pn>/tables.json
- **Evidence commit:** 062ce46
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Owner groups update local names and re-pin runners that pin changed blobs; Group 03: 05269854 calibration research files still name $19B8 TipInRetardAirScale

### B01-ROM-PROFILE-05-POPULATED-OWNERSHIP-20261216
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner host PASS; coordinator 3/3 raw byte SHA256
- **Scope:** Inert populated constructor ownership only; real profiles, runtime isolation and restore OPEN.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-05-populated-ownership-result-2026-12-16.json
- **Evidence commit:** 4493ce99268a8149334dc5e131f4195e44af3663
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### B01-ROM-PROFILE-01-SIBLING-ANNOTATION-PROVENANCE-20261216
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Documentary provenance; coordinator 6/6 cross-repo text and blob matches
- **Scope:** 04887051 actual labels 398 vs reported 397; retain discrepancy. 05293014AC 357 labels, both runtime profiles OPEN.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-01-sibling-annotation-provenance-2026-12-16.json
- **Evidence commit:** 4493ce99268a8149334dc5e131f4195e44af3663
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### B04-RESET-ADC-BOUNDARY-OBSERVATION-20261216
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner historical native repeat and passive observation
- **Scope:** 64/64 replay; 32 warm endpoint comparisons not continuous with seeded ADC fixture; not stock defect. Raw observation JSON not remote.
- **Path:** docs/evidence/b04-initial-reset-adc-boundary-observation-2026-12-16.md
- **Evidence commit:** 688f1cabb4ac32da44710b42fce64335cca8d4b6
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### B01-ROM-PROFILE-01-SIBLING-ANNOTATION-SNAPSHOT-20261216
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner documentary 17/17 checks
- **Scope:** Twelve annotation JSON artifacts reported identical across three pinned revisions; historical 398 vs 397 count inconsistency persists; root cause and semantics OPEN.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-01-sibling-annotation-snapshot-reconciliation-2026-12-16.json
- **Evidence commit:** edd5dd9b22a64e9c83eeac2c3f3646dfb52fa383
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### B01-ROM-PROFILE-01-PRIMARY10A-CONSTRUCTOR-PROVENANCE-20261217
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner historical archive provenance review
- **Scope:** Direct historical constructor provenance for 05293013AC; four historical cases already counted. No current runnable profile.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-01-primary10a-constructor-provenance-2026-12-17.json
- **Evidence commit:** 1a2df8f58e5432238cd57d4ccddc240ed60d98f9
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### B02-HISTORICAL-CONSTRUCTOR-PROVENANCE-20261217
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner historical archive and pinned source chain review
- **Scope:** Historical source linkage across five profiles now reported 5/5; current runtime 0/5. 98 historical cases not new coverage.
- **Path:** docs/evidence/b02-lifecycle-history-2026-12-09/B02-historical-constructor-provenance-2026-12-17.json
- **Evidence commit:** 1a2df8f58e5432238cd57d4ccddc240ed60d98f9
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### B04-WARM-RESET-ADC-ENTRY-20261217
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner same-instance native bridge PASS; independent outer ZIP SHA256
- **Scope:** Warm historical endpoints continued without reseed to ADC entry, original guard unchanged. Arrival only; acquisition, cold EEPROM continuation, E2.4–6 and lifecycle OPEN.
- **Path:** docs/evidence/b04-warm-reset-adc-entry-2026-12-17/README.md
- **Evidence commit:** 1aa86b0574549adc8b002bd59b198685eae77d5b
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### B01-ROM-PROFILE-03-CURRENT-SOURCE-CHAIN-IMAGE-INTAKE-20261217
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner documentary review
- **Scope:** Seven source paths compared; five historical source and documentary image identities; actual original image admission and current runtime OPEN.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-03-current-source-chain-and-image-intake-2026-12-17.json
- **Evidence commit:** 52703c7891c662445c1d7afd39b8a88068c21327
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### B04-WARM-RESET-ADC-ADMISSION-20261217
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner bounded same-instance diagnostic; ADC completion OPEN
- **Scope:** All 32 histories extend from ADC entry to first rejected ADC result read, 144 retired instructions, 32 interrupted attempts excluded. No guard bypass or new samples; request G05 applicable ADC availability/validity/conversion contract.
- **Path:** docs/evidence/b04-warm-reset-adc-admission-2026-12-17/README.md
- **Evidence commit:** de912ea167012242c2dd4d36c953822596d02cab
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### B01-ROM-PROFILE-01-OWNER-IMAGE-INTAKE-20261217
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner local identity receipt, documentary
- **Scope:** Five image identities match catalogue per owner; no independent raw cloud ROM hash or runnable profile.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-01-owner-image-intake-receipt-2026-12-17.json
- **Evidence commit:** 3168ee5663f293bdca16b40c8b73268e44491cb5
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### B01-ROM-PROFILE-05-OWNER-CONSTRUCTOR-ADMISSION-20261217
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner HOST PASS; documentary receipt
- **Scope:** Five inert base Bench constructors with exact images, 95/95 reported checks, zero CPU steps; three individual and two empty symbol maps, current operational profiles and restore OPEN.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-05-owner-constructor-admission-receipt-2026-12-17.json
- **Evidence commit:** 3168ee5663f293bdca16b40c8b73268e44491cb5
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### B04-AH-RENDERED-LOG-RECOVERY-20261217
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner documentary rendered-copy recovery
- **Scope:** Three reconstructed logs, original raw identities OPEN, historical PASS rows and steps not new execution. MainLoop entry not completed Main.
- **Path:** docs/evidence/b04-ah-rendered-log-recovery-2026-12-17/README.md
- **Evidence commit:** 92fe6b679fa8f70c4bf6bc5efa09483f79250eaa
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### B01-ROM-PROFILE-06-SIBLING-LABEL-DEFINITION-CLOSURE-20261217
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Static documentary name lookup closure
- **Scope:** 36 additional name definitions; all 755 links are names, not independently assembled addresses or central registry IDs. Shared blobs, family discrepancy and table differences retained.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-06-sibling-label-definition-closure-2026-12-17.json
- **Evidence commit:** c9ebb397192e8c5ce93f4a4f09e45890fd0fee33
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### GROUP04-REMOTE-EVIDENCE-DEPENDENCY-AUDIT-20261217
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner remote hash and historical recount; documentary readback
- **Scope:** Five remote byte identities reported match; 2240 historical PASS rows/445460 steps no new execution. ADC completion 0/32 and E2.4 0/16 separate; no applicable G05 delta identified.
- **Path:** docs/evidence/group04-remote-evidence-dependency-audit-2026-12-17.md
- **Evidence commit:** a0da4740e2db8744cb5a451e46e61ebd5c635fd1
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### B01-ROM-PROFILE-06-SIBLING-CANDIDATE-ADMISSION-PREP-20261217
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Synthetic host preflight; actual images OPEN
- **Scope:** Test-only adapter preparation, 39 synthetic checks. Candidate script not committed in this change. No native owner image test or runtime profile qualification.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-06-sibling-candidate-admission-prep-2026-12-17.json
- **Evidence commit:** 0c61a9b0a2c952a905370de70f6c00ed589bb2df
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### B04-AH-CROSS-SLICE-CONSISTENCY-20261217
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner executed documentary analysis
- **Scope:** 2784 overlapping comparisons on previously reconstructed logs, observed relationships not independently derived firmware oracle. Full byte marginals not Cartesian grid. No new CPU execution.
- **Path:** docs/evidence/b04-ah-cross-slice-consistency-2026-12-17.md
- **Evidence commit:** 5727a09a52372e7e90ea4d02606fefc776e0c22f
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### B01-ROM-PROFILE-06-SIBLING-CANDIDATE-ADMISSION-OWNER-20261217
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Owner candidate HOST PASS; documentary receipt
- **Scope:** Two exact-image owner-reported metadata/constructor tests, zero CPU steps. Individual fault table hashes differ; no family substitution or production loader qualification.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-06-sibling-candidate-admission-owner-receipt-2026-12-17.json
- **Evidence commit:** 8aceb503811e94151c1c9a357a65a2078ac130d9
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### B01-ROM-PROFILE-06-MUX-CONSUMER-FAULT-DELTA-PREP-20261217
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Static role candidates and synthetic tool preflight
- **Scope:** Six static consumer-role candidates, four unresolved offsets, no physical identification or approved runtime aliases. Actual fault-table delta not run.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-06-mux-consumer-fault-delta-prep-2026-12-17.json
- **Evidence commit:** 8aceb503811e94151c1c9a357a65a2078ac130d9
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### B03-FAMILY-C-EXPANDED-MATRIX-PREFLIGHT-20261217
- **ROM:** Not separately specified in intake; exact image applicability in scope and primary evidence
- **Architecture:** CPU16
- **Level:** Preflight only; native OPEN
- **Scope:** 5056 planned additional selected scenarios across two ROMs; zero executed. Seeded routine entry not full shutdown.
- **Path:** docs/evidence/b03-family-c-expanded-matrix-preflight-2026-12-17.md
- **Evidence commit:** 0cb81aec310021ab11b8c7585012a57b54421f22
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Technical scope and remaining gates unchanged; see primary evidence and intakeDisposition.gateNote.; Canonical integration HOLD until PR15 is integrated and this batch is separately reviewed.

### B01-ROM-PROFILE-06-FAULT-TABLE-DELTA-OWNER-20261217
- **ROM:** See pinned evidence
- **Architecture:** CPU16
- **Level:** host — scoped owner evidence read back
- **Scope:** Two exact sibling/parent table comparisons; Static not natural fault behavior; profile12 extends.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-06-fault-table-delta-owner-receipt-2026-12-17.json
- **Evidence commit:** 3924cf1bd95d6d5520726a700317cf7d9af377f9
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Preserve owner scope and open gates. Documentary staging only.

### B01-ROM-PROFILE-07-LOADER-PARTIAL-20261218
- **ROM:** See pinned evidence
- **Architecture:** CPU16
- **Level:** historical — scoped owner evidence read back
- **Scope:** Three reconstructed identities, two missing (historical snapshot); Superseded by later five-ROM full host gate; preserve history.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-07-explicit-loader-candidate-2026-12-18.md
- **Evidence commit:** 3924cf1bd95d6d5520726a700317cf7d9af377f9
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Preserve owner scope and open gates. Documentary staging only.

### B01-ROM-PROFILE-07-LOADER-FULL-20261218
- **ROM:** See pinned evidence
- **Architecture:** CPU16
- **Level:** host — scoped owner evidence read back
- **Scope:** Five exact saved ROM identities, explicit host constructor; No runtime promotion; prior historical 417 retained.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-07-explicit-loader-full-qualification-2026-12-18.md
- **Evidence commit:** 3924cf1bd95d6d5520726a700317cf7d9af377f9
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Preserve owner scope and open gates. Documentary staging only.

### B01-ROM-PROFILE-08-RESET-ENTRY-20261218
- **ROM:** See pinned evidence
- **Architecture:** CPU16
- **Level:** native — scoped owner evidence read back
- **Scope:** Five exact images, stop before first MainLoop instruction; Bounded candidate reset; no IRQ, physical timing or legacy sibling baseline.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-08-reset-entry-candidate-2026-12-18.md
- **Evidence commit:** 3924cf1bd95d6d5520726a700317cf7d9af377f9
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Preserve owner scope and open gates. Documentary staging only.

### B01-ROM-PROFILE-09-FIRST-MAINLOOP-ADC-20261218
- **ROM:** See pinned evidence
- **Architecture:** CPU16
- **Level:** native — scoped owner evidence read back
- **Scope:** Five exact images, natural first iteration and separate controlled ADC-call selector matrix; Separate natural and seeded cases; not independent ADC conversion model.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-09-first-mainloop-adc-2026-12-18.md
- **Evidence commit:** 3924cf1bd95d6d5520726a700317cf7d9af377f9
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Preserve owner scope and open gates. Documentary staging only.

### B01-ROM-PROFILE-10-NATURAL-ADC-CADENCE-20261218
- **ROM:** See pinned evidence
- **Architecture:** CPU16
- **Level:** native — scoped owner evidence read back
- **Scope:** Five exact images, 16 natural passes, traced/untraced and legacy comparisons; No physical alias or complete runtime; G07 BATTERYTEMP13 response.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-10-natural-adc-cadence-2026-12-18.md
- **Evidence commit:** 3924cf1bd95d6d5520726a700317cf7d9af377f9
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Preserve owner scope and open gates. Documentary staging only.

### B01-ROM-PROFILE-11-ADC-CONDITIONS-20261218
- **ROM:** See pinned evidence
- **Architecture:** CPU16
- **Level:** native — scoped owner evidence read back
- **Scope:** Five exact ROMs, three synthetic condition sets, 40 natural passes/session; Six remain unobserved; raw aliases unchanged; historical 417 unchanged.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-11-adc-conditions-2026-12-18.md
- **Evidence commit:** 3924cf1bd95d6d5520726a700317cf7d9af377f9
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Preserve owner scope and open gates. Documentary staging only.

### B01-ROM-PROFILE-12-FAULT-TABLE-CONSUMER-20261218
- **ROM:** See pinned evidence
- **Architecture:** CPU16
- **Level:** native — scoped owner evidence read back
- **Scope:** Controlled native ReportFault calls after real reset entry, eight own rows per five ROMs; Not natural fault monitor, physical MIL, or full runtime.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-12-fault-table-consumer-2026-12-18.md
- **Evidence commit:** 3924cf1bd95d6d5520726a700317cf7d9af377f9
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Preserve owner scope and open gates. Documentary staging only.

### B03-FAMILY-C-ADMISSION-DOMAIN-20261217
- **ROM:** See pinned evidence
- **Architecture:** CPU16
- **Level:** native — scoped owner evidence read back
- **Scope:** Two exact Family C ROMs, bounded marker and admission slices; Only this finite high-byte/delay/key domain; no full lifecycle or E2.4.
- **Path:** docs/evidence/b03-family-c-domain-closure-2026-12-17.md
- **Evidence commit:** d7021fac1308232af6a1108d305d3bbd96bbaca4
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Preserve owner scope and open gates. Documentary staging only.

### B03-FAMILY-C-REKEY-RESTORE-20261218
- **ROM:** See pinned evidence
- **Architecture:** CPU16
- **Level:** native — scoped owner evidence read back
- **Scope:** Stock rekey/restore and separately isolated G05 AUTO_IACK01 candidate; Legacy LDED EXT blocker remains; no core promotion or actual peripheral timing.
- **Path:** docs/evidence/b03-family-c-rekey-2026-12-18/RESULT.md
- **Evidence commit:** d7021fac1308232af6a1108d305d3bbd96bbaca4
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Preserve owner scope and open gates. Documentary staging only.

### B03-B04-COMPOSITION-SIBLING-20261218
- **ROM:** See pinned evidence
- **Architecture:** CPU16
- **Level:** native — scoped owner evidence read back
- **Scope:** Family C post-boot composed restore/write/pending; D/E/F/G legacy marker/admission/restore; Keep C stop-on-failure vs D/E/F/G continue-with-zero distinct; no full runtime.
- **Path:** docs/evidence/b03-b04-composition-2026-12-18/RESULT.md
- **Evidence commit:** d7021fac1308232af6a1108d305d3bbd96bbaca4
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Preserve owner scope and open gates. Documentary staging only.

### B04-SIBLING-G05-RESET-MAIN-20261218
- **ROM:** See pinned evidence
- **Architecture:** CPU16
- **Level:** native — scoped owner evidence read back
- **Scope:** Four D/E/F/G exact 256KiB ROMs with immutable G05 candidate and synthetic MMIO; Candidate only; no actual ADC/QSPI or IRQ scheduler; E2.4 OPEN.
- **Path:** docs/evidence/b04-sibling-g05-reset-main-2026-12-18/RESULT.md
- **Evidence commit:** d7021fac1308232af6a1108d305d3bbd96bbaca4
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Preserve owner scope and open gates. Documentary staging only.

### B01-ROM-PROFILE-13-20261219
- **ROM:** See pinned evidence
- **Architecture:** CPU16
- **Level:** scoped model evidence
- **Scope:** Five images, 1710 passes. Corrected scan counter oracle 10410/10410. Preserve original failure 9595/10410.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-13-crank-running-2026-12-19.md
- **Evidence commit:** c026a839f62ef63203b4947e27656ffddf05cfff
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Preserve owner scope and open gates. Documentary staging only.

### B01-ROM-PROFILE-14-20261220
- **ROM:** See pinned evidence
- **Architecture:** CPU16
- **Level:** scoped model evidence
- **Scope:** P1487 natural monitor. Original 55/60, schedule-aware revalidation 60/60 plus 56/56. Threshold lifetime still open.
- **Path:** docs/evidence/b01-warm-pass-history-2026-12-11/ROM-PROFILE-14-qspi-fault-lifetime-2026-12-20.md
- **Evidence commit:** c026a839f62ef63203b4947e27656ffddf05cfff
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Preserve owner scope and open gates. Documentary staging only.

### B04-EARLY-QSPI-PIT-20261219
- **ROM:** See pinned evidence
- **Architecture:** CPU16
- **Level:** scoped model evidence
- **Scope:** 148/148 early scenarios. PICR 0338 PITR 7 vector 38. Logical periods 256/1024/4096. Immediate ADC and accepted PIT only.
- **Path:** docs/evidence/b04-early-qspi-pit-main-2026-12-19/RESULT.md
- **Evidence commit:** f1e8b36b2c0c5f0c6ed2ecc950b0e73aadfda3e7
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Preserve owner scope and open gates. Documentary staging only.

### SBEC3-IDLE-NAMES-UNITS-20261221
- **ROM:** 04887050, 04887051, 05293013AC, 05293014AC, 05007038, 05293148AA, 05032017AA, 05269834AJ
- **Architecture:** CPU16
- **Level:** Annotation and tool correction; byte-identical rebuild; ReCore CI 50707636765 audit PASS
- **Scope:** ShiftIdleRateCoolant group (A/B/C) and C IacCrankCoolant named; port.py restores reference x units where the final RAM names show the same input or a variable of the same unanimous unit.
- **Path:** tools/port.py; annotations/hand/<pn>/tables.json
- **Evidence commit:** b9a5857
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Owner groups re-download XDFs, update placeholder names and re-pin runners that pin changed blobs

### SBEC3-FLAG-BITS-FAMILY-20261221
- **ROM:** 04887050, 04887051, 05293013AC, 05293014AC, 05007038, 05293148AA
- **Architecture:** CPU16
- **Level:** Annotation and tool correction; byte-identical rebuild; ReCore CI 50743980459 audit PASS; follow-up ReCore CI 50773758981 audit PASS
- **Scope:** Flag bit texts rewritten from the code where the A/B/C layout differs from 05293190AC; SensorFaultCollect named (A $1B8AE, B $1E1CA); flag_xref --all checks untouched bits and moved layouts. Follow-up: A/B EGR monitor, catalyst, LDP and O2TestFlags texts; A EgrFlowMonitor renamed EgrOutputControl; B routines and RAM $0217/$02B5 named.
- **Path:** annotations/hand/<pn>/bits.json; annotations/hand/<pn>/labels.json; tools/flag_xref.py
- **Evidence commit:** af3ad6a
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** ControlFlags943 bit 5 on B; O2TestFlags bit 2 and EgrMonFlags bit 1 meaning; 05269833AH layout items; Owner groups re-pin runners that pin changed blobs and switch to the new names

### SBEC3-ALIGNED-NAMES-20261221
- **ROM:** 04887050, 04887051, 05293013AC, 05293014AC, 05007038, 05293148AA, 05293190AC, 05269833AH, 05269833AI, 05269834AJ, 05032017AA, 05269854
- **Architecture:** CPU16
- **Level:** Annotation correction; byte-identical rebuild; ReCore CI 50782039136 audit PASS; follow-up ReCore CI 50788769900 audit PASS; second follow-up ReCore CI 50792575244 audit PASS; third follow-up ReCore CI 50796101206 audit PASS; fourth follow-up ReCore CI 50799436053 audit PASS; fifth follow-up ReCore CI 50801632830 audit PASS; sixth follow-up ReCore CI 50844882884 audit PASS
- **Scope:** Names proven by code-identical routines: 24 B routines, A SciSendByte, A/B misfire counters and O2HeaterFlags, family C knock/EEPROM/misfire record names. Follow-up: reference and 256 KiB knock names; src/05269854 regenerated with 04887050 knock and misfire names. Second follow-up: 564 RAM names from 04887050 on 05269854. Third follow-up: 50 routine names and 236 table/scalar entries on 05269854. Fourth follow-up: eight 05269854 table names and BatteryTempAlternateCurve on A/B. Fifth follow-up: family C misfire counters and six tables. Sixth follow-up: hand files for 05269833AH and 05032017AA.
- **Path:** annotations/hand/<pn>/labels.json; annotations/hand/<pn>/ram.json; annotations/hand/<pn>/bits.json
- **Evidence commit:** 740d70f
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Disputed names (family C $05AC, MonStatusO2Resp/Sensor, IoDriver6E/IoOcChan0, IdleMonTimer/PspSwitch667, SwitchMonFlags/MonFlags09D) for later; Owner groups switch to the new names and re-pin

### SBEC3-SPARK-TERMS-20261221
- **ROM:** 05293190AC, 05269833AH, 05269833AI, 05269834AJ, 05032017AA, 04887050, 04887051, 05293013AC, 05293014AC, 05007038, 05293148AA, 05269854
- **Architecture:** CPU16
- **Level:** Annotation correction; byte-identical rebuild; ReCore CI 50850893566 fast PASS
- **Scope:** CalcSpark correction bytes named after their producer routines on every image; old CalcSparkD* names were shuffled on A/B/C/05269854.
- **Path:** annotations/ram.json; annotations/hand/<pn>/ram.json; annotations/ports/05269854/ram.json; ReCore patches/spark/v2
- **Evidence commit:** 62ec666
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Owner groups check old-name users against the mapping table and re-pin

### SBEC3-DECEL-CHARGE-NAMES-20261221
- **ROM:** 04887050, 04887051, 05293013AC, 05293014AC, 05007038, 05293148AA, 05269854; reference text 05293190AC
- **Architecture:** CPU16
- **Level:** Annotation correction; byte-identical rebuild; ReCore CI 50866790785 audit PASS
- **Scope:** Decel fuel cut-off tables and timers named by role; reference bit 0 wording corrected; A/B $4064 ChargeVoltsBattTemp.
- **Path:** annotations/hand/<pn>/{tables,ram}.json; annotations/tables.json; annotations/ports/05269854
- **Evidence commit:** b8a4177
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Owner groups switch names and re-pin

### SBEC3-STRUCT-TABLES-20261221
- **ROM:** 05293190AC (purge names), 256 KiB images, 04887050, 04887051, 05293013AC, 05293014AC, 05007038, 05293148AA, 05269854
- **Architecture:** CPU16
- **Level:** Annotation correction; byte-identical rebuild; ReCore CI 50894511930 audit PASS
- **Scope:** Tables in structurally different routines named by role; reference purge duty Part/Closed swap fixed; A ControlFlags943 bit 5 TCC lock-up.
- **Path:** annotations/tables.json; annotations/hand/<pn>/{tables,ram,bits}.json; annotations/ports/05269854/tables.json
- **Evidence commit:** 22c9a2a
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** Owner groups check purge duty name users and re-pin

### SBEC3-MIGRATION-TO-NEON-20261221
- **ROM:** all SBEC3 images (documentation move)
- **Architecture:** CPU16
- **Level:** Repository restructuring; blob-identical copy; byte-identical rebuild; owner accepted 2026-12-22, merged by fast-forward; no new evidence count
- **Scope:** 484 SBEC3/CPU16 files copied from ECU-Test-Bench 111bf81 to neon emulator/ (455) and research/ (29); ReCore-only stock analysis merged into neon docs and TODO; ReCore 2ee3367 stock pages point to neon. Follow-up: 28 stock audits moved from ReCore to neon research/audits/stock; ReCore e35b1c3/4837b9e loads the pinned neon copies (tools/neon_stock.json).
- **Path:** emulator/; research/; docs/migration/ETB_20261221.json; TODO.md (branch migration/sbec3-from-etb-20261221)
- **Evidence commit:** f98329e
- **Owner:** DDex89/neon-sbec3-firmware
- **Open:** G05/G04 continue in neon paths; G01 records new locations; G00 records the manifest check; FCC/HC11 material to neon-fcc-firmware separately; neon stock_knock_foreground_audit expects CLR/CLRW reads

# SYNTHETIC_DEVICE_BINDING01 — scoped native CPU-to-test-device PASS / publication complete

Group 05; baseline 695cd15631ad7a252e3e1252c38cada8da057434. Recovered progress since previous interaction: DEVICE_EVENT_CONSUMER01, EVENT_DOMAIN_CLOSURE01 and EPOCH_TRANSITION_GATE01 already published and inspected; no rerun or additive credit of those prior tests. Selected next gap: actual CPU instruction execution reading and writing synthetic device state under a bounded nominal clock adapter.

Exact four core inputs from locally available MEMORY_RETIREMENT01 original archive; CRC and 8/8 manifest hashes verified, independently Git-pinned by new runner to firmware afa7bdb4043e2b3341a329a5c1bcca48dba3304e. Three reference forms 45 LDAA indexed, 4A STAA indexed and 274C NOP matched timing reference v1 blob 5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14. Actual Linux Python 3.13.5 execution exit 0, empty stderr. Six-instruction synthetic sequence: read counter A, store latch, read counter B, store ordinary RAM, read latch, NOP. Two periodic clock configurations, two seed sets including counter wrap, both existing shared-interpreter variants, every two-cut partition of 28 supplied nominal clocks. Explicit event-before-retirement tie convention, not a hardware timing fact. CPU byte read/write hooks service synthetic registers while ordinary RAM falls through to original core. Independent closed-form counter/prefix oracle verifies CPU state, memory, mapped values and ordering, no extra events after completion. No source changes to production core.

| Metric | Count |
|---|---:|
| Schedules | 3480 |
| Prefix observations | 13920 |
| Assertions | 222720 |
| Actual completed CPU steps | 20880 |
| Reference CLT across repeated schedules | 97440 |
| Synthetic periodic events | 66120 |
| Mapped byte accesses | 13920 |
| Invalid budget rejection controls | 8 |

Separate connector run of exact earlier producer ad9699237a639e0f6cde7e5ec3de41256d5efab3 and consumer 6596d41a45bc52e2e3ae537f0efa00d848d86ed3: 23 and 15 events respectively, all accepted and acknowledged. Aggregate matches native Python event count (23+15)*1740. This compares totals, not an independent per-event cross-language readback or live binding of these JavaScript modules. The Python runner uses its own simple bounded scheduling and hook implementation.

Runner commit f6661de110bc67bfe3cf649b64a4599cdef8f5e2, blob 542d7a007ccb5990e697c5c9a61fc5077233412d. Exact local native archive 05_CPU16_SYNTHETIC_DEVICE_BINDING01_NATIVE_20261216.zip, 115454 bytes, CRC and 9/9 manifest hashes PASS, SHA-256 6866f7f7990738d6a0fae6f41db4207b70cbc7a1246c2d4fa26b6e12225bceff, Git blob 38198bf05df515f63467eaacf960a21f381a8a12. Primary publication 6c06e860a2619f8087446072b21a640abe0912c7, non-force. Independent seven remote file byte SHA-256 comparisons PASS; receipt e5b6c9e8579c76264aae83f2d7a17446bc8347b7, blob fe7b6e95d1d1f6eb4645e19e9fc8679edf1e3ecd. Direct GitHub DNS probe returned no address in local agent runtime; connector used for publication.

Scope: mapped byte hooks in a toy register model, not the existing MMIO routing/fault module, real hardware, actual timer implementation, interrupt scheduling, unknown-duration or reset integration, physical access phases, or production scheduling. No observed or physical CLT. No new ISA identities or fixed credit; fixed group campaign remains 793/793, scoped nominal 826/842, disposition 842/842. Main independently advanced to b68a5eec27c1502da015d8f129cda9d704bdd664; central register still lists 739/793 in inspected admission entry. No central/main/core/firmware/other-group modifications. Next: bind the existing pinned synthetic MMIO routing/lifecycle fixtures to the nominal boundary adapter; explicitly test incomplete/fault state and prohibit inferred timestamps. Do not repeat this successful bounded sequence absent a revision change or concrete discrepancy.

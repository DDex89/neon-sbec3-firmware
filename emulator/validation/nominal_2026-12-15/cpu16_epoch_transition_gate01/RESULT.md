# EPOCH_TRANSITION_GATE01 — connector UNIT PASS / primary publication COMPLETE

Group 05. Bound the earlier offline completeness classification to an explicit synthetic transition gate using six exact producer/consumer fixtures. Previous domain-assessment results are not counted as new coverage. The gate compares actual ordered records to the supplied generated event domain, requires all acknowledgements, and rejects missing/non-prefix/pending records without state mutation. Unknown-duration and unanchored epochs require explicit prefix-only policy; receipts never classify these as complete elapsed-time coverage. Known epochs close under known-only policy. Successor begins with an empty consumer; receipts retain previous coverage class. Stale prior-epoch application and acknowledgement rejected. Six full multi-epoch sequences also tested within a single instance; terminal sentinel cannot advance.

| Metric | Count |
|---|---:|
| Fixtures / epochs | 6 / 18 |
| Subset cases attempted | 366 |
| Accepted application/ack cases | 252 |
| Application rejections | 114 |
| Transition refusal checks | 480 |
| Missing-event refusal | 156 |
| Domain-mismatch refusal | 156 |
| Pending acknowledgement refusal | 156 |
| Partial-policy refusal | 12 |
| Known closures | 6 |
| Generated-prefix-only closures | 12 |
| Stale event/ack rejection | 24 |
| Invalid-policy rejection | 252 |
| Assertions | 1722 |

Counts of transition refusals include two explicit policy attempts per missing/domain/pending case; these are not 480 distinct device faults. Known/prefix closure counters refer to isolated subset cases; full-sequence checks counted only in assertions. Zero actual CPU or device executions; no new fixed-form credit. Observed/physical CLT remain null.

Publication eb7e2a6c0ec2250544b49836e35a451136599396. Runner ba51206df202489de7b6837ab819e1de7505a8c4, report c6e488bfacd68c5d8d22046d7511ea65b7a45886, log 08cfea9e17b36f44354432eb0709f11019afe4a9. Exact published inputs retrieved and reexecuted in connector, stdout and counters match. Source, JSON and log directly published. No separate Node run, ZIP or SHA-256 manifest.

Scope: in-memory gate with precomputed fixture domain, not an online scheduler, actual peripheral integration, durable queue, or hardware reset policy. Next: consolidate these bounded contracts into a single synthetic end-to-end acceptance matrix, then evaluate a pinned CPU retirement adapter; avoid extrapolating fixture evidence to actual hardware timing. Main a4c99e614dd7d69fbaa5a2050acb9d56919884c7; no main, core, firmware, central registry or other-group changes.

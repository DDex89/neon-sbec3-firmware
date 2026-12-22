# DEVICE_EVENT_CONSUMER01 — connector UNIT PASS / primary publication COMPLETE

Group 05. Prior periodic nominal delivery source ad9699237a639e0f6cde7e5ec3de41256d5efab3 executed to generate six bounded event fixtures (two configurations, three anchors). Each contains known, unknown-duration and unanchored epochs, then a separately anchored epoch. Consumer fixture inputs embedded in standalone test source; independent direct schedule enumeration agrees. Final published consumer and producer independently retrieved and replayed in connector; all six generated event arrays exactly match embedded inputs, stdout matches report.

Consumer is an isolated in-memory test double: applied event identity is epoch/sink/sequence, identical retries do not alter state, conflicting duplicates rejected, acknowledgement separate from application and idempotent. Per-sink sequence must be contiguous and new events monotonically ordered by local tick and sink ID. Explicit epoch transition requires no pending acknowledgements; no automatic abandonment/recovery. Unanchored epoch rejects events. Directed controls add out-of-order and same-tick order rejection, invalid nominal anchor, unknown sink, conflicting ack, and input/snapshot alias isolation. Rejection leaves tested state unchanged.

| Metric | Count |
|---|---:|
| Producer fixtures | 6 |
| Enumerated histories/prefix observations | 1080 |
| Assertions | 46795 |
| First-application traversal edges | 171 |
| First-acknowledgement traversal edges | 903 |
| Duplicate application controls | 3954 |
| Duplicate acknowledgement controls | 3051 |
| Rejection controls | 11309 |
| Epoch transitions in terminal histories | 720 |
| Directed boundary fixture | 1 |
| Actual CPU executions | 0 |
| Actual device executions | 0 |

Counts are synthetic test operations/prefixes, not distinct real events. Initial publication afdb9406dc97f9f1d659317d329c78141354e99f superseded by directed boundary supplement 1bb04dc825a05e15e6d74abcd3ac25b41d40a025. Final source blob 6596d41a45bc52e2e3ae537f0efa00d848d86ed3, stdout 09fb82c9f9876656d832dc8eb66583125b4fe2af, report aa6101f77b2242c65e7b67dc81b5a3b446b7da19. Superseded/repeated counts not added. No standalone Node run, ZIP or SHA-256 manifest created in this cycle; primary files directly published with exact Git identity and reproducibility check.

Limitations: exactly-once applies only to accepted identities in current in-memory instance, not crash recovery or durable/device effects. No expected full schedule in generic consumer: missing events from another sink cannot always be detected, nor does empty pending set prove that all scheduled events arrived. Reset/transition rule is a fixture policy, not silicon. No real peripheral callbacks, CPU/MMIO scheduling, physical timing or actual device state. Next bounded gap: reconcile producer-generated expected event domain with consumer application/acknowledgement before closing epoch, without adding hardware claims; actual CPU/peripheral integration remains OPEN. Fixed 793/793, scoped 826/842 and disposition 842/842 unchanged. Central main a4c99e614dd7d69fbaa5a2050acb9d56919884c7. No other-group, core, firmware, main or registry changes.

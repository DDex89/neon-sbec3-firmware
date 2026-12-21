# Dual unified IRQ owner archive reconciliation — 2026-12-12

Both actual owner ZIP attachments reopened directly. CRC PASS for both; 6/6 member manifest SHA256 match; exit 0/0. Separate runners and overlapping synthetic scope, not duplicate archives or additive unique coverage.

| Archive | SHA256 | Cases / events | Runner SHA256 |
|---|---|---|---|
| 05_CPU16_IRQ_UNIFIED_INTEGRATION01_20261212_152815_997930543(1).zip | f1088ab814783eacf090d2931e3f2c4a4f50f18ad26a6179bbd048b2b43ec78d | 56 / 872 | 7afa2f4beff41645064b8654fb8bd5b9c7a5569460f82ff8cda2da0ee4b49f46 |
| 05_CPU16_UNIFIED_IRQ_INTEGRATION_20261212_152704_845284396(1).zip | bd4c3b639c83dd8e4ab31ef285f2243c287d963beaf5e9fac2a24a581bfd3901 | 68 / 1316 | 2dd772af8c71b4444b6ba70312b7cf3520dbf2fa4e58ee0624cf4efce11da66e |

Both firmware revision afa7bdb4043e2b3341a329a5c1bcca48dba3304e. Recounted all event labels from original JSON. 56-case run: 58 frames, 116 IACK observations, 56 fetches, 104 completed steps, 206 rejects, 226 samples, 106 offers, six final fault-latched cases. 68-case run: 70 starts, 134 IACK observations, 68 fetches, 128 completed steps, 310 rejects, 294 samples, 312 offers, six final fault-latched cases. 56/56 and 68/68 final-to-last-event equalities; 28/28 and 34/34 cross-core pair equalities.

Independent documentary checks directly on uploaded JSON, not executing runner: 4510 and 7132 predicates PASS respectively. Per event: retirement/step/boundary equality, IP coherence, CCR coherence, sample counter equality; consecutive step delta and unchanged rejection snapshots; in 68-case report also compare recorded rejection digest pairs. No independent recomputation of fixture memory digests or full instruction replay in this review. Counts overlap prior reviews and do not add qualification credit.

At GitHub revision f3d39c6d5dcbd8deab5e71f2f464c877fd1e9dab all 14 published file blob identities match independently computed original member/segment blob IDs (three small members plus four JSON segments per archive). 56-case JSON stored in cpu16_irq_unified_integration01/owner_native, 600000+600000+600000+119411 bytes, original SHA256 b32f8c846b1ee11f3df121df10317a5b2e866f45c12444d224f3a8e4ea6c9f71. 68-case JSON stored in cpu16_unified_irq_integration01/owner_152704, 800000+800000+800000+518237 bytes, original SHA256 2631683d848c231f925a01409b1ec0cc4fbab140b95d42ed924933663e486e13. Metadata blob comparisons, not a full second download. No new primary upload needed.

Scoped NATIVE PASS / DOCUMENTARY VERIFIED for both. Keep separate runner provenance. Next guard/stack fault integration already prepared at bac24aaf44bb18f591c1f0c71feddaf6956789cd; native pending. No physical IACK, IARB, stock ROM, hardware timing or recovery claims; no main or aggregate modification.

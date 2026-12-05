# CAL-DISCOVERY-38 — axis label precision and stable item identity

2026-12-05. Reused local actual canonical/curated/CAL36 synchronized XDF files, no new generation. Native Python ElementTree and independent Fraction arithmetic. SHA-256 checked: canonical 95009d634b8a7d3b9b480c3eaf80d45f25aebcd32f473e9c25d60d08b0d1043b; curated 335a0922a360dfa05a284bed586a1c500a794646eee898c90eb74ee515f6f0b8; CAL36 output ad4e29470fb3ea59821b4b8630d846c1405b97402608a9c1208caeaba6f6d645. Fresh stock ROM SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38 matches recorded stock. Read current tools/xdf.py blob 8861d97dba4038d4cf9c5688d69c52ae0135c4e8 and research generator blob 1e2e825afbb32eefef0d5b2c765ca1e5efd62ead.

## Label discrepancy resolution

Independent rational inverse of the existing reviewed stock row scale, compared with each of four main-map y-axis display label vectors. All 52/52 labels match in each artifact under its existing presentation convention. Curated displays raw coordinates rounded to two decimals; generated displays raw coordinates rounded to integers. WOT max raw rounding error zero; part-throttle max 0.49606299212598426 raw count. The previously reported seven differing labels in each part-throttle map are explained by display rounding, not different underlying coordinates. Canonical part-throttle labels also reproduce its legacy nominal pressure conversion, which is not evidence of physically calibrated pressure. Generated units field lacks an explicit raw-unit label. Preserve the distinction between numerical provenance (closed for these four label vectors), display precision/units policy (open) and physical qualification (open).

## Stable item identity model

Read-only native enumeration of tag/address identity (Z address for table, embedded address for constant, address plus mask for flag). Unique keys canonical 37/37, curated 121/121, generated 424/424. All canonical keys and titles preserved in curated; all curated keys and titles preserved in generated. Independently reconfirmed original numeric ID retention canonical-to-curated 37/37, canonical-to-generated 4/37 (33 reassigned), curated-to-generated 4/121 (106 reassigned, 11 absent).

In-memory allocation model only: reserve curated IDs for existing keys, assign new keys deterministically in sorted order above the maximum reserved ID. Actual metadata inputs produced 424 unique IDs, preserving all 121 curated IDs including all 37 canonical IDs and allocating 303 new IDs. Nine checks passed: uniqueness, preservation of both baselines, no overlap of new and reserved IDs, identical assignments across 32 seeded permutations, rejection of duplicate baseline key, duplicate output key, duplicate reserved ID, missing baseline key. This is a candidate policy tested on these artifacts, not implemented in generator, not an XDF migration or release, not proven across future layouts. Existing ID compatibility problem remains until approved production implementation and external application validation.

## Remaining

CAL36 strict full gate remains FAIL on one separate condition structure; not rerun or waived here. No new generation, DNS check, CPU16 or hardware qualification. TunerPro, physical units and retention open. No ASM, FLASH, stock calibration, XDF, either generator, CI or hardware changes. S01 OPEN.

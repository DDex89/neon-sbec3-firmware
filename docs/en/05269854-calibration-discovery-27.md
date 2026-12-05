# CAL-DISCOVERY-27 — exact native geometry regression and inventory separation

2026-12-05. CAL26 evidence and registry commits verified. Source pin 6a128c3eb135f90bfbaf6e77cb61612e8c0db0f5. Both bank blobs match CAL25/26. Local /mnt/data has no checkout and getent ahosts github.com returns no address. Python 3.13.5 available.

## Exact published regression now executed

Retrieved both standalone geometry files via GitHub API, reconstructed in an isolated local temporary directory, verified with git hash-object before final execution. The initial textual validator copy differed in line wrapping; replaced by decoded base64 response and verified exact blob identity.

- tools/research_xdf_geometry_05269854.py: Git blob 096f9e76026db4a57f832fd2ef5040971c2ced4d, SHA-256 9c6806f591724649375f21d51cb8cb014edb78b7105929c092272f85395d623f.
- tools/test_research_xdf_geometry_05269854.py: Git blob a2c4229a7861d3f60569f1d13919104ee1cfa9b6, SHA-256 1703c67c928dded7c52ffffa0322e7f9ed52d121659452efaa092f466f1e812b.

python -m py_compile on both files passed; exact committed test driver executed with the exact committed module, exit 0, 19/19 PASS (3 positive, 16 negative). This resolves CAL25's outstanding exact committed regression run. Do not count the initial formatting-only copy run as separate evidence. All tests are synthetic; native actual curated/full XDF execution remains pending. CAL26's 45/45 independent actual curated lexical readback remains a separate evidence class.

## Adjacent adaptation selector inventory

Read-only candidate range 1F0E..1F15 from CAL26 checked as half-open byte spans against every row in four published manifests, with integer sizes for all rows. 347 table spans (a168bbb0b6328da56cfb37b2b141df8383c2dfa5), 194 scalar spans (363d54ed236c20c253d69147d2cfa6936b5ef393), 39 condition-list spans (da5ea92d533dfed58c02ee6e79b4d79b6bff6023), two direct-index spans (6005868e25a4e74e8789d1886b4cb319818e3999): zero intersections in all four groups. Literal references to the selector base and adjacent parameter in pinned source: bank0 two; bank1 zero. This is lexical evidence, not exhaustive alias or computed-reference closure. Exact stock ROM byte verification remains open: the historical private blob retrieval failed UTF-8 decoding; alternate REST blob request likewise rejected binary. Current ReCore main tree did not contain the historical blob. No fresh ROM hash. Do not infer physical units, persistence or edit admission.

Known inventory unchanged (347 tables, 194 scalars, 39 condition lists, two prior direct-index structures, one pending adjacent candidate). Next: exact historical ROM retrieval through a supported binary file path, candidate bounds and persistence verification, additional nonstandard readers, and actual native XDF generation/check. No ASM, FLASH, stock calibration, XDF, either generator, CI or hardware changes. S01 OPEN.

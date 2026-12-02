# third_party

## SBECBootLoader

- Source: https://github.com/dino2gnt/SBECBootLoader (copied unchanged from the `master` branch,
  files dated 2023-10-11).
- Author: Dino Yancey (dino2gnt), copyright (C) 2022.
- Terms: published by the author for free use on the 2GNT forum, topic "Fun ECU facts and
  developments" (https://forums.2gnt.com/dcboard.php?az=show_topic&forum=54&topic_id=5890).
  Included here with the author's permission. The MIT license of this project does not apply to
  this folder.
- Use in this project: reading and reflashing SBEC3 controllers on the bench through the SCI line
  (20 V on SCI RX for bootstrap and programming) and fixing the image checksum.

## ecu-test-bench

- Source: https://github.com/DDex89/ECU-Test-Bench, `profiles/NEON_420A_CANDIDATE_01.json` at commit
  ce66446a4c123d4cc9b5f5258ea1a3b5ea804d93 (copied unchanged; sha256
  86fc21fc7cf67406366552f23c18ba0fdd943200b98f192d51243c883f4012c5).
- Same author as this project. The profile is a research-only candidate (see its `status` and
  `gates`), not a measured pattern.
- Use in this project: default input of `tools/crank_cam_fixture.py`; `--profile` takes any other
  copy.

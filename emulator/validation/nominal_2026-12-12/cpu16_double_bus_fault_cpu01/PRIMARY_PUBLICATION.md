# Primary evidence publication — Double Bus Fault CPU01

Original local ZIP 05_CPU16_DOUBLE_BUS_FAULT_CPU01_20261212.zip, 71198 bytes, SHA256 027cde938cdb574eeec1e50a3347f9ecccd976be0ece35c9ecf2b6a249dfe0f1, Git blob identity 0f8c921bfeeab82945f9e83a14fad84668127c4c. Direct inspection of the original ZIP in this cycle confirmed CRC and exact original member identities. No CPU rerun.

Full original report/native.json, 1489988 bytes, SHA256 6f68d313cb48e9441a4b5d607a370b9d587750d28e43f5fc4b393f1fababdc38, original Git blob 34f444ea434b3491189ee27bef6075c36b7b6e18, restored losslessly in three ordered parts (500000+500000+489988 bytes). Exact full SHA256 verified against original bytes before publication; each part read back unchanged at its publishing commit. Part hashes:
- native.json.part00 6d9e817834df7d68bba51884b66a58b03ac6e17e7091a75143d31f1ba5d02dd2
- native.json.part01 c312b4072efd3e882963a31e7f5e1d9f1e73903e29cbc2c728d767a00a79319b
- native.json.part02 8c0c97df24b5d18e1f3448c76a40b0ca60c5b09c0e94c74cef77da6660f638c7

Original REFERENCE.md, revisions.txt, exitcode.txt also published and exact original Git blob IDs matched. Existing runner, oracle, review JSON, log and manifest retained. All seven input dependencies are available at pinned revisions: four core files in firmware afa7bdb4043e2b3341a329a5c1bcca48dba3304e, run_reset.py in cpu16_reset_contract01, run_entry.py in cpu16_irq7_entry01, run_double_fault.py in cpu16_double_bus_fault_contract01. Use the original SHA256SUMS.txt for validation after staging the dependencies and concatenating report/native.json.part0[0-2] into report/native.json in a disposable copy. Evidence publication revision f975110b2abb525b200ae37d6d35a1c7cdb6ac73. Original primary member data preserved; binary ZIP wrapper itself is not yet uploaded. Prior scoped native result and exclusions unchanged; no additional execution, ISA credit, or main changes.

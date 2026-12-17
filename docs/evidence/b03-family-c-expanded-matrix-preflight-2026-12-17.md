# B03 Family C — isolated expanded matrix preflight

Evidence ID B03-FAMILY-C-EXPANDED-MATRIX-PREFLIGHT-20261217. Input 5727a09a52372e7e90ea4d02606fefc776e0c22f. Group 04. This is preparation for execution, not a native PASS.

Fetched existing build and audit runner sources and verified their reported Git blob identities at the pinned input. The two original 128 KiB ROM SHA-256 values are already qualified; tools/build.py explicitly supports producing hash-identical images from the repository source without requiring original binary input. The new local driver requires both complete image hashes and sizes to match before running any tests.

| Pinned tool | Git blob |
|---|---|
| build.py | 76ca08951e21a5f2e41dad7a9702cff89e97dde3 |
| asm16.py | 3e03aec374e4712e1f29f5df9ce8cb1c725a037f |
| variants.json | e5cead655c90cdac57c6ca1ba98438218b63825d |
| cpu16sim.py | 6d3b53e241085d4f686af59a06cb5a3c05315d37 |
| cpu16.py | 9da4a5068bda97cd35f7b0f7556c166edeee2085 |
| cpu16_isa.json | 7cc7427ae08bd042e4ec007aab8f3458257d5742 |
| stock_family_c_s01_audit.py | 04cdabcd8b1c40b7765ace4279574729c20e5235 |
| stock_family_c_eeprom_write_audit.py | 7a8db53eaa39202cf6501fe21785d539beeed6c1 |
| stock_family_c_eeprom_fault_audit.py | 2d5fc6bdbbb6e708f9be51c3944c2572f721c4b5 |
| stock_family_c_rekey_audit.py | 12583d900a9b233c1f3411f0bce9babeacd88395 |

## Execution request

Run the four unchanged historical suites first (s01, eeprom_write, eeprom_fault, rekey). Do not add replay cases to unique coverage. Expand selected Reset marker seeds to the 240 byte values not in the historical multiples-of-17 set, two checksum outcomes each: 480 additional fixtures per ROM. Expand selected shutdown admission reference high bytes with 1, 2, 5, 254 (disjoint from historical 0,3,4,255), all 256 delay seeds and both key states: 2048 additional fixtures per ROM. Total proposed 5056 additional selected scenarios across two ROMs. Use fresh CPU instance per case, original interpreter unchanged; verify output assertions and unchanged FLASH. The extension still uses seeded synthetic routine entry and is not full shutdown, natural Main scheduling or electrical EEPROM behavior.

A standalone Python driver run_group04_family_c_matrix.py was created in the conversation runtime, SHA-256 9a1d297200803242bb5c038449588f1f3d8e603d638573093815136c325996ae. Python compilation and self-test of disjoint matrix definitions passed. The script itself is supplied as a conversation attachment, not claimed to be published in this repository. Uses a temporary clone and detached checkout, exact tool blob checks, ROM hash gate, process exit checks, full logs, per-case expanded rows, summary, manifest and ZIP on Desktop. No source checkout modifications or ROM payload in result ZIP.

Direct Git CLI in current cloud container failed DNS resolution for github.com; no local repository present. GitHub connector read/write available but no shell/approved workflow dispatch exposed. File title search did not return the needed original archive in accessible conversation/Library. Local Windows execution is required unless a separate execution environment becomes available. No CPU tests ran here; new native coverage 0. Group 05 dependency HEAD 9592870ef296d07c985f8f60faf1d6e79ed0fcf9 unchanged; warm ADC and E2.4 remain OPEN. No firmware, calibration, shared model, CI, main or other group writes.

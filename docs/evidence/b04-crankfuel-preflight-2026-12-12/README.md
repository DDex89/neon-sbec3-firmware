# B04 CrankFuel original-ROM structural preflight — accepted 2026-12-12

Evidence ID B04-CRANKFUEL-PREFLIGHT-20261212. Group 04. Owner-run WSL Python 3.14.4, base 31700d39607ce0b793f2848d94d8f4c2c651bd83; main observed c1c27611af370f5a1e6a0342215c2caac6e066d6. Original upload B04_CRANKFUEL_PREFLIGHT_20261212_003046_598420.zip, 12592 bytes, SHA-256 a403987458f6f09385b362f3cd32c4f87588d843969d59186ec2214014d4f7b8. Independently verified ZIP CRC 6/6, internal SHA-256 5/5, exact four script/decoder Git blob hashes against pinned repository, and parsed four unique ROM records. Original ZIP retained in conversation; its six exact member files published here rather than repackaging or claiming a new ZIP is byte-identical. This README is additional and is not covered by the original manifest.

| ROM | Reset call | Reset return | Callee interval (exclusive end) | Static instructions / structurally reachable | Routine SHA-256 |
|---|---|---|---|---:|---|
| AI | 0DA90 | 0DA94 | 1211C–123D0 | 223/223 | c5e07cf605479367f82d512d5df22d886481793f8dd49590d464b5f952303dca |
| AJ | 0DA90 | 0DA94 | 1211C–123D0 | 223/223 | c5e07cf605479367f82d512d5df22d886481793f8dd49590d464b5f952303dca |
| F | 0DA96 | 0DA9A | 123C0–12680 | 225/225 | a5398632d91f201541fc60c43aecf77c1ac574409ced7bf24a682efa5cf1c30d |
| G | 0DAC4 | 0DAC8 | 121E6–1249A | 223/223 | 70fbc85f55c61fabc0d45c2a60bc3606580c38c5d51790049066764ef58011e8 |

894/894 static instruction occurrences across the four images; not retired instructions. 11 Lookup2D and 2 Lookup3D static call sites per ROM. All four exact original image pins reported verified by the local runner, no missing ROMs, exit 0. AI/AJ exact routine-byte hash equality confirms the earlier provisional structural equivalence; does not establish equality of tables or external dependencies. Search succeeded in Downloads ZIPs; 6375 files, 245 archives, 265 candidates, zero recorded errors. No further root search required.

Original ROM bytes not distributed or independently rehashed in the receiving environment; local owner-run log is the provenance for image checks. Structural admission PASS 4/4. Structural reachability is not feasible-path coverage. No CPU instructions executed, no native semantic, timing, hardware, EEPROM or full Reset-to-First-Main claim. Next gate Lookup3D independent contract and offline qualification. B03/B04/S01 OPEN; physical DEFERRED. No changes to firmware, calibration, core, CI, main or common registry. Group 01 owns integration and registration.

Verify original members with sha256sum -c SHA256SUMS.txt.

# Group 03 — ROM-PROFILE-07: explicit exact-image constructor candidate

Date: 2026-12-18. Parent group head: `74dc28bfd82ad1b5c20449768898f059d957b16d`.
Scope: B01/B02 host constructor only. This is not a release or CPU-runtime qualification.

## Implementation

- `tools/qualification/group03_profile_loader.py` exposes `new_profile_session(data, part_number=None)`. Only five allowlisted 128 KiB FLASH identities, selected by a full SHA-256. Caller input cannot provide equates; no parent fallback, monkeypatch or global helper replacement.
- `group03_rom_catalogue.json` pins each own source/annotation blob, exact image and each ADC, thermistor and FaultTable span. The loader rejects a catalogue/source/span/identity mismatch, verifies ADC pointers, table layout and DTC row IDs/BCD. Unknown mux destinations retain raw RAM offsets, not guessed meanings.
- Two protected metadata hooks were introduced in the branch-local `Bench`; its legacy defaults still invoke the original functions. The explicit subclass receives immutable per-image profile data and creates fresh mutable per-session maps. CPU core and the previous session factory are unchanged.
- For 05269854 the previous legacy helper leaves FaultTable names empty. The exact original source and reconstructed image establish table $3505..$3D24, 208 10-byte rows with sequential IDs, BCD codes, and own code witnesses at $1DF38/$1DF3C/$1DF44 and $1E092/$1E096/$1E09E/$1E0C6/$1E0D8. 57 rows differ from 04887050 only in attribute byte 3. The explicit loader reads this image's own table; the old default remains unchanged. This is a static candidate, not fault firing or DTC semantics evidence.

## Executed evidence

| FLASH PN | Exact SHA-256 identity and source | New host constructor checks | Status |
|---|---|---:|---|
| 04887050 | rebuilt; matches catalogue SHA-256 | 34/34 | PASS |
| 05293013AC | rebuilt; matches catalogue SHA-256 | 34/34 | PASS |
| 05269854 | rebuilt; matches catalogue SHA-256 | 34/34 | PASS |
| 04887051 | own port and owner span descriptors pinned; full image unavailable | not run | BLOCKED |
| 05293014AC | own port and owner span descriptors pinned; full image unavailable | not run | BLOCKED |

12/12 shared gates passed: unchanged helper identities, legacy factory probe, exact reconstructed sibling fault table digests, rejection of patched-parent FLASH, catalogue/source tampering, multi-ROM separation and nested ZIP exact-identity search. Total 114/114 top-level executed checks; the legacy factory probe contains 27/27 nested checks (not additive native coverage).

Additional independent legacy comparison: original fixture Git blob `095e72114092887429cb8c0abbbee068cd15514f` vs branch fixture `e116d33500ac4a1e0f95b43d99cc029bea532bcf`, all constructor instance attributes and timeline values equal on the three reconstructed ROMs; identical 27/27 old/new empty-equate probes. This does not test CPU execution.

Receipt: [ROM-PROFILE-07-explicit-loader-candidate-2026-12-18.json](ROM-PROFILE-07-explicit-loader-candidate-2026-12-18.json).
Original test ZIP: [GROUP03_PROFILE_LOADER_20261218_064746_672392Z.zip](originals/GROUP03_PROFILE_LOADER_20261218_064746_672392Z.zip).

## Owner completion gate

From the group branch checkout (preserve LF / `core.autocrlf=false`):
```powershell
python tools/qualification/run_group03_profile_loader.py --owner-search --rebuild --out ([Environment]::GetFolderPath('Desktop'))
```
It searches Downloads and Desktop (including redirected Windows folders and Desktop/repo), plain exact-size files and bounded nested ZIPs; uses exact SHA-256 identity, never filename as proof. Missing base images rebuild from verified sources. Result contains no ROM contents or local source paths in successful checks. Return codes: 0 all five pass; 1 failure; 2 exact inputs missing. If missing input is in an unsupported archive format, extract locally to an authorized directory and rerun. No file or source deletions. Do not pass a patched parent or promote partial evidence.

All tests are constructor-only with zero CPU steps (no boot, no IRQ, no simulation or physical test). No native coverage increment; historical native coverage remains 417. Sibling unknown ADC semantics and sparse 05269854 symbol mapping remain unresolved. The production entry point is a candidate on the group branch; no main/other group or release change.

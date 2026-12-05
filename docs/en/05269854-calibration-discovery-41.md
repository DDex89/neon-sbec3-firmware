# CAL-DISCOVERY-41 — cross-class inventory coverage reconciliation

2026-12-05. Read-only native ElementTree metadata extraction from hash-verified CAL36 synchronized scratch XDF; compared via independent JS with current published research manifests. No new generation or raw calibration changes.

## Coverage of scalar definitions and flag storage

Generated XML contains 348 table nodes, 49 numeric constants, 27 flags. 49 distinct numeric constant spans (48 one-byte, one two-byte) all match address and width in CAL23 scalar metadata blob 363d54ed236c20c253d69147d2cfa6936b5ef393. 27 flags use 11 distinct one-byte storage addresses. Exact address set matches previously reviewed curated admission manifest blob a2c997df0d7c581a51f00f43b0b4e082b4ed3d5a (27 reviewed flags). Six flag-storage addresses already present in CAL23 scalar inventory; five reviewed addresses absent from CAL23. No new flag semantics or setting changes. 55 of 194 scalar inventory rows represented by numeric constants or shared flag storage, 139 not represented. All 50 CAL23 physical-pending rows remain outside current generated definitions.

## Supplementary union accounting

Against all 583 original CAL29 spans, the five reviewed flag-storage addresses outside scalar metadata have zero overlaps. Checked exact manifests: CAL24 geometry a168bbb0b6328da56cfb37b2b141df8383c2dfa5, CAL23 metadata 363d54ed236c20c253d69147d2cfa6936b5ef393, CAL21 layout da5ea92d533dfed58c02ee6e79b4d79b6bff6023, CAL25 direct-index 6005868e25a4e74e8789d1886b4cb319818e3999 and CAL28 eight-byte supplement. The five are distinct one-byte spans from earlier admission evidence, not new discovery or new editable admission. Diagnostic union accounting: existing 583 spans/8175 bytes plus five separately reviewed flag-storage spans = 588 spans/8180 bytes. Preserve original CAL29 manifest and label supplementary union separately; do not confuse storage spans with XML nodes. No new physical or dynamic qualification.

Strict full geometry remains FAIL on the separate condition-list node per CAL40. Current generated output not published or edited. No new calibration admission, no native generation in this pass, no ASM/FLASH/stock values/XDF/generator/CI/hardware modifications. S01 OPEN.

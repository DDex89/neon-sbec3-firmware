# CAL-DISCOVERY-39 — stable XDF identity across inventory growth

2026-12-05. CAL38 report and two registry commits confirmed. Fetched published canonical XDF blob 0ef7d849e58220534e1a12b098b00951192a890a, curated XDF blob 5dcd713b2381518a030f12671e5039688b766122 and CAL24 geometry manifest blob a168bbb0b6328da56cfb37b2b141df8383c2dfa5.

## Read-only allocation policy evaluation

Independent JavaScript lexical metadata extraction, not native XML or generator execution. Canonical 37 items, curated 121 items, manifest 347 tables. Model identity uses item kind and storage address (plus mask for flags); curated IDs unique, highest 691. Union of curated keys and 347 manifest Z addresses gives 423 model keys, including 302 new table identities, excluding the separately inventoried extra condition node. This is not a generated XDF. All 37 canonical and 121 curated IDs preserved in model.

CAL38 sorted allocation is deterministic for a fixed set, but recomputation from the original baseline alone does not guarantee stability under future growth. An independent synthetic early-sorting key changed all 302 previously allocated new IDs in the stateless model. Persistent registry candidate instead retains every allocated ID, including reserved IDs for temporarily absent items, and allocates new identities above the existing high-water mark. Existing IDs unchanged on the same synthetic extension. This is a policy model, not an implemented migration.

## Executed checks

11/11 checks PASS: canonical baseline retention; curated baseline retention; unique model IDs; append 64 synthetic keys without reassignment; reverse initial input order; retain removed key reservation; restore key without reassignment; early-sorting insertion without reassignment; stateless negative control detects reassignment; reject duplicate prior IDs; reject duplicate incoming keys. Model full max ID 993. Allocation history intentionally matters when a registry is extended over multiple batches; determinism is relative to the same prior registry and same new key set. No claim of future format compatibility, no exhaustive identity collision proof beyond the tested inputs. No actual full CAL36 output re-read in this pass.

## Disposition

Recommend a persistent, versioned identity ledger with reserved retired IDs for any future approved implementation; use the previously verified curated baseline as compatibility anchor. Do not treat sorted recalculation as a stable migration strategy. Strict full geometry gate remains OPEN/FAIL per CAL36; no waiver or new structure admission. Physical units, retention and TunerPro remain open. No new native runs, DNS check, ROM hash, ASM, FLASH, XDF, either generator, stock values, CI or hardware changes. S01 OPEN.

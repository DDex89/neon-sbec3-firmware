# CAL-DISCOVERY-31 — conditional adaptation initialization and lifecycle evidence

2026-12-05. CAL30 documentation and both register commits confirmed. Re-read pinned source revision 6a128c3eb135f90bfbaf6e77cb61612e8c0db0f5, bank0 blob a29905d26d99f79d36cf41ae991b0f764dea5b11 and bank1 d52ae25c07425b84b3b70d4dba4e6aa60cfc4d26 unchanged.

## Initialization versus runtime use

Independent two-bank lexical review of literal array bases and named initialization/runtime routines: bank0 contains initialization and later read/update references; bank1 no corresponding literal references in this search. This does not exclude computed references or broad memory operations. Re-read bank0 lines 14268–14310, 16480–16570 and 12540–12600, confirming separate conditional initialization and runtime call contexts. No inference of unconditional initialization on all reset classes from these paths.

Historical original ReCore ROM retrieved again as base64 at revision 93e9658ba48077c5a859d703110e9eca15de09ad, path references/05269854/original/flash.bin. Blob e61e8c99813e95d2cfb4c8327c58bb2922fd01d0, decoded 131072 bytes. CAL28 SHA-256 reused, not recomputed. Stock initialization seed bytes are all zero; the conditional seed-copy branch is not enabled by this stock configuration. This is a static stock configuration observation, not a claim that the entire adaptive routine is inactive or that either RAM array always contains zeros.

## Persistence evidence boundary

Reviewed existing docs/en/eeprom-128k-audit.md (blob 6a15a1b4e3437a7c81cd940ac3b4b96a95889655) and docs/en/ram-map-128k.md (blob 506bc729f28075de0e5cd721fec5bc4ab2ce430b). Neither contains the searched literal array bases or named routines. Absence of documentation references does not prove absence of retention or persistence. Ordinary controlled shutdown, reset with retained supply, and loss of retained supply are distinct experimental conditions. No new physical or simulator retention evidence. Persistence, restore and complete reset-class behavior remain OPEN.

## Qualification and next

Keep the three direct-index structures as read-only research inventory; no promotion to editable XDF. Counts unchanged: 347 tables, 194 scalars, 39 condition lists, three direct-index structures, 583 total spans. Next: establish reset/persistence evidence via approved stationary bench or appropriate native model, distinguish retained RAM from explicit restore, and complete full native XDF verification. No new native regression, actual full XDF, CPU16, physical tests, or DNS check in this pass. No ASM, FLASH, calibration values, XDF, either generator, CI or hardware changes. S01 OPEN.

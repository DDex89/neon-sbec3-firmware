# HIGHSPEED17 replay status — 2026-12-21

- Original scoped native PASS and independent audit PASS were observed on 2026-12-19; see HIGHSPEED17_RECOVERY_CHECKPOINT.md. Original ZIP remains unavailable (no durable qualification or coverage credit).
- A second run was started after restoring the exact runner and nine source pins; another environment reset removed its output directory. Completion and archive identity cannot be verified. It is not a second credited execution.
- Verified current exact runner Git blob 593e6b2819a666701d30111a5fb28e8ef8f45da5 and SHA-256 8d5357c08c0bc2e11efda8ca11904fdf46deb6ed34416d87709218e240cfffce. Host observer self-test rerun: 14/14 PASS, zero native CPU steps.
- Exact independent auditor blob 38764b2799ce49b6fb2da53aedd40260e6a287e3; SHA-256 8fcfabd3d5768362ba9f09fceb60cb8591e700e20fbcb95c3bf6ee44c4a61b72; syntax check PASS.
- Added replay_highspeed17.py, a single-command durable local replay helper (Python and Git, approved repos only, exact revisions, nine blob IDs and stock ROM SHA check). Syntax check PASS; end-to-end helper not executed in this session. Runner and auditor remain unchanged.
- Usage from an existing checkout containing this helper: python replay_highspeed17.py [output-directory]. Default Windows output is the registered Desktop; creates a unique subdirectory, retains native archive, log, independent audit JSON and receipt with archive SHA-256. No push, no firmware edits, no reclassification.
- Next admission gate: audit and publish a newly generated archive with its own SHA-256; confirm remote bytes. Keep physical validation deferred. Do not attach the original archive SHA to new bytes.

# CPU16-G05-MMIO-FAULT-REQUAL-01-20261212 — owner native PASS, reviewed

Owner attachment: 05_CPU16_MMIO_FAULT_REQUAL_20261212_055503_777067868.zip (9031 bytes).
SHA-256: 441549e0580731ea9d24d5b15f5ea0019131d70668dc9661e94652aff1a4ea92.
ZIP CRC PASS, 3/3 SHA256SUMS entries PASS, exit code 0, 16 PASS lines, Python 3.14.4.
Primary members:
- native.json (165875 bytes): f2a73c38cd47b3148db23609997ca47b7e942397a623ce8cd487f386e3b8c283
- launcher.log (912 bytes): eb47fdeb3291be515e86992d65cd61ee29b30ba557ba05d0ce990bc0e8101e39
- exitcode.txt (2 bytes): 9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa

Runner 223c4197c99ce569ec50c8bb3c85736227074660 blob 83142b9c34a573176d8688d07b2c12350227bf60 SHA256 7d03de20b52a0ede9086b1ec0c15dd04eab181ceeb2c1b8913bfd9a6e7254bbd. Core revision afa7bdb4043e2b3341a329a5c1bcca48dba3304e, four reported Git blobs independently fetched and matched. Six original dependency SHA pins plus fixture and replacement fault module match prepared runner. No new runtime by reviewer.

| Metric | Expected | Observed |
|---|---:|---:|
| Cases | 16 | 16 |
| Decisions | 42 | 42 |
| Attempts | 18 | 18 |
| Completed | 4 | 4 |
| Access faults | 12 | 12 |
| Internal faults | 2 | 2 |
| Admission denials | 4 | 4 |
| Latched denials | 18 | 18 |
| Boundary faults | 2 | 2 |
| Reset vector reads | 16 | 16 |

Both CPU and RawFrameCPU independently report these eight cases with identical outcome sequences:
- lifecycle: denied, completed, access_fault(permission_or_width), latched_denial, latched_denial after warm reset, denied, completed with fresh session.
- rom: access_fault(permission_or_width), latched_denial.
- partial_ram: access_fault(unmapped), latched_denial.
- partial_mmio: access_fault(permission_or_width), latched_denial.
- mutating_write: access_fault(device_fault), latched_denial.
- invalid_read: access_fault(device_read_value), latched_denial.
- internal: internal_fault(RuntimeError), latched_denial.
- external_boundary: boundary_fault(external_boundary_change), latched_denial.

Independent offline review of native.json: 182 assertions PASS (84 before/after boundary receipt matches, 24 unchanged denied/boundary snapshots, 18 dispatch step increments, 14 gate checks, 14 partial-effect policy checks, 14 fault PC checks [lifecycle exempt from fixed PC expectation], 4 reset vector checks, 4 callback mutation checks, 2 partial RAM, 2 partial MMIO, 2 invalid-read mutation). Row counts independently summed. Partial RAM retains 0000abcd, partial MMIO retains abcd, callback writes retain 1234 with no successful transfer trace, invalid read retains 5500 with no successful transfer trace. Not atomic, no rollback.

Owner native PASS in the defined synthetic host scope. New ISA forms 0, nominal/observed/physical CLT null, stock ROM null. Historical original still not recovered, no historical coverage credit. Full primary ZIP remains in the conversation attachment; this Git record is a review, not the original archive. Coordinator admission and primary-file publication pending. No registry changes. Next: IRQ recognition integration, separate from IRQ7/arbitration/entry.

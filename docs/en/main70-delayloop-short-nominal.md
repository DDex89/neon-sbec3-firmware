# MAIN-70 — short DelayLoop nominal qualification

2026-12-05. The owner supplied neon-sbec3-firmware-aa1984f1721dd60c5e3ed302baf710b3c7124658.zip. Reuse gate MAIN-62 applied. Recent Stock, Bench, ReCore, FCC and DinoFuel commit summaries reviewed; existing CAL55/MAIN67 ordinary paths and parallel semantic qualification suites not repeated.

Archive 6880864 bytes, 468 ZIP entries, CRC test PASS. Manifest blob 2c4fd09038e22f70fd58418e37c90f563c1611a7 matches MAIN69 remote pin. All 23 manifest inputs independently checked against archive bytes: Git blob SHA-1, SHA-256 and size all match. Four candidate components extracted together in an isolated local directory, preserving the published candidate aa1984f1721dd60c5e3ed302baf710b3c7124658. No main-core edits.

Original 05269854 ROM SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38 and 42-byte DelayLoop fragment SHA-256 3dcd89bfb924ff088bb3bb433f44a3c4c14720bc6fde1f4fa5529297d434ad1a independently verified. Executed only previously excluded short-input domain E=0..4, five initial D patterns, three non-overflowing AM values (0, 1, -1), both shared-interpreter frame modes. Checked normal return, seven modeled instructions per call, E arithmetic, AM doubling under the candidate model, and selected register preservation. Python 3.13-compatible script compiled and executed successfully.

| Frame mode | Completed calls | Modeled instructions |
|---|---:|---:|
| CPU | 75 | 525 |
| RawFrameCPU | 75 | 525 |
| Total | 150 | 1050 |

All assertions passed. Ten exploratory completed calls excluded from headline count to avoid overlap. Historical reported MAIN completed execution total 1149770 + 150 = 1149920; not globally unique scenarios or independently rerun historical total. Nominal short routine contract qualified on this candidate only. Full CCR/DSP semantics and physical delay remain outside this test; no hardware time inferred. Seven matching 128-KB routine bodies were already documented in MAIN67; no new sibling execution claimed. Family G still open.

Exact executed portable runner published at commit 33d79353d7a8c244881490d45f5c3f421fec97e8, tools/stock_main70_delay_short_nominal.py, local and re-fetched Git blob a5e521d95b75e2407b7be883dd86625236f91a0c, SHA-256 79a6b7b11e1e8281ea5ac27959944697a8cdd48799a58fd2db38c8ee38efe518. Stdout SHA-256 64761dae2394e713d470f264cafd8cdc557af536e13b4d15f63e98ef94aa46f2. Place runner beside the four exact candidate component files; the script verifies all pins and requires the original ROM supplied by owner.

MAIN68/69 BLOCKED_LOCAL_CANDIDATE cleared for this candidate and nominal scope. No repeat of ordinary-delay, baseline unsupported attempts or parallel 18 suites. No changes to firmware, ASM, FLASH, calibration, XDF, emulator, CI or hardware. Lookup2D deferred, Windows/TunerPro DEFERRED_POST_S01. B03/B04/S01 OPEN.

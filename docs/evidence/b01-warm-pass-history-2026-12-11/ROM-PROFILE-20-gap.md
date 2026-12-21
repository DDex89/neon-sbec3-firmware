# Group 03 — SCI service boundary

Base c033038673bc1417417b231bb17f97caf2ea27a3. Controlled CPU16 calls following the stage 17 boot and handshake. No scheduled interrupts or clock calibration in this test. Empty frame Mode 02 PID 02. Five ROMs, 130 cases each plus one immediate normal request after each case and one initial reference per ROM.

At every split after bytes 1 through 6, 0–12 ObdRequest invocations preserved the response (390 cases). At 13 calls the service changed from state 14 to 13 before the suffix. At 14 it rearmed. No response in the 120 cases with gaps 13–16. At exactly 13 the suffix was supplied before rearming and the next request started with a fresh service call. The initial exploratory harness advanced past state 13 and failed its end check. The saved runner stops on state 13.

Status masks 02, 04, 08 and 0E were supplied at each of seven positions. In all 140 cases the receive count skipped that byte and no reply was emitted. All 650 follow-up requests returned the reference bytes. This establishes a service-count threshold under the tested call ordering. It does not establish a physical timeout or actual serial error generation. Historical coverage 417 unchanged.

Run from the repository root with python tools/qualification/run_group03_gap20.py --rom-dir ROM_DIR --out gap20.json then python -m zipfile -c evidence.zip gap20.json and python tools/qualification/verify_group03_gap20.py evidence.zip.

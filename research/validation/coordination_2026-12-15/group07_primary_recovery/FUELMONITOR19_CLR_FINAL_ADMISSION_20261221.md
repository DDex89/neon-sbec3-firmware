# FuelSenderMonitor19 — native scoped PASS

Base 47c27b77ed8815b50fc09c09d526542b3975ae22. Windows owner replay on firmware ad00ed9cdadcbedd02a4c4e3d37b2f8486296159, ROM 05269854 SHA256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38.

Archive 07_FUELMONITOR19_CLR_20261221_183121_889525.zip SHA256 f3eb402960aefdb42c28c8c33c534a5d114d4bd880e5a5932a2d7ec14b75fd79. Archive hash verified and independent auditor rerun successfully in review environment. Runner SHA256 fdeceb7bb6d0b2f4be10caed904e8608566505c01d61e7cf09b7e6734d272de4. Observations SHA256 767f18ceae8afbc2d3c72fefa746ad878fb76d4e7221b2cbfe740b73e499fe45.

3136/3136 MAIN passes, 12 natural counter writes, threshold reached after 3072 passes, 48 rejects, 1 admission and 1 low report at zero-based index 3103, fault row $3AD7 clock 623125176. Zero high reports, CAM errors and division overflows. Raw mux $0328=0, battery 227, no crank/cam edges, no state forcing. Physical DEFERRED; additive global coverage 0. Supersedes incomplete 2304-pass status for this exact scope only.

Next: high threshold (>230, verify exact comparator from ROM), recovery and reference behavior under natural ADC stimulus; preserve low baseline and source pins. IAC EDIVS and TPS retention remain separate blockers. Binary archive retained in owner upload; this commit is documentary only, not binary publication. G00/G01 intake requested without duplicate coverage.

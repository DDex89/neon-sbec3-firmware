# TCC-29 — nominal variable TPS observation on 05269854
2026-12-07 (Asia/Jerusalem). Owner: Stock SBEC3/main. Technical PARTIAL. Physical DEFERRED.

## Evidence
Owner-executed archive TCC29_NATIVE_20261207_022731.zip SHA-256 db258aff3a685f8809e34cb511b97a2363b209141dc38b35cd4f895793840906; inspected independently in chat. Local HEAD a5be9643e32ec3e4576a9dd696b70aa7f29bca80; Python 3.14.3; exit zero, stderr empty. CSV SHA-256 f901efe909b8f0e98630340760701f4c3eaa7b2095d42a9ffb88e2f778de1718; runner SHA-256 57e0759d783eda3aa5e48bf611e57332366e78fa7d68f2138c12a3fa79fc9984; summary SHA-256 a14c4677d07a692f4718babae90d1e169f932be6a13607f08134be7af48a3afd. Runner contains original image digest assertion; no independently recomputed image hash in this review. Archive remains owner-held; archive code not executed in chat.

24 cycles at supplied 800 rpm; 3.600000024 modeled seconds after boot. 3158 CSV rows and distinct clock samples; 5 input changes, 4 input codes. 1636 rows at 40, 614 at 55, 466 at 80, 442 at 45; observed field labeled throttle_state is 144 in every sampled row. 302 IdleControl and 469 IacStepperDrive entries; no reported CAM errors or division overflows. These are observations, not independent assertions of TPS conversion or learning.

## Independent archive-to-archive comparison
Compared with registered MAIN74_IAC_20261207_010202.zip. Removing the five input-change marker rows and the additional input column yields 3153 rows on each side. At corresponding row ordinal all shared numerical state columns other than clock are equal. 2268 clock values differ; two adjacent event labels exchange order (IacFixedTarget and IacStepperDrive). Thus state-column equality does not imply identical instruction timing or trace identity. One new nominal owner-executed trajectory; no aggregate independent case count increment for shared observations.

## Disposition
Input change observation PASS; sampled field constant. Actual ADC conversion, field identity, complete learning and retention, first valid conversion and TPS-to-TCC functional integration remain OPEN. A sampled value is not a proof of absence of transient changes. Distinguish model input, acquisition result, processed value and consumer in future ordinary observation; do not infer stock defect. No further identical sweeps warranted. No new execution in this review; no firmware, calibration, XDF, emulator, CI configuration or hardware changes.

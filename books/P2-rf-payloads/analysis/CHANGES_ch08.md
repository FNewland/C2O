# P2 Chapter 8 — changes

## 2026-12-01 — first draft (agent P2b)
- Wrote `chapters/08_spectrum_monitoring_geolocation.md` (≈5200 words), 5 worked examples, 10 problems.
- Script `analysis/ch08_geoloc.py`; log `NUMBERS_ch08.md`. Figures 8_1_roc, 8_2_tdoa_fdoa, 8_3_crlb.
- Plan deviations: `geoloc` tool does not exist; computed with own scripts. BARNES2017 benchmark not reproduced line by line (scenario details not read); compared in character only: single snapshot at 162 MHz is FDOA-limited (164 km), multi-snapshot TDOA reaches 73 × 14 m. Added AIS-position Doppler check (WE8.5) and per-burst TDOA CRLB (0.37 µs for AIS).
- No baseline finding. Requirement implications noted: emitter/receiver oscillator stability ≈10⁻⁸ over a pass for Doppler positioning; S5 orbit knowledge enters geolocation directly.

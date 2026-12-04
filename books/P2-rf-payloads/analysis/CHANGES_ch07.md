# P2 Chapter 7 — changes

## 2026-12-01 — first draft (agent P2b)
- Wrote `chapters/07_adsb_from_orbit.md` (≈5000 words), 4 worked examples, 10 problems. What-if only; no extensions.
- Script `analysis/ch07_adsb.py`; log `NUMBERS_ch07.md`. Figures 7_1_ppm, 7_2_garbling, 7_3_adsb_cn.
- Plan deviations: WE7.3 replaced recorded-frame pyModeS lab by own CRC-24/CPR decoding of published example frames plus a PPM Monte Carlo (no recording available); Fig 7.3 footprint map replaced by garbling curves (no coastline data offline); GOMX-1 frame-count comparison problem dropped (mission duration not in source); added WE7.4 data volume and thinning.
- No design-review finding (what-if). Observation: keeping every frame needs 9.7× HIGH capacity; on-board thinning required.

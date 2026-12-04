# P1 Chapter 1 — Changes

## 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/01_optical_payload_in_mission.md` (≈6 300 words): STM, requirement families, verification
  methods (ECSS-E-ST-10-02), comparator instruments, platform flow-down, RSSSA licensing, fixed vs designed.
  WE 1.1 (EOSAT-1 requirement set PLR-01…12 with verification methods) and WE 1.2 (SpaceCDF first cut);
  8 problems with answers.
- Script `analysis/ch01_requirements.py` (+ `.out`, `.json`); numbers in `analysis/NUMBERS_ch01.md`.
- Figures: `fig_P1_01_1_stm`, `fig_P1_01_2_gsd_swath`, `fig_P1_01_3_flowdown` (scripts in `figures/scripts/`).
- Comparator values re-read by WebFetch on 2026-12-01 from sources already in SOURCES.md (HAWKEYE: 8 bands
  412–867 nm, ~120 m, 575 km, scene 200 × 600 km, 9-day repeat, 10:30; KNIGHT2014: 185 km, 30/15 m, 886 mm
  EFL, 14 FPMs × 494 detectors, 3.6 ms, 14→12 bit, SNR 130/130/90; GASCON2017: 295 km, 786 km, 20.6°, TMA,
  13 bands; PLANET-SPECS Table 1-A; SIMERA-TS100; OCI). No new references; the editor may widen the
  "Supports" fields of those entries.

**Design-review finding P1-DR-02 (provisional number).** SpaceCDF `size_optical_imager` overstates swath
(280.2 vs 273.5 km: full angle inside a half-angle tangent) and data rate (1920 Mbit/s from a fixed 40 MHz
read rate, against 95.9 Mbit/s at 244 Hz); its aperture rule (max of f/8 and 1.22λh/GSD) ignores SNR, and its
mass relation is unsourced. Options: correct the function (use `camera_geometry` geometry and the
velocity-matched line rate; add an SNR-based aperture criterion); or document its limits in D1. Owner:
SpaceCDF / D1. Text: Ch. 1 WE 1.2, Ch. 3 §3.1.

**Plan deviations.** Script named `ch01_requirements.py` (task naming) instead of `01_requirements.py`. STM
and comparator data are embedded in the figure scripts / analysis JSON instead of `figures/data/*.yaml|csv`.
OCI is not plotted in Fig. 1.2: its swath is not stated in the verified source. PLR numbering and values are
a P1 proposal (PLR-04 0.5 % out-of-band, PLR-06 2 × Ltyp, PLR-08 MTF ≥ 0.2) for the author's review.

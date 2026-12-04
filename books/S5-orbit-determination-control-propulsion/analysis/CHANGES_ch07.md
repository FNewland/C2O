# S5 Chapter 7 — changes log

## 2026-12-01 — drafting pass (chapters 5–8 agent)

- Wrote `chapters/07_estimation.md` (about 6400 words): state-transition matrix, normal equations, a priori,
  consider parameters, EKF with Joseph update, SNC and DMC, the lag rule for white-acceleration filters,
  smoothing, consistency tests, covariance analysis, on-board navigation; five worked examples; 10 problems.
- Library `ch07_odlib.py` (stand-in for tools/orbitdyn + tools/odkit): J2–J4 + drag with co-rotating
  exponential atmosphere referenced to 6.45e-13 kg/m³ at the TLE orbit's mean WGS-84 geodetic altitude of
  505.8 km (series baseline), so that the orbit-mean density equals the design value (consistent with
  Ch 1's S5-DR-01); variational STM; Gauss–Newton batch with a priori. Checked: acceleration against the
  potential gradient (5e-9 m/s²), STM against finite differences (4.4e-9 relative).
- Scripts: `ch07_batch_gps.py`, `ch07_ekf_gps.py`, `ch07_range_only.py`, `ch07_burn_calibration.py`,
  `ch07_covariance.py`, `ch07_problems.py`. Figures 7.1–7.4. Numbers in `NUMBERS_ch07.md`.
- Plan deviation: PLAN example (a) asked for simulator telemetry exported and committed. A full simulator
  run was not made; instead the truth is the simulator's own orbit (SGP4 of the TLE) and the noise is the
  simulator's GPS model re-implemented exactly (aocs_basic `_publish_gps_pvt`, PDOP draw). The chapter says so.
- Findings exposed and reported in other chapters: drag on the simulator's orbit is ~1/30 of configured
  (S5-DR-81, Ch 8); formal covariance 18.5× smaller than actual for SGP4 truth (teaching point, not a DR).
- X3 now backed by analysis (see EXTENSIONS_ch07.md). With the geometric B of S5-DR-51 the 24 h X3 limit fails.
- No new references. Nothing outside the named files was changed.

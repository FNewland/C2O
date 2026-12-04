# S5 Chapter 6 — changes log

## 2026-12-01 — drafting pass (chapters 5–8 agent)

- Wrote `chapters/06_od_measurements.md` (about 5800 words): measurement models and partials (GNSS PVT and
  pseudorange, range, range-rate, angles), UERE budget, GNSS geometry from orbit, receivers and operating
  constraints, ranging and Doppler, media, TLE as a priori, EOSAT-1's measurement set; two worked examples;
  8 problems with answers.
- Scripts: `ch06_gps_error_budget.py`, `ch06_tracking_geometry.py` (imports the simulator's
  `OrbitPropagator.contact_windows` and reproduces O1's 103 passes / 48 h), `ch06_problems.py`.
  Figures 6.1 (`fig_s5_06_1_pdop.py`) and 6.2 (`fig_s5_06_2_tracking.py`). Numbers in `NUMBERS_ch06.md`.
- Read [GPS-SPS-PS] Tables 3.4-1 and 3.4-2 (WebFetch, 2026-12-01): SIS URE 7.0 m 95 % (all AOD, global),
  3.8 m (zero AOD), 9.7 m (any AOD); URRE 0.006 m/s 95 %. Position standards (Table 3.8-3) not used.
  Read [TraCSS-OMM] (2026-12-01): its wording is "not recommended for assessing mutual physical or
  electromagnetic interference" and not suitable for numerical integration; the PLAN/SOURCES summary
  "unsuitable for collision assessment" is a paraphrase that the editor may wish to tighten in SOURCES.md.
- **Design-review finding S5-DR-61 (provisional), low severity.** Simulator GPS errors are white and PDOP
  is redrawn at random each update, not from geometry; noise is 2.26× the open UERE budget (conservative).
  Options (a) keep and teach, (b) add Gauss–Markov SIS error, (c) almanac-driven PDOP. Owner: editor / S4.
- Observation: the simulator's PDOP after a fix is 1.2 ± 0.3 (σ ≈ 6 m per axis), not the 1.8 initial value
  that NUMBERS.md "supporting values" uses for 9 m; both are quoted in the chapter.
- Plan deviations: PLAN Fig 6.3 (PN code schematic) omitted (described in text); the PDOP figure uses an
  idealised Walker constellation [ASSUMPTION] instead of a committed almanac (no web budget to fetch one);
  export-control speed/altitude limits named but not quantified (no verified source; L1 owns them).
- No new references; extensions X1 and X2 used as defined. Nothing outside the named files was changed.

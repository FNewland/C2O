# S5 Chapter 5 — changes log

## 2026-12-01 — drafting pass (chapters 5–8 agent)

- Wrote `chapters/05_drag_and_lifetime.md` (about 6350 words): thermosphere drivers, density models,
  ballistic coefficient from geometry, circular and eccentric decay, Monte Carlo lifetime band, along-track
  error from density error; three worked examples; 8 problems with answers.
- Scripts: `ch05_lifetime.py`, `ch05_density.py`, `ch05_projected_area.py`, `ch05_lifetime_band.py`,
  `ch05_density_error_alongtrack.py`, `ch05_problems.py`. Figures 5.1–5.4 (`fig_s5_05_1_density.py`,
  `fig_s5_05_2_decay.py`, `fig_s5_05_3_area.py`, `fig_s5_05_4_band.py`). Numbers in `NUMBERS_ch05.md`.
- Density: NRLMSIS 2.1 via pymsis (run locally, nothing vendored) and the MIT spacecdf-common global-mean
  table; the configuration's CIRA-72-based exponential table is carried in the script only to reproduce
  `prop.yaml` (not reprinted in the book; source listed as closed further reading).
- **Design-review finding S5-DR-51 (provisional).** Configured drag area 0.070 m² (B 77.9 kg/m²) is below the
  bus ram face 0.0827 m²; Sun-tracking wings give 0.265 m², B 21.3 kg/m², drag make-up 27.65 m/s per year,
  natural lifetime about 3.3 yr. Options (a)–(d) in §5.3.2. **Duplicates S5-DR-31 of Chapter 10** (budget side)
  and relates to S5-DR-01 of Chapter 1 (altitude of the design density); the renumbering agent should merge
  S5-DR-51 into S5-DR-31 or keep both with cross-references.
- **Discrepancy for the editor (not a DR).** `prop.yaml`'s NRLMSIS cross-check (4.7 yr at F10.7 = 140; 33 yr
  sustained F10.7 = 70) could not be reproduced: this book gets 5.45 and 29.2 yr with the same model family
  (global mean, Ap 12); the densities agree with an independent pymsis run to 3 %. The book quotes its own
  values. The configuration comment should state its Ap, averaging and stop altitude, or be updated.
- Plan deviations: script names follow the drafting instruction (`chNN_<topic>.py`) instead of PLAN's
  `05_<topic>.py`; tools/lifetime does not exist, so the integrators live in the scripts. PLAN's example (b)
  is presented as a finding instead of "after the author's ruling", since Q1 is open; the configured B stays
  the book's working value.
- No new references; no new extensions. Nothing outside the named files was changed.

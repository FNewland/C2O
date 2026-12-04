# S5 Chapter 1 — drafting log

## 2026-12-01 — first draft (agent S5a, chapters 1–4)

- Wrote `chapters/01_orbit_engineers_job.md` (about 6 300 words): outcomes, §1.1–1.5 as PLAN.md, worked examples
  1.1 (orbit from the TLE) and 1.2 (capability bounds), Tables 1.1–1.3, Figures 1.1–1.2, 8 problems with answers.
- Scripts: `analysis/ch02_astro.py` (shared library), `analysis/ch01_baseline.py`, `analysis/ch01_problems.py`;
  figures `fig_s5_01_1_lifecycle.py`, `fig_s5_01_2_groundtrack.py` with the shared helper
  `figures/scripts/s5_fig_ch01_04_common.py`. Numbers in `NUMBERS_ch01.md`.
- New source `[ECSS-M-10]` in `SOURCES_ch01.md` (phases and reviews verified in the fetched ECSS-M-ST-10C text).
- File slug chosen: `01_orbit_engineers_job.md` (PLAN.md gives titles, not slugs).

### Deviations from PLAN.md
- Problems: 8 instead of 6 (added capability with 0.5 kg and burn times, so that most problems have numerical answers).
- The plan states the simulator's LLA uses "a spherical 6371 km Earth". It uses the WGS-84 flattening on a 6371 km
  equatorial radius (`smo_common/orbit/propagator.py _eci_to_lla`). Reproducing orbit.yaml's "513 km (503–530)"
  confirms this; the chapter states it. The Ch 2 problem on the spherical LLA was adjusted accordingly.

### Design-review finding
- **S5-DR-01 (provisional)**: the drag line's design density (6.45 × 10⁻¹³ kg/m³) is quoted "at 513 km", which is the
  simulator-convention altitude; the WGS-84 mean altitude is 505.8 km. Density there is 1.118× higher (NRLMSIS 2.1
  scale height 64.7 km at F10.7 = 140), drag make-up 8.45 instead of 7.56 m/s per year, +2.07 m/s on the 2-year
  requirement with margins, which removes the +1.6 m/s blowdown margin. Options in §1.4.1; to be closed in Ch 5/10.

### Observations for other owners (no change made)
- `tools/c2o_core/VALIDATION.md` §3 and `tests/test_orbit.py` treat 513 km as a WGS-84 mean geodetic altitude
  (a = 6880.6 km, i_SSO 97.411°). The simulator's 513 km is 7.1 km above the WGS-84 mean (505.8 km), so a = 6873.6 km
  on that reading; for the c2o_core maintainer.
- The manual `07_orbit_ops.md` quotes a = 6873.7 km, a third value beside 6871.9 (Kepler) and 6868.9 (Brouwer); it is
  close to the mean geocentric distance (6873.4 km).

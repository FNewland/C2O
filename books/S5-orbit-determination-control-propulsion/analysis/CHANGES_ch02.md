# S5 Chapter 2 — drafting log

## 2026-12-01 — first draft (agent S5a)

- Wrote `chapters/02_two_body_frames_time.md` (about 5 600 words): §2.1–2.5 as PLAN.md plus §2.1.3 (elements to
  state), §2.3.4 (frame/time table for EOSAT-1 products) and §2.4.3 (time-tag accuracy); worked examples 2.1 (T-0
  state in TEME, ITRF, geodetic, checked against astropy to 12.5 m) and 2.2 (osculating vs mean a); Tables 2.1–2.2;
  Figures 2.1–2.3; 8 problems with answers.
- Scripts: `ch02_astro.py`, `ch02_frames_time.py`, `ch02_osculating_vs_mean.py`, `ch02_problems.py`; figures
  `fig_s5_02_1_frames.py`, `fig_s5_02_2_osculating.py`, `fig_s5_02_3_timescales.py`. Numbers in `NUMBERS_ch02.md`.
- New source `[IERS-BULC]` in `SOURCES_ch02.md`.
- Analysis scripts are named `chNN_<topic>.py` as the drafting instructions require, not `02_frames_time.py` as in
  PLAN.md.

### Deviations from PLAN.md
- Problem 2.5: the plan's "spherical LLA differs from WGS 84 by up to about 14 km" is true for a true 6371 km sphere
  (+7.1 km at the equator, −14.2 km at the pole); the simulator's convention differs by a nearly constant 7.1 km. The
  problem asks for both.
- Worked example 2.1 compares with the simulator's convention as re-implemented from its description, not by
  importing `smo_common` (GPL boundary of TOOL_MAP §1.8).

### Observation for S6/S7 (no change made)
- `mission.yaml` labels the CUC epoch "J2000.0 = 2000-01-01T12:00:00 UTC". J2000.0 is 12:00:00 TT = 11:58:55.816 UTC;
  software assuming one and receiving the other is off by 64.184 s (489 km along-track). Stated in §2.4.2.

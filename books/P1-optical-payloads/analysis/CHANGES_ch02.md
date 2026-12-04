# P1 Chapter 2 — Changes

## 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/02_imaging_geometry.md` (≈5 900 words): acquisition modes, flat/spherical ground sampling,
  pushbroom timing with Earth rotation and crab, coverage-fraction and simulated revisit, cloud, solar zenith
  and glint, geolocation (control vs knowledge). WE 2.1–2.5; 8 problems with answers.
- Scripts `ch02_geometry.py`, `ch02_revisit.py` (extends H5 to 0–75° latitude; reproduces H5 at the
  equator), `ch02_sun_glint.py`; numbers in `NUMBERS_ch02.md`; assumptions A-03, A-04 in `EXTENSIONS_ch02.md`.
- Figures `fig_P1_02_1` … `fig_P1_02_5`. Fig 2.5 computed in a Sun-fixed frame with the O1 LTAN (10:01)
  rather than with `sim/tools/orbit_tools.py` (local solar time is independent of Earth rotation for an SSO);
  results are equivalent for this purpose.

**Design-review finding P1-DR-01 (provisional).** Sun glint in the eastern swath: a ≈35°-wide latitude band in
every season has glint angles < 20° (illustrative limit) at the east edge, minima 6.2–12.8°; `planner.yaml`
has a solar-elevation gate but no glint constraint. Options: (a) mask on ground; (b) add a glint-angle field
to planner opportunities; (c) roll west for ocean targets (limited by `max_off_nadir_deg`); (d) along-track
tilt of the instrument. Proposed (a)+(b). Owners: P1 Ch. 9 (limit), O1/planner.

**Design-review finding P1-DR-03 (provisional).** Band-to-band offset from Earth rotation: 1.18 px per 100 µm
of line spacing at the equator (crab 3.71°), varying with latitude, against PLR-09's 0.2 px. Options:
(a) minimum line spacing + ground correction; (b) yaw steering in S4; (c) apply PLR-09 after ground
correction. Proposed (a)+(c). Owners: P1 Ch. 8, S4.

**Plan deviations / corrections.** WE 2.4's sign check in PLAN.md ("glint west of nadir") is wrong for a
morning (10:01 LTAN) pass; the minimum glint lies east, on the Sun side. Corrected in the text.
WE 2.3 now reports 9.40 d (2 s sampling) where H5 printed 9.39 d (coarser sampling); both are stated.
Chapter length 5 900 words against the plan's 7 000 estimate.

# S5 Chapter 8 — changes log

## 2026-12-01 — drafting pass (chapters 5–8 agent)

- Wrote `chapters/08_orbit_products.md` (about 5700 words): SGP4 theory, TEME, WGS-72; B* and what it absorbs;
  SGP4 accuracy against a numerical orbit; TLE format, Alpha-5, OMM; differential correction and the
  simulator's burn re-fit; CCSDS ODM messages; screening ephemeris with covariance; orbit uplink;
  four worked examples; 8 problems with answers.
- Scripts: `ch08_bstar.py`, `ch08_sgp4_vs_numerical.py`, `ch08_tle_fit.py` (calls the simulator's
  `OrbitPropagator.apply_delta_v` directly), `ch08_write_oem.py` (prints an OEM excerpt; `--out` writes the
  full 72 h message, not committed), `ch08_problems.py`. Figures 8.1 and 8.2. Numbers in `NUMBERS_ch08.md`.
- **Design-review finding S5-DR-81 (provisional).** The `orbit.yaml` TLE's B* = 1.0e-5 ER⁻¹ is equivalent to
  B = 7848 kg/m²; SGP4 decays 1.45 m/day against the configuration's 37.49 m/day (×25.8). B* = 2.58e-4 would
  match. Options (a) change B*, (b) add a drag-decay term with re-fit, (c) document. Owner: author, simulator, O1.
- **Design-review finding S5-DR-82 (provisional).** `sim/tools/orbit_tools.py` uplinks the state as six
  float32 SET_PARAM commands (0x0231–0x0236) with no epoch: 0.5 m / 0.49 mm/s quantisation (≤ 63 m/day drift)
  and 7.6 km per second of execution-time error. Options (a) epoch + double precision, (b) uplink mean
  elements, (c) time-tagged execution. Owner: S7 / simulator. (Semantics of how the on-board software consumes
  the parameters were not traced; the finding is stated "as the tool stands".)
- Read [TraCSS-OMM] for Alpha-5 (letters A–Z without I and O for 10–33, numbers 100 000–339 999) and OMM fields.
- Removed an unverified "further reading" item (Spacetrack Report No. 3) to respect the brief.
- No new references; no new extensions. Nothing outside the named files was changed.

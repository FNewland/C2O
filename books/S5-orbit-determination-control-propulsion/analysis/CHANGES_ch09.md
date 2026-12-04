# CHANGES — Chapter 9 (drafting pass, 2026-12-01)

- Wrote `chapters/09_manoeuvre_design.md` (≈7 200 words): sections 9.1–9.6 as PLAN.md, four worked examples
  (1 km raise and burn times; finite-burn loss checked by integration; out-of-plane error of the disposal; cost of a
  0.05° inclination change), Tables 9.1–9.5, Figures 9.1–9.3, verification note, summary, 9 problems with answers.
- Scripts: `ch09_common.py` (shared constants, config reader, blowdown model; also used by Ch 10–12),
  `ch09_impulsive.py`, `ch09_finite_burn.py`, `ch09_execution_error.py`, `ch09_problems.py`; results in `NUMBERS_ch09.md`.
- Figures: `fig_s5_09_1_burn_geometry`, `fig_s5_09_2_finite_burn`, `fig_s5_09_3_timeline` (scripts in figures/scripts).
- Plan deviations: script names follow the drafting instruction `chNN_<topic>.py` (PLAN lists `09_impulsive.py` etc.).
  Section 9.3 split into 9.3.1 arc losses, 9.3.2 disposal burns, 9.3.3 attitude. `tools/deltav` and `tools/orbitdyn`
  do not exist; the scripts carry their own implementations.
- Findings (not raised as DR): the six disposal burns (329–450 s) all exceed the 300 s default `abort.t_burn_max_s`;
  prop.yaml already notes the PROP_SET_LIMITS step, and the chapter states it as a procedure requirement. The apsidal drift
  of the disposal orbit (−3.60 °/day) means burns must be re-timed to the current apogee; for O1 NOM-014.
- Reconfirmed prop.yaml's 0.005 % gravity loss for a 32 s burn: it corresponds to inertially fixed thrust; velocity-tracking
  thrust has no loss in a.
- New source: [EDELBAUM-1961] (closed, further reading), see `SOURCES_ch09.md`.
- Open: σ_a = 5 m per OD solution in the calibration example is an assumption pending Ch 7's covariance analysis.

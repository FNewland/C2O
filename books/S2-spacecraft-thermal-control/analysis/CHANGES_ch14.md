# CHANGES — Chapter 14

## 2026-12-01 — Draft pass 1

- Wrote `chapters/14_correlation.md` (about 5 050 words): meaning and limits of correlation, GEVS §2.6.4.5 criteria,
  sensitivity-guided parameter choice, weighted least squares and identifiability, designed separating case,
  transient correlation, test-to-flight model, in-orbit correlation and trending; WE14.1 synthetic balance
  correlation, WE14.2 flight-prediction uncertainty, WE14.3 in-orbit fit; 7 problems; figures 14.1–14.3.
- Scripts: `ch14_simarticle.py` (simulator network loaded read-only as the test article), `ch14_correlation.py`,
  `ch14_inflight.py`, `ch14_problems.py`; figure scripts `fig_S2_14_1_scatter.py`, `fig_S2_14_2_sensitivity.py`,
  `fig_S2_14_3_inflight.py`. Numbers in `NUMBERS_ch14.md`.
- Plan deviation: the plan's "simulator as test article" is realised with the simulator's network module and the
  book's own flux and dissipation inputs, not the full engine (`thermal_network_runs.py`); this keeps the test
  deterministic and makes the code-to-code check exact. WE14.2 of the plan became WE14.3; a new WE14.2 propagates the
  fitted covariance to flight predictions.
- No design-review findings. Observation for the editor: the internal (εA)_eff couplings cannot be identified from
  three steady balance cases (factor-of-two uncertainty) but do not affect flight predictions; recommend a designed
  fourth case with a heater on the −Z face in X7.

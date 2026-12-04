# CHANGES — Chapter 15 (drafting pass, 2026-12-01, agent S5d)

- Wrote `chapters/15_end_of_life_disposal.md`: sections 15.1–15.7 as PLAN.md, four worked examples (disposal and residual life in
  six scenarios; partial disposal and success probability; what-if sail X7; CanX-7 benchmark), Tables 15.1–15.5, Figures
  15.1–15.3, verification note, summary, 9 problems with answers.
- Scripts: `ch15_disposal.py` (orbit-averaged eccentric decay with time-varying NRLMSIS density; runs about 4 min),
  `ch15_disposal_scan.py` (Figure 15.1 data, about 1.5 min), `ch15_sail_sizing.py`, `ch15_problems.py`; NUMBERS_ch15.md.
  Figures `fig_s5_15_1_disposal`, `fig_s5_15_2_sail`, `fig_s5_15_3_rules`.
- Reproduced prop.yaml: 34.32 m/s, 1.46/4.18 yr (1.5/4.2), 405.7 km/29.90 m/s (405/30.1). Not reproduced: prop.yaml's NRLMSIS
  F10.7-70 disposal figure 7.2 yr (this book 6.59 yr) and 360 km/42.8 m/s (371.6 km/39.51 m/s); consistent with Ch 5's finding
  that the configuration's NRLMSIS cross-check does not state its averaging.
- Plan deviations: tools/lifetime does not exist; spacecdf-common disposal module (MIT) used. CanX-7 "validation" presented
  honestly as a reproduction (the 0.38 factor is calibrated on CanX-7) plus an independent tumbling-plate check (4–11 % short).
  PLAN open question 6: the X7 what-if sail is used; the Northern Fire and Ice sail is not brought in.

## Design-review findings (final numbers)
- **S5-DR-12** Disposal perigee 390 km has no margin against the solar-cycle forecast: NRLMSIS 2.1 with NOAA cycle 25 + cycle 26
  from 2028.63 gives 4.94 yr (nominal), 5.20 yr (weak); weak case needs 385.2 km, 35.68 m/s (+1.36; +1.57 with margins).
  Options: 385 km and 39.3 m/s reserve; declare and re-run at end of active phase; time disposal. Owner S5, L1, O1.
- **S5-DR-13** Pressurant cannot be passivated: diaphragm [X8] traps 9.33 bar/1306 J after depletion (above 0.69 MPa PV
  threshold). Options: gas-side vent valve; surface-tension PMD; justify residual. Owner S5, L2, L1.

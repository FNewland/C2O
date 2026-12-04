# Chapter 4 drafting log

**2026-12-01, pass 1 (drafting agent S2a).** Wrote `chapters/04_view_factors_radiative_exchange.md` (≈5 800 words);
scripts `ch04_viewfactors.py` (closed forms + Monte Carlo ray tracer, standing in for the unbuilt `tools/viewfactor`),
`ch04_internal_exchange.py`, `ch04_wing_body_vf.py`; figures `fig_S2_04_1_plate_sphere`, `fig_S2_04_2_radiosity`,
`fig_S2_04_3_mc_conv`, `fig_S2_04_4_wing_body`; `NUMBERS_ch04.md`, `EXTENSIONS_ch04.md` (interior ε assumptions).

Plan deviations
- Figure order: the radiosity schematic appears before the Monte Carlo convergence plot, so they are Figures 4.2 and
  4.3 respectively (PLAN lists them the other way).
- WE4.3 computes with `ch04_wing_body_vf.py`; `tools/viewfactor` does not exist (TOOLS.md).
- Problem 4.8 added (Earth view factor at 60°).

Design-review findings (provisional numbers)
- **S2-DR-04** The configured internal coupling of the −Z radiator back (0.003 m², "low-e VDA") implies an inner ε ≈ 0.20;
  a VDA back (ε 0.05) gives 0.0008 m². Leak at ΔT 20 K: 0.28 W vs 0.07 W (conduction 0.8 W). Options: set ≈0.001 m², or
  describe the back as ε ≈ 0.2. Small effect on the FPA cooler sink (Ch. 8, 10).
- **S2-DR-05** The simulator omits wing–body radiation. The ±Y faces see their wing with F = 0.33–0.40 (orbit mean
  0.356); net +2.92 W on the +Y panel orbit-averaged (irradiation 4.06 W less 1.14 W hidden Earth load): +2.0 K local,
  ≈ +4.7 K body with both wings. Options: add drive-angle-dependent couplings and Earth blocking to the simulator; carry
  as a known bias (book's choice for Ch. 6–12); correlate in test. Author's open question 7.

Also: the configured ±X/±Y/+Z internal couplings correspond to an interior ε of 0.57–0.71 in the enclosure model and are
accepted as engineering estimates; panel-to-panel exchange (23–49 % of panel-to-core) is absent from the simulator.

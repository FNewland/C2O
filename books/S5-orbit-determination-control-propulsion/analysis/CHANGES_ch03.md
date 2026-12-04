# S5 Chapter 3 — drafting log

## 2026-12-01 — first draft (agent S5a)

- Wrote `chapters/03_perturbations.md` (about 5 900 words): §3.1–3.6 as PLAN.md; worked examples 3.1 (J₂ rates and
  the J₄ correction, six routes), 3.2 (acceleration ladder), 3.3 (position error from each omitted force);
  Tables 3.1–3.3; Figures 3.1–3.3; 8 problems with answers.
- Scripts: `ch03_forces.py` (Cowell propagator standing in for tools/orbitdyn), `ch03_density.py` (NRLMSIS 2.1 via
  pymsis), `ch03_j2_rates.py`, `ch03_magnitude_ladder.py`, `ch03_force_model_errors.py`, `ch03_problems.py`;
  figures `fig_s5_03_1_ladder.py`, `fig_s5_03_2_drifts.py`, `fig_s5_03_3_rsw_gauss.py`. Numbers in `NUMBERS_ch03.md`.
- Corrected during checking: the sign of the closed-form J₄ node term (now derived by Lagrange's equation in the text,
  agreeing with Cowell to 0.04 %); a draft statement that atmospheric co-rotation changes the relative speed by less
  than 0.3 % (it is 0.85 % for EOSAT-1's retrograde orbit, 1.7 % in drag force).

### Deviations from PLAN.md
- Worked example (a) plan text "0.987 °/day with Kepler a … difference explained by J₄ and Brouwer a": confirmed and
  extended to six routes; the J₂² remainder (−0.0009 °/day) is identified as well.
- Worked example (b) plan values: J₂ ≈ 1e-2 (now 1.6e-2 RMS, 2.3e-2 max), SRP 1.9e-7 (1.87e-7), Sun and Moon "of order
  1e-6" (4.7e-7 and 8.2e-7 maxima).
- Figure 3.2 plots node drift and inclination change instead of node and perigee drift: with e ≈ 0.001 the perigee
  is ill-defined; the eccentricity vector is shown in Figure 4.5 instead.
- Problem "Encke versus Cowell step count" replaced by the along-track effect of a 20 % density error (Problem 3.7),
  which the chapter's analysis supports numerically.
- Tesseral harmonics are described but not modelled (the stand-in propagator has zonal terms only); tools/orbitdyn
  should add them (TOOLS.md specifies degree 8).
- μ_Sun and μ_Moon are standard values (IAU 2015 nominal, DE430) used without a separate SOURCES entry; recorded as
  an assumption in NUMBERS_ch03.md. The editor may wish to add a constants source in Appendix A.

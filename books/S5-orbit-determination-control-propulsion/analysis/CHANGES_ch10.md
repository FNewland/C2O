# CHANGES — Chapter 10 (drafting pass, 2026-12-01)

- Wrote `chapters/10_dv_budgets_station_keeping.md` (≈5 600 words): sections 10.1–10.6, four worked examples
  (capability with the 5 g floor; ±2 km ground-track deadband; ±1 km altitude deadband; propellant check in mission order),
  Tables 10.1–10.5, Figures 10.1–10.3, 8 problems with answers.
- Scripts: `ch10_budget.py`, `ch10_sensitivity.py`, `ch10_deadband.py`, `ch10_problems.py`; `NUMBERS_ch10.md`.
  `ch10_sensitivity.py` reads Chapter 5's `ch05_lifetime_out.json` for the NRLMSIS densities at F10.7 = 70/140/200 (if present).
- Reproduced prop.yaml's budget exactly (64.14 m/s; margins +2.74/+1.64 m/s unrounded vs prop.yaml's +2.8/+1.7 rounded).

## Design-review findings (provisional numbers; the last agent renumbers)

- **S5-DR-31 — Drag area and the Δv budget.** Configured A = 0.070 m² (B = 77.9) is below the bus ram face (0.0827 m²);
  orbit-mean area with Sun-tracking wings 0.265 m² (B = 21.3) gives 27.6 m/s/yr drag make-up and a two-year requirement of
  110.6 m/s against 65.8 m/s. Options quantified (Table 10.3): keep configured value (needs an attitude/array justification);
  passive disposal (C, fails by 4–5 m/s); wings parked edge-on (D, closes by +0.2 m/s on mean Isp, fails by 0.9 m/s on
  blowdown, power roughly halves — S3 to confirm); one-year maintenance then passive decay (E, closes). Break-even B is
  67.3/71.2/74.3 kg/m² (mean/blowdown/floor capability). Natural lifetime with tracking wings scales to 1.37 yr (mean) —
  shorter than the two-year mission. Author decision needed (PLAN open question 1). The book keeps B = 77.9 elsewhere.
- **S5-DR-32 — Unusable propellant.** The capability (65.8 m/s) counts the 5 g that the `prop_min_g` interlock refuses to
  burn; removing it costs 0.80 m/s and halves the blowdown margin to +0.84 m/s. Remedy: unusable-propellant line, or a
  justified lower floor.

- Plan deviations: worked example (b) uses the drag scale factor k (density × 77.9/B) for one sensitivity figure covering
  both 1.5× density and geometry-based B. Ch 10 is ≈5 600 words against the plan's 6 500.
- Open: the drag make-up figures for the F10.7 cases (section 10.2) depend on Chapter 5's script output; rerun if Ch 5 changes.

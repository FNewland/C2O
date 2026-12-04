# CHANGES — Chapter 2 drafting pass (2026-12-01)

- Wrote `chapters/02_sunlight_orbit_eclipse.md` (≈5600 words): TSI and distance, AM0 spectrum and reference
  irradiance, SSO geometry and β, cylindrical and conical shadow, projected area for nadir/tracked/parked/tumbling,
  closed-form orbit-average generation (WE2.1), LEOP (WE2.2), albedo; 8 problems with answers.
- Script `analysis/ch02_geometry.py` (shared geometry module, imported by ch01/ch04 scripts and figure 2.4).
- Figures fig_s3_02_1..4. Plan deviations: Figure 2.1 uses the Willson (1985) AM0 composite as tabulated in
  Anspaugh (1996) Table 3-1 (transcribed to `analysis/data/am0_willson1985_anspaugh1996_table3-1.csv`), because the
  NREL E-490 data file could not be downloaded from this environment. Figure 2.4 shows the closed-form trace with the
  simulator's orbit averages, not a simulator time trace (power_budget.py was not re-run for a trace).
  Worked examples renumbered: plan WE2.2/WE2.3 became WE2.1 (generation) and WE2.2 (LEOP); the β/eclipse sweep is
  presented in §2.2.3/§2.3.1 without a WE number.
- **Findings:**
  - **F9 (new):** `eps_basic` tumbling fallback multiplies the Cauchy mean projected area by |cos β|; the Cauchy
    average already covers all orientations, so the factor understates tumbling generation by 1/cos β (14 % at the
    worst β: 7.97 W vs 9.26 W). Conservative; recommend either removing the factor or documenting it as a planar-tumble
    assumption.
  - Observation: the worst-generation β (29 July 2027 in the sweep) falls three weeks after aphelion; with the
    distance correction EOL worst-β generation is 44.2 W, not 45.7 W. Margins still close; budgets claiming worst case
    should include it (Ch. 12).

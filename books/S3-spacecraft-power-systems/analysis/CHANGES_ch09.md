# S3 — Changes, chapter 9 (pass 1, 2026-12-01)

- Wrote `chapters/09_power_conditioning.md` (about 7 500 words): buck/boost/buck-boost analysis and loss model;
  MPPT algorithms (P&O, incremental conductance, fractional Voc) and partial shading; CC–CV charge control and
  temperature inhibits; bus impedance and constant-power-load stability. Worked examples WE9.1 (buck MPPT design),
  WE9.2 (P&O through a sunlit arc), WE9.3 (CC–CV vs simulator taper), WE9.4 (input filter). 8 problems with answers.
- Scripts: ch09_cell_model.py (single-diode fit, independent of chapter 3's), ch09_buck_design.py, ch09_mppt_sim.py,
  ch09_cccv.py, ch09_stability.py, ch09_problems.py. Numbers and checks in NUMBERS_ch09.md.
- Figures: fig_s3_09_1_buck, fig_s3_09_2_po, fig_s3_09_3_cccv, fig_s3_09_4_impedance (scripts in figures/scripts/).
- No new extension. Uses chapter 5's EXT-S3-09 (dVoc/dT −6.0 mV/K; an earlier draft of ch09_cell_model.py used
  −6.2 mV/K and was aligned in this pass) and EXT-S3-10 (one buck channel per 18-cell string). See EXTENSIONS_ch09.md.
- No new references (all keys from SOURCES.md).

## Plan deviations
- Script names follow the task's `chNN_<topic>.py` convention instead of PLAN.md's `09_<topic>.py`.
- WE9.4 (input filter) added; plan's figure 9.2 extended with a partial-shading panel.
- WE9.1/9.2 designed for one wing-string channel (EXT-S3-10), so the plan's 'wing current at MPP' input is a string
  current here.

## Findings for the editor / design review
- C9-1. Combined converter × tracking efficiency from the analysis is 0.981 against the simulator constant 0.97
  (mildly conservative, keep).
- C9-2. The hot-EOL headroom of the 18-cell string at the 33.4 V bus cap is only 2.15 V (Dmax 0.95), and rests on
  the 5 % EOL voltage-loss assumption of EXT-S3-03; re-run when chapter 4's radiation result is final.
- C9-3. Cold open-circuit voltage 58.10 V needs a 100 V-class switch at 0.75 derating unless S2 shows the wing stays
  above −42.8 °C at eclipse exit (EXT-S3-07 dependency).
- C9-4. Converter sized on the configured area share (0.060 m² per wing string) rather than chapter 5's 0.0543 m² of
  active cells: conservative for current ratings by about 10 %.
- C9-5. The simulator's state of charge is energy-based (Wh/100 Wh) while a real BMS counts charge; the two differ
  by about 1.5 points per eclipse swing near full charge (WE9.3). Teaching note, no change requested.

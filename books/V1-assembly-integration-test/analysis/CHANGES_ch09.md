# V1 Chapter 9 — changes log

## 2026-12-01 — Draft pass 1 (chapters 9–12 agent)

- Wrote `chapters/09_mechanical_tests.md` (about 7 950 words before references): sections 9.1–9.8 per PLAN, three worked
  examples (signature judgement on synthetic SDOF data; sine displacement limit; random responses by Miles' equation with
  numerical SDOF check), summary, 8 problems with answers.
- Script `analysis/ch09_mechanical.py` (73 numbers → `NUMBERS_ch09.md`, `ch09_mechanical.json`). Checks: envelope grms by
  two routes (8.19 / 8.189); Miles vs numerical SDOF within 1.0 % at 100, 200, 300 Hz; sine crossover by velocity route;
  synthetic signature shifts against the SDOF closed-form peak; input displacement integral against a lumped 20 Hz bound.
- Figures: `fig_v1_09_1_setup.png` (schematic), `fig_v1_09_2_random_tol.png`, `fig_v1_09_3_signature.png` (synthetic,
  labelled), `fig_v1_09_4_sine.png`; scripts in `figures/scripts/`.
- No new references; only SOURCES.md keys cited. Cross-volume values used from S1 E-07, E-12, E-13 and S1 NUMBERS H5.2.

### Design-review finding (provisional number; the last agent renumbers)

- **V1-DR-91 — Sine test returns to the baseline.** V1-X04 deleted the sine test on the condition f₁ > 150 Hz (GEVS
  App. B §2.4.3, 1.5 × 100 Hz). S1 E-07 sets only a 100 Hz design goal (40 Hz hard), and EOSAT-1 uses a rail-style
  dispenser, for which GEVS App. B asks that a sine test be considered regardless. Options: keep (recommended), delete on
  S1 analysis, or decide at the test from the first low-level signature (the procedure adopts this). Analysis: response at
  100 Hz is 18.84 g (Q 10, no notch against 21.25 g) and 46.91 g (Q 25, notch −6.9 dB).

### Plan deviations

- Title follows PLAN ("Mechanical test campaign"); file slug `09_mechanical_tests`. Analysis script named per the task
  brief (`ch09_mechanical.py`) instead of PLAN's `09_random_response.py` / `09_signature_shift.py` (one script holds both).

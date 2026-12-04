# S1 — Change log, Chapter 2

## 2026-12-01 — Drafting pass (chapters 1–4 agent)

**Written.** `chapters/02_launch_and_deployer_environments.md` (about 7 150 words). Sections 2.1–2.9 per PLAN.md plus a
verification statement. Worked examples 2.1 (QS forces and clamp comparison), 2.2 (sine crossover), 2.3 (exact and
numerical g_rms of the SpaceX MPE with segment table, GEVS spectra), 2.4 (interface SRS, pseudo-velocity, imager mode).
Environment specification Table 2.2. Eight problems with answers.

**Scripts.** `analysis/ch02_environments.py`; numbers in `analysis/NUMBERS_ch02.md`. The exact log-log segment integral is
implemented in the script pending `tools/randvib` (not yet in `tools/`).

**Figures.** fig_s1_02_1_envmap, fig_s1_02_2_sine_crossover, fig_s1_02_3_psd, fig_s1_02_4_srs_spec, fig_s1_02_5_dispenser.

**Design-review finding.**
- **S1-DR-02 (provisional)** — At the imager's 300 Hz mode the unattenuated interface shock SRS (E-05) is 159.9 g,
  giving 1 724 N against the 444 N random 3σ load (ratio 3.88). E-05's "verified by analysis and similarity" rests on
  dispenser attenuation that the open documents do not quantify. Options: (a) supplier shock-transfer data (recommended),
  (b) ECSS-E-HB-32-25 distance/joint attenuation analysis, (c) size the bracket for the unattenuated SRS, (d) imager
  unit-level shock qualification (fallback).

**Plan deviations.**
- Worked-example order changed so the text reads in section order: WE 2.2 is the sine crossover and WE 2.3 the g_rms
  example (PLAN had them the other way round). Figures 2.2 and 2.3 renumbered to match (sine 2.2, PSD 2.3).
- WE 2.1's clamp comparison is presented as an order-of-magnitude comparison showing a preloaded interface; whether contact
  holds dynamically is left to the dispenser supplier, since the open manual gives no friction or contact data.
- Problem 5's 139.3 dB OASPL is used as a given number, not attributed to the RPUG (its acoustic table is not recorded in
  SOURCES.md).

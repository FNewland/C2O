# S8 Chapter 3 — Changes

## 2026-12-01 — Pass 1: first draft

- Wrote `chapters/03_link_budget_spacecraft_side.md` (about 7 500 words): sections 3.1–3.7 as PLAN.md plus 3.8 verification; Worked Examples 3.1 (EIRP chain, two bookkeepings), 3.2 (antenna temperature from the E2 pattern and NF cascade at two reference planes), 3.3 (full design-control table and margins per rung/station/elevation), 3.4 (pattern margin over a nadir pass), 3.5 (worst case, RSS, statistical and Monte Carlo per YUEN82, correlated case), 3.6 (uplink, sensitivity, dynamic range, dish check), 3.7 (UHF beacon by differences); 9 problems with answers.
- Scripts: `ch03_downlink_budget.py`, `ch03_tsys_cascade.py`, `ch03_uplink_budget.py`, `ch03_pattern_margin.py`, `ch03_margin_statistics.py`, `ch03_problems.py`. Numbers in `NUMBERS_ch03.md`. Downlink margins reproduce manual/05_ttc.md and NUMBERS.md N2 to 0.05 dB.
- Figures: `fig_s8_03_1_eirp_waterfall.py`, `fig_s8_03_2_margin_elevation.py`, `fig_s8_03_3_margin_sphere.py` (plotted against angle from +Z since the E2 model is symmetric about Z; a full Mollweide map is Ch 11's), `fig_s8_03_4_mc_margin.py`.
- Findings (provisional, range 3x):
  - **S8-DR-31** Uplink margin stated three ways: 39.7 dB from the manual's inputs, "> 6 dB" in the manual, 25 dB fixed Eb/N0 in rfsim.yaml (= plan Q6). Options listed; book uses "> 6 dB" as a requirement floor and 39.7 dB as prediction.
  - Minor: manual §3.1 quotes 164.0 dB FSL at 10° for the uplink; correct value at 2025 MHz is 163.3 dB.
  - Minor: E5's 649 K is referred to the receiver input; at the antenna port it is 728 K, and the manual's 800 K is then 0.41 dB (not 0.9 dB) more pessimistic. Suggest E5 state its reference plane.
  - Minor, for Ch 12 / E4: 0.3 dB mismatch corresponds to VSWR 1.70, not 1.5 (0.18 dB).
  - Minor: ttc.yaml comment beacon "~27 dB" and LOW "~46 dB" are stale (computed 29.1 and 38.0 dB) (= plan Q8).
  - Teaching result: the nadir patch pattern widens the margin spread over a pass (21.2 vs 16.2 dB) because it peaks at nadir; the worst case stays at 5° (24.4 dB with pattern).
- Tolerance tables 3.4/3.5 are assumptions to be replaced by measured spreads.

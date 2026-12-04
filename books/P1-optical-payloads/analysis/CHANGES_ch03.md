# P1 Chapter 3 — Changes

## 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/03_first_order_design.md` (≈5 600 words): focal length, field, f-number drivers;
  ray-transfer matrices, stops and pupils, telecentricity and filter shift, cos⁴ relative illumination;
  telescope forms with the on-axis Cassegrain obscuration and focal-plane-width argument; weighted trade with
  sensitivity; f-number sweep; packaging. WE 3.1–3.4; 8 problems with answers.
- Scripts `ch03_first_order.py`, `ch03_fnumber_trade.py` (asserts that N = 2.8 reproduces H3/H4),
  `ch03_trade.py`; numbers in `NUMBERS_ch03.md`; refinements of X-01/X-02 in `EXTENSIONS_ch03.md`.
- Figures `fig_P1_03_1_paraxial_layout`, `fig_P1_03_2_telescope_forms`, `fig_P1_03_3_trade_matrix`,
  `fig_P1_03_4_fnumber_trade`.

**Results to note.** X-02 (N = 2.8) now has a stated lower bound: PLR-06 (no saturation below 2 × Ltyp)
requires N ≥ 2.65 at 4.098 ms. Telecentricity does not change the cos⁴ fall-off (12.8 % at the edge); the
text says so explicitly.

**Plan deviations.** RayOptics is not installed in this environment: Fig. 3.1 is a ray-transfer-matrix model
drawn by its own script, and WE 3.2's second method is an exact projected-solid-angle integration instead of a
RayOptics model. Figure numbers 3.3 and 3.4 are swapped relative to PLAN.md (trade matrix is 3.3, f-number
trade is 3.4) to follow order of appearance; scripts renamed to match. `tools/optpay` (T15) does not exist,
so all numbers come from the chapter scripts. Trade scores are engineering judgement with written evidence
(Table 3.3); the author should review them.

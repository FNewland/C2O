# Change log — Chapter 10 (drafting pass 2026-12-01 to 2026-12-03)

- Wrote `chapters/10_capacity_footprint.md` (about 5 400 words): §10.1–10.6 as planned; WE 10.1 (ATP,
  reproduces H6), WE 10.2 (simplified index), WE 10.3 (constellation scaling), WE 10.4 (four end-of-life
  options, added); 8 problems with answers.
- New analysis: `analysis/ch10_footprint.py` → `ch10_footprint.out.json` (runtime about 3.5 min);
  `NUMBERS_ch10.md`. The simplified index uses constant >1 cm flux (from Ch 9) and fragment residual lifetime
  (B_f = 10 kg/m², assumption) as consequence, 200-yr horizon; checked by the C ≡ 1 limit (= ATP, 1.487).
- Figures: fig_l2_10_1_footprint (bar), fig_l2_10_2_index (line plot vs altitude in place of the planned
  contour, since the index is linear in P_d).
- Plan deviations: T3 `tools/footprint/` does not exist; script used. ESA's environmental/health index is
  described from ESASER2026 §7 (read in full) and ESAHealthIndex2025; not reproduced.
- Footprints use the tumbling collision area 0.214 m² (X-1) with B = 77.9 kg/m² lifetimes; the 0.07 m²
  H6 values are reproduced alongside.
- No design-review finding raised; the analysis confirms the NOM-014 design. Noted that a 300 km perigee
  (59.93 m/s) is unaffordable within the prop.yaml budget (2.8 m/s margin).
- Style pass done.

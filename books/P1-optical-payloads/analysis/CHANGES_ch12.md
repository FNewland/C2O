# P1 Ch. 12 — Changes

## 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/12_thermal_structural_contamination.md` (about 8 100 words): thermal interface of the cooled FPA
  (chain, readiness vs limits, dark signal vs temperature, cooler authority law, physical cold stage), lens-barrel
  thermal defocus and athermalisation, mount architecture, first mode and loads (with `tools/testlevels`),
  line-of-sight stability, contamination (film model, outgassing screening, decontamination), stray light and
  baffle sizing, payload ICD (Table 12.5, 17 entries). Worked examples 12.1–12.4; 8 problems with answers.
- Scripts: `ch12_thermal_interface.py`, `ch12_defocus.py`, `ch12_contamination.py`, `ch12_baffle.py`,
  `ch12_structure.py`, `ch12_problems.py`; results in `NUMBERS_ch12.md`.
- Figures: `fig_P1_12_1_fpa_chain`, `fig_P1_12_2_cooler_authority`, `fig_P1_12_3_defocus_T`, `fig_P1_12_4_baffle`.
- Plan deviations: Fig 12.4 is the cooler-authority curve instead of an ICD table-figure (the ICD is a Markdown
  table, Table 12.5, which is easier to read and maintain); worked examples renumbered in order of appearance
  (WE 12.3 first mode, WE 12.4 contamination); figures renumbered in order of first mention.
- Doubling temperature aligned with Ch. 5 (7 K). Imager temperatures taken from S2 NUMBERS_ch08 (I3–I5): if S2
  changes them, rerun `ch12_thermal_interface.py` and `ch12_defocus.py`.
- Extensions proposed in `EXTENSIONS_ch12.md` (X-01 refinement, X-12a to X-12d).

### Design-review findings (provisional IDs; final IDs in Appendix F)

- **P1-DR-12a** — The 15 W cooler allocation and its Stirling classification rest on the FPA zone's lumped
  parasitic conductance UA = C/τ = 0.833 W/K. A physically isolated cold stage leaks ~2.3 × 10⁻³ W/K (0.05 W/K
  with ×22 allowance); a thermoelectric cooler then needs 4.81 W with driver. Options: keep as teaching
  abstraction (recommended for the simulator), re-derive the FPA zone and reduce the allocation to ~5 W (hardware
  baseline), or keep 15 W as an EOL allocation. Related: S2-DR-07 (lifted heat not routed).
- **P1-DR-12b** — A titanium barrel (Ch. 4's choice) does not hold focus over S2's predicted imager range
  +10.9…+37.9 °C: 0.405 µm/K, 5.46 µm at ±13.5 K vs a 5.31 µm thermal remainder (Ch. 12 budget) or ±8.6 K allowed by
  Ch. 4's half-DoF allocation. Options: lens–barrel residual ≤ 4.66 ppm/K as a supplier requirement (recommended);
  narrow the imager range (S2); focus mechanism (not recommended). κ aligned with Ch. 4 WE 4.4 (3.81 ppm/K).
- Cross-volume, not raised here: the imager-node limit for cooler margin (+16.5 °C imaging) and hot-case loss of
  FPA regulation are owned by S2 (S2-DR-11, S2-DR-17); Chapter 12 cites them.

No new references; no files outside the volume changed; no git commit.

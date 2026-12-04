# Chapter 3 drafting log

**2026-12-01, pass 1 (drafting agent S2a).** Wrote `chapters/03_surfaces_coatings.md` (≈6 100 words); scripts
`ch03_face_properties.py`, `ch03_wing_plate.py`; figures `fig_S2_03_1_spectral`, `fig_S2_03_2_alpha_eps`,
`fig_S2_03_3_wing`; `NUMBERS_ch03.md`, `EXTENSIONS_ch03.md` (no new value).

Plan deviations
- WE3.4 (EOL radiator): X3's Δα could not be read from NASA/TP-2005-212792 (PDF not text-extractable), so the chapter
  brackets Δα = 0.02/0.05/0.10 and states the assumption; results 0.24 K (isolated radiator) and 0.17 K (body) per 0.01.
- Worked example order: WE3.3 (wing) placed last, as §3.6, after degradation and measurement, because it uses all of
  them; the figure numbering follows the text.
- Problem 3.5 answer is qualitative with supporting numbers (the plan's "choose a finish" problem).

Unresolved
- Wing plate minimum −45.0 … −47.6 °C vs simulator −52 °C (4.4–7.0 K, 4–6.5 % of the swing); maximum agrees within
  1 K. Candidate causes listed in §3.6 (hinge boundary, eclipse Earth view, case set); to be resolved by the
  independent network run of Chapter 6.
- K: script gives 291.2 W/m² BOL from the eps.yaml loss stack; eps.yaml comments say 292 (and 267.9 EOL = 292 × 0.9175).
- The simulator subtracts delivered power (K) from the panels; terminal power would move 0.29 W per ±X face from panel
  to body (noted, not a finding).

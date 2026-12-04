# S1 — Change log, Chapter 12

## 2026-12-01 — Drafting pass (agent for Chapters 12–14, appendices, front and back matter)

**Written.** `chapters/12_accommodation.md` (about 8 100 words): §12.1–12.6 per PLAN.md, four worked examples (12.1 tank,
12.2 mass properties, 12.3 thrust line, 12.4 thermo-elastic tilt), three tables, four figures, nine problems with answers.

**Scripts.** `ch12_tank.py`, `ch12_mass_properties.py`, `ch12_thermoelastic.py`, `ch12_problems.py` → `out/ch12_*.json`;
`NUMBERS_ch12.md`; `EXTENSIONS_ch12.md` (E-C12-1 MDP 26.0 bar; E-C12-2 imager bracket standoff 20 mm); `SOURCES_ch12.md`
(ECSS-E-ST-32-02 Rev.2 Table 4-1 and definitions read from the PDF).

**Figures.** fig_s1_12_1_pressure_ladder, _2_cg_box, _3_cg_migration, _4_thermoelastic (shared style
`figures/scripts/_s1_ch1214_style.py` used by the Ch. 13–14 figures; Ch. 12 scripts carry their own style block; Montserrat
static instances from `design/docs/assets/fonts`).

**Checks.** Clamped-plate FD coefficient converges at second order and is bounded by the clamped-strip limit; cylinder wall
cross-checked against the sphere value; CG equals NUMBERS H1b; inertia bracketed by shell and solid idealisations; momentum
dimensional and limiting-case checks; thermo-elastic limiting cases.

**Design-review findings** (final IDs from Appendix E; provisional IDs used while drafting in brackets).
- **S1-DR-07** [S1-DR-12] 560 cm³ tank does not fit a conventional PV in the 1U module (sphere 102.3 mm; largest sphere /
  cylinder in 90 × 90 × 80 mm: 268 / 318 cm³; flat walls 3.20 mm). Owner S5.
- **S1-DR-08** [S1-DR-13] `aocs.yaml` tensor is the stowed tensor (formalises E-15); deployed 2.46× I_xx, 5.26× I_zz. Owner S4.
- **S1-DR-09** [S1-DR-14] 5.0 mm thrust-line offset saturates the wheels' 0.060 N·m·s Z authority in 35–81 s of a 300–490 s
  burn; wheels alone need ≤ 0.30–0.44 mm. Owners S1, S4, S5, O1.

**Plan deviations.** Script names follow the drafting instruction (`ch12_*.py`). WE 12.1 adds the packaging and flat-wall
analysis that exposed S1-DR-07. The MDP is set to the operations alarm limit (26 bar) instead of a computed MEOP, because
the hot-case temperature is an assumption until S2 rules. Stowed wings modelled on ±X after S1-DR-01 (Ch. 1). Bracket
geometry aligned with Ch. 7 (70 mm bolt square, dowel pins) and Ch. 6 (12 mm ribbed deck). Figures renumbered in order of
appearance (PLAN had the CG box as 12.1).

**Notes for the editor.** The 24 bar tank-pressure warning limit lies below the assumed 50 °C hot case (24.76 bar). The
SpaceX guide's pressurised-system rules were not re-read and no numbers from them are quoted.

Nothing outside the named files was changed. No git commit.

# S1 — Change log, Chapter 1

## 2026-12-01 — Drafting pass (chapters 1–4 agent)

**Written.** `chapters/01_structures_in_the_life_of_a_spacecraft.md` (about 7 200 words with tables). Sections 1.1–1.6
per PLAN.md, with a new §1.2.2 for finding S1-DR-01 and a verification statement (§1.6). Worked examples 1.1 (imager
load path), 1.2 (requirement set and verification matrix, 12 requirements), 1.3 (SpaceCDF parametric vs bottom-up).
Eight problems with answers.

**Scripts.** `analysis/_s1common.py` (shared loader, used by ch01–ch04 scripts); `analysis/ch01_mass_breakdown.py`
(imports the SpaceCDF function directly, with a formula fallback). Output `analysis/out/ch01_mass_breakdown.json/.txt`.
Numbers in `analysis/NUMBERS_ch01.md`.

**Figures.** `figures/scripts/_style.py` (shared house style) and fig_s1_01_1_exploded, fig_s1_01_2_loadpath,
fig_s1_01_3_massbreakdown, fig_s1_01_4_phases (PNG, 200 dpi, in `figures/out/`). Font: DejaVu Sans, because Montserrat is
installed only as a variable font that matplotlib renders at its thinnest weight.

**Design-review finding.**
- **S1-DR-01 (provisional)** — E-10 places the stowed wings on the ±Y faces, which are 100 mm wide; the 209 mm panels
  can stow only on the ±X faces. Options (a) amend E-10 to ±X stacks, CG unchanged (recommended); (b) keep ±Y with a
  narrower, three-fold wing. Proposed amendment in `analysis/EXTENSIONS_ch01.md`. Chapter 12 (another agent) already
  cites S1-DR-01 for this finding and models the stacks on ±X.

**Plan deviations.**
- Script named `ch01_mass_breakdown.py` (task instruction) instead of PLAN's `01_mass_breakdown.py`.
- Problem 5 compares the 12U parametric estimate with a like-for-like bottom-up list, not with NASA-SOA-6 Table 6-1 12U
  figures, because only the 6U range of that table is verified in SOURCES.md.
- PLAN.md not edited (task restricts writes); the editor should note the new §1.2.2 and §1.6.

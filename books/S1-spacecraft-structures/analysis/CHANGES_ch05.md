# S1 Chapter 5 — change log

## 2026-12-01 — First draft (agent S1b, Chapters 5–8)

**Written.** `chapters/05_beams_columns_frames.md` (about 6 800 words): §5.1–5.6 per PLAN.md, four worked examples,
two tables, four figures, eight problems with answers.

**Scripts and outputs.** `analysis/ch05_common.py` (shared inputs for Chapters 5–8: configs, E-10 layout, typical
materials, factor chain, E-03 envelope, frame definition); `analysis/ch05_beams.py` → `out/ch05_beams.json`;
`NUMBERS_ch05.md`. Figures `figures/scripts/fig_s1_05_1_sections.py`, `_2_shearflow`, `_3_column`, `_4_rail_bc`
(shared style `figures/scripts/_style_ch05_08.py`, Montserrat from `design/docs/assets/fonts`), PNG 200 dpi in
`figures/out/`.

**Checks run.** Timoshenko FE reproduces bending-only and shear-only closed forms to five figures; mesh convergence
6→122 elements; Rayleigh quotient above each eigenvalue; direct-stiffness frame against the guided-strut formula
(1.5 %) and a two-bar truss against statics (identical); channel shear centre by two formulas.

**Headline results.** Box under 17 g lateral: rail stress 16.7 MPa, MoS_u +15.2 (rails not sized by QS strength;
0.108 mm wall would suffice). Rail column: +5.93 braced at 122 mm ribs, −0.23 if unbraced over 366 mm (wall-to-rail
joints are structural). Stowed box first lateral mode 290.5 Hz fixed / 209.8 Hz pinned (X), 472.5 / 392.9 Hz (Y);
torsion 567 Hz closed box vs 7.1 Hz open. Propulsion-module struts 462.5 Hz, MoS_y +3.88.

**Plan deviations.** Scripts named `chNN_<topic>.py` per the drafting instruction (PLAN listed `05_rail_beam.py`,
`05_column.py`, `05_box_beam_mode.py`, `05_frame_stiffness.py`; all four are blocks of `ch05_beams.py`). WE 5.1 treats
the whole box with the rails as flanges (the PLAN's "rail between clamp contacts" is covered by the boundary-condition
bounds of §5.5.1, since the EXOpod clamp layout is not modelled). WE 5.2 uses the corner rail itself as the column (no
separate side-frame angle exists in the S1-X5-01 frame). Problem 5.8 added. `tools/handcalc` does not exist; methods
computed in the script.

**Extensions.** S1-X5-01 (frame), S1-X5-02 (propulsion-module struts): `EXTENSIONS_ch05.md`.

**Design-review findings.** None against the baseline in this chapter.

Nothing outside the named files was changed. No git commit.

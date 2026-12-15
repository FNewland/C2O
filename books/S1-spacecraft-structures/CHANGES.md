# S1 — Change log

## 2026-12-01 — Research plan (pass 1)

Drafted the research plan for *Spacecraft Structures: Design, Analysis and Test* under `books/kit/DRAFTING_BRIEF.md`.
No chapters written.

**Files created**
- `PLAN.md` — purpose and audience; 14 chapters in four parts plus appendices A–D; per chapter: learning outcomes,
  sections to ### level, EOSAT-1 worked examples with inputs, figures with scripts, analysis scripts, problems, source
  keys and word estimates (about 101 000 words of chapters, 116 000 total); interfaces with all other volumes; seven open
  questions.
- `SOURCES.md` — 58 references verified on 2026-12-01 (22 ECSS, 16 NASA, 3 launch/deployer, 6 SmallSat papers, 2 MIT OCW,
  2 datasheets, 6 software docs, 1 closed further reading); a list of planned sources not yet verified.
- `TOOLS.md` — existing capabilities in `sim/` and `design/` the volume uses; six new C2O tools (`structloads`,
  `handcalc`, `boltjoint`, `randvib`, `testlevels` shared with V1, `fe-route` with correlation functions), each with
  open validation benchmarks.
- `EOSAT1_EXTENSIONS.md` — 13 proposed extensions (E-01 to E-13) and three consistency findings (E-14 imager mass,
  E-15 inertia tensor, E-16 separation rate).
- `analysis/00_baseline_check.py` and its output `analysis/out/00_baseline_check.json` — six headline numbers with
  independent checks.
- `NUMBERS.md` — the baseline results with inputs and checks.

**Headline results** (NUMBERS.md): wet mass 12.40 kg is 0.40 kg over the CDS 6U typical maximum and 22.5 % under the
EXOpod Nova 6UXL limit; CG (0.0, −5.1, +0.4) mm, inside the CDS box, 5.2 mm from the thrust line (config: 5.0 mm);
configured inertia matches the stowed box within 4.2 %; SpaceX MPE 5.57 g rms, GEVS workmanship 6.79 g rms, EOSAT-1
protoflight envelope 8.19 g rms; stowed wing panel SSSS first mode 47.6 Hz (FD check 47.572 Hz); imager Miles response
13.72 g rms (exact 13.73), 3σ 41.2 g, 444 N; ECSS Phase B multipliers 1.65 (yield) and 1.875 (ultimate) on limit load.

**Findings for the editor**: `tcs.yaml` node masses sum to 11.23 kg of 12.0 kg dry; imager mass 1.1 kg in configs vs
1.26 kg on the current datasheet; `aocs.yaml` inertia is the stowed tensor; SpaceCDF `launch_loads("falcon_9")` gives
primary-payload factors, not dispensed-CubeSat factors.

**Limits of this pass**: the session's shared web-search budget ran out part-way through source verification; the
remaining sources were verified by fetching primary-source pages directly. Items that could not be verified are listed at
the end of `SOURCES.md` and are not cited.

Nothing outside `books/S1-spacecraft-structures/` was changed. No git commit made.

## 2026-12-03 — Independent review and integration

Rerun of all 44 analysis and 58 figure scripts (all pass); GEVS-spectrum plateau defect fixed in four scripts and every
dependent number updated; Gmsh preference file kept inside the volume; final finding IDs applied; worked examples of Ch5,
6 and 11 renumbered; cross-references and captions fixed; tool names aligned with the series tool map; style fixes; per-chapter
NUMBERS, SOURCES, EXTENSIONS and CHANGES merged; PLAN.md status section; `analysis/review_independent_checks.py` (24 checks
pass). Details and open items in REVIEW.md.


---

## Chapter drafting passes (merged at review, 2026-12-03)

The per-chapter change logs in `analysis/CHANGES_ch*.md` are kept; their content is merged here. Provisional finding numbers in these logs map to final identifiers through Appendix E, Table E.1.

### Drafting log — Chapter 1 (`analysis/CHANGES_ch01.md`)

### S1 — Change log, Chapter 1

#### 2026-12-01 — Drafting pass (chapters 1–4 agent)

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

### Drafting log — Chapter 2 (`analysis/CHANGES_ch02.md`)

### S1 — Change log, Chapter 2

#### 2026-12-01 — Drafting pass (chapters 1–4 agent)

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

### Drafting log — Chapter 3 (`analysis/CHANGES_ch03.md`)

### S1 — Change log, Chapter 3

#### 2026-12-01 — Drafting pass (chapters 1–4 agent)

**Written.** `chapters/03_materials_and_processes.md` (about 7 900 words). Sections 3.1–3.10 per PLAN.md (§3.7.4 thermal
mismatch added; §3.10 verification statement). Worked examples 3.1 (CLT, FR-4 vs CFRP stowed panel), 3.2 (outgassing
screen and bound), 3.3 (A286 in 7075 thermal mismatch), 3.4 (frame material weighted trade with SCC gate and sensitivity).
Eight problems with answers.

**Scripts.** `analysis/ch03_materials.py`; numbers in `analysis/NUMBERS_ch03.md`. New/extended references in
`analysis/SOURCES_ch03.md` (MIL-HDBK-5J added, existence only; NASA-RP-1228 content read and recorded).

**Figures.** fig_s1_03_1_material_chart, fig_s1_03_2_clt, fig_s1_03_3_galvanic (from the NASA RP-1228 ranking, which was
read, instead of ECSS-E-HB-32-20, whose PDF had no text layer), fig_s1_03_4_rail.

**Plan deviations and limits.**
- Material properties are typical values recorded as assumptions (NUMBERS_ch03 N3.1), stated as such in the chapter
  opening and in Table 3.1. No open controlled source of allowables could be read this pass (ECSS-E-HB-32-20 PDF had no
  text; MIL-HDBK-5J PDF too large to fetch). Appendix A must replace them.
- WE 3.3 (outgassing): the NASA database is interactive only, so no TML/CVCM values were retrieved; the example gives the
  screening record as a template (Table 3.2) and computes the outgassing bound at the CDS limits instead.
- Worked examples renumbered to follow section order (PLAN: 3.1 trade, 3.2 CLT, 3.3 outgassing, 3.4 mismatch; chapter:
  3.1 CLT, 3.2 outgassing, 3.3 mismatch, 3.4 trade in §3.9).
- The trade gives every candidate the same specific-stiffness score because the four alloys differ by 1.6 % in E/ρ.

### Drafting log — Chapter 4 (`analysis/CHANGES_ch04.md`)

### S1 — Change log, Chapter 4

#### 2026-12-01 — Drafting pass (chapters 1–4 agent)

**Written.** `chapters/04_factors_margins_and_verification.md` (about 6 500 words). Sections 4.1–4.8 per PLAN.md (§4.4.3
buckling and joint margins added). Worked examples 4.1 (ECSS chain), 4.2 (one element under ECSS, GEVS, NASA-STD-5001B,
D1), 4.3 (rail-end bearing margin), 4.4 (mass budget at CDR). EOSAT-1 factor set Table 4.5. Eight problems with answers.

**Scripts.** `analysis/ch04_factor_chain.py`; numbers in `analysis/NUMBERS_ch04.md`. `tools/structloads` does not exist
yet; the chain is computed by the script.

**Figures.** fig_s1_04_1_factor_ladder, fig_s1_04_2_factor_compare, fig_s1_04_3_mos_template.

**Design-review finding.**
- **S1-DR-03 (provisional)** — With D1 Table 8.4 margins at CDR, EOSAT-1's predicted dry mass is 13.024 kg against the
  configured 12.0 kg; the 0.77 kg unallocated covers 42.9 % of the 1.794 kg of margin required. Predicted wet 13.424 kg
  leaves 16.1 % to the 16.0 kg 6UXL allocation (15.0 % with E-14). Options: (a) declare 12.0 kg as CBE + unallocated and
  hold margins against the 15.6 kg dry allocation, no simulated value changes (recommended); (b) raise configured dry mass
  to 13.0 kg (cross-volume effects on Δv, inertia, power, thermal); (c) reduce CBE. Editor to decide whether the series
  baseline states the margin policy against the dispenser allocation.

**Consistency notes for the editor.**
- WE 4.3 uses the E-09 temper 7075-T7351 (typical σ_y 435 MPa) and gives MoS_y 35.6 at Phase B. NUMBERS H6.7 used
  typical 7075-T6 (503 MPa) and gives 41. Chapter 5 (another agent) quotes "MoS 41 on yield, NUMBERS H6.7" for the rail
  end; the two should be aligned on the E-09 temper (35.6), or H6.7 annotated as a T6 value.
- D1's teaching factors (1.25/1.5) are reconciled in §4.3 and Table 4.2, as the PLAN's interface table asks.
- Chapters 1–4 use blockquoted worked examples and numbered reference lists in O1/D1 style; some sibling chapters use
  bold headings and bulleted key lists. The editor may harmonise.

### Drafting log — Chapter 5 (`analysis/CHANGES_ch05.md`)

### S1 Chapter 5 — change log

#### 2026-12-01 — First draft (agent S1b, Chapters 5–8)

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

### Drafting log — Chapter 6 (`analysis/CHANGES_ch06.md`)

### S1 Chapter 6 — change log

#### 2026-12-01 — First draft (agent S1b)

**Written.** `chapters/06_plates_panels_sandwich.md` (about 6 400 words): §6.1–6.6 per PLAN.md, four worked examples,
two tables, four figures, eight problems with answers.

**Scripts and outputs.** `analysis/ch06_plates.py` → `out/ch06_plates.json` (FD solver SSSS/CCCC with ghost nodes and
Richardson; Rayleigh–Ritz with Legendre basis and exact null-space point/edge constraints; Navier series isotropic,
orthotropic and sandwich with shear); `NUMBERS_ch06.md`. Figures `fig_s1_06_1_plate_modes`, `_2_fd_convergence`,
`_3_sandwich_modes`, `_4_holddowns`.

**Checks run.** Ritz reproduces SSSS closed form (47.5726245 Hz) and three zero rigid-body modes free-free; Ritz vs FD
on SSSS + centre point (86.38 vs 86.38 Hz); FD O(h²) convergence; Ritz basis convergence for point supports
(degree 8–16); H4 reproduced (47.57 Hz, FD 47.572 Hz).

**Design-review findings.**
- **S1-DR-01 (provisional; first recorded by Chapter 1).** Stowed wings cannot lie on the 100 mm ±Y faces; Chapter 6
  adopts the ±X stowage and adds that hold-down points need solid lands in the ±X walls, and that the −X stowed wing
  covers the thruster and UHF dipole until deployment (O1, S8).
- **S1-DR-22 (provisional).** E-06's four hold-down points give a stowed-panel f1 of 13.98 Hz < 40 Hz RPUG minimum
  (system first mode 13.97 Hz in Chapter 8). Options: FR-4 on twelve points (127.97 Hz), honeycomb 0.3/5/0.3 on six
  points (267.3 Hz), thicker FR-4 (5.94 mm for four points), composite stack, waiver. Recommended honeycomb on six or
  FR-4 on twelve; Chapter 8 carries FR-4 on twelve as baseline. Proposed amendment S1-X6-03 (editor ruling needed).
  Chapter 14 (another agent) already cites S1-DR-22 with 127.97 Hz.

**Other results.** −Z deck: imager rocking governs; only the 12 mm ribbed deck (0.133 kg) exceeds 300 Hz (479.3 Hz);
sandwich deck rocks at 194.8 Hz because of core shear under point loads; bracket allocation ≥ 384.7 Hz. OBC board on
four standoffs 134.1 Hz, 3σ 38.3 g, 0.529 mm; centre standoff → dominant 410.1 Hz, 0.105 mm.

**Plan deviations.** One script instead of `06_plate_holddowns.py`, `06_sandwich.py`, `06_pcb.py`. WE 6.3 compares four
constructions (plain, two ribbed, sandwich) instead of two, because rocking, not strength, decided it. Fig 6.3/6.4
swapped relative to PLAN so figures number in order of appearance (sandwich modes 6.3, hold-downs 6.4). Point-support
results by Rayleigh–Ritz (Leissa tabulated point-support values were not re-verified in this pass, so none is quoted).

**Assumptions to replace.** Honeycomb core properties; insert allowable 1000 N; deck clear span and simple support;
board mass 0.100 kg; hold-down inset 10 mm.

Nothing outside the named files was changed. No git commit.

### Drafting log — Chapter 7 (`analysis/CHANGES_ch07.md`)

### S1 Chapter 7 — change log

#### 2026-12-01 — First draft (agent S1b)

**Written.** `chapters/07_joints.md` (about 5 600 words): §7.1–7.9 per PLAN.md, four worked examples, one table, four
figures, eight problems with answers.

**Scripts and outputs.** `analysis/ch07_joints.py` → `out/ch07_joints.json` (reads `out/ch06_plates.json`);
`NUMBERS_ch07.md`. Figures `fig_s1_07_1_preload`, `_2_joint_diagram`, `_3_imager_mount`, `_4_separation`.

**Sources read this pass.** ECSS-E-ST-32-10C Rev.2 Corr.1 (Table 4-4 joints; clause 4.1.5.2 KLD typical 1.2 for joints,
inserts, sandwich discontinuities; bolt preload not covered by Table 4-4 → ECSS-E-HB-32-23) and NASA-STD-5020B (Table 3
preload variation 25 % lubricated / 35 % non-lubricated for torque control, non-separation-critical; Table 1 relaxation
5 %; §4.4.6 friction ≤ 0.20 bare cleaned metal, ≤ 0.10 other surfaces, no friction at ultimate; Eq. 8–9 φ and n), both
already in SOURCES.md. No new references.

**Open item for the editor.** The text extraction of ECSS-E-ST-32-10 Table 4-4 was ambiguous for the gapping/sliding
"other" cells; Chapter 7 uses 1.1 on DLL (× KLD 1.2 → 1.98 on limit) and says in the text that the cell must be
confirmed against the published table.

**Results.** Imager joint (four M3 A286, 1.2 N·m): separation +1.24, bolt tension at ultimate +0.91, but slip −0.57
(μ 0.10) / −0.14 (μ 0.20) under the lateral 3σ load → design decision: two Ø3 dowel pins (70.7 MPa at ultimate).
Thermal preload ±131.0 N for ±40 K. Hinge-bracket M2.5 slip −0.11 coated / +0.78 bare faying surfaces. Staking removes
159 MPa 3σ lead bending.

**Plan deviations.** `tools/boltjoint` does not exist; methods in the script. PLAN problem 8 (reproduce an RP-1228
example) replaced by a torque-for-65 %-yield problem, because the RP-1228 example values were not re-read in this pass
and could not be quoted. Figures renumbered in order of appearance (preload 7.1, joint diagram 7.2, mount 7.3,
separation 7.4; PLAN had 7.1 joint diagram, 7.2 preload, 7.3 separation, 7.4 mount). One script instead of four.

**Design-review findings.** None against the baseline (the slip result concerns S1's own proposed joint and is resolved
in the chapter).

Nothing outside the named files was changed. No git commit.

### Drafting log — Chapter 8 (`analysis/CHANGES_ch08.md`)

### S1 Chapter 8 — change log

#### 2026-12-01 — First draft (agent S1b)

**Written.** `chapters/08_structural_dynamics.md` (about 5 800 words): §8.1–8.6 per PLAN.md, four worked examples,
three tables, four figures, eight problems with answers.

**Scripts and outputs.** `analysis/ch08_dynamics.py` → `out/ch08_dynamics.json` (reads `out/ch05_beams.json`,
`out/ch06_plates.json`); `NUMBERS_ch08.md`. Figures `fig_s1_08_1_transmissibility`, `_2_lumped_model`, `_3_modes`,
`_4_effmass`.

**Checks run.** Transmissibility peak numerical vs closed form (7 figures); Σ m_eff = free mass (X 11.265 kg + 1.135 kg
at supports = 12.40 kg; Y 10.908 + 1.492); antiphase wing mode at the local frequency with zero m_eff; Rayleigh above
and Dunkerley below each first eigenvalue; rigid-wing limit of the deployed-wing model equals the closed form;
2-DOF hand case sums to total mass.

**Results.** Stowed EOSAT-1 first mode 122.5 Hz (X, wings, m_eff 3.157 kg) and 290.8 Hz (Y, imager): meets RPUG 40 Hz and
E-07 100 Hz with the twelve-point wing. With the E-06 four-point wing the system first mode is 13.97 Hz (confirms
S1-DR-22). Honeycomb wing on six points: 209.7 Hz. Frequency allocation table (S1-X8-02) requires OBC boards with a
centre standoff and an imager bracket ≥ 384.7 Hz. Deployed wing 1.36 Hz with 5 N·m/rad latched hinge lines; 2.71 N·m/rad
gives 1 Hz.

**Plan deviations.** PLAN's "12-DOF lumped model": the Y model has 12 free DOF (7 after condensing massless rotations);
the X model, which needs the wing oscillators, has 14 (9 after condensation). Scripts `08_rayleigh_dunkerley.py` and
`08_deployed_wing.py` are blocks of `ch08_dynamics.py`. `tools/randvib` does not exist; eigen-solution with
`scipy.linalg.eigh` in the script. Problem 8.8 added. The "90 % of mass" retention practice is stated as common project
practice without attributing it to a standard (not verified in ECSS-E-ST-32-11 in this pass).

**Extensions.** S1-X8-01 (latched hinge-line stiffness), S1-X8-02 (frequency allocation).

Nothing outside the named files was changed. No git commit.

### Drafting log — Chapter 9 (`analysis/CHANGES_ch09.md`)

### CHANGES_ch09 — Chapter 9, Random vibration, sine and shock response

#### 2026-12-01 — first draft

- Wrote `chapters/09_random_sine_shock.md` (about 7 900 words): sections 9.1–9.7 as PLAN.md, four worked examples,
  five figures, five tables, summary and eight problems with answers.
- Scripts: `ch09_psd.py` (shared spectra and SDOF helpers, also used by Ch. 10–11), `ch09_random_response.py`,
  `ch09_fatigue.py`, `ch09_sine.py`, `ch09_srs.py`, `ch09_problems.py`; results in `out/ch09_*.json`; numbers in
  `NUMBERS_ch09.md`. Figures `fig_s1_09_1`–`fig_s1_09_5` (scripts import `figures/scripts/_style.py`).
- Headline results: WE 9.1 imager 13.72 g rms Miles / 13.73 exact, 41.2 g 3σ, 444 N (reproduces H5); 503 N at the
  384.7 Hz bracket allocation (matches Ch. 13); WE 9.2 stowed panel on the 12-point grid 127.96 Hz (Ch. 6 127.97 Hz),
  largest point load 28.8 N 3σ (45.7 N at Q 25), base reaction 39.7 N rms; WE 9.3 bolt fatigue damage 2.2e-14,
  allowable stress 410× actual; sweep effects within 2 % at EOSAT-1 rates; WE 9.4 synthetic shock within −2.4/+3.4 dB
  of the E-05 SRS.

**Plan deviations.**
- WE 9.2 uses Chapter 6's adopted twelve-point FR-4 panel (S1-DR-22) with an independent Ritz implementation; an
  extra Fig 9.5 shows its first mode. WE 9.3 uses Chapter 7's M2.5 hinge-bracket bolts (S1-X7-02).
- WE 9.4 compares a synthetic shock with the E-05 SRS but does not quantify dispenser attenuation; S1-DR-02 (Ch. 2)
  stays open.
- `tools/randvib/` does not exist; the chapter says so and uses the scripts.

**Observation for Chapter 8 / editor (not a DR).** The twelve-point panel's first mode carries only 11.6 % of the
panel mass; the mass-dominant mode is 189.5 Hz with 67.9 %. Chapter 8 (and Chapter 10) model each wing as one
oscillator at 127.97 Hz with the whole mass, which is conservative for the first-mode requirement.

**Assumptions introduced:** snubber stiffness 1e6 N/m (sensitivity only); bolt load factor 0.2; illustrative S–N
curve N = 1e6 (100 MPa/S)^5; exposures 60 s acceptance and 120 s flight at MPE; life factor 4.

### Drafting log — Chapter 10 (`analysis/CHANGES_ch10.md`)

### CHANGES_ch10 — Chapter 10, Finite element modelling with open solvers

#### 2026-12-01 — first draft

- Wrote `chapters/10_finite_element_modelling.md` (about 7 500 words): sections 10.1–10.8 as PLAN.md, four worked
  examples, five figures, five tables, summary and nine problems with answers.
- Installed Gmsh 4.15.2 (pip) and CalculiX ccx 2.21 (apt `calculix-ccx`) in the drafting environment. Scripts:
  `ch10_fe_common.py` (Gmsh/ccx route, parsers, ground springs), `ch10_fe_benchmarks.py`, `ch10_eosat1_fe.py`,
  `ch10_eosat1_post.py` (no solver needed), `ch10_fe_modeshapes.py`, `ch10_wall_variant.py`, `ch10_problems.py`.
  Cached results `out/ch10_*.json` and `out/ch10_eosat1_mesh.npz`, so figures rebuild without the solvers.
- Headline results: SSSS benchmark S8R within 0.72 % on 28 elements (converges to −0.26 %); EOSAT-1 model passes the
  ECSS-E-ST-32-03 checks (six rigid modes, strain energy 7.6e-16 J, reactions 12.4000 kg); first mode 123.5 Hz,
  3.163 kg (Ch. 8 lumped 122.5 Hz, 3.157 kg); imager 13.43/10.10/13.19 g rms vs WE 9.1 13.72; deck MoS +8.19/+9.76.

**Model checks that found errors (reported in the text as teaching cases):** spiders sharing deck nodes gave two
spurious zero-energy modes; `*DLOAD` without `OP=NEW` accumulated gravity cases; enforcing rigid motion through ground
springs did not move the structure (the check enforces motion on structural nodes instead).

**Design-review finding S1-DR-32 (provisional number).** AOCS unit on the 3 mm plain +Z deck and −Y wall at 191.5 Hz
(184.9 Hz on the finest mesh), below Chapter 8's 200 Hz allocation. Options: ribbed +Z (and mid) deck; strut to the
+Y wall; accept after coupled random analysis. Recommended: ribbed deck.

**Mass-budget observation (for Ch. 12 / editor).** The FE CG is (0.00, −5.14, +3.37) mm against H1b's
(0.0, −5.1, +0.4) mm; the 3.0 mm in Z is the deck mass distribution (−Z deck 0.133 kg, others 0.3335 kg) that the
budget lumps at the centre. With the decks at their stations the budget and model agree to 0.04 mm. Recorded as
S1-X10-03.

**Plan deviations.**
- The CalculiX manual §5.1 cantilever is replaced by an Euler–Bernoulli cantilever benchmark (B32 and S8R) and the
  SSSS plate; the manual example's inputs were not re-read in this pass.
- Analyses run with ccx 2.21 while CCX-2.24 is cited (keywords unchanged; noted in SOURCES_ch11.md).
- Wings, imager and propulsion module are oscillators (as Ch. 8) instead of rigid point masses; walls use a
  bending-equivalent thickness (S1-X10-01); −Z deck is the Ch. 6 ribbed plate as an equivalent shell with rib-stress
  recovery; stowed wings on the ±X faces (S1-DR-01).
- `tools/fe-route/` does not exist; the scripts are its prototype. code_aster cross-check left as Problem 10.7.
- Figures `fig_s1_10_1`–`fig_s1_10_5` as planned; Fig 10.5 shows an EXPLAINED status for the CG row.

### Drafting log — Chapter 11 (`analysis/CHANGES_ch11.md`)

### CHANGES_ch11 — Chapter 11, Mechanisms and deployables

#### 2026-12-01 — first draft

- Wrote `chapters/11_mechanisms_deployables.md` (about 8 700 words): sections 11.1–11.8 as PLAN.md, five worked
  examples, five figures, six tables, summary and eight problems with answers.
- Scripts: `ch11_spring_sizing.py`, `ch11_deploy_dynamics.py`, `ch11_burnwire.py`, `ch11_tipoff.py`,
  `ch11_wing_loss.py` (runs `sim/tools/power_budget.py` on temporary config copies), `ch11_deploy_tm.py` (production
  `EPSBasicModel`, driven as `power_budget.py` drives it), `ch11_problems.py`. Nothing in `sim/` modified.
- Re-read ECSS-E-ST-33-01 clauses 4.7.5 and 4.8 and EXOpod Nova §2.3/§2.5 (WebFetch, 2026-12-01); additions in
  `SOURCES_ch11.md`. New design values in `EXTENSIONS_ch11.md` (S1-X11-01 to -04).
- Headline results: T_min 68.5 / 56.5 mN·m; springs give margins +0.20 / +0.16; wing deploys in 0.69 s; fold latch
  absorbs 0.56 J; clamp ≥ 103.7 N per snubber (random governs); burn wire 0.224 Ω, cuts in 0.87 s at 1.5 A;
  one wing lost leaves EOL margin ratio 1.21 (1.05 imaging), both lost is power-negative; detumble 3886 s from 10 °/s.

**Design-review finding S1-DR-31 (provisional number).** Outer fold latches at 25.6 rad/s and absorbs 0.56 J;
27° overtravel on Chapter 8's 5 N·m/rad latched stiffness, 7.5 N·m peak on a 50 N·m/rad stop. Options: lower fold
spring energy, damper, compliant stop with positive lock, release sequencing. Recommended: (a) + (c), with latch
shock measured (ECSS-E-ST-33-01 4.8.3.3.5).

**Uses S1-DR-01** (Ch. 1/6): stowage on ±X; checks MEC-08: 10 mm stack against at least 25.0 mm protrusion allowance
(EXOpod Table 1, Y value to be confirmed in the ICD).

**Observations for other volumes (not DRs).** (1) The UHF dipole on −X is covered by the stowed −Y wing; O1's order
(LEOP-004 wings, COM-006 antenna) is compatible and should also be enforced in flight software. (2) The UHF beacon
transmits from about 31 min with its dipole stowed (S8 link budget). (3) `geometry.yaml` calls the deployable the
UHF tape-spring dipole while the `ttc.yaml` comment ties its release to the S-band high rung (simulator owners).

**Plan deviations.**
- Fig 11.5 uses the production EPS model driven directly instead of a cached CSV from a full simulator run.
- WE 11.4 (tip-off) placed in §11.8 and WE 11.5 in §11.7; spring sizing uses the latch plunger as the S term and the
  separation tumble as T_D; travel angles 90°/180° assumed.
- Problems 4 and 6 have answer guides rather than single numbers (fault-finding and simulator exercises).

### Drafting log — Chapter 12 (`analysis/CHANGES_ch12.md`)

### S1 — Change log, Chapter 12

#### 2026-12-01 — Drafting pass (agent for Chapters 12–14, appendices, front and back matter)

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

### Drafting log — Chapter 13 (`analysis/CHANGES_ch13.md`)

### S1 — Change log, Chapter 13

#### 2026-12-01 — Drafting pass (agent for Chapters 12–14, appendices, front and back matter)

**Written.** `chapters/13_structural_test.md` (about 7 100 words): §13.1–13.10 per PLAN.md, four worked examples (13.1 level
derivation, 13.2 sine burst, 13.3 signature prediction, 13.4 interface-force prediction and notching), four tables, four
figures, nine problems with answers.

**Scripts.** `ch13_test_levels.py`, `ch13_signature.py` (uses the Ch. 14 stick model), `ch13_problems.py` →
`out/ch13_*.json`; `NUMBERS_ch13.md`; `SOURCES_ch13.md` (ECSS-E-ST-10-03 Table 4-1 tolerances and clause 6.5.2 criteria read).

**Figures.** fig_s1_13_1_test_spec, _2_signature, _3_notching, _4_test_flow.

**Results.** Envelope 8.19 g rms (breakpoint integral and numerical maximum agree); tolerance band 6.76–11.57 g rms,
overall ±10 % 7.37–9.01 g rms; sine burst 12.5 g axial / 21.25 g lateral at 25 Hz (4.3 % overshoot from the 122.5 Hz mode,
stroke-limited below 20.5 Hz laterally); 3σ interface force about Y 2 942 N vs 2 584 N strength-test force at Q = 10
(notch −1.3 dB at 352–431 and 584–714 Hz); a 15 % imager-joint stiffness loss passes the ECSS system criterion and shows only
on the imager channel → unit-level criteria added to the specification.

**Plan deviations.** The 5 % frequency-shift criterion is the ECSS one (clause 6.5.2.7), not an assumed practice as PLAN
said. WE 13.2 of the plan (pre-test prediction) is split into WE 13.3 (signature) and WE 13.4 (interface force and notch);
WE 13.4 of the plan (sequence and duration) is §13.10.3. Axial notching left to the Ch. 10 FE axial modes (Ch. 8 models
only the lateral planes). EXOpod "TestPod" not named as a product (not in SOURCES.md); a generic test pod is described.
NASA-STD-7001 not used (content not read).

**Notes for the editor.** Ch. 8 allocates the imager bracket ≥ 384.7 Hz (S1-X8-02) while H5/WE 9.1 use 300 Hz; at 384.7 Hz
the imager response is 15.5 g rms, 46.6 g 3σ, 503 N (stated in §13.10.1).

**Design-review findings.** None against the baseline (the notch and the unit-level criteria are test-specification
decisions).

Nothing outside the named files was changed. No git commit.

### Drafting log — Chapter 14 (`analysis/CHANGES_ch14.md`)

### S1 — Change log, Chapter 14

#### 2026-12-01 — Drafting pass (agent for Chapters 12–14, appendices, front and back matter)

**Written.** `chapters/14_correlation_closeout.md` (about 6 400 words): §14.1–14.8 per PLAN.md, four worked examples
(14.1 correlation, 14.2 update, 14.3 final margins, 14.4 handover), six tables, three figures, eight problems with answers.

**Scripts.** `ch14_correlation.py` (Ch. 8 X model with rail-end springs; synthetic test stated as such), `ch14_final_margins.py`,
`ch14_handover.py`, `ch14_problems.py` → `out/ch14_*.json`; `NUMBERS_ch14.md`.

**Figures.** fig_s1_14_1_mac, _2_freq_corr, _3_vmatrix.

**Results and checks.** Rigid-spring limit reproduces Ch. 8 WE 8.1 to all digits. Before update the 49.8 %-mass mode is 8.1 %
off (fails 5 %) and XOR off-diagonal 0.114 (fails 0.10) while all MAC ≥ 0.925; after update all Δf ≤ 0.11 %, MAC ≥ 0.998, XOR
0.028. Three of four parameters recovered within 4.5 %; k_θ unidentified (sensitivity ≤ 0.019; scan shows 0.05–0.4 fit within
0.33 %). Final margins with K_M 1.0: all ECSS-chain margins rise (rail end +42.97 equals Ch. 4's direct value); the tie line
(factor 2, no K_M) falls from +1.17 to +1.12 because the update stiffens the wing hold-downs. Verification matrix: 15
requirements (STR-01–12 from Ch. 1; STR-13–15 added from Ch. 12). Handover: no structural slew limit (root moment 1.11 mN·m);
deployed-wing settling 35 s at assumed ζ = 0.01.

**Plan deviations.** The synthetic test perturbs the stick model of Ch. 8 instead of the Ch. 10 FE model (keeps the
correlation reproducible without CalculiX). The WE 8.4 slew constraint of the plan becomes "no structural limit" plus a
settling recommendation.

**Design-review findings.** None new; the chapter uses the final IDs of Appendix E.

Nothing outside the named files was changed. No git commit.

### Drafting log — front and back matter (`analysis/CHANGES_chFM.md`)

### S1 — Change log, front matter, appendices, back matter and the findings register

#### 2026-12-01 — Drafting pass (last agent of the volume)

**Written.**
- `chapters/00_front_matter.md` (about 2 000 words): title block, How to Use This Book (audience, parts, EOSAT-1, numbers,
  extensions and findings, conventions), Using This Book with the C2O Tools (tool-map names `struct`, `fe_bridge`,
  `testlevels`; none released; scripts carry the methods).
- `chapters/91_appendix_a_material_data.md` — tables generated by `analysis/chApp_A_material_table.py` from the Ch. 3 and
  Ch. 5 property dictionaries (ast, no execution).
- `chapters/92_appendix_b_validation_cases.md` — written by `analysis/chApp_B_write_appendix.py` from
  `analysis/chApp_B_validation_report.py` (29 cases read from the chapter scripts' JSON outputs).
- `chapters/93_appendix_c_derivations.md` — seven derivations, checks in `analysis/chApp_C_derivation_checks.py`.
- `chapters/94_appendix_d_eosat1_structural_data_sheet.md` — values from `analysis/chApp_D_datasheet.py`.
- `chapters/95_appendix_e_design_review_register.md` — the register (Appendix E was not in PLAN.md; added because the
  task asks for one register of findings).
- `chapters/99_back_matter.md` — About This Book, Licence, Acknowledgement of Generative AI, Colophon, adapted from O1.

**Findings register (final IDs).** S1-DR-01 ← DR-01 (Ch. 1) and DR-21 (Ch. 6); S1-DR-02 ← DR-02 (Ch. 2); S1-DR-03 ← DR-03
(Ch. 4); S1-DR-04 ← DR-22 (Ch. 6); S1-DR-05 ← DR-32 (Ch. 10); S1-DR-06 ← DR-31 (Ch. 11); S1-DR-07/08/09 ← DR-12/13/14
(Ch. 12); S1-DR-10 ← E-14. Chapters 12–14 and the appendices use the final IDs; **the editor must apply the map to Chapters
1–11**, which still carry the provisional numbers. Findings of Chapters 9–11 were read from the chapter texts and checked against CHANGES_ch10 and CHANGES_ch11
(CHANGES_ch09 had not been written when this pass closed; Chapter 9 records no new finding).

**Consistency notes for the editor.**
- A286 appears with σ_y 827 / σ_u 1103 MPa (Ch. 3) and 880 / 1100 MPa as the fastener class (Ch. 5–7); Appendix A lists both.
- Ch. 10's FE model carries the imager bracket at 384.7 Hz (Ch. 8 allocation) while H5, Ch. 9, Ch. 12–14 use 300 Hz (E-13).
- Ch. 1–4 use blockquoted worked examples and numbered reference lists; Ch. 5–14 use bold headings and keyed lists.
- Figures of Ch. 12 and 13 renumbered in order of appearance relative to PLAN.md.
- PLAN.md not edited (task limits writes); appendix E and the STR-13–15 requirements should be added to it.

Nothing outside the named files was changed. No git commit.


## 2026-12-04 — Iodine propulsion baseline (partial revision)

- `analysis/ch12_tank.py`: designs the former module's 560 cm³ tank as a worked example; its four values (560 cm³, 22.0 bar, 0.400 kg, 1240 kg/m³) and the former 26 bar S12 high limit on parameter 0x0B01 (retired) are held as constants. Rerun; outputs unchanged.
- `analysis/ch12_mass_properties.py`: iodine unit 0.82 kg dry, 96 × 96 × 113 mm; 0.378 kg of iodine; unallocated 1.10 kg (0.77 + 0.33 saved, held as margin by prop.yaml); thrust 0.80 mN, 20-minute arcs, 1800 s watchdog. Rerun: wet 12.378 kg; CG wet (0, −5.15, −1.07) mm, dry (0, −5.31, −2.74) mm; stowed dry inertia diag(0.2026, 0.1633, 0.0790) kg·m²; deployed (0.4478, 0.1568, 0.3177); 0.0051 N·m·s per arc against 0.060 N·m·s.
- `analysis/ch05_common.py` rerun (wet mass 12.378 kg now read from prop.yaml). The S1 NX decks that use it were not rerun (heavy FE jobs); the Chapter 5 and later numbers that depend on the wet mass (0.18 % lower) still carry 12.40 kg and should be refreshed when the decks are next run.
- Chapter 12: status note at §12.1; WE 12.2 inputs and results (CG, inertia, solid-box bracket, deployed tensor); §12.2.4 migration; WE 12.3 iodine paragraph with the former case kept; S1-DR-07 and S1-DR-09 closed (kept as worked findings); new S1-DR-11, the 113 mm unit against the 100 mm body X (owners S1, V2, S5); Table 12.3. Appendix E register updated.
- Figures 12.2 and 12.3 rerun on the new mass properties.
- Second pass (2026-12-04): Chapter 1 text, Table 1.1 (iodine unit 0.82 + 0.378 kg; unallocated 1.10 kg) with a note that Chapters 5–11 and 13 were computed with the former masses and are to be refreshed with the NX decks, WE 1.x axial load 12.378 × 10 g0 = 1 213.9 N (303.5 N per rail end, 7.18 MPa), STR-01 margin 22.6 %, STR-03 CG (0.0, −5.2, −1.1) mm, summary. Chapter 12 thrust-line offset corrected to the script's 5.26 mm wet and 5.98 mm dry (the text still carried the former 5.16 and 5.47 mm). Appendix D regenerated from `chApp_D_datasheet.py` (mass, CG, inertia, offset, no pressure vessel, unit envelope row, prop-strut frequency marked to rerun). Draft PDF rebuilt 2026-12-04. Still open: the NX decks and the chapters that depend on them; S1 `00_baseline_check.py` still reports the former 0.77 kg unallocated through `tcs_unallocated_kg`.
- Third pass (2026-12-04): `analysis/00_baseline_check.py` H1 now counts the 0.82 kg iodine unit instead of the former 1.15 kg module (`tcs_unallocated_kg` 0.77 → 1.10 kg, node sum 11.23 → 10.90 kg); rerun: wet 12.378 kg, excess over CDS 0.378 kg (3.2 %), Nova margins 11.6 % and 22.6 %, layout CG wet (0.0, −5.2, −1.1) mm and dry (0.0, −5.3, −2.7) mm, thrust-line offset 5.26 mm, rail-end example 1 213.9 N and 7.18 MPa. NUMBERS.md H1, H1b and H6.7 updated; the N-rows of Chapters 1–5 that quote 12.40 kg stay with the NX-deck refresh noted above.

## 2026-12-15 — GenCube research review (findings S1-R2-01 to S1-R2-14)

Applied the round-2 review of 15 December 2026 (`15b_books_S1_S2_S3_S4.md`) under the change brief of the same day.

- **Front matter.** Series legal notice between `legal-notice:v1` markers. EOSAT-1 description brought to the iodine baseline (0.378 kg, 12.378 kg wet, iodine thruster), with a sentence on the former module.
- **Board model (S1-R2-01, -02, -03, -04; wrong, check, finding, missing).** `analysis/ch06_plates.py` now pins the OBC board at the four PC/104 mounting holes (5.08, 5.08), (85.09, 5.08), (8.89, 90.805), (82.55, 90.805) mm in place of a symmetric 5 mm inset, and records the effective mass of each mode. Rerun: four holes 139.8 Hz (was 134.1), Γ 1.398, 82 % effective mass, 9.37 g rms, 39.3 g, 0.499 mm, 298 microstrain; with a centre support 431.6 Hz dominant (was 410.1), 101.6 g, 0.136 mm, 230 microstrain. `ch07_joints.py` rerun (WE 7.4: 0.771 N, 164 MPa, margin +60, 8391 cycles). `out/ch08_dynamics.json`: only the board frequency of WE 8.3 was updated, by hand (see the note for the owner below). WE 6.1, its summary line and Problem 6.6, WE 7.4, Table 8.3 and its interpretation, S1-X6-02 and S1-X8-02 follow. The text states that a bought PC/104 board has no centre hole and that the centre support applies to a project-designed board only; the published test range (270–500 Hz, second-hand) is set beside the pinned-plate bound with a marker; pitch conventions of 15, 15.24 and 16 mm are named; the 3.5 boards of the 0.35 kg node are stated against S2's 4.7.
- **New finding S1-DR-12** (Chapter 8, Appendix E): the board frequency allocation rests on a centre standoff that a bought board cannot take.
- **Joints (S1-R2-05, -06; missing, check).** §7.6: the NASA-STD-5020B locking rule as a requirement and the stack rod as the adhesive-only case; vendor M3 torque as a data point. WE 7.3: vendor M2.5 torque added as a marked second data point; the example's 0.50 N·m is unchanged.
- **New §12.5 "Mounting a board stack and units without a common pattern"** (S1-R2-07, -08; missing), about 1 600 words: the board as a mechanical part, rods and spacers and the load path to the rails, WE 12.5 (OBC stack), the unit tray. New script `analysis/ch12_stack_mount.py` and `out/ch12_stack_mount.json`. Former §12.5 and §12.6 are now §12.6 and §12.7; references in Chapters 12 and 14 and Appendix E updated. The points left for a later edition are listed at the end of the section.
- **Thruster protrusion and the stowed wing (S1-R2-09; inconsistent, finding).** S1-DR-11 now says that option (b) passes under the stowed −Y wing stack and gives the two ways out with the 23 mm total (92 % of the 25.0 mm allowance); Chapter 11 §11.3, Table 12.3, Appendix D and the register carry it.
- **Nova protrusion (S1-R2-10; check).** Second reading of Table 1 (size classes) added with a marker; MEC-08 still uses 25.0 mm.
- **Test levels (S1-R2-11; missing).** Table 13.1 SpaceX row filled, with markers.
- **Shock wording (S1-R2-12; check; owner ruling 11).** Chapters 2, 9 (Problem 7) and 13, Table 2.2, Appendix D, S1-DR-02 and E-05 no longer say that shock is verified by analysis and similarity; they state a decision not to run a test that the guide advises, with its evidence, marked to be checked against RPUG §6.1 and Table 6-2. No test added.
- **Fleet route (S1-R2-13; fine).** No change.
- **CDS numbers by size and the 366.0 mm length (S1-R2-14; owner ruling 12).** Every 366 mm occurrence in the volume is the EOSAT-1 body length and is correct; Chapter 1 now states that 366.0 mm is the CDS 6U and 12U rail length and that Exolaunch calls 340.5 mm standard and 365.9 mm XL. New Table D.2. The J-SSOD mass does not appear in this volume.
- **Internal inconsistencies.** Former-module values corrected in the front matter, WE 1.1 inputs, Table 2.2 (WE 2.1 annotated), Table 14.5 (STR-01, STR-03) and the handover sheet; provisional finding numbers in `EOSAT1_EXTENSIONS.md` replaced by the final ones (S1-DR-04, -05, -06). `analysis/chApp_D_datasheet.py` exists; no correction needed.
- **Logs.** `NUMBERS.md` and `analysis/NUMBERS_ch06.md`, `_ch07.md`, `_ch12.md` (rows N6.50–N6.53, N7.30, 12.60–12.66); `SOURCES.md` section K; `EOSAT1_EXTENSIONS.md` and `analysis/EXTENSIONS_ch06.md`, `_ch08.md`.

**For the owner.**
- Rerunning `analysis/ch08_dynamics.py` changes many of its stored outputs by up to 0.2 % because the script now reads the 1.528 kg iodine unit where the stored JSON and the Chapter 8 text hold the former 1.55 kg module. The stored file was kept and only the board frequency changed; the full rerun belongs with the refresh that Chapter 1 already announces.
- Figures were not regenerated (no figure plots the board case).
- Not confirmed against primary documents and marked in the text: the Brummitt thesis values; RPUG §6.1 and Table 6-2; Nova Table 1 protrusion columns; the vendor M2.5 torque; the connector qualification level; the unit mounting patterns of §12.5.3; the 1U and 2U CDS lengths of Table D.2.
- No French copy of this volume exists; English only.

Nothing outside `books/S1-spacecraft-structures/` was changed. No git commit.

## 2026-12-15 — Owner rulings of 15 December 2026: findings recorded between volumes

- **S1-DR-13.** Appendix E (identifier map, entry, status table): V2's launch ICD and the E-10 layout table still carry the former module's centre of gravity, (0.0, −5.1, +0.4) mm, against (0.0, −5.2, −1.1) mm in NUMBERS H1b.1 (with V2-DR-23). No value changed.

## 2026-12-15 — Third pass: former-module results labelled, finding S1-DR-14

- **No rerun.** The analysis scripts do not take the propulsion unit's mass as an input. Its dry mass is a constant in `_s1common.py`, `ch01_mass_breakdown.py`, `ch05_common.py`, `ch05_beams.py`, `ch08_dynamics.py` and `ch14_correlation.py` (1.15 kg) and in `ch10_eosat1_fe.py` (1.55 kg wet, 0.77 kg unallocated), while the propellant is read from `prop.yaml`; run today they would use a 1.528 kg module at 12.378 kg, which is neither the former module nor the iodine unit of Table 1.1. The finite-element model of Chapter 10 needs Gmsh and CalculiX, which are not installed here, and Chapters 13 and 14 read the results of Chapters 4 to 8. No script was changed or run, no stored output or figure was touched, and no number in the text was changed.
- **Labels.** A note "Computed for the former module" at the head of Chapters 4, 5, 8, 10, 13 and 14, naming the worked examples, tables and figures concerned. Labels at the inputs: Chapter 4 WE 4.3 and WE 4.4 (inputs, Table 4.4 caption and its two propulsion rows); Chapter 5 WE 5.1 (opening sentence and inputs), WE 5.2, WE 5.3, WE 5.4 inputs; Chapter 8 WE 8.1 (masses, module oscillator, Table 8.1 and Figure 8.4 captions), problems 8.5 and 8.6; Chapter 10 §10.2.2, WE 10.2 inputs, Table 10.3 caption; Chapter 11 §11.5 (12.40 kg); Chapter 12 problem 3; Chapter 13 WE 13.2 and WE 13.4 inputs and the test-article line of Table 13.4; Chapter 14 WE 14.1 inputs and sanity check; Appendix B effective-mass row; S1-DR-03 analysis in Appendix E.
- **New finding S1-DR-14** (Appendix E: identifier map, entry, status table): lists the affected tables and figures, the script constants and the order of a refresh; cross-references S1-DR-13 and V2-DR-23. The paragraph under Table 1.1 now names the chapters concerned and the finding. §14.8 counts fourteen findings, twelve open, and names S1-DR-13 and S1-DR-14.
- No French copy of this volume exists; English only. PDFs not rebuilt.
